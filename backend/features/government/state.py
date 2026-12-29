"""
O estado político da partida é o replay dos eventos: quem fundou, filiou, contribuiu,
quanto cada partido já tem de apoio, o resultado de cada turno, o governo em vigor, a
fila do Congresso e a aprovação. `apply` é o único lugar que muda o estado, na partida
rodando e na retomada.
"""

from collections.abc import Container, Iterable
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from decimal import Decimal
from typing import Any, assert_never

from backend.core.dates import next_month_start
from backend.core.dto.events.government import GovernmentEventDTO
from backend.core.enum import (
    CampaignActionKind,
    DealBreaker,
    DealStatus,
    DiceBand,
    DividendPolicy,
    FederationProposalStatus,
    FederationStatus,
    MeasureKind,
    MeasureStatus,
    Ministry,
    Region,
    StateCompanySize,
    StateControl,
    StateLever,
    VoterGroup,
    VoterValue,
)
from backend.core.enum import GovernmentEventType as Event
from backend.core.utils import required
from backend.features.economy.monetary import SelicBoard, SelicDecision
from backend.features.government import (
    campaign,
    house,
    promises,
    second_round,
    voters,
)
from backend.features.government import (
    deals as deal_rules,
)
from backend.features.government import (
    federations as federation_rules,
)
from backend.features.government.deals import Deal
from backend.features.government.event_payloads import (
    ApprovalMeasuredPayload,
    BlocGuidedPayload,
    CampaignActionPayload,
    CampaignLeftoverPayload,
    CampaignSpentPayload,
    ComputerPartyAddedPayload,
    ComputerPartyRemovedPayload,
    ContributionSetPayload,
    DealAnsweredPayload,
    DealBrokenPayload,
    DealProposedPayload,
    DealWithdrawnPayload,
    DonationMadePayload,
    ElectionRoundPayload,
    FederationAnsweredPayload,
    FederationEndedPayload,
    FederationLeftPayload,
    FederationProposedPayload,
    FederationWithdrawnPayload,
    GroupAmounts,
    GroupVotePayload,
    GuidanceRuleSetPayload,
    HouseElectedPayload,
    ImpeachedPayload,
    ImpeachmentRequestedPayload,
    ImpeachmentVotedPayload,
    MeasureProposedPayload,
    MeasureVotedPayload,
    MeasureWithdrawnPayload,
    MemberExpelledPayload,
    MinisterLeftPayload,
    PartiesPreparedPayload,
    PartyAmounts,
    PartyFoundedPayload,
    PartyJoinedPayload,
    PartyLeftPayload,
    PromisesSetPayload,
    PromisesSettledPayload,
    PromisesWeighedPayload,
    RunoffContributionPayload,
    RunoffEndorsedPayload,
    SelicDecidedPayload,
    SelicSetPayload,
    SlatePayload,
    SovereignFavoritismPayload,
    StateCompanyFoundingFailedPayload,
    StateOrderSetPayload,
    TallyPayload,
    TermStartedPayload,
    TicketSetPayload,
    ViceAnsweredPayload,
    ViceInvitedPayload,
    ViceWithdrawnPayload,
)
from backend.features.government.federations import Federation, FederationProposal
from backend.features.government.preparation import PreparedPayload
from backend.features.government.promises import GroupEffects, Promise
from backend.features.state_companies.orders import StateOrder

# A medida aprovada vale depois da noventena
VIGENCE_DAYS = 90
# Satisfação de um grupo sem posse registrada
NEUTRAL_SATISFACTION = Decimal(50)


@dataclass(frozen=True)
class ProfileMove:
    """Uma medida aprovada que moveu o perfil do partido do governo."""

    day: date
    measure_id: int
    changes: dict[VoterValue, Decimal]


def _zero_by_group() -> dict[VoterGroup, Decimal]:
    return dict.fromkeys(VoterGroup, Decimal(0))


@dataclass
class Party:
    id: int
    name: str
    abbr: str
    # Cor escolhida pelo fundador (hex); o partido do computador não tem
    color: str | None
    # As 3 bandeiras do partido
    flags: tuple[VoterValue, ...]
    founder_id: int | None
    is_computer: bool
    founded: date
    # Nome do candidato do partido do computador
    candidate_name: str | None = None
    # Filiados na ordem de entrada e a contribuição mensal de cada um
    members: dict[int, Decimal] = field(default_factory=dict)
    # O dia em que cada filiado entrou: decide quem ainda concorre na eleição em curso
    joined: dict[int, date] = field(default_factory=dict)
    # Quanto de cada contribuição vai para a campanha do Congresso; o resto é da presidência
    congress: dict[int, Decimal] = field(default_factory=dict)
    candidate_id: int | None = None
    vice_id: int | None = None
    vice_accepted: bool = False
    # Quem recusou o convite desta chapa; some ao convidar de novo ou ao retirar
    vice_declined_id: int | None = None
    # O perfil de hoje, de 0 a 100 em cada valor, e o que o moveu
    radar: dict[VoterValue, Decimal] = field(default_factory=dict)
    moves: list[ProfileMove] = field(default_factory=list)
    # Apoio da campanha em curso em cada grupo (verba, doações e ações); volta a zero a
    # cada eleição e cai pela metade a cada 3 meses, até o dia em `campaign_day`
    campaign: dict[VoterGroup, Decimal] = field(default_factory=_zero_by_group)
    # O mesmo para a campanha do Congresso: volta a zero na eleição da casa
    house_campaign: dict[VoterGroup, Decimal] = field(default_factory=_zero_by_group)
    campaign_day: date | None = None
    # Rejeição que as ações já repararam em cada grupo nesta campanha
    repaired: dict[VoterGroup, Decimal] = field(default_factory=_zero_by_group)
    # Rejeição em cada grupo: atravessa as eleições e só cai por reparação
    rejection: dict[VoterGroup, Decimal] = field(default_factory=_zero_by_group)
    # Apoio que os meses de governo deixaram em cada grupo; cai pela metade em 3 meses
    term_support: dict[VoterGroup, Decimal] = field(default_factory=_zero_by_group)
    # Afinidade que as promessas cumpridas somaram em cada grupo: não cai com o tempo
    loyalty: dict[VoterGroup, Decimal] = field(default_factory=_zero_by_group)
    # As promessas da campanha em curso e as das eleições passadas
    promises: list[Promise] = field(default_factory=list)
    past_promises: list["PromiseRecord"] = field(default_factory=list)
    spent: Decimal = Decimal(0)
    # O caixa do partido: fundo público e contribuições do mês, de onde saem as ações; a
    # sobra vira propaganda no fechamento do mês
    cash: Decimal = Decimal(0)
    # Os valores em que o líder trocou a orientação padrão da bancada
    guidance: dict[VoterValue, bool] = field(default_factory=dict)
    # Os parceiros da federação que disputa a eleição em curso; o estado religa a cada evento
    partners: list["Party"] = field(default_factory=list, repr=False, compare=False)

    def __post_init__(self) -> None:
        if not self.radar:
            self.radar = voters.initial_radar(self.flags)

    @property
    def budget(self) -> Decimal:
        """Verba por mês: a soma das contribuições."""
        return sum(self.members.values(), Decimal(0))

    def felt_rejection(self, group: VoterGroup) -> Decimal:
        """A rejeição que o eleitor sente: a do partido mais metade da de cada parceiro da federação."""
        return federation_rules.effective_rejection(
            self.rejection[group], [a.rejection[group] for a in self.partners]
        )

    def standing(self, group: VoterGroup) -> voters.Standing:
        rejection = self.felt_rejection(group)
        return voters.standing(
            group,
            self.radar,
            self.campaign[group]
            + self.term_support[group]
            + self.loyalty[group]
            + promises.campaign_yield(self.promises, group, rejection),
            rejection,
        )

    def standings(self) -> dict[VoterGroup, voters.Standing]:
        return {g: self.standing(g) for g in VoterGroup}

    def add_campaign(self, amount: Decimal) -> None:
        """A verba vira apoio igual em todos os grupos."""
        points = voters.campaign_points(amount)
        for group in VoterGroup:
            self.campaign[group] += points

    def convert_leftover(self, amount: Decimal) -> None:
        """A sobra do caixa vira apoio igual em todos os grupos."""
        self.cash -= amount
        points = voters.leftover_points(amount)
        for group in VoterGroup:
            self.campaign[group] += points
        self.spent += amount

    def add_house_campaign(self, amount: Decimal) -> None:
        """A verba do Congresso vira apoio à bancada, igual em todos os grupos."""
        points = voters.campaign_points(amount)
        for group in VoterGroup:
            self.house_campaign[group] += points

    @property
    def rules(self) -> dict[VoterValue, bool]:
        """A orientação padrão da bancada: Sim nas bandeiras do partido, salvo o que o líder trocou."""
        return {**house.flag_rules(self.flags), **self.guidance}

    def decay_to(self, day: date) -> None:
        """O apoio da campanha perde a parte que o tempo leva entre `campaign_day` e `day`."""
        if self.campaign_day is not None and day > self.campaign_day:
            keep = campaign.decay_factor((day - self.campaign_day).days)
            for group in VoterGroup:
                self.campaign[group] *= keep
                self.house_campaign[group] *= keep
        if self.campaign_day is None or day > self.campaign_day:
            self.campaign_day = day

    def reset_house_campaign(self) -> None:
        self.house_campaign = _zero_by_group()

    def reset_campaign(self) -> None:
        self.campaign = _zero_by_group()
        self.campaign_day = None
        self.repaired = _zero_by_group()
        self.spent = Decimal(0)
        self.cash = Decimal(0)


