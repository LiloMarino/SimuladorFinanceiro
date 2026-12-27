"""As assembleias de quem tem cota: uma votação por pauta, do convite ao desfecho. A troca de
comando é de toda entidade; as outras pautas vêm de `VentureRules.agendas`."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any, cast

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import (
    FundAssemblyBlock,
    VentureAssemblyDTO,
    VentureAssemblyVoteDTO,
)
from backend.core.enum import (
    FundAssemblyAgenda,
    FundAssemblyStatus,
    FundBuybackState,
    PlayerKind,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    UnprocessableEntityError,
)
from backend.features.market_maker.sessions import window_end
from backend.features.ventures.rules import (
    AgendaRules,
    AssemblyBlock,
    Tally,
    VentureWords,
)
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.ventures.market import VentureMarket

# Pregões da votação, contando o da abertura, e pregões que o aliado tem para aceitar o convite
ASSEMBLY_SESSIONS = 5
INVITE_SESSIONS = 5

# A fração das cotas em circulação que dá o direito de convocar: 0,10 é 10%
CONVENE_SHARE = Decimal("0.10")

# Meses entre uma assembleia e a seguinte na mesma entidade, contados do fim da anterior
INTERVAL_MONTHS = 3

REPLACE_MANAGER = FundAssemblyAgenda.REPLACE_MANAGER

# Os estados da assembleia que ainda corre: o convite e a votação
ACTIVE = (FundAssemblyStatus.INVITED, FundAssemblyStatus.VOTING)


def tally(
    *,
    total: Decimal,
    manager_player_id: int,
    holdings: Mapping[int, Decimal],
    votes: Mapping[int, bool],
) -> Tally:
    """Apura a troca de comando sobre as cotas que cada jogador tem agora.

    O gestor não vota: as cotas dele contam contra. Quem tem cota e votou pesa o que tem;
    quem não votou, os bots e o formador de mercado (o que sobra de `total`) abstêm.
    """
    in_favor = Decimal(0)
    against = holdings.get(manager_player_id, Decimal(0))
    for player_id, quotas in holdings.items():
        if player_id == manager_player_id or quotas <= 0:
            continue
        vote = votes.get(player_id)
        if vote is True:
            in_favor += quotas
        elif vote is False:
            against += quotas
    non_voting = max(Decimal(0), total - sum(holdings.values(), Decimal(0)))
    return Tally(
        in_favor=in_favor,
        against=against,
        abstention=total - in_favor - against,
        non_voting=non_voting,
    )


def convene_block(
    *,
    quotas: Decimal,
    total: Decimal,
    is_manager: bool,
    listed: bool,
    active: bool,
    last_end: date | None,
    today: date,
    grace_ends: date | None = None,
    held: AssemblyBlock | None = None,
) -> AssemblyBlock:
    """Por que alguém não pode convocar a troca de gestor agora, e quando o intervalo, a carência ou a pauta que a segura libera; nulo quando pode.

    `held` é o impedimento de outra pauta em votação, o último a valer.
    """
    if grace_ends is not None and today < grace_ends:
        return "grace", grace_ends
    if not listed:
        return "unlisted", None
    if is_manager:
        return "manager", None
    if active:
        return "pending", None
    if quotas < total * CONVENE_SHARE:
        return "share", None
    if last_end is not None:
        next_allowed = add_months(last_end, INTERVAL_MONTHS)
        if today < next_allowed:
            return "interval", next_allowed
    return held or (None, None)


def block_message(
    words: VentureWords, block: FundAssemblyBlock, next_allowed: date | None
) -> str:
    """O texto dos impedimentos da troca de comando, que as outras pautas também usam."""
    venture = words.venture
    the_venture = venture.the.capitalize()
    match block:
        case "unlisted":
            return f"{the_venture} ainda não abriu o capital."
        case "manager":
            return f"{words.manager.the.capitalize()} não convoca assembleia contra si mesmo."
        case "pending":
            return f"{the_venture} já tem uma votação aberta desta pauta."
        case "share":
            return (
                f"Convocar exige {CONVENE_SHARE:.0%} das {words.quotas} {venture.of}."
            )
        case "grace" if next_allowed is not None:
            return (
                f"A assembleia só abre depois da carência, em {next_allowed:%d/%m/%Y}."
            )
        case "interval" if next_allowed is not None:
            return f"{the_venture} aceita nova assembleia a partir de {next_allowed:%d/%m/%Y}."
        case _:
            return f"{the_venture} não aceita assembleia agora."


class ReplaceManager[V: Venture, A: VentureAssemblyDTO](AgendaRules[V, A]):
    """A troca de comando: quem tem cota convoca, indica quem assume, e o gestor não vota."""

    wins = FundAssemblyStatus.REPLACED
    loses = FundAssemblyStatus.KEPT
    joint = False

    def __init__(self, assemblies: Assemblies[V, A]) -> None:
        self._assemblies = assemblies

    def block(
        self,
        venture: V,
        player_id: int,
        today: date,
        holdings: Mapping[int, Decimal] | None,
    ) -> AssemblyBlock:
        assemblies = self._assemblies
        held = assemblies.holdings(venture) if holdings is None else holdings
        last = next(
            (
                a
                for a in reversed(venture.assembly_history)
                if a.agenda is REPLACE_MANAGER
            ),
            None,
        )
        return convene_block(
            quotas=held.get(player_id, Decimal(0)),
            total=venture.account.quotas,
            is_manager=player_id == venture.terms.manager_player_id,
            listed=venture.listed,
            active=REPLACE_MANAGER in venture.assemblies,
            last_end=last.closed_on if last else None,
            today=today,
            grace_ends=assemblies.grace_ends,
            held=next(
                (
                    block
                    for agenda in assemblies.agendas.values()
                    if (block := agenda.holds_control_change(venture)) is not None
                ),
                None,
            ),
        )

    def can_vote(self, venture: V, player_id: int) -> bool:
        return player_id != venture.terms.manager_player_id

    def refusal(self, venture: V, player_id: int) -> str | None:
        if self.can_vote(venture, player_id):
            return None
        words = self._assemblies.market.rules.words
        manager = words.manager
        return (
            f"{manager.the.capitalize()} não vota: as {words.quotas} "
            f"del{'a' if manager.feminine else 'e'} contam contra"
        )

    def tally(
        self,
        venture: V,
        holdings: Mapping[int, Decimal],
        votes: Mapping[int, bool],
    ) -> Tally:
        return tally(
            total=venture.account.quotas,
            manager_player_id=venture.terms.manager_player_id,
            holdings=holdings,
            votes=votes,
        )

    def holds_control_change(self, venture: V) -> AssemblyBlock | None:
        return None

    def apply(self, venture: V, assembly: A, today: date) -> None:
        """Vencendo a troca, o indicado assume na hora."""
        candidate_id = assembly.candidate_player_id
        if candidate_id is None:
            return
        market = self._assemblies.market
        names = self._assemblies.nicknames()
        headlines = market.rules.headlines()
        previous = assembly.previous_manager_player_id
        if assembly.status is not self.wins:
            market.announce(
                today,
                headlines.assembly_kept(venture.ticker, names.get(previous, "?")),
            )
            return
        self._assemblies.replace_manager(venture, candidate_id)
        market.announce(
            today,
            headlines.assembly_replaced(
                venture.ticker,
                names.get(previous, "?"),
                names.get(candidate_id, "?"),
            ),
        )
        market.rules.after_assembly_replacement(venture, previous, today)


class Assemblies[V: Venture, A: VentureAssemblyDTO]:
    """As assembleias das entidades de um mercado.

    O estado vivo mora em `Venture` (a assembleia ativa e os votos de cada pauta e as concluídas
    pelo voto); esta classe valida, grava e apura, e a regra de cada pauta aplica o desfecho.
    """

    def __init__(self, market: VentureMarket[V]) -> None:
        self.market = market
        # A troca de comando só abre a partir deste dia; nulo, sem carência
        self.grace_ends: date | None = None
        self._replace = ReplaceManager(self)

    @property
    def agendas(self) -> dict[FundAssemblyAgenda, AgendaRules[V, Any]]:
        """A regra de cada pauta, na ordem de `FundAssemblyAgenda`, que é a da apuração."""
        rules: dict[FundAssemblyAgenda, AgendaRules[V, Any]] = {
            REPLACE_MANAGER: self._replace,
            **self.market.rules.agendas(),
        }
        return {
            agenda: rules[agenda] for agenda in FundAssemblyAgenda if agenda in rules
        }

    # =========================
    # Estado gravado
    # =========================

    def load(
        self, venture_id: int
    ) -> tuple[
        dict[FundAssemblyAgenda, A],
        dict[FundAssemblyAgenda, dict[int, bool]],
        list[A],
    ]:
        """As assembleias ativas por pauta com os votos delas e as concluídas pela votação, da mais antiga à mais nova."""
        rows: list[A] = self.market.rules.assembly_store().assemblies(venture_id)
        active = {a.agenda: a for a in rows if a.status in ACTIVE}
        votes = {
            agenda: {
                v.player_id: v.in_favor for v in repository.venture.assembly_votes(a.id)
            }
            for agenda, a in active.items()
        }
        return active, votes, [a for a in rows if self._by_vote(a.status)]

    def _by_vote(self, status: FundAssemblyStatus) -> bool:
        """Se a assembleia foi concluída pela votação: o convite recusado, vencido ou cancelado não conta."""
        return any(
            status in (rules.wins, rules.loses) for rules in self.agendas.values()
        )

    # =========================
    # Cotas
    # =========================

    def holdings(self, venture: V) -> dict[int, Decimal]:
        """As cotas dos jogadores (sem bots) na carteira pessoal, por id de jogador."""
        return self.held_by(venture, bots=False)

    def held_by(self, venture: V, *, bots: bool) -> dict[int, Decimal]:
        """As cotas na carteira pessoal dos participantes que são bots (`bots`) ou jogadores."""
        held: dict[int, Decimal] = {}
        for player in self.market.participants():
            if (player.kind == PlayerKind.BOT) is not bots:
                continue
            position = self.market.engine.broker.get_positions(player.client_id).get(
                venture.ticker
            )
            if position is not None and position.size > 0:
                held[player.id] = position.size
        return held

    def nicknames(self) -> dict[int, str]:
        return {player.id: player.nickname for player in self.market.participants()}

    def score(
        self,
        venture: V,
        agenda: FundAssemblyAgenda,
        holdings: Mapping[int, Decimal] | None = None,
    ) -> Tally:
        """O placar de agora da votação da pauta; as cotas são as de agora."""
        held = self.holdings(venture) if holdings is None else holdings
        return self.agendas[agenda].tally(
            venture, held, venture.assembly_votes.get(agenda, {})
        )

    def can_vote(
        self,
        venture: V,
        agenda: FundAssemblyAgenda,
        player: PlayerDTO,
        holdings: Mapping[int, Decimal],
    ) -> bool:
        """Se `player` tem voto na pauta: cotista jogador que a regra dela aceita."""
        if player.kind == PlayerKind.BOT or holdings.get(player.id, Decimal(0)) <= 0:
            return False
        return self.agendas[agenda].can_vote(venture, player.id)

    def open_votes_for(self, player: PlayerDTO) -> list[tuple[V, A]]:
        """As votações abertas em que `player` pode votar e ainda não votou, com a entidade de cada uma."""
        found: list[tuple[V, A]] = []
        for venture in self.market.ventures.values():
            holdings = self.holdings(venture)
            found += [
                (venture, assembly)
                for agenda, assembly in venture.assemblies.items()
                if assembly.status is FundAssemblyStatus.VOTING
                and self.can_vote(venture, agenda, player, holdings)
                and player.id not in venture.assembly_votes.get(agenda, {})
            ]
        return found

    def invites_for(self, player: PlayerDTO) -> list[tuple[V, A]]:
        """Os convites de troca de comando que esperam a resposta de `player`."""
        return [
            (venture, invite)
            for venture in self.market.ventures.values()
            if (invite := venture.assemblies.get(REPLACE_MANAGER)) is not None
            and invite.status is FundAssemblyStatus.INVITED
            and invite.candidate_player_id == player.id
        ]

    # =========================
    # Convocar
    # =========================

    def block_for(
        self,
        venture: V,
        player: PlayerDTO,
        today: date,
        agenda: FundAssemblyAgenda = REPLACE_MANAGER,
        holdings: Mapping[int, Decimal] | None = None,
    ) -> AssemblyBlock:
        """Por que `player` não põe a pauta em votação agora."""
        return self.agendas[agenda].block(venture, player.id, today, holdings)

    def draft(
        self,
        venture: V,
        agenda: FundAssemblyAgenda,
        convener_player_id: int,
        today: date,
        *,
        candidate_player_id: int | None = None,
        invited: bool = False,
    ) -> A:
        """A assembleia convocada hoje, ainda sem gravar: a votação que abre já ou, com
        `invited`, o convite que espera o indicado."""
        convened = self.market.rules.assembly_dto(
            id=0,
            agenda=agenda,
            convener_player_id=convener_player_id,
            candidate_player_id=candidate_player_id,
            previous_manager_player_id=venture.terms.manager_player_id,
            status=FundAssemblyStatus.INVITED if invited else FundAssemblyStatus.VOTING,
            called_on=today,
            started_on=None if invited else today,
            ends_on=window_end(
                today, INVITE_SESSIONS if invited else ASSEMBLY_SESSIONS
            ),
            closed_on=None,
            in_favor_quotas=None,
            against_quotas=None,
            abstention_quotas=None,
        )
        return cast("A", convened)

    def add(self, venture: V, assembly: A) -> A:
        """Grava a assembleia recém-convocada e a põe na entidade, sem voto algum."""
        created = self.market.rules.assembly_store().create_assembly(
            venture.terms.id, assembly
        )
        venture.assemblies[created.agenda] = created
        venture.assembly_votes[created.agenda] = {}
        return created

    def convene(
        self,
        venture: V,
        convener: PlayerDTO,
        candidate_nickname: str | None,
        today: date,
    ) -> A:
        """Convoca a troca de comando: com o próprio convocador indicado a votação abre já; com um
        aliado, o convite espera a resposta dele."""
        rules = self.market.rules
        block, next_allowed = self.block_for(venture, convener, today)
        if block is not None:
            raise ConflictError(rules.block_message(block, next_allowed))
        nickname = (
            convener.nickname if candidate_nickname is None else candidate_nickname
        )
        candidate = next(
            (
                u
                for u in self.market.participants()
                if u.nickname == nickname and u.kind != PlayerKind.BOT
            ),
            None,
        )
        if candidate is None:
            raise UnprocessableEntityError("O indicado precisa ser um jogador da sala")
        if candidate.id == venture.terms.manager_player_id:
            raise UnprocessableEntityError(f"O indicado já é {rules.words.manager.the}")
        if (refusal := rules.candidate_block(candidate.id)) is not None:
            raise ConflictError(refusal)
        assembly = self.add(
            venture,
            self.draft(
                venture,
                REPLACE_MANAGER,
                convener.id,
                today,
                candidate_player_id=candidate.id,
                invited=True,
            ),
        )
        if candidate.id == convener.id:
            return self._open_voting(venture, assembly, today)
        return assembly

    def answer(self, venture: V, player: PlayerDTO, accept: bool, today: date) -> None:
        """O aliado indicado responde ao convite: aceitar abre a votação, recusar encerra."""
        assembly = venture.assemblies.get(REPLACE_MANAGER)
        if (
            assembly is None
            or assembly.status is not FundAssemblyStatus.INVITED
            or assembly.candidate_player_id != player.id
        ):
            noun = self.market.rules.words.venture
            raise ForbiddenError(f"Não há convite d{noun.this} esperando você")
        if accept:
            if (refusal := self.market.rules.candidate_block(player.id)) is not None:
                raise ConflictError(refusal)
            self._open_voting(venture, assembly, today)
        else:
            self.conclude(venture, assembly, FundAssemblyStatus.DECLINED, today)

    def cancel(self, venture: V, player: PlayerDTO, today: date) -> None:
        """Quem convocou cancela o convite que o aliado ainda não respondeu."""
        assembly = venture.assemblies.get(REPLACE_MANAGER)
        if assembly is None or assembly.status is not FundAssemblyStatus.INVITED:
            raise ConflictError("Não há convite esperando resposta")
        if assembly.convener_player_id != player.id:
            raise ForbiddenError("Só quem convocou cancela o convite")
        self.conclude(venture, assembly, FundAssemblyStatus.CANCELLED, today)

    def expire_invite(self, venture: V, today: date) -> None:
        """O convite que passou do último pregão sem resposta cai como recusa."""
        assembly = venture.assemblies.get(REPLACE_MANAGER)
        if (
            assembly is not None
            and assembly.status is FundAssemblyStatus.INVITED
            and today >= assembly.ends_on
        ):
            self.conclude(venture, assembly, FundAssemblyStatus.EXPIRED, today)

    def _open_voting(self, venture: V, assembly: A, today: date) -> A:
        """A votação abre hoje, com quem convocou a favor, e a manchete da convocação sai."""
        voting = assembly.model_copy(
            update={
                "status": FundAssemblyStatus.VOTING,
                "started_on": today,
                "ends_on": window_end(today, ASSEMBLY_SESSIONS),
            }
        )
        self.market.rules.assembly_store().save_assembly(voting)
        venture.assemblies[assembly.agenda] = voting
        self.record_vote(venture, voting, assembly.convener_player_id, True, today)
        if voting.candidate_player_id is not None:
            names = self.nicknames()
            self.market.announce(
                today,
                self.market.rules.headlines().assembly_called(
                    venture.ticker,
                    names.get(voting.convener_player_id, "?"),
                    names.get(voting.candidate_player_id, "?"),
                    voting.ends_on,
                ),
            )
        return voting

    def conclude(
        self,
        venture: V,
        assembly: A,
        status: FundAssemblyStatus,
        today: date,
    ) -> A:
        """Grava o fim da assembleia; as concluídas pela votação entram no histórico, de onde sai o intervalo até a próxima troca."""
        closed = assembly.model_copy(update={"status": status, "closed_on": today})
        self.market.rules.assembly_store().save_assembly(closed)
        venture.assemblies.pop(assembly.agenda, None)
        venture.assembly_votes.pop(assembly.agenda, None)
        if self._by_vote(status):
            venture.assembly_history.append(closed)
        return closed

    def cancel_open(self, venture: V, agenda: FundAssemblyAgenda, today: date) -> None:
        """Encerra sem resultado a assembleia aberta da pauta, quando o motivo dela deixa de existir."""
        assembly = venture.assemblies.get(agenda)
        if assembly is not None:
            self.conclude(venture, assembly, FundAssemblyStatus.CANCELLED, today)

    def cancel_every_open(self, venture: V, today: date) -> None:
        """Encerra sem resultado as assembleias abertas da entidade que sai do mercado."""
        for agenda in FundAssemblyAgenda:
            self.cancel_open(venture, agenda, today)

    # =========================
    # Votar e apurar
    # =========================

    def vote(
        self,
        venture: V,
        agenda: FundAssemblyAgenda,
        player: PlayerDTO,
        in_favor: bool,
        today: date,
    ) -> None:
        """O cotista vota na pauta; mudar o voto vale até o fim da votação."""
        words = self.market.rules.words
        assembly = venture.assemblies.get(agenda)
        if assembly is None or assembly.status is not FundAssemblyStatus.VOTING:
            raise ConflictError(
                f"Não há votação aberta desta pauta n{words.venture.this}"
            )
        refusal = self.agendas[agenda].refusal(venture, player.id)
        if refusal is not None:
            raise ForbiddenError(refusal)
        if not self.can_vote(venture, agenda, player, self.holdings(venture)):
            raise ForbiddenError(f"Só vota quem tem {words.quotas} {words.venture.of}")
        self.record_vote(venture, assembly, player.id, in_favor, today)

    def record_vote(
        self,
        venture: V,
        assembly: A,
        player_id: int,
        in_favor: bool,
        today: date,
    ) -> None:
        repository.venture.save_assembly_vote(
            assembly.id,
            VentureAssemblyVoteDTO(
                player_id=player_id, in_favor=in_favor, voted_on=today
            ),
        )
        venture.assembly_votes.setdefault(assembly.agenda, {})[player_id] = in_favor

    def counted(self, assembly: A, result: Tally) -> A:
        """A assembleia com o placar do fechamento."""
        return assembly.model_copy(
            update={
                "in_favor_quotas": result.in_favor,
                "against_quotas": result.against,
                "abstention_quotas": result.abstention,
            }
        )

    def advance(self, venture: V, today: date) -> None:
        """O fechamento do pregão da assembleia: o convite sem resposta cai e a votação do
        último pregão é apurada pelas cotas de agora, com o desfecho aplicado na hora."""
        # O indicado que deixou de poder assumir encerra a troca sem resultado
        swap = venture.assemblies.get(REPLACE_MANAGER)
        if (
            swap is not None
            and swap.candidate_player_id is not None
            and self.market.rules.candidate_block(swap.candidate_player_id) is not None
        ):
            self.cancel_open(venture, REPLACE_MANAGER, today)
        self.expire_invite(venture, today)
        for agenda, rules in self.agendas.items():
            assembly = venture.assemblies.get(agenda)
            if (
                rules.joint
                or assembly is None
                or assembly.status is not FundAssemblyStatus.VOTING
                or today < assembly.ends_on
            ):
                continue
            result = self.score(venture, agenda)
            closed = self.conclude(
                venture,
                self.counted(assembly, result),
                rules.wins if result.wins else rules.loses,
                today,
            )
            rules.apply(venture, closed, today)

    # =========================
    # Troca de comando
    # =========================

    def replace_manager(self, venture: V, manager_player_id: int) -> None:
        """O indicado assume: as ordens do gestor que sai saem do livro e a recompra dele cai."""
        market = self.market
        market.buyback.sync(venture)
        market.rules.before_control_change(venture, manager_player_id)
        venture.terms = venture.terms.model_copy(
            update={
                "manager_player_id": manager_player_id,
                "manager_since": market.engine.current_date,
            }
        )
        market.engine.matching_engine.cancel_all(venture.account.client_id)
        market.buyback.finish(venture, FundBuybackState.CANCELED)
