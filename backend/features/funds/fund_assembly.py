from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from backend.core.dto.fund import (
    FundAssemblyAutoVoteDTO,
    FundAssemblyDTO,
    FundAssemblyFeeDTO,
    FundAssemblyMergeDTO,
    FundAssemblyOptionDTO,
    FundAssemblyPanelDTO,
    FundAssemblyResultDTO,
    FundAssemblyRiskTypeDTO,
    FundAssemblyStance,
    FundAssemblyStatusDTO,
    FundAssemblyTallyDTO,
    FundAssemblyVoterDTO,
    FundMergeSideDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import FundAssemblyBlock
from backend.core.enum import (
    FundAssemblyAgenda,
    FundAssemblyStatus,
    FundRiskType,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    UnprocessableEntityError,
)
from backend.core.utils import next_month_turn, ratio
from backend.features.funds import headlines
from backend.features.funds.fund_comanagers import operators_of
from backend.features.market_maker.sessions import window_session
from backend.features.ventures.assembly import (
    ASSEMBLY_SESSIONS,
    CONVENE_SHARE,
    INVITE_SESSIONS,
    REPLACE_MANAGER,
)
from backend.features.ventures.assembly import block_message as common_block_message
from backend.features.ventures.rules import (
    AgendaRules,
    AssemblyBlock,
    Noun,
    Tally,
    VentureWords,
)

if TYPE_CHECKING:
    from backend.features.funds.fund_book import Fund
    from backend.features.ventures.market import VentureMarket

# Como a tela chama a gestora, quem a comanda e a fração do patrimônio dela
WORDS = VentureWords(
    venture=Noun("gestora"),
    manager=Noun("gestor", feminine=False),
    quota="cota",
    quotas="cotas",
)


FEE = FundAssemblyAgenda.FEE_INCREASE
MERGE = FundAssemblyAgenda.MERGE
RISK = FundAssemblyAgenda.RISK_TYPE_CHANGE

# As pautas da proposta do gestor: quem opera não vota e os votos que ninguém dá seguem o CDI
MANAGER_PROPOSALS = (FEE, RISK)


@dataclass(frozen=True)
class AutoVote:
    """Os votos que ninguém dá: bots cotistas e formador de mercado na proposta do gestor (taxa ou tipo de risco).

    `in_favor` é o voto dos dois: a favor quando a gestora bateu o CDI na janela de desempenho.
    """

    bots: Decimal
    market: Decimal
    in_favor: bool

    @property
    def quotas(self) -> Decimal:
        return self.bots + self.market

    @property
    def stance(self) -> FundAssemblyStance:
        return "favor" if self.in_favor else "against"


def fee_tally(
    *,
    total: Decimal,
    holdings: Mapping[int, Decimal],
    votes: Mapping[int, bool],
    excluded: Collection[int],
    automatic: Decimal = Decimal(0),
    automatic_in_favor: bool = False,
) -> Tally:
    """Apura o aumento de taxa: vota quem tem cota e não opera a gestora.

    O gestor e os co-gestores (`excluded`) não pesam nem a favor nem contra. As cotas dos bots
    e do formador de mercado (`automatic`) pesam inteiras para o lado de `automatic_in_favor`.
    """
    eligible = {
        player_id: quotas
        for player_id, quotas in holdings.items()
        if player_id not in excluded and quotas > 0
    }
    in_favor = sum((q for u, q in eligible.items() if votes.get(u) is True), Decimal(0))
    against = sum((q for u, q in eligible.items() if votes.get(u) is False), Decimal(0))
    if automatic_in_favor:
        in_favor += automatic
    else:
        against += automatic
    return Tally(
        in_favor=in_favor,
        against=against,
        abstention=total - in_favor - against,
        non_voting=total - sum(eligible.values(), Decimal(0)) - automatic,
    )


def raises_fee(fund: Fund, management_fee: Decimal, performance_fee: Decimal) -> bool:
    """Se alguma taxa pedida passa da que está em vigor: só a alta passa pela votação."""
    terms = fund.terms
    return (
        management_fee > terms.management_fee or performance_fee > terms.performance_fee
    )


def stance_of(
    player_id: int, manager_player_id: int | None, votes: Mapping[int, bool]
) -> FundAssemblyStance:
    """Para onde vão as cotas de um jogador: o gestor sempre contra, quem não votou abstém.

    Sem `manager_player_id` (a pauta em que o gestor vota como qualquer cotista) vale só o voto.
    """
    if player_id == manager_player_id:
        return "against"
    vote = votes.get(player_id)
    if vote is None:
        return "abstain"
    return "favor" if vote else "against"


def fee_block(
    *, is_manager: bool, listed: bool, active: bool
) -> FundAssemblyBlock | None:
    """Por que alguém não pode propor o aumento de taxa agora; nulo quando pode.

    Só o gestor principal propõe, sem exigir cotas e sem intervalo entre propostas.
    """
    if not listed:
        return "unlisted"
    if not is_manager:
        return "manager_only"
    if active:
        return "pending"
    return None


def merge_block(
    *,
    is_manager: bool,
    listed: bool,
    active: bool,
    today: date,
    grace_ends: date | None = None,
    merge_ends: date | None = None,
    swap_ends: date | None = None,
) -> tuple[FundAssemblyBlock | None, date | None]:
    """Por que alguém não pode propor a fusão desta gestora agora, e até quando; nulo quando pode.

    Só o gestor principal propõe, sem exigir cotas e sem intervalo entre propostas. A carência do
    modo aquisição hostil vale como na troca de gestor, e a troca de gestor em votação ou com
    convite pendente (`swap_ends`) segura a fusão até o resultado dela.
    """
    if grace_ends is not None and today < grace_ends:
        return "grace", grace_ends
    block = fee_block(is_manager=is_manager, listed=listed, active=active)
    if block == "pending":
        return block, merge_ends
    if block is not None:
        return block, None
    if swap_ends is not None:
        return "swap_open", swap_ends
    return None, None


class _FundAgenda(AgendaRules["Fund", FundAssemblyDTO]):
    """Uma pauta que só a gestora tem, apurada com quem opera tendo ou não voto."""

    wins = FundAssemblyStatus.APPROVED
    loses = FundAssemblyStatus.REJECTED
    joint = False

    def __init__(self, assemblies: FundAssemblies) -> None:
        self._assemblies = assemblies

    def holds_control_change(self, venture: Fund) -> AssemblyBlock | None:
        return None


class _ManagerProposal(_FundAgenda):
    """A proposta do gestor: só ele leva a voto, quem opera não vota, e os bots cotistas e o
    formador de mercado votam pelo desempenho."""

    agenda: FundAssemblyAgenda
    # O que se vota, como a recusa a quem opera o diz
    subject: str

    def block(
        self,
        venture: Fund,
        player_id: int,
        today: date,
        holdings: Mapping[int, Decimal] | None,
    ) -> AssemblyBlock:
        is_manager = player_id == venture.terms.manager_player_id
        return fee_block(
            is_manager=is_manager,
            listed=venture.listed,
            active=self.agenda in venture.assemblies,
        ), None

    def can_vote(self, venture: Fund, player_id: int) -> bool:
        return player_id not in operators_of(venture)

    def refusal(self, venture: Fund, player_id: int) -> str | None:
        if player_id not in operators_of(venture):
            return None
        return f"O gestor e os co-gestores não votam {self.subject}"

    def tally(
        self,
        venture: Fund,
        holdings: Mapping[int, Decimal],
        votes: Mapping[int, bool],
    ) -> Tally:
        auto = self._assemblies.auto_vote(venture)
        return fee_tally(
            total=venture.account.quotas,
            holdings=holdings,
            votes=votes,
            excluded=operators_of(venture),
            automatic=auto.quotas,
            automatic_in_favor=auto.in_favor,
        )


class _FeeIncrease(_ManagerProposal):
    agenda = FEE
    subject = "o aumento de taxa"

    def apply(self, venture: Fund, assembly: FundAssemblyDTO, today: date) -> None:
        """A taxa aprovada fica pendente e vale no primeiro dia útil do mês seguinte ao resultado."""
        if (
            assembly.status is not FundAssemblyStatus.APPROVED
            or assembly.closed_on is None
            or assembly.proposed_management_fee is None
            or assembly.proposed_performance_fee is None
        ):
            return
        venture.terms = venture.terms.model_copy(
            update={
                "pending_management_fee": assembly.proposed_management_fee,
                "pending_performance_fee": assembly.proposed_performance_fee,
                "pending_from": next_month_turn(assembly.closed_on),
            }
        )
        market = self._assemblies.market
        market.save(venture)
        if assembly.proposed_management_fee != assembly.previous_management_fee:
            market.announce(
                today,
                headlines.management_fee_changed(
                    venture.ticker, assembly.proposed_management_fee
                ),
            )
        if assembly.proposed_performance_fee != assembly.previous_performance_fee:
            market.announce(
                today,
                headlines.performance_fee_changed(
                    venture.ticker, assembly.proposed_performance_fee
                ),
            )


class _RiskTypeChange(_ManagerProposal):
    agenda = RISK
    subject = "a troca de tipo"

    def apply(self, venture: Fund, assembly: FundAssemblyDTO, today: date) -> None:
        """O tipo aprovado vale no próprio fechamento; o uso acima do limite novo segue aberto."""
        risk_type = assembly.proposed_risk_type
        if assembly.status is not FundAssemblyStatus.APPROVED or risk_type is None:
            return
        venture.terms = venture.terms.model_copy(update={"risk_type": risk_type})
        market = self._assemblies.market
        market.save(venture)
        market.announce(today, headlines.risk_type_changed(venture.ticker, risk_type))


class _Merge(_FundAgenda):
    """A fusão vota nas duas gestoras, com todo cotista, e o `FundBook` apura as duas juntas."""

    joint = True

    def block(
        self,
        venture: Fund,
        player_id: int,
        today: date,
        holdings: Mapping[int, Decimal] | None,
    ) -> AssemblyBlock:
        open_merge = venture.assemblies.get(MERGE)
        open_swap = venture.assemblies.get(REPLACE_MANAGER)
        return merge_block(
            is_manager=player_id == venture.terms.manager_player_id,
            listed=venture.listed,
            active=open_merge is not None,
            today=today,
            grace_ends=self._assemblies.market.assemblies.grace_ends,
            merge_ends=open_merge.ends_on if open_merge else None,
            swap_ends=open_swap.ends_on if open_swap else None,
        )

    def can_vote(self, venture: Fund, player_id: int) -> bool:
        return True

    def refusal(self, venture: Fund, player_id: int) -> str | None:
        return None

    def tally(
        self,
        venture: Fund,
        holdings: Mapping[int, Decimal],
        votes: Mapping[int, bool],
    ) -> Tally:
        # Na fusão o gestor e os co-gestores votam como qualquer cotista
        return fee_tally(
            total=venture.account.quotas, holdings=holdings, votes=votes, excluded=()
        )

    def holds_control_change(self, venture: Fund) -> AssemblyBlock | None:
        assembly = venture.assemblies.get(MERGE)
        return None if assembly is None else ("merge_open", assembly.ends_on)

    def apply(self, venture: Fund, assembly: FundAssemblyDTO, today: date) -> None:
        """A fusão aprovada é aplicada sobre as duas gestoras pelo `FundBook`."""


class FundAssemblies:
    """O que é só da gestora nas assembleias: as propostas do gestor, a fusão, o voto automático
    e a seção Assembleia da tela. A votação em si corre em `market.assemblies`."""

    def __init__(
        self,
        market: VentureMarket[Fund],
        beat_cdi: Callable[[Fund, date], bool],
    ) -> None:
        self.market = market
        # A decisão de desempenho que bots e formador de mercado votam no aumento de taxa
        self._beat_cdi = beat_cdi
        self.agendas: dict[FundAssemblyAgenda, AgendaRules[Fund, FundAssemblyDTO]] = {
            FEE: _FeeIncrease(self),
            MERGE: _Merge(self),
            RISK: _RiskTypeChange(self),
        }

    def auto_vote(self, fund: Fund) -> AutoVote:
        """O voto dos bots cotistas e do formador de mercado no aumento de taxa, pelas cotas e pelo desempenho de agora.

        O voto é calculado a cada consulta: acompanha o desempenho até o fechamento.
        """
        operators = operators_of(fund)
        bots = sum(
            (
                quotas
                for player_id, quotas in self.market.assemblies.held_by(
                    fund, bots=True
                ).items()
                if player_id not in operators
            ),
            Decimal(0),
        )
        market = fund.account.maker_quotas
        return AutoVote(
            bots=bots,
            market=market,
            in_favor=bots + market > 0
            and self._beat_cdi(fund, self.market.engine.current_date),
        )

    def propose_fee(
        self,
        fund: Fund,
        proposer: PlayerDTO,
        management_fee: Decimal,
        performance_fee: Decimal,
        today: date,
    ) -> FundAssemblyDTO:
        """O gestor principal leva um aumento de taxa à votação, que abre hoje sem voto algum."""
        block, _ = self.market.assemblies.block_for(fund, proposer, today, FEE)
        if block == "manager_only":
            raise ForbiddenError(block_message(block, None))
        if block is not None:
            raise ConflictError(block_message(block, None))
        if not raises_fee(fund, management_fee, performance_fee):
            raise UnprocessableEntityError(
                "A proposta não sobe nenhuma taxa: baixar vale sem votação"
            )
        terms = fund.terms
        assemblies = self.market.assemblies
        draft = assemblies.draft(fund, FEE, proposer.id, today)
        return assemblies.add(
            fund,
            draft.model_copy(
                update={
                    "previous_management_fee": terms.management_fee,
                    "previous_performance_fee": terms.performance_fee,
                    "proposed_management_fee": management_fee,
                    "proposed_performance_fee": performance_fee,
                }
            ),
        )

    def propose_risk_type(
        self,
        fund: Fund,
        proposer: PlayerDTO,
        risk_type: FundRiskType,
        today: date,
    ) -> FundAssemblyDTO:
        """O gestor principal leva a troca do tipo de risco à votação, que abre hoje sem voto algum."""
        block, _ = self.market.assemblies.block_for(fund, proposer, today, RISK)
        if block == "manager_only":
            raise ForbiddenError("Só o gestor propõe a troca do tipo de risco.")
        if block is not None:
            raise ConflictError(block_message(block, None))
        terms = fund.terms
        if risk_type is terms.risk_type:
            raise UnprocessableEntityError("A gestora já é desse tipo")
        assemblies = self.market.assemblies
        draft = assemblies.draft(fund, RISK, proposer.id, today)
        return assemblies.add(
            fund,
            draft.model_copy(
                update={
                    "previous_risk_type": terms.risk_type,
                    "proposed_risk_type": risk_type,
                }
            ),
        )

    def propose_merge(
        self, mother: Fund, daughter: Fund, proposer: PlayerDTO, today: date
    ) -> None:
        """O gestor principal das duas leva a fusão às assembleias, que abrem hoje juntas e fecham no mesmo pregão.

        Quem propõe vota a favor nas duas; as linhas guardam a gestora parceira e qual delas é a incorporada.
        """
        assemblies = self.market.assemblies
        for fund in (mother, daughter):
            block, next_allowed = assemblies.block_for(fund, proposer, today, MERGE)
            if block == "manager_only":
                raise ForbiddenError("Só o gestor propõe a fusão.")
            if block is not None:
                raise ConflictError(block_message(block, next_allowed))
        for fund, partner, absorbed in (
            (mother, daughter, False),
            (daughter, mother, True),
        ):
            draft = assemblies.draft(fund, MERGE, proposer.id, today)
            created = assemblies.add(
                fund,
                draft.model_copy(
                    update={"partner_fund_id": partner.terms.id, "absorbed": absorbed}
                ),
            )
            assemblies.record_vote(fund, created, proposer.id, True, today)

    def merge_ready(self, fund: Fund, today: date) -> bool:
        """Se a votação da fusão da gestora chegou ao último pregão."""
        assembly = fund.assemblies.get(MERGE)
        return (
            assembly is not None
            and assembly.status is FundAssemblyStatus.VOTING
            and today >= assembly.ends_on
        )

    def close_merge(
        self,
        fund: Fund,
        today: date,
        approved: bool,
        shortfall: Decimal = Decimal(0),
    ) -> FundAssemblyDTO | None:
        """Grava o fim da votação da fusão com o placar de agora; aprovada só quando as duas assembleias aprovam e o caixa cobre a saída.

        `shortfall` é o que faltou nos caixas quando as duas votações ganharam e a fusão caiu por isso: a assembleia guarda o motivo.
        """
        assembly = fund.assemblies.get(MERGE)
        if assembly is None:
            return None
        assemblies = self.market.assemblies
        counted = assemblies.counted(
            assembly, assemblies.score(fund, MERGE)
        ).model_copy(update={"merge_shortfall": shortfall if shortfall > 0 else None})
        rules = self.agendas[MERGE]
        return assemblies.conclude(
            fund, counted, rules.wins if approved else rules.loses, today
        )

    # =========================
    # Painel
    # =========================

    def panel(
        self,
        fund: Fund,
        viewer: PlayerDTO,
        today: date,
        nicknames: Mapping[int, str],
        colors: Mapping[int, str],
        merge_view: Callable[[Fund, FundAssemblyDTO], FundAssemblyMergeDTO | None],
        partners: Mapping[int, tuple[str, str]],
        merge_partners: list[FundMergeSideDTO],
    ) -> FundAssemblyPanelDTO:
        """A seção Assembleia como `viewer` a vê.

        `merge_view` monta a fusão de cada votação (ela mora nas duas gestoras) e `partners` dá o
        ticker e o nome de cada gestora por id.
        """
        assemblies = self.market.assemblies
        holdings = assemblies.holdings(fund)
        total = fund.account.quotas
        auto = self.auto_vote(fund)
        options = []
        for agenda in FundAssemblyAgenda:
            block, next_allowed = assemblies.block_for(
                fund, viewer, today, agenda, holdings
            )
            options.append(
                FundAssemblyOptionDTO(
                    agenda=agenda,
                    can_convene=block is None,
                    block=block,
                    next_allowed_on=next_allowed,
                )
            )
        return FundAssemblyPanelDTO(
            current=[
                self._status(
                    fund,
                    assembly,
                    viewer,
                    today,
                    holdings,
                    nicknames,
                    colors,
                    merge_view(fund, assembly),
                )
                for assembly in sorted(
                    fund.assemblies.values(), key=lambda a: a.called_on
                )
            ],
            history=[
                result
                for assembly in reversed(fund.assembly_history)
                if (result := _result(assembly, nicknames, partners)) is not None
            ],
            options=options,
            automatic_vote=(
                _auto_dto(auto.quotas, auto, total) if auto.quotas > 0 else None
            ),
            merge_partners=merge_partners,
            convene_quotas=total * CONVENE_SHARE,
            my_quotas=holdings.get(viewer.id, Decimal(0)),
            blocked_founding_until=self.market.founding.blocked_until(viewer.id, today),
        )

    def _status(
        self,
        fund: Fund,
        assembly: FundAssemblyDTO,
        viewer: PlayerDTO,
        today: date,
        holdings: Mapping[int, Decimal],
        nicknames: Mapping[int, str],
        colors: Mapping[int, str],
        merge: FundAssemblyMergeDTO | None,
    ) -> FundAssemblyStatusDTO:
        agenda = assembly.agenda
        voting = assembly.status is FundAssemblyStatus.VOTING
        manager_id = fund.terms.manager_player_id
        operators = operators_of(fund)
        votes = fund.assembly_votes.get(agenda, {})
        total = fund.account.quotas
        assemblies = self.market.assemblies
        current = assemblies.score(fund, agenda, holdings) if voting else None
        auto = self.auto_vote(fund) if voting and agenda in MANAGER_PROPOSALS else None
        voters = (
            sorted(
                (
                    FundAssemblyVoterDTO(
                        player_id=player_id,
                        nickname=nicknames.get(player_id, "?"),
                        color=colors.get(player_id),
                        quotas=quotas,
                        share=ratio(quotas, total),
                        stance=stance_of(
                            player_id, None if agenda is MERGE else manager_id, votes
                        ),
                        is_manager=player_id == manager_id,
                    )
                    for player_id, quotas in holdings.items()
                    if agenda in (REPLACE_MANAGER, MERGE) or player_id not in operators
                ),
                key=lambda voter: voter.quotas,
                reverse=True,
            )
            if voting
            else []
        )
        start = (
            assembly.started_on
            if voting and assembly.started_on
            else assembly.called_on
        )
        return FundAssemblyStatusDTO(
            id=assembly.id,
            agenda=agenda,
            status=assembly.status,
            convener_player_id=assembly.convener_player_id,
            convener_nickname=nicknames.get(assembly.convener_player_id, "?"),
            candidate_player_id=assembly.candidate_player_id,
            candidate_nickname=_nickname(assembly.candidate_player_id, nicknames),
            fee=_fee_dto(assembly),
            risk_type_change=_risk_type_dto(assembly),
            merge=merge,
            called_on=assembly.called_on,
            started_on=assembly.started_on,
            ends_on=assembly.ends_on,
            session=window_session(
                start, today, ASSEMBLY_SESSIONS if voting else INVITE_SESSIONS
            ),
            sessions=ASSEMBLY_SESSIONS if voting else INVITE_SESSIONS,
            tally=_tally_dto(current) if current else None,
            voters=voters,
            non_voting=current.non_voting if current else Decimal(0),
            bots=_auto_dto(auto.bots, auto, total) if auto else None,
            market=_auto_dto(auto.market, auto, total) if auto else None,
            my_vote=votes.get(viewer.id),
            can_vote=voting and assemblies.can_vote(fund, agenda, viewer, holdings),
        )


def _nickname(player_id: int | None, nicknames: Mapping[int, str]) -> str | None:
    return None if player_id is None else nicknames.get(player_id, "?")


def _fee_dto(assembly: FundAssemblyDTO) -> FundAssemblyFeeDTO | None:
    """As taxas da pauta de aumento; nulo nas outras pautas."""
    if (
        assembly.previous_management_fee is None
        or assembly.previous_performance_fee is None
        or assembly.proposed_management_fee is None
        or assembly.proposed_performance_fee is None
    ):
        return None
    return FundAssemblyFeeDTO(
        management_from=assembly.previous_management_fee,
        management_to=assembly.proposed_management_fee,
        performance_from=assembly.previous_performance_fee,
        performance_to=assembly.proposed_performance_fee,
    )


def _risk_type_dto(assembly: FundAssemblyDTO) -> FundAssemblyRiskTypeDTO | None:
    """Os tipos da pauta de troca de tipo de risco; nulo nas outras pautas."""
    if assembly.previous_risk_type is None or assembly.proposed_risk_type is None:
        return None
    return FundAssemblyRiskTypeDTO(
        risk_type_from=assembly.previous_risk_type,
        risk_type_to=assembly.proposed_risk_type,
    )


def _auto_dto(
    quotas: Decimal, auto: AutoVote, total: Decimal
) -> FundAssemblyAutoVoteDTO:
    return FundAssemblyAutoVoteDTO(
        quotas=quotas, share=ratio(quotas, total), stance=auto.stance
    )


def _tally_dto(result: Tally) -> FundAssemblyTallyDTO:
    return FundAssemblyTallyDTO(
        in_favor=result.in_favor,
        against=result.against,
        abstention=result.abstention,
        total=result.total,
        missing_to_win=result.missing_to_win,
    )


def _result(
    assembly: FundAssemblyDTO,
    nicknames: Mapping[int, str],
    partners: Mapping[int, tuple[str, str]],
) -> FundAssemblyResultDTO | None:
    """O resultado gravado de uma votação concluída."""
    if (
        assembly.started_on is None
        or assembly.closed_on is None
        or assembly.in_favor_quotas is None
        or assembly.against_quotas is None
        or assembly.abstention_quotas is None
    ):
        return None
    approved = assembly.status is FundAssemblyStatus.APPROVED
    partner = (
        partners.get(assembly.partner_fund_id)
        if assembly.partner_fund_id is not None
        else None
    )
    effective_on = None
    if approved and assembly.agenda is FEE:
        effective_on = next_month_turn(assembly.closed_on)
    elif approved and assembly.agenda is RISK:
        effective_on = assembly.closed_on
    return FundAssemblyResultDTO(
        id=assembly.id,
        agenda=assembly.agenda,
        status=assembly.status,
        convener_nickname=nicknames.get(assembly.convener_player_id, "?"),
        candidate_nickname=_nickname(assembly.candidate_player_id, nicknames),
        previous_manager_nickname=nicknames.get(
            assembly.previous_manager_player_id, "?"
        ),
        started_on=assembly.started_on,
        closed_on=assembly.closed_on,
        tally=_tally_dto(
            Tally(
                in_favor=assembly.in_favor_quotas,
                against=assembly.against_quotas,
                abstention=assembly.abstention_quotas,
                non_voting=Decimal(0),
            )
        ),
        fee=_fee_dto(assembly),
        risk_type_change=_risk_type_dto(assembly),
        effective_on=effective_on,
        partner_ticker=partner[0] if partner else None,
        partner_name=partner[1] if partner else None,
        absorbed=assembly.absorbed,
        merge_shortfall=assembly.merge_shortfall,
    )


def block_message(block: FundAssemblyBlock, next_allowed: date | None) -> str:
    """Os impedimentos da fusão e da proposta do gestor; os da troca de gestor são os de toda entidade."""
    match block:
        case "manager_only":
            return "Só o gestor propõe aumento de taxa."
        case "pending" if next_allowed is not None:
            return f"Já há uma fusão em votação até {next_allowed:%d/%m}."
        case "swap_open":
            return "A gestora tem uma troca de gestor em andamento: a fusão espera o resultado dela."
        case "merge_open" if next_allowed is not None:
            return f"A gestora tem uma fusão em votação até {next_allowed:%d/%m}: a troca de gestor espera o resultado dela."
        case "merge_open":
            return "A gestora tem uma fusão em votação: a troca de gestor espera o resultado dela."
        case "frozen" if next_allowed is not None:
            return f"O gestor governa o país e a gestora fica congelada até {next_allowed:%d/%m/%Y}."
        case "frozen":
            return "O gestor governa o país e a gestora fica congelada."
        case "no_partner":
            return "A fusão exige outra gestora que o mesmo gestor gere."
        case "busy":
            return "A gestora tem emissão, recompra, oferta ou operação alavancada em aberto."
        case _:
            return common_block_message(WORDS, block, next_allowed)