@dataclass(frozen=True)
class PromiseRecord:
    """As promessas de um partido numa eleição que passou, como ficaram na apuração."""

    cycle: int
    year: int
    promises: tuple[Promise, ...]
    elected: bool


@dataclass(frozen=True)
class BalanceItem:
    """Uma promessa no balanço: quanto do caminho foi andado e o que deixou em cada grupo."""

    promise: Promise
    done: Decimal
    effects: GroupEffects


@dataclass(frozen=True)
class Balance:
    """O balanço das promessas de um governo, no fim do mandato ou no impeachment sem vice."""

    day: date
    party_id: int
    term_start: date
    items: tuple[BalanceItem, ...]
    # Impeachment sem vice: o mandato acabou antes do fim
    impeached: bool

    @property
    def total(self) -> GroupEffects:
        return promises.total(item.effects for item in self.items)


@dataclass(frozen=True)
class Poll:
    """A pesquisa do mês: o que cada grupo achava de cada partido no dia."""

    day: date
    standings: dict[int, dict[VoterGroup, voters.Standing]]
    # O líder da chapa de cada partido federado que segue: a pesquisa soma os dois
    leaders: dict[int, int] = field(default_factory=dict)

    @property
    def vote(self) -> voters.Vote:
        return voters.merge(voters.vote(self.standings), self.leaders)


@dataclass(frozen=True)
class Donation:
    day: date
    player_id: int
    party_id: int
    amount: Decimal


@dataclass(frozen=True)
class BaseCharge:
    """A verba de base de um partido num mês: o que os filiados pagaram e o apoio que rendeu."""

    day: date
    party_id: int
    amount: Decimal
    points: Decimal


@dataclass(frozen=True)
class CampaignRecord:
    """Uma ação avulsa de campanha como saiu: o dado e o efeito, guardados no dia."""

    id: int
    day: date
    kind: CampaignActionKind
    party_id: int
    # Quem disparou; nulo no partido do computador
    player_id: int | None
    group: VoterGroup | None
    rival_id: int | None
    price: Decimal
    rolls: tuple[int, ...]
    roll: int
    band: DiceBand
    # Retorno decrescente do dia: 1, 0,5, 0,25...
    rate: Decimal
    # Mudança do apoio de quem a ação atinge, em cada grupo atingido (negativa no ataque)
    support: Decimal
    # Mudança da rejeição do partido que agiu no grupo (negativa repara, positiva é a culatra)
    rejection: Decimal

    @property
    def target_id(self) -> int:
        """O partido cujo apoio a ação mexe: o rival no ataque, o próprio nos demais."""
        if self.kind is CampaignActionKind.ATTACK and self.rival_id is not None:
            return self.rival_id
        return self.party_id


@dataclass(frozen=True)
class RunoffPoll:
    """A pesquisa semanal entre os turnos: o voto exato de cada grupo no dia."""

    day: date
    vote: voters.Vote


@dataclass(frozen=True)
class RunoffContribution:
    """A contribuição única de 2º turno de um filiado do finalista (nulo no computador)."""

    day: date
    player_id: int | None
    party_id: int
    amount: Decimal


@dataclass(frozen=True)
class Declaration:
    """O apoio declarado pelo partido eliminado; `endorsed_id` nulo é neutralidade."""

    day: date
    party_id: int
    player_id: int | None
    endorsed_id: int | None


@dataclass(frozen=True)
class Ticket:
    """A chapa e os dados do partido na apuração, guardados como estavam."""

    candidate_id: int | None
    vice_id: int | None
    abbr: str
    name: str
    color: str | None
    is_computer: bool
    candidate_name: str | None
    # As promessas que a chapa levou à urna
    promises: tuple[Promise, ...] = ()


@dataclass(frozen=True)
class RoundResult:
    """O que um turno apurou, guardado como saiu (os partidos mudam depois)."""

    day: date
    cycle: int
    round: int
    # Pontos de cada partido na apuração; no 2º turno, já com a transferência
    points: dict[int, Decimal]
    shares: dict[int, Decimal]
    finalists: list[int]
    winner_id: int | None
    # Quem concorreu e a chapa de cada um
    tickets: dict[int, Ticket]
    # No 2º turno: para qual finalista foram os eleitores de cada partido que saiu
    transfers: dict[int, int]
    donations: dict[int, Decimal]
    # O voto de cada grupo no turno (no 2º, entre os finalistas) e quem não votou, em pontos do eleitorado
    groups: dict[VoterGroup, voters.GroupVote] = field(default_factory=dict)
    not_voted: Decimal = Decimal(0)


@dataclass(frozen=True)
class Term:
    """O governo em vigor; sem partido é o governo do computador."""

    party_id: int | None
    president_id: int | None
    vice_id: int | None
    start: date
    # Mandatos seguidos do mesmo presidente: o 2º é o último
    consecutive: int
    # O vice assumiu depois de um impeachment, ou o computador ficou no lugar
    succession: bool = False
    # A satisfação de cada grupo na posse; vazia vale o ponto neutro
    satisfaction: dict[VoterGroup, Decimal] = field(default_factory=dict)
    # As promessas da chapa, cobradas no fim do mandato
    promises: tuple[Promise, ...] = ()
    # Com as chapas fechadas, metade do balanço já pesou no voto; `applied` é o que pesou
    weighed: bool = False
    applied: GroupEffects = field(default_factory=dict)
    settled: bool = False


@dataclass
class Measure:
    """Uma proposta do presidente ao Congresso e o que aconteceu com ela."""

    id: int
    kind: MeasureKind
    # A alíquota (0.20), o teto em reais ou os pontos somados, conforme o tipo
    value: Decimal | None
    # O que a medida muda, como estava no dia da proposta
    before: Decimal | None
    sector: str | None
    segment: str | None
    # Nulo quando quem propôs é o partido do computador que governa
    proposer_id: int | None
    # Início do governo que propôs: a marca e o efeito na aprovação contam por governo
    term_start: date
    proposed: date
    # O partido que governava no dia da proposta
    party_id: int | None = None
    status: MeasureStatus = MeasureStatus.QUEUED
    decided: date | None = None
    # Como a casa votou: nula na medida da fila ou votada antes da casa existir
    tally: house.Tally | None = None
    effective: date | None = None
    # O nome do programa de auxílio ou de obras; na medida que leva a verba a zero, o do
    # programa que ela extingue
    name: str | None = None
    # O nome do programa que a medida troca por `name`; nulo fora de um rebatismo
    renamed_from: str | None = None
    # Obra com endereço: a fatia da carteira do presidente no setor (ou segmento) no dia da
    # proposta, de 0 a 1; nula na obra sem endereço e nas outras medidas
    stake: Decimal | None = None
    # Fundar ou privatizar estatal: o código da ação, o porte (só na fundação) e a alavanca
    # de preço (só na fundação); o nome da empresa fica em `name`
    ticker: str | None = None
    size: StateCompanySize | None = None
    lever: StateLever | None = None


@dataclass(frozen=True)
class ApprovalPoint:
    """A satisfação de cada grupo no fechamento de um mês do governo."""

    day: date
    satisfaction: dict[VoterGroup, Decimal]


@dataclass(frozen=True)
class GovernedMonth:
    """Um fechamento de mês de um governo de partido de jogador, com a aprovação medida."""

    day: date
    party_id: int
    term_start: date
    approval: int
    # Os partidos com ministro no cargo no fechamento
    ministers: tuple[int, ...] = ()


@dataclass(frozen=True)
class Impeachment:
    day: date
    president_id: int | None
    party_id: int | None
    # O vice que assumiu; nulo quando o computador ficou no lugar
    successor_id: int | None
    # O início do mandato derrubado
    term_start: date
    # O que o dia da queda sabia e depois pode mudar, porque partido sem filiado se desfaz:
    # a sigla do presidente e, sem vice, o partido do computador que assume, com o nome na
    # chapa dele (nulos com vice ou no governo neutro)
    party_abbr: str | None = None
    heir_party_id: int | None = None
    heir_candidate: str | None = None


@dataclass(frozen=True)
class ElectedHouse:
    """A casa que uma eleição formou e o dia em que ela toma posse."""

    day: date
    takes_office: date
    cycle: int
    house: house.House


@dataclass(frozen=True)
class ImpeachmentRequest:
    """O pedido aberto: a casa vota no dia marcado."""

    opened: date
    vote_day: date
    # O partido do jogador que abriu o pedido; nulo quando o fechamento do mês abriu sozinho
    party_id: int | None = None


@dataclass(frozen=True)
class ImpeachmentVote:
    day: date
    opened: date
    president_id: int | None
    tally: house.Tally
    approved: bool


@dataclass(frozen=True)
class CycleHistory:
    """As pesquisas e os marcos de uma eleição, guardados para a linha do tempo do mapa."""

    cycle: int
    polls: list[Poll]
    race_polls: list[RunoffPoll]
    actions: list[CampaignRecord]
    declarations: list[Declaration]


@dataclass
class GovernmentState:
    parties: dict[int, Party] = field(default_factory=dict)
    next_party_id: int = 1
    # Eleições já concluídas: o índice do ciclo em curso
    cycle: int = 0
    last_collection: date | None = None
    polls: list[Poll] = field(default_factory=list)
    donations: list[Donation] = field(default_factory=list)
    results: list[RoundResult] = field(default_factory=list)
    # As eleições encerradas, na ordem, com o que a campanha de cada uma deixou
    past_cycles: list[CycleHistory] = field(default_factory=list)
    # Finalistas enquanto o 2º turno não acontece
    runoff: list[int] | None = None
    # A disputa do 2º turno por grupo, o dia do 1º turno, as pesquisas semanais, as
    # contribuições únicas e os apoios declarados pelos partidos eliminados
    race: second_round.Race | None = None
    race_started: date | None = None
    race_polls: list[RunoffPoll] = field(default_factory=list)
    race_contributions: list[RunoffContribution] = field(default_factory=list)
    declarations: list[Declaration] = field(default_factory=list)
    # A verba de base e as ações avulsas da campanha em curso
    charges: list[BaseCharge] = field(default_factory=list)
    actions: list[CampaignRecord] = field(default_factory=list)
    next_action_id: int = 1
    # O eleito que espera a posse
    pending_term: Term | None = None
    term: Term | None = None
    # O partido que governa desde cada posse ou sucessão, na ordem; nulo é o governo do computador sem partido
    governing_since: list[tuple[date, int | None]] = field(default_factory=list)
    measures: dict[int, Measure] = field(default_factory=dict)
    next_measure_id: int = 1
    # As medidas de fundação de estatal que não acharam ticker livre: cada fundação tenta uma vez só
    failed_foundings: set[int] = field(default_factory=set)
    # A satisfação medida no fechamento de cada mês do governo em curso
    approvals: list[ApprovalPoint] = field(default_factory=list)
    # Meses seguidos abaixo do piso, depois da carência; o impeachment vem no limite
    low_streak: int = 0
    # A bancada só cobra de novo depois que a aprovação fecha um mês acima de 45
    demand_armed: bool = True
    last_measured: date | None = None
    # O último mês cujo fechamento das contas públicas já está no log (o fim do mês)
    last_budget_month: date | None = None
    impeachments: list[Impeachment] = field(default_factory=list)
    # Os fechamentos de mês dos governos de partidos de jogador, de todos os mandatos
    governed_months: list[GovernedMonth] = field(default_factory=list)
    # As casas eleitas, em ordem; antes da 1ª eleição vale a casa inicial do computador
    houses: list[ElectedHouse] = field(default_factory=list)
    # A orientação de cada bancada em cada votação aberta: "measure:7" ou "impeachment"
    orientations: dict[str, dict[int, bool]] = field(default_factory=dict)
    # Quem deu cada orientação, pela mesma votação e partido
    orientation_authors: dict[str, dict[int, int]] = field(default_factory=dict)
    request: ImpeachmentRequest | None = None
    # Os partidos que já abriram um pedido neste mandato: cada um abre um só
    requesters: set[int] = field(default_factory=set)
    impeachment_votes: list[ImpeachmentVote] = field(default_factory=list)
    # Os acordos de apoio por emenda, da proposta ao fim
    deals: dict[int, Deal] = field(default_factory=dict)
    next_deal_id: int = 1
    # O balanço das promessas de cada governo que acabou
    balances: list[Balance] = field(default_factory=list)
    # A preparação de cada jogador no lobby, à espera da abertura da campanha; vazia depois
    preparations: list[PreparedPayload] = field(default_factory=list)
    # Quem a última cobrança não conseguiu cobrar: o mês e o valor que faltou
    unpaid: dict[int, tuple[date, Decimal]] = field(default_factory=dict)
    # As decisões das reuniões do Copom, a última reunião feita e a SELIC que o presidente
    # marcou para a próxima
    selic_board: SelicBoard = field(default_factory=SelicBoard)
    last_meeting: date | None = None
    selic_plan: Decimal | None = None
    # As ordens dadas às estatais (só as que fogem do padrão) e, por mês de início da
    # vigência, as que valem desde então
    state_orders: dict[str, StateOrder] = field(default_factory=dict)
    state_order_history: dict[date, dict[str, StateOrder]] = field(default_factory=dict)
    # O dia do último evento aplicado
    today: date | None = None
    # As federações e as propostas, da proposta ao fim, e o partido que saiu de uma
    # federação, com a eleição em que fica impedido de se federar
    federations: dict[int, Federation] = field(default_factory=dict)
    proposals: dict[int, FederationProposal] = field(default_factory=dict)
    next_federation_id: int = 1
    next_proposal_id: int = 1
    blocked: dict[int, int] = field(default_factory=dict)

    @property
    def satisfaction(self) -> dict[VoterGroup, Decimal]:
        """A satisfação de cada grupo hoje: a do último fechamento, ou a da posse."""
        if self.approvals:
            return self.approvals[-1].satisfaction
        start = self.term.satisfaction if self.term else {}
        return {g: start.get(g, NEUTRAL_SATISFACTION) for g in VoterGroup}

    def house_on(self, day: date) -> house.House:
        """A casa em exercício no dia: a última cuja posse já chegou, ou a inicial do computador."""
        seated = [e for e in self.houses if e.takes_office <= day]
        return seated[-1].house if seated else house.initial_house()

    def governing_party_on(self, day: date) -> int | None:
        """O partido no governo no dia: vale a posse ou sucessão de dias antes dele, a do próprio dia entra no seguinte."""
        governing = [party for since, party in self.governing_since if since < day]
        return governing[-1] if governing else None

    def is_aligned(self, abbr: str, day: date) -> bool:
        """O partido da sigla governa ou tem acordo de apoio em vigor no dia; a posse do dia só vale a partir do seguinte."""
        governing_id = self.governing_party_on(day)
        governing = self.parties.get(governing_id) if governing_id else None
        if governing is not None and governing.abbr == abbr:
            return True
        bloc = next((b for b in self.house_on(day).blocs if b.abbr == abbr), None)
        return bloc is not None and self.deal_of(bloc.key, day) is not None

    def deals_in_force(self, day: date) -> list[Deal]:
        """Os acordos que valem no dia, na ordem em que foram propostos."""
        return [d for d in self.deals.values() if d.in_force(day)]

    def deal_of(self, bloc_key: int, day: date) -> Deal | None:
        """O acordo em vigor da bancada no dia."""
        return next(
            (d for d in self.deals_in_force(day) if d.bloc_key == bloc_key), None
        )

    def pending_deal_of(self, bloc_key: int) -> Deal | None:
        return next(
            (
                d
                for d in self.deals.values()
                if d.bloc_key == bloc_key and d.status is DealStatus.PENDING
            ),
            None,
        )

    def amendments_on(self, day: date) -> Decimal:
        """
        O que os acordos pagam no fechamento do mês que acaba em `day`, em fração do PIB por
        ano. Conta o que vigorava na véspera: o fechamento nunca depende de um fato do
        próprio dia, que na partida rodando pode vir depois dele.
        """
        return deal_rules.amendments(self.deals.values(), day - timedelta(days=1))

    def last_refusal(self, bloc_key: int) -> date | None:
        """O dia da última recusa da bancada, para a espera até a próxima proposta."""
        days = [
            d.answered
            for d in self.deals.values()
            if d.bloc_key == bloc_key
            and d.status is DealStatus.DECLINED
            and d.answered is not None
        ]
        return max(days, default=None)

    def history_of(self, cycle: int) -> CycleHistory | None:
        """O que a eleição `cycle` deixou: a encerrada vem guardada, a em curso vem do estado."""
        past = next((h for h in self.past_cycles if h.cycle == cycle), None)
        if past is not None or cycle != self.cycle:
            return past
        return CycleHistory(
            cycle, self.polls, self.race_polls, self.actions, self.declarations
        )

    def federation_of(self, party_id: int, cycle: int) -> Federation | None:
        """A federação do partido para a eleição `cycle`, formada e não desfeita."""
        return next(
            (
                f
                for f in self.federations.values()
                if f.status is FederationStatus.ACTIVE
                and f.cycle == cycle
                and f.includes(party_id)
            ),
            None,
        )

    def federation_blocked(self, party_id: int, cycle: int) -> bool:
        """O partido que saiu de uma federação fica impedido de se federar até a eleição seguinte à dela."""
        return cycle <= self.blocked.get(party_id, -1)

    def leaders_among(self, running: Container[int]) -> dict[int, int]:
        """
        O líder da chapa de cada partido que segue, nas federações da eleição em curso cujo
        líder concorre: o voto do que segue soma ao dele.
        """
        return {
            f.other(f.candidate_party_id): f.candidate_party_id
            for f in self.federations.values()
            if f.status is FederationStatus.ACTIVE
            and f.cycle == self.cycle
            and f.candidate_party_id in running
        }

    def congress_federation(self, party_id: int, day: date) -> Federation | None:
        """A federação cuja lista o partido integra no Congresso do dia."""
        return next(
            (
                f
                for f in self.federations.values()
                if f.includes(party_id) and f.in_congress(day)
            ),
            None,
        )

    def congress_federations(self, day: date) -> list[Federation]:
        return [f for f in self.federations.values() if f.in_congress(day)]

    def sent_proposal_of(self, party_id: int, day: date) -> FederationProposal | None:
        """A proposta aberta que o partido enviou: só uma por vez."""
        return next(
            (
                p
                for p in self.proposals.values()
                if p.is_open(day) and p.from_party_id == party_id
            ),
            None,
        )

    def received_proposals_of(
        self, party_id: int, day: date
    ) -> list[FederationProposal]:
        """As propostas abertas que esperam a resposta do partido, na ordem em que chegaram."""
        return [
            p
            for p in self.proposals.values()
            if p.is_open(day) and p.to_party_id == party_id
        ]

    def elected_house(self) -> ElectedHouse | None:
        """A última casa eleita, tenha ou não tomado posse."""
        return self.houses[-1] if self.houses else None

    def advance(self, day: date) -> None:
        """Leva o apoio de campanha de todos os partidos até `day`, aplicando a queda do tempo."""
        self.today = day
        for party in self.parties.values():
            party.decay_to(day)

    def month_actions(
        self,
        party_id: int,
        kind: CampaignActionKind,
        group: VoterGroup | None,
        day: date,
    ) -> list[CampaignRecord]:
        """
        As vezes que o partido fez a mesma ação no mesmo grupo no mês de `day`, da mais antiga
        à mais nova; a contagem recomeça no dia seguinte ao 1º turno.
        """
        since = date(day.year, day.month, 1)
        if self.race_started is not None:
            since = max(since, self.race_started + timedelta(days=1))
        return [
            a
            for a in self.actions
            if (a.party_id, a.kind, a.group) == (party_id, kind, group)
            and (a.day.year, a.day.month) == (day.year, day.month)
            and a.day >= since
        ]

    def uses(
        self,
        party_id: int,
        kind: CampaignActionKind,
        group: VoterGroup | None,
        day: date,
    ) -> int:
        """Quantas vezes o partido fez a mesma ação no mesmo grupo no mês de `day`."""
        return len(self.month_actions(party_id, kind, group, day))

    def runoff_total(self, party_id: int) -> Decimal:
        """Quanto o partido já contribuiu no 2º turno."""
        return sum(
            (c.amount for c in self.race_contributions if c.party_id == party_id),
            Decimal(0),
        )

    def party_of(self, player_id: int) -> Party | None:
        return next(
            (p for p in self.parties.values() if player_id in p.members),
            None,
        )

    def player_parties(self) -> list[Party]:
        return [p for p in self.parties.values() if not p.is_computer]

    def computer_parties(self) -> list[Party]:
        return [p for p in self.parties.values() if p.is_computer]


def replay(events: Iterable[GovernmentEventDTO]) -> GovernmentState:
    state = GovernmentState()
    for event in events:
        apply(state, event)
    return state


def apply(state: GovernmentState, event: GovernmentEventDTO) -> None:
    day = event.event_date
    # Cada handler recebe o payload do seu evento, tipado como `event_payloads` o declara
    p: Any = event.payload
    state.advance(day)
    match event.event_type:
        case Event.PARTY_FOUNDED:
            _apply_party_founded(state, day, p)
        case Event.COMPUTER_PARTY_ADDED:
            _apply_computer_party_added(state, day, p)
        case Event.COMPUTER_PARTY_REMOVED:
            _apply_computer_party_removed(state, p)
        case Event.PARTY_JOINED:
            _apply_party_joined(state, day, p)
        case Event.PARTY_LEFT:
            _apply_party_left(state, p)
        case Event.MEMBER_EXPELLED:
            _apply_member_expelled(state, p)
        case Event.CONTRIBUTION_SET:
            _apply_contribution_set(state, p)
        case Event.PARTIES_PREPARED:
            _apply_parties_prepared(state, p)
        case Event.TICKET_SET:
            _apply_ticket_set(state, p)
        case Event.VICE_INVITED:
            _apply_vice_invited(state, p)
        case Event.VICE_WITHDRAWN:
            _apply_vice_withdrawn(state, p)
        case Event.VICE_ANSWERED:
            _apply_vice_answered(state, p)
        case Event.CAMPAIGN_SPENT:
            _apply_campaign_spent(state, day, p)
        case Event.CAMPAIGN_LEFTOVER:
            _apply_campaign_leftover(state, day, p)
        case Event.DONATION_MADE:
            _apply_donation_made(state, day, p)
        case Event.CAMPAIGN_ACTION:
            _apply_action(state, day, p)
        case Event.RUNOFF_POLL:
            _apply_runoff_poll(state, day)
        case Event.RUNOFF_ENDORSED:
            _apply_endorsement(state, day, p)
        case Event.RUNOFF_CONTRIBUTION:
            _apply_runoff_contribution(state, day, p)
        case Event.ELECTION_ROUND:
            _apply_round(state, day, p)
        case Event.TERM_STARTED:
            _apply_term_started(state, day, p)
        case Event.MEASURE_PROPOSED:
            _apply_measure_proposed(state, day, p)
        case Event.MEASURE_WITHDRAWN:
            _apply_measure_withdrawn(state, p)
        case Event.MEASURE_VOTED:
            _apply_measure_voted(state, day, p)
        case Event.APPROVAL_MEASURED:
            _apply_approval_measured(state, day, p)
        case Event.IMPEACHED:
            _apply_impeachment(state, day, p)
        case Event.HOUSE_ELECTED:
            _apply_house(state, day, p)
        case Event.BLOC_GUIDED:
            _apply_bloc_guided(state, p)
        case Event.GUIDANCE_RULE_SET:
            _apply_guidance_rule_set(state, p)
        case Event.IMPEACHMENT_REQUESTED:
            _apply_impeachment_requested(state, day, p)
        case Event.IMPEACHMENT_VOTED:
            _apply_impeachment_vote(state, day, p)
        case Event.DEAL_PROPOSED:
            _apply_deal_proposed(state, day, p)
        case Event.DEAL_ANSWERED:
            _apply_deal_answered(state, day, p)
        case Event.DEAL_WITHDRAWN:
            _apply_deal_withdrawn(state, p)
        case Event.DEAL_BROKEN:
            _apply_deal_broken(state, day, p)
        case Event.MINISTER_DISMISSED:
            _apply_minister_dismissed(state, day, p)
        case Event.MINISTER_RESIGNED:
            _apply_minister_resigned(state, p)
        case Event.PROMISES_SET:
            _apply_promises_set(state, p)
        case Event.PROMISES_WEIGHED:
            _apply_promises_weighed(state, p)
        case Event.PROMISES_SETTLED:
            _apply_promises_settled(state, day, p)
        case Event.SELIC_SET:
            _apply_selic_set(state, p)
        case Event.SELIC_DECIDED:
            _apply_selic_decided(state, day, p)
        case Event.STATE_ORDER_SET:
            _apply_state_order(state, p)
        case Event.STATE_ORDERS_IN_FORCE:
            _apply_state_orders_in_force(state, day)
        case Event.STATE_COMPANY_FOUNDING_FAILED:
            _apply_state_company_founding_failed(state, p)
        case Event.SOVEREIGN_FAVORITISM:
            _apply_sovereign_favoritism(state, p)
        case Event.FEDERATION_PROPOSED:
            _apply_federation_proposed(state, day, p)
        case Event.FEDERATION_WITHDRAWN:
            _apply_federation_withdrawn(state, day, p)
        case Event.FEDERATION_ANSWERED:
            _apply_federation_answered(state, day, p)
        case Event.FEDERATION_LEFT:
            _apply_federation_left(state, day, p)
        case Event.FEDERATION_ENDED:
            _apply_federation_ended(state, p)
        case Event.BUDGET_MEASURED:
            state.last_budget_month = date.fromisoformat(p["month"])
        case _:
            assert_never(event.event_type)
    _link_partners(state)


def _next_id(current: int, used: int) -> int:
    """O próximo id livre: o contador nunca recua, e passa do id que o evento acabou de usar."""
    return max(current, used + 1)


def _apply_party_founded(
    state: GovernmentState, day: date, p: PartyFoundedPayload
) -> None:
    party_id = p["party_id"]
    founder = p["founder_id"]
    state.parties[party_id] = Party(
        id=party_id,
        name=p["name"],
        abbr=p["abbr"],
        color=p["color"],
        flags=_flags(p["flags"]),
        founder_id=founder,
        is_computer=False,
        founded=day,
        members={founder: _money(p["contribution"])},
        joined={founder: day},
        congress=_congress(p["congress"], founder),
    )
    state.next_party_id = _next_id(state.next_party_id, party_id)


def _apply_computer_party_added(
    state: GovernmentState, day: date, p: ComputerPartyAddedPayload
) -> None:
    party_id = p["party_id"]
    state.parties[party_id] = Party(
        id=party_id,
        name=p["name"],
        abbr=p["abbr"],
        color=None,
        flags=_flags(p["flags"]),
        founder_id=None,
        is_computer=True,
        founded=day,
        candidate_name=p["candidate_name"],
    )
    state.next_party_id = _next_id(state.next_party_id, party_id)


def _apply_computer_party_removed(
    state: GovernmentState, p: ComputerPartyRemovedPayload
) -> None:
    state.parties.pop(p["party_id"], None)


def _apply_party_joined(
    state: GovernmentState, day: date, p: PartyJoinedPayload
) -> None:
    party = state.parties[p["party_id"]]
    player_id = p["player_id"]
    party.members[player_id] = _money(p["contribution"])
    party.joined[player_id] = day
    party.congress = {**party.congress, **_congress(p["congress"], player_id)}


def _apply_party_left(state: GovernmentState, p: PartyLeftPayload) -> None:
    _remove_member(state, p["player_id"])


def _apply_member_expelled(state: GovernmentState, p: MemberExpelledPayload) -> None:
    _remove_member(state, p["player_id"])


def _apply_contribution_set(state: GovernmentState, p: ContributionSetPayload) -> None:
    player_id = p["player_id"]
    party = state.party_of(player_id)
    if party is not None:
        party.members[player_id] = _money(p["contribution"])
        party.congress = {**party.congress, **_congress(p["congress"], player_id)}
    state.unpaid.pop(player_id, None)


def _apply_parties_prepared(state: GovernmentState, p: PartiesPreparedPayload) -> None:
    state.preparations = list(p["players"])


def _apply_ticket_set(state: GovernmentState, p: TicketSetPayload) -> None:
    party = state.parties[p["party_id"]]
    party.candidate_id = p["candidate_id"]
    party.vice_id = p["vice_id"]
    party.vice_accepted = p["vice_accepted"]


def _apply_vice_invited(state: GovernmentState, p: ViceInvitedPayload) -> None:
    party = state.parties[p["party_id"]]
    party.vice_id = p["vice_id"]
    party.vice_accepted = False
    party.vice_declined_id = None


def _apply_vice_withdrawn(state: GovernmentState, p: ViceWithdrawnPayload) -> None:
    party = state.parties[p["party_id"]]
    party.vice_id = None
    party.vice_accepted = False
    party.vice_declined_id = None


def _apply_vice_answered(state: GovernmentState, p: ViceAnsweredPayload) -> None:
    party = state.parties[p["party_id"]]
    if p["accepted"]:
        party.vice_accepted = True
    else:
        party.vice_declined_id = party.vice_id
        party.vice_id = None
        party.vice_accepted = False


def _apply_campaign_spent(
    state: GovernmentState, day: date, p: CampaignSpentPayload
) -> None:
    # O partido de jogador recebe contribuições e fundo no caixa do partido
    funds = _money_map(p["fund"])
    for party_id, amount in _money_map(p["spent"]).items():
        party = state.parties.get(party_id)
        if party is None:
            continue
        if not party.is_computer:
            party.cash += amount + funds.get(party_id, Decimal(0))
            continue
        party.spent += amount
        party.add_campaign(amount)
        state.charges.append(
            BaseCharge(day, party_id, amount, voters.campaign_points(amount))
        )
    for party_id, amount in _money_map(p["house"]).items():
        party = state.parties.get(party_id)
        if party is not None:
            party.spent += amount
            party.add_house_campaign(amount)
    collected = date.fromisoformat(p["month"])
    state.last_collection = collected
    state.unpaid = {
        player_id: (collected, amount)
        for player_id, amount in _money_map(p["unpaid"]).items()
    }
    state.polls.append(
        Poll(
            day,
            {pid: party.standings() for pid, party in state.parties.items()},
            state.leaders_among(state.parties),
        )
    )


def _apply_campaign_leftover(
    state: GovernmentState, day: date, p: CampaignLeftoverPayload
) -> None:
    for party_id, amount in _money_map(p["converted"]).items():
        party = state.parties.get(party_id)
        if party is not None and amount > 0:
            party.convert_leftover(amount)
            state.charges.append(
                BaseCharge(day, party_id, amount, voters.leftover_points(amount))
            )


def _apply_donation_made(
    state: GovernmentState, day: date, p: DonationMadePayload
) -> None:
    party_id = p["party_id"]
    amount = _money(p["amount"])
    party = state.parties[party_id]
    party.spent += amount
    if state.race is not None:
        state.race.gain(party_id, voters.campaign_points(amount))
    else:
        party.add_campaign(amount)
    state.donations.append(Donation(day, p["player_id"], party_id, amount))


def _apply_runoff_poll(state: GovernmentState, day: date) -> None:
    if state.race is not None:
        state.race_polls.append(RunoffPoll(day, state.race.vote()))


def _apply_term_started(
    state: GovernmentState, day: date, p: TermStartedPayload
) -> None:
    pending = state.pending_term
    state.term = Term(
        party_id=p["party_id"],
        president_id=p["president_id"],
        vice_id=p["vice_id"],
        # O mandato começa na data da posse (1º de janeiro), mesmo que o primeiro pregão seja depois
        start=pending.start if pending else day,
        consecutive=p["consecutive"],
        satisfaction=dict(pending.satisfaction) if pending else {},
        promises=pending.promises if pending else (),
    )
    state.pending_term = None
    state.governing_since.append((day, state.term.party_id))
    _reset_government(state, day)


def _apply_measure_proposed(
    state: GovernmentState, day: date, p: MeasureProposedPayload
) -> None:
    measure_id = p["measure_id"]
    size = p.get("size")
    lever = p.get("lever")
    state.measures[measure_id] = Measure(
        id=measure_id,
        kind=MeasureKind(p["kind"]),
        value=_opt_money(p["value"]),
        before=_opt_money(p["before"]),
        sector=p["sector"],
        segment=p["segment"],
        proposer_id=p["proposer_id"],
        term_start=required(state.term).start,
        proposed=day,
        party_id=required(state.term).party_id,
        name=p.get("name"),
        renamed_from=p.get("renamed_from"),
        stake=_opt_money(p.get("stake")),
        ticker=p.get("ticker"),
        size=StateCompanySize(size) if size else None,
        lever=StateLever(lever) if lever else None,
    )
    state.next_measure_id = _next_id(state.next_measure_id, measure_id)


def _apply_measure_withdrawn(
    state: GovernmentState, p: MeasureWithdrawnPayload
) -> None:
    state.measures[p["measure_id"]].status = MeasureStatus.WITHDRAWN


def _apply_measure_voted(
    state: GovernmentState, day: date, p: MeasureVotedPayload
) -> None:
    measure = state.measures[p["measure_id"]]
    measure.decided = day
    measure.tally = _tally(p)
    if p["approved"]:
        measure.status = MeasureStatus.APPROVED
        measure.effective = day + timedelta(days=VIGENCE_DAYS)
        _move_profile(state, measure, day)
        _end_program(state, measure)
    else:
        measure.status = MeasureStatus.REJECTED
    _move_bloc_profiles(state, measure, day)


def _apply_approval_measured(
    state: GovernmentState, day: date, p: ApprovalMeasuredPayload
) -> None:
    satisfaction = _satisfaction(p["satisfaction"])
    state.approvals.append(ApprovalPoint(day, satisfaction))
    state.low_streak = p["low_streak"]
    state.last_measured = date.fromisoformat(p["month"])
    _remember_month(state, satisfaction, day)
    _apply_demands(state, day, p["demand"], p["value"])
    _record_governed_month(state, day, p["value"], tuple(p.get("ministers", ())))


def _apply_bloc_guided(state: GovernmentState, p: BlocGuidedPayload) -> None:
    state.orientations.setdefault(p["ref"], {})[p["party_id"]] = p["yes"]
    state.orientation_authors.setdefault(p["ref"], {})[p["party_id"]] = p["player_id"]


def _apply_guidance_rule_set(state: GovernmentState, p: GuidanceRuleSetPayload) -> None:
    state.parties[p["party_id"]].guidance[VoterValue(p["value"])] = p["yes"]


def _apply_impeachment_requested(
    state: GovernmentState, day: date, p: ImpeachmentRequestedPayload
) -> None:
    requester = p["party_id"]
    state.request = ImpeachmentRequest(
        day, date.fromisoformat(p["vote_day"]), requester
    )
    if requester is not None:
        state.requesters.add(requester)


def _apply_deal_withdrawn(state: GovernmentState, p: DealWithdrawnPayload) -> None:
    state.deals[p["deal_id"]].status = DealStatus.WITHDRAWN


def _apply_selic_set(state: GovernmentState, p: SelicSetPayload) -> None:
    state.selic_plan = _opt_money(p["selic"])


def _apply_selic_decided(
    state: GovernmentState, day: date, p: SelicDecidedPayload
) -> None:
    state.selic_board.record(
        SelicDecision(day, _money(p["selic"]), float(_money(p["credibility"])))
    )
    state.last_meeting = date.fromisoformat(p["meeting"])
    state.selic_plan = None


def _apply_state_orders_in_force(state: GovernmentState, day: date) -> None:
    state.state_order_history[next_month_start(day)] = dict(state.state_orders)


def _apply_state_company_founding_failed(
    state: GovernmentState, p: StateCompanyFoundingFailedPayload
) -> None:
    state.failed_foundings.add(p["measure_id"])


def _apply_federation_withdrawn(
    state: GovernmentState, day: date, p: FederationWithdrawnPayload
) -> None:
    proposal = state.proposals[p["proposal_id"]]
    proposal.status = FederationProposalStatus.WITHDRAWN
    proposal.answered_on = day


def _apply_federation_ended(state: GovernmentState, p: FederationEndedPayload) -> None:
    for federation_id in p["federation_ids"]:
        state.federations[federation_id].status = FederationStatus.ENDED


def _apply_sovereign_favoritism(
    state: GovernmentState, p: SovereignFavoritismPayload
) -> None:
    """A compra de gestora aliada soma os pontos de rejeição ao partido que governa, em todos os grupos."""
    term = state.term
    party = state.parties.get(term.party_id) if term and term.party_id else None
    if party is None:
        return
    points = _money(p["points"])
    for group in VoterGroup:
        party.rejection[group] = voters.add_rejection(party.rejection[group], points)


def _apply_state_order(state: GovernmentState, p: StateOrderSetPayload) -> None:
    """A ordem dada vale da próxima virada de mês; sem código, solta todas as estatais."""
    ticker = p["ticker"]
    if ticker is None:
        state.state_orders = {}
        return
    order = StateOrder(StateControl(p["control"]), DividendPolicy(p["dividend_policy"]))
    if order.is_default:
        state.state_orders.pop(ticker, None)
    else:
        state.state_orders[ticker] = order


def _link_partners(state: GovernmentState) -> None:
    """Cada partido aponta para o parceiro da federação que disputa a eleição em curso."""
    for party in state.parties.values():
        federation = state.federation_of(party.id, state.cycle)
        partner = state.parties.get(federation.other(party.id)) if federation else None
        party.partners = [partner] if partner else []


def _apply_federation_proposed(
    state: GovernmentState, day: date, p: FederationProposedPayload
) -> None:
    proposal_id = p["proposal_id"]
    state.proposals[proposal_id] = FederationProposal(
        id=proposal_id,
        from_party_id=p["from_party_id"],
        to_party_id=p["to_party_id"],
        name=p["name"],
        candidate_party_id=p["candidate_party_id"],
        candidate_id=p["candidate_id"],
        cycle=p["cycle"],
        sent_on=day,
        expires_on=date.fromisoformat(p["expires_on"]),
    )
    state.next_proposal_id = _next_id(state.next_proposal_id, proposal_id)


def _apply_federation_answered(
    state: GovernmentState, day: date, p: FederationAnsweredPayload
) -> None:
    """A resposta aceita forma a federação e deixa sem efeito as outras propostas abertas dos dois partidos para a mesma eleição."""
    proposal = state.proposals[p["proposal_id"]]
    proposal.answered_on = day
    if not p["accepted"]:
        proposal.status = FederationProposalStatus.DECLINED
        return
    proposal.status = FederationProposalStatus.ACCEPTED
    federation_id = required(p["federation_id"])
    state.federations[federation_id] = Federation(
        id=federation_id,
        parties=(proposal.from_party_id, proposal.to_party_id),
        candidate_party_id=proposal.candidate_party_id,
        candidate_id=proposal.candidate_id,
        name=proposal.name,
        cycle=proposal.cycle,
        formed_on=day,
        in_force_from=date.fromisoformat(p["in_force_from"]),
        ends_on=date.fromisoformat(p["ends_on"]),
    )
    state.next_federation_id = _next_id(state.next_federation_id, federation_id)
    # As promessas do parceiro saem sem custo: quem disputa é a chapa do líder
    if proposal.cycle == state.cycle:
        follower = state.parties.get(
            proposal.from_party_id
            if proposal.candidate_party_id == proposal.to_party_id
            else proposal.to_party_id
        )
        if follower is not None:
            follower.promises = []
    for other in state.proposals.values():
        if (
            other.id != proposal.id
            and other.status is FederationProposalStatus.OPEN
            and other.cycle == proposal.cycle
            and (
                other.involves(proposal.from_party_id)
                or other.involves(proposal.to_party_id)
            )
        ):
            other.status = FederationProposalStatus.VOID


def _apply_federation_left(
    state: GovernmentState, day: date, p: FederationLeftPayload
) -> None:
    """
    Sair desfaz a federação na hora para os dois, e a federação agendada de qualquer um
    dos dois para uma eleição mais à frente cai junto. Quem saiu fica impedido de se
    federar na eleição que vem.
    """
    federation = state.federations[p["federation_id"]]
    leaver = p["party_id"]
    federation.status = FederationStatus.LEFT
    federation.left_by = leaver
    federation.left_on = day
    state.blocked[leaver] = federation.cycle + 1
    for other in state.federations.values():
        if (
            other.status is FederationStatus.ACTIVE
            and other.cycle > federation.cycle
            and any(other.includes(pid) for pid in federation.parties)
        ):
            other.status = FederationStatus.ENDED
    for proposal in state.proposals.values():
        if (
            proposal.status is FederationProposalStatus.OPEN
            and proposal.cycle > federation.cycle
            and any(proposal.involves(pid) for pid in federation.parties)
        ):
            proposal.status = FederationProposalStatus.VOID


def _reset_government(state: GovernmentState, day: date) -> None:
    """Um governo novo começa sem a fila do anterior e sem o histórico de aprovação."""
    for measure in state.measures.values():
        if measure.status is MeasureStatus.QUEUED:
            measure.status = MeasureStatus.DROPPED
    state.approvals = []
    state.low_streak = 0
    state.demand_armed = True
    state.selic_plan = None
    state.request = None
    state.requesters = set()
    state.orientations.pop("impeachment", None)
    _cut_deals(state, day)


def _record_governed_month(
    state: GovernmentState, day: date, approval: int, ministers: tuple[int, ...]
) -> None:
    """O fechamento do mês de um governo de partido de jogador entra no histórico do capital político."""
    term = state.term
    party = state.parties.get(term.party_id) if term and term.party_id else None
    if term is not None and party is not None and not party.is_computer:
        state.governed_months.append(
            GovernedMonth(day, party.id, term.start, approval, ministers)
        )


def _apply_impeachment(state: GovernmentState, day: date, p: ImpeachedPayload) -> None:
    term = required(state.term)
    successor = p["successor_id"]
    party = state.parties.get(term.party_id) if term.party_id is not None else None
    heir_id = p["party_id"] if successor is None else None
    heir = state.parties.get(heir_id) if heir_id is not None else None
    state.impeachments.append(
        Impeachment(
            day=day,
            president_id=term.president_id,
            party_id=term.party_id,
            successor_id=successor,
            term_start=term.start,
            party_abbr=party.abbr if party else None,
            heir_party_id=heir_id,
            heir_candidate=heir.candidate_name if heir else None,
        )
    )
    # Sem vice, governa o partido do computador com mais cadeiras; nulo, o governo neutro
    state.term = Term(
        party_id=(term.party_id if successor is not None else p["party_id"]),
        president_id=successor,
        vice_id=None,
        start=day,
        consecutive=1,
        succession=True,
        satisfaction=state.satisfaction,
        # O vice herda as promessas da chapa e é cobrado no fim do mandato
        promises=term.promises if successor is not None else (),
        weighed=term.weighed,
        applied=term.applied,
    )
    state.governing_since.append((day, state.term.party_id))
    _reset_government(state, day)


def _cut_deals(state: GovernmentState, day: date) -> None:
    """Um governo novo herda uma base vazia: os acordos acabam sem quebra e as propostas caem."""
    for deal in state.deals.values():
        if deal.status is DealStatus.ACTIVE:
            deal.status = DealStatus.CUT
            if deal.end is not None:
                deal.end = min(deal.end, day - timedelta(days=1))
        elif deal.status is DealStatus.PENDING:
            deal.status = DealStatus.WITHDRAWN


def _apply_demands(
    state: GovernmentState, day: date, demanding: bool, approval: int
) -> None:
    """
    O fechamento que deixou o governo fraco abre a cobrança de cada bancada da base, com
    prazo para responder; a aprovação acima de 45 rearma a cobrança para a próxima queda.
    """
    if demanding:
        state.demand_armed = False
        for deal in state.deals_in_force(day):
            deal.demand_ratio = deal_rules.demanded(deal.ratio)
            deal.demand_by = day + timedelta(days=deal_rules.ANSWER_DAYS)
    if deal_rules.has_recovered(approval):
        state.demand_armed = True


def _apply_deal_proposed(
    state: GovernmentState, day: date, p: DealProposedPayload
) -> None:
    deal_id = p["deal_id"]
    answer_by = p["answer_by"]
    ministry = p.get("ministry")
    state.deals[deal_id] = Deal(
        id=deal_id,
        bloc_key=p["bloc_key"],
        party_id=p["party_id"],
        abbr=p["abbr"],
        seats=p["seats"],
        ratio=_money(p["ratio"]),
        proposed=day,
        proposer_id=p["proposer_id"],
        answer_by=date.fromisoformat(answer_by) if answer_by else None,
        ministry=Ministry(ministry) if ministry else None,
    )
    state.next_deal_id = _next_id(state.next_deal_id, deal_id)


def _apply_deal_answered(
    state: GovernmentState, day: date, p: DealAnsweredPayload
) -> None:
    """A resposta aceita abre o acordo (e encerra o anterior da mesma bancada, que a renovação substitui); a recusada guarda o dia."""
    deal = state.deals[p["deal_id"]]
    deal.answered = day
    if not p["accepted"]:
        deal.status = DealStatus.DECLINED
        return
    deal.sector = p["sector"]
    deal.segment = p["segment"]
    deal.ramp_start = day
    for old in state.deals.values():
        if old.bloc_key == deal.bloc_key and old.status is DealStatus.ACTIVE:
            if (
                old.ramp_start is not None
                and old.covers(day - timedelta(days=1))
                and (old.sector, old.segment) == (deal.sector, deal.segment)
            ):
                deal.ramp_start = old.ramp_start
            old.status = DealStatus.CUT
            old.end = day - timedelta(days=1)
    deal.status = DealStatus.ACTIVE
    deal.start = day
    deal.end = date.fromisoformat(required(p["end"]))


def _apply_deal_broken(state: GovernmentState, day: date, p: DealBrokenPayload) -> None:
    """
    O acordo acaba na hora. Quando o governo para de pagar, os grupos do aliado somam
    rejeição ao partido do presidente; quando o aliado rompe, os grupos do governo somam
    rejeição ao aliado.
    """
    deal = state.deals[p["deal_id"]]
    deal.status = DealStatus.BROKEN
    deal.end = day
    deal.broken_by = DealBreaker(p["by"])
    # A saída por aprovação baixa é o fim do apoio, sem culpado
    if deal.broken_by is DealBreaker.APPROVAL:
        return
    current = state.house_on(day)
    term = state.term
    governing = current.of_party(term.party_id) if term and term.party_id else None
    ally = current.bloc(deal.bloc_key)
    default_mix = dict(voters.WEIGHTS)
    if deal.broken_by is DealBreaker.GOVERNMENT:
        victim = state.parties.get(term.party_id) if term and term.party_id else None
        mix = ally.mix if ally is not None else default_mix
    else:
        victim = state.parties.get(deal.party_id) if deal.party_id else None
        mix = governing.mix if governing is not None else default_mix
    if victim is None:
        return
    for group, amount in deal_rules.break_rejection(mix).items():
        victim.rejection[group] = voters.add_rejection(victim.rejection[group], amount)


def _apply_minister_dismissed(
    state: GovernmentState, day: date, p: MinisterLeftPayload
) -> None:
    """A pasta volta ao presidente, e os grupos do aliado somam rejeição ao partido dele."""
    deal = state.deals[p["deal_id"]]
    deal.ministry = None
    term = state.term
    victim = state.parties.get(term.party_id) if term and term.party_id else None
    if victim is None:
        return
    ally = state.house_on(day).bloc(deal.bloc_key)
    mix = ally.mix if ally is not None else dict(voters.WEIGHTS)
    for group, amount in deal_rules.dismissal_rejection(mix).items():
        victim.rejection[group] = voters.add_rejection(victim.rejection[group], amount)


def _apply_minister_resigned(state: GovernmentState, p: MinisterLeftPayload) -> None:
    state.deals[p["deal_id"]].ministry = None


def _dissolve_federations(state: GovernmentState, party_id: int) -> None:
    """O partido que deixa de existir desfaz as federações dele e anula as propostas abertas, sem impedir o parceiro."""
    for federation in state.federations.values():
        if federation.status is FederationStatus.ACTIVE and federation.includes(
            party_id
        ):
            federation.status = FederationStatus.LEFT
            federation.left_by = party_id
            federation.left_on = state.today
    for proposal in state.proposals.values():
        if proposal.status is FederationProposalStatus.OPEN and proposal.involves(
            party_id
        ):
            proposal.status = FederationProposalStatus.VOID


def _remove_member(state: GovernmentState, player_id: int) -> None:
    state.unpaid.pop(player_id, None)
    party = state.party_of(player_id)
    if party is None:
        return
    del party.members[player_id]
    if not party.members:
        _dissolve_federations(state, party.id)
        del state.parties[party.id]
        return
    # A fundação passa ao filiado mais antigo que ficou
    if party.founder_id == player_id:
        party.founder_id = next(iter(party.members))
    party.congress.pop(player_id, None)
    party.joined.pop(player_id, None)
    if party.candidate_id == player_id:
        party.candidate_id = None
    if party.vice_id == player_id:
        party.vice_id = None
        party.vice_accepted = False


def _apply_round(state: GovernmentState, day: date, p: ElectionRoundPayload) -> None:
    tickets = {
        int(pid): Ticket(
            candidate_id=t["candidate_id"],
            vice_id=t["vice_id"],
            abbr=t["abbr"],
            name=t["name"],
            color=t["color"],
            is_computer=t["is_computer"],
            candidate_name=t["candidate_name"],
            promises=tuple(promises.from_payload(item) for item in t["promises"]),
        )
        for pid, t in p["tickets"].items()
    }
    winner = p["winner_id"]
    result = RoundResult(
        day=day,
        cycle=p["cycle"],
        round=p["round"],
        points=_money_map(p["points"]),
        shares=_money_map(p["shares"]),
        finalists=list(p["finalists"]),
        winner_id=winner,
        tickets=tickets,
        transfers={int(a): b for a, b in p["transfers"].items()},
        donations=_money_map(p["donations"]),
        groups=_group_votes(p["groups"]),
        not_voted=Decimal(str(p["not_voted"])),
    )
    state.results.append(result)
    # Sem finalistas ninguém concorreu: o governo continua do computador
    if winner is None and result.finalists:
        state.runoff = result.finalists
        if len(result.finalists) == 2:
            _start_race(state, result, tickets)
        return

    ticket = tickets.get(winner) if winner is not None else None
    previous = state.term
    president = ticket.candidate_id if ticket else None
    same_president = (
        previous is not None
        and president is not None
        and previous.president_id == president
    )
    winner_party = state.parties.get(winner) if winner is not None else None
    state.pending_term = Term(
        party_id=winner,
        president_id=president,
        vice_id=ticket.vice_id if ticket else None,
        start=date(day.year + 1, 1, 1),
        consecutive=(previous.consecutive + 1 if previous and same_president else 1),
        satisfaction=_satisfaction(p["winner_satisfaction"]),
        promises=tuple(winner_party.promises) if winner_party else (),
    )
    # As promessas de quem perdeu ficam no histórico do partido, sem efeito
    for party in state.parties.values():
        if party.promises:
            party.past_promises.append(
                PromiseRecord(
                    cycle=result.cycle,
                    year=day.year,
                    promises=tuple(party.promises),
                    elected=party.id == winner,
                )
            )
            party.promises = []
    # O ciclo encerrado guarda as pesquisas e os marcos para a linha do tempo
    state.past_cycles.append(
        CycleHistory(
            cycle=result.cycle,
            polls=state.polls,
            race_polls=state.race_polls,
            actions=state.actions,
            declarations=state.declarations,
        )
    )
    # A campanha seguinte recomeça do zero: os partidos ficam, o apoio não
    state.runoff = None
    state.race = None
    state.race_started = None
    state.race_polls = []
    state.race_contributions = []
    state.declarations = []
    state.cycle += 1
    state.polls = []
    state.donations = []
    state.charges = []
    state.actions = []
    for party in state.parties.values():
        party.reset_campaign()


def _apply_action(state: GovernmentState, day: date, p: CampaignActionPayload) -> None:
    """A ação rola no dia: o dado e o preço vêm do evento, o efeito sai das regras e do estado."""
    party = state.parties.get(p["party_id"])
    if party is None:
        return
    kind = CampaignActionKind(p["action"])
    group_value = p["group"]
    group = VoterGroup(group_value) if group_value else None
    rolls = tuple(p["rolls"])
    result = campaign.outcome(
        kind,
        rolls,
        state.uses(party.id, kind, group, day),
        campaign.EVENT_REPAIR_LIMIT - party.repaired[group] if group else Decimal(0),
        party.rejection[group] if group else Decimal(0),
    )
    record = CampaignRecord(
        id=state.next_action_id,
        day=day,
        kind=kind,
        party_id=party.id,
        player_id=p["player_id"],
        group=group,
        rival_id=p["rival_id"],
        price=_money(p["price"]),
        rolls=rolls,
        roll=result.roll,
        band=result.band,
        rate=result.rate,
        support=result.support,
        rejection=result.rejection,
    )
    state.next_action_id += 1
    state.actions.append(record)
    party.spent += record.price
    # A ação do jogador sai do caixa do partido; o evento a marca com `from_cash`
    if p["from_cash"]:
        party.cash -= record.price
    target = state.parties.get(record.target_id)
    affected_groups = [group] if group else list(VoterGroup)
    if state.race is not None:
        # Entre os turnos o efeito mexe no voto do grupo, e o ataque que sai pela culatra
        # tira votos de quem atacou
        if result.support != 0:
            state.race.gain(record.target_id, result.support, affected_groups)
    elif target is not None and result.support != 0:
        for affected in affected_groups:
            target.campaign[affected] += result.support
    if group is not None and result.rejection != 0:
        party.rejection[group] = voters.clamp(party.rejection[group] + result.rejection)
        if result.rejection < 0:
            party.repaired[group] += -result.rejection


def _party_net(party: Party, group: VoterGroup) -> Decimal:
    """A afinidade do grupo com o partido (com a que as promessas cumpridas somaram) menos a rejeição."""
    return (
        voters.affinity(group, party.radar)
        + party.loyalty[group]
        - party.felt_rejection(group)
    )


def _start_race(
    state: GovernmentState, result: RoundResult, tickets: dict[int, Ticket]
) -> None:
    """O 1º turno sem vencedor abre o 2º: a transferência dos eliminados é calculada ali."""
    leaders = state.leaders_among(tickets)
    running = [
        state.parties[pid] for pid in (*tickets, *leaders) if pid in state.parties
    ]
    state.race = second_round.start(
        {p.id: p.standings() for p in running},
        {p.id: {g: _party_net(p, g) for g in VoterGroup} for p in running},
        (result.finalists[0], result.finalists[1]),
        leaders,
    )
    state.race_started = result.day
    state.race_polls = []
    state.race_contributions = []
    state.declarations = []


def _apply_endorsement(
    state: GovernmentState, day: date, p: RunoffEndorsedPayload
) -> None:
    """O eliminado declara apoio (ou neutralidade) uma vez; os indecisos dele seguem pela confiança."""
    race = state.race
    party = state.parties.get(p["party_id"])
    if race is None or party is None or party.id in race.endorsements:
        return
    endorsed = p["endorsed_id"]
    trust = {
        g: second_round.trust(
            voters.affinity(g, party.radar) + party.loyalty[g], party.felt_rejection(g)
        )
        for g in VoterGroup
    }
    race.endorse(party.id, endorsed, trust)
    state.declarations.append(Declaration(day, party.id, p["player_id"], endorsed))


def _apply_runoff_contribution(
    state: GovernmentState, day: date, p: RunoffContributionPayload
) -> None:
    """A contribuição única rende a diferença da raiz do total do partido, em todos os grupos."""
    race = state.race
    party = state.parties.get(p["party_id"])
    if race is None or party is None:
        return
    amount = _money(p["amount"])
    before = state.runoff_total(party.id)
    state.race_contributions.append(
        RunoffContribution(day, p["player_id"], party.id, amount)
    )
    party.spent += amount
    race.gain(party.id, second_round.contribution_points(before + amount, before))


def _group_votes(
    stored: dict[str, GroupVotePayload],
) -> dict[VoterGroup, voters.GroupVote]:
    """O voto por grupo guardado no evento da rodada."""
    return {
        VoterGroup(group): voters.GroupVote(
            shares=_money_map(value["shares"]),
            undecided=_money(value["undecided"]),
        )
        for group, value in stored.items()
    }


def _apply_promises_set(state: GovernmentState, p: PromisesSetPayload) -> None:
    """
    A chapa fica com a lista nova. Quem já tinha anunciado e volta atrás (retira, troca
    ou baixa o alvo) paga a rejeição de voltar atrás nos grupos que queriam a medida.
    """
    party = state.parties.get(p["party_id"])
    if party is None:
        return
    new = [promises.from_payload(item) for item in p["promises"]]
    by_key = {item.key: item for item in new}
    for old in party.promises:
        cost = promises.retreat(old, by_key.get(old.key))
        for group, amount in cost.items():
            party.rejection[group] = voters.add_rejection(
                party.rejection[group], amount
            )
    previous = party.promises
    party.promises = new
    # Entre os turnos a promessa acrescentada rende na hora, no voto de cada grupo
    if state.race is not None and party.id in state.race.finalists:
        for group in VoterGroup:
            felt = party.felt_rejection(group)
            gained = promises.campaign_yield(
                new, group, felt
            ) - promises.campaign_yield(previous, group, felt)
            if gained != 0:
                state.race.gain(party.id, gained, [group])


def _apply_promises_weighed(state: GovernmentState, p: PromisesWeighedPayload) -> None:
    """Metade do balanço em vigor passa a pesar no voto do partido que governa e concorre."""
    term = state.term
    party = state.parties.get(p["party_id"])
    if term is None or party is None:
        return
    weighed = promises.effects_from_payload(p["effects"])
    _credit(party, weighed)
    state.term = replace(term, weighed=True, applied=weighed)


def _apply_promises_settled(
    state: GovernmentState, day: date, p: PromisesSettledPayload
) -> None:
    """O balanço do mandato fecha o que falta do que já pesou no voto."""
    term = state.term
    party_id = p["party_id"]
    if term is None:
        return
    items = tuple(
        BalanceItem(
            promise=promises.from_payload(item["promise"]),
            done=Decimal(str(item["done"])),
            effects=promises.effects_from_payload(item["effects"]),
        )
        for item in p["items"]
    )
    balance = Balance(
        day=day,
        party_id=party_id,
        term_start=term.start,
        items=items,
        impeached=p["impeached"],
    )
    state.balances.append(balance)
    party = state.parties.get(party_id)
    if party is not None and not party.is_computer:
        _credit(party, promises.remaining(balance.total, term.applied))
    state.term = replace(term, settled=True, applied={})


def _credit(party: Party, effects: GroupEffects) -> None:
    """Afinidade que não cai e rejeição que só o balanço mexe."""
    for group, effect in effects.items():
        party.loyalty[group] += effect.loyalty
        party.rejection[group] = voters.clamp(party.rejection[group] + effect.rejection)


def _support_allies(state: GovernmentState, governing: set[int], day: date) -> None:
    """Cada mês de acordo soma apoio ao partido aliado nos grupos dele; o apoio cai pela metade em 3 meses, como o do mandato."""
    current = state.house_on(day)
    for deal in state.deals_in_force(day):
        party = state.parties.get(deal.party_id) if deal.party_id else None
        bloc = current.bloc(deal.bloc_key)
        if party is None or bloc is None or party.id in governing:
            continue
        for group, points in deal_rules.month_support(bloc.mix).items():
            party.term_support[group] = (
                party.term_support[group] * voters.SUPPORT_MONTHLY_KEEP + points
            )


def _remember_month(
    state: GovernmentState, satisfaction: dict[VoterGroup, Decimal], day: date
) -> None:
    """O mês fechado mexe no apoio e na rejeição dos partidos do presidente e do vice."""
    term = state.term
    if term is None:
        return
    governing = {
        party.id: party
        for party in (
            state.parties.get(term.party_id) if term.party_id is not None else None,
            state.party_of(term.vice_id) if term.vice_id is not None else None,
        )
        if party is not None and not party.is_computer
    }
    for party in governing.values():
        for group, value in satisfaction.items():
            party.term_support[group], party.rejection[group] = voters.remember_month(
                party.term_support[group],
                party.rejection[group],
                voters.month_verdict(value),
            )
    _support_allies(state, set(governing), day)


def _apply_house(state: GovernmentState, day: date, p: HouseElectedPayload) -> None:
    """A casa eleita no 1º turno; a campanha do Congresso acaba com a eleição."""
    blocs = tuple(
        house.Bloc(
            key=b["key"],
            party_id=b["party_id"],
            abbr=b["abbr"],
            name=b["name"],
            color=b["color"],
            is_computer=b["is_computer"],
            votes=_money(b["votes"]),
            seats=b["seats"],
            mix={VoterGroup(g): Decimal(str(v)) for g, v in b["mix"].items()},
            region_seats={Region(r): n for r, n in b.get("region_seats", {}).items()},
        )
        for b in p["blocs"]
    )
    state.houses.append(
        ElectedHouse(
            day=day,
            takes_office=date.fromisoformat(p["takes_office"]),
            cycle=p["cycle"],
            house=house.House(
                blocs,
                below=tuple(p["below"]),
                last=_money(p["last"]),
                upcoming=_money(p["upcoming"]),
                slates=tuple(_slate(s) for s in p["slates"]),
                regions=tuple(
                    house.RegionCut(
                        Region(r["region"]), _money(r["last"]), _money(r["upcoming"])
                    )
                    for r in p.get("regions", [])
                ),
            ),
        )
    )
    for party in state.parties.values():
        party.reset_house_campaign()


def _slate(s: SlatePayload) -> house.Slate:
    """A lista federada guardada na casa eleita."""
    first, second = s["keys"]
    return house.Slate(
        keys=(first, second),
        name=s["name"],
        votes=_money(s["votes"]),
        seats=s["seats"],
    )


def _apply_impeachment_vote(
    state: GovernmentState, day: date, p: ImpeachmentVotedPayload
) -> None:
    request = state.request
    approved = p["approved"]
    state.impeachment_votes.append(
        ImpeachmentVote(
            day=day,
            opened=request.opened if request else day,
            president_id=state.term.president_id if state.term else None,
            tally=_tally(p),
            approved=approved,
        )
    )
    state.request = None
    state.orientations.pop("impeachment", None)
    # Sem os votos para derrubar, a contagem de meses abaixo do piso recomeça do zero
    if not approved:
        state.low_streak = 0
        _wear_requester(state, request)


def _wear_requester(state: GovernmentState, request: ImpeachmentRequest | None) -> None:
    """O pedido de jogador que a casa rejeita soma rejeição ao partido que pediu, nos grupos que ainda aprovam o presidente."""
    requester = (
        state.parties.get(request.party_id) if request and request.party_id else None
    )
    if requester is None:
        return
    reactions = house.impeachment_reactions(state.satisfaction)
    for group, reaction in reactions.items():
        if reaction < 0:
            requester.rejection[group] = voters.add_rejection(
                requester.rejection[group], voters.REJECTED_REQUEST_REJECTION
            )


def _move_bloc_profiles(state: GovernmentState, measure: Measure, day: date) -> None:
    """A bancada que o líder orientou a votar Sim move o perfil do partido, como aprovar a medida."""
    if measure.tally is None:
        return
    governing = state.term.party_id if state.term else None
    for key, vote in measure.tally.blocs.items():
        party = state.parties.get(key) if key > 0 else None
        if party is None or party.is_computer or key == governing:
            continue
        if vote.orientation:
            _move_party_profile(party, measure, day)


def _move_profile(state: GovernmentState, measure: Measure, day: date) -> None:
    """A medida aprovada move o perfil do partido que governa; o do computador não muda."""
    term = state.term
    party = state.parties.get(term.party_id) if term and term.party_id else None
    if party is None or party.is_computer:
        return
    _move_party_profile(party, measure, day)


def _end_program(state: GovernmentState, measure: Measure) -> None:
    """Levar a verba de um programa com nome a zero soma rejeição ao partido que governa, nos grupos que o programa atendia."""
    if measure.name is None or measure.value:
        return
    term = state.term
    party = state.parties.get(term.party_id) if term and term.party_id else None
    if party is None or party.is_computer:
        return
    for group in voters.program_groups(measure.kind):
        party.rejection[group] = voters.add_rejection(
            party.rejection[group], voters.PROGRAM_END_REJECTION
        )


def _move_party_profile(party: Party, measure: Measure, day: date) -> None:
    if measure.kind.is_spending:
        return
    changes = voters.radar_moves(measure.kind, measure.value, measure.before)
    if not changes:
        return
    for value, points in changes.items():
        party.radar[value] = voters.clamp(party.radar[value] + points)
    party.moves.append(ProfileMove(day, measure.id, changes))


def _money(value: str) -> Decimal:
    return Decimal(str(value))


def _opt_money(value: str | None) -> Decimal | None:
    return None if value is None else Decimal(str(value))


def _flags(flags: list[str]) -> tuple[VoterValue, ...]:
    return tuple(VoterValue(value) for value in flags)


def _congress(value: str, player_id: int) -> dict[int, Decimal]:
    """A parte da contribuição que vai ao Congresso."""
    return {player_id: Decimal(value)}


def _tally(p: TallyPayload) -> house.Tally:
    """A votação guardada no evento."""
    return house.Tally(
        yes=p["yes"],
        no=p["no"],
        blocs={
            int(key): house.BlocVote(
                seats=b["seats"],
                orientation=b["orientation"],
                yes=b["yes"],
                no=b["no"],
                defected=b["defected"],
                cause=VoterGroup(cause) if (cause := b["cause"]) else None,
            )
            for key, b in p["blocs"].items()
        },
    )


def _satisfaction(stored: GroupAmounts) -> dict[VoterGroup, Decimal]:
    """A satisfação por grupo guardada no evento; o grupo sem valor fica no ponto neutro."""
    return {
        g: Decimal(str(stored.get(g.value, NEUTRAL_SATISFACTION))) for g in VoterGroup
    }


def _money_map(stored: PartyAmounts) -> dict[int, Decimal]:
    return {int(k): Decimal(str(v)) for k, v in stored.items()}
