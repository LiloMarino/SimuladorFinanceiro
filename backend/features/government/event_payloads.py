"""
O payload de cada evento do governo, como fica gravado no JSON da partida: o dinheiro vai
como texto, a data como ISO e o dicionário por id com a chave em texto. Toda chave que o
emissor grava sempre é obrigatória (um valor que pode faltar vai como `X | None`); só é
`NotRequired` a chave que parte dos emissores omite. `state.apply` entrega cada payload
tipado ao handler do evento.
"""

from typing import NotRequired, TypedDict

from backend.features.government.preparation import PreparedPayload
from backend.features.government.promises import EffectPayload, PromisePayload

# Satisfação por grupo, em texto
GroupAmounts = dict[str, str]
# Valor em dinheiro por id de partido (a chave é o id em texto)
PartyAmounts = dict[str, str]
# Valor em dinheiro por id de jogador (a chave é o id em texto)
PlayerAmounts = dict[str, str]


class PartyFoundedPayload(TypedDict):
    party_id: int
    name: str
    abbr: str
    color: str
    flags: list[str]
    founder_id: int
    contribution: str
    congress: str


class ComputerPartyAddedPayload(TypedDict):
    party_id: int
    name: str
    abbr: str
    candidate_name: str
    flags: list[str]


class ComputerPartyRemovedPayload(TypedDict):
    party_id: int


class PartyJoinedPayload(TypedDict):
    party_id: int
    player_id: int
    contribution: str
    congress: str


class PartyLeftPayload(TypedDict):
    player_id: int


class MemberExpelledPayload(TypedDict):
    player_id: int
    by: int


class ContributionSetPayload(TypedDict):
    player_id: int
    contribution: str
    congress: str


class PartiesPreparedPayload(TypedDict):
    players: list[PreparedPayload]


class TicketSetPayload(TypedDict):
    party_id: int
    candidate_id: int
    vice_id: int | None
    vice_accepted: bool


class ViceInvitedPayload(TypedDict):
    party_id: int
    vice_id: int


class ViceWithdrawnPayload(TypedDict):
    party_id: int


class ViceAnsweredPayload(TypedDict):
    party_id: int
    accepted: bool
    auto: NotRequired[bool]


class CampaignSpentPayload(TypedDict):
    month: str
    spent: PartyAmounts
    # A verba do Congresso
    house: PartyAmounts
    unpaid: PlayerAmounts
    # O partido de jogador recebe contribuições e fundo no caixa do partido
    fund: PartyAmounts


class CampaignLeftoverPayload(TypedDict):
    converted: PartyAmounts


class DonationMadePayload(TypedDict):
    player_id: int
    party_id: int
    amount: str


class CampaignActionPayload(TypedDict):
    player_id: int | None
    party_id: int
    action: str
    group: str | None
    rival_id: int | None
    price: str
    rolls: list[int]
    # A ação do jogador sai do caixa do partido: o evento a marca
    from_cash: bool


class RunoffEndorsedPayload(TypedDict):
    party_id: int
    player_id: int | None
    endorsed_id: int | None


class RunoffContributionPayload(TypedDict):
    party_id: int
    player_id: int | None
    amount: str


class TicketPayload(TypedDict):
    candidate_id: int | None
    vice_id: int | None
    abbr: str
    name: str
    color: str | None
    is_computer: bool
    candidate_name: str | None
    promises: list[PromisePayload]


class GroupVotePayload(TypedDict):
    shares: PartyAmounts
    undecided: str


class ElectionRoundPayload(TypedDict):
    cycle: int
    round: int
    tickets: dict[str, TicketPayload]
    points: PartyAmounts
    shares: PartyAmounts
    finalists: list[int]
    winner_id: int | None
    # No 2º turno: o partido eliminado (chave) e o finalista que recebeu os eleitores dele
    transfers: dict[str, int]
    donations: PartyAmounts
    winner_satisfaction: GroupAmounts
    groups: dict[str, GroupVotePayload]
    not_voted: str


class TermStartedPayload(TypedDict):
    party_id: int | None
    president_id: int | None
    vice_id: int | None
    consecutive: int


class MeasureProposedPayload(TypedDict):
    measure_id: int
    kind: str
    value: str | None
    before: str | None
    sector: str | None
    segment: str | None
    proposer_id: int | None
    name: NotRequired[str | None]
    renamed_from: NotRequired[str | None]
    stake: NotRequired[str | None]
    ticker: NotRequired[str | None]
    size: NotRequired[str | None]
    lever: NotRequired[str | None]


class MeasureWithdrawnPayload(TypedDict):
    measure_id: int


class BlocVotePayload(TypedDict):
    seats: int
    orientation: bool
    yes: int
    no: int
    defected: int
    cause: str | None


class TallyPayload(TypedDict):
    """O placar de uma votação."""

    yes: int
    no: int
    defected: int
    blocs: dict[str, BlocVotePayload]


class MeasureVotedPayload(TallyPayload):
    measure_id: int
    approved: bool


class ApprovalMeasuredPayload(TypedDict):
    value: int
    demand: bool
    satisfaction: GroupAmounts
    low_streak: int
    month: str
    # Os partidos com ministro no cargo no fechamento
    ministers: NotRequired[list[int]]


class ImpeachedPayload(TypedDict):
    successor_id: int | None
    party_id: int | None


class PromisesSetPayload(TypedDict):
    party_id: int
    promises: list[PromisePayload]


class PromisesWeighedPayload(TypedDict):
    party_id: int
    effects: dict[str, EffectPayload]


class SettledItemPayload(TypedDict):
    promise: PromisePayload
    done: str
    effects: dict[str, EffectPayload]


class PromisesSettledPayload(TypedDict):
    party_id: int
    items: list[SettledItemPayload]
    impeached: bool


class SlatePayload(TypedDict):
    keys: list[int]
    name: str
    votes: str
    seats: int


class BlocPayload(TypedDict):
    key: int
    party_id: int | None
    abbr: str
    name: str
    color: str | None
    is_computer: bool
    votes: str
    seats: int
    mix: GroupAmounts
    # Cadeiras por região; a casa apurada no país inteiro vem sem elas
    region_seats: NotRequired[dict[str, int]]


class RegionCutPayload(TypedDict):
    region: str
    last: str
    upcoming: str


class HouseElectedPayload(TypedDict):
    cycle: int
    takes_office: str
    slates: list[SlatePayload]
    blocs: list[BlocPayload]
    below: list[int]
    last: str
    upcoming: str
    regions: NotRequired[list[RegionCutPayload]]


class BlocGuidedPayload(TypedDict):
    ref: str
    party_id: int
    yes: bool
    player_id: int


class GuidanceRuleSetPayload(TypedDict):
    party_id: int
    value: str
    yes: bool
    player_id: int


class ImpeachmentRequestedPayload(TypedDict):
    vote_day: str
    party_id: int | None


class ImpeachmentVotedPayload(TallyPayload):
    approved: bool


class DealProposedPayload(TypedDict):
    deal_id: int
    bloc_key: int
    party_id: int | None
    abbr: str
    seats: int
    ratio: str
    proposer_id: int
    answer_by: str | None
    ministry: NotRequired[str | None]


class DealAnsweredPayload(TypedDict):
    deal_id: int
    accepted: bool
    by: int | None
    end: str | None
    sector: str | None
    segment: str | None


class DealWithdrawnPayload(TypedDict):
    deal_id: int


class DealBrokenPayload(TypedDict):
    deal_id: int
    by: str
    oriented_no: bool


class MinisterLeftPayload(TypedDict):
    """A demissão e a entrega do cargo, pelo acordo que levava a pasta."""

    deal_id: int


class SelicSetPayload(TypedDict):
    selic: str | None


class SelicDecidedPayload(TypedDict):
    selic: str
    previous: str
    credibility: str
    meeting: str


class StateOrderSetPayload(TypedDict):
    ticker: str | None
    control: str
    dividend_policy: str


class StateCompanyFoundingFailedPayload(TypedDict):
    measure_id: int


class SovereignFavoritismPayload(TypedDict):
    points: str


class FederationProposedPayload(TypedDict):
    proposal_id: int
    from_party_id: int
    to_party_id: int
    name: str
    candidate_party_id: int
    candidate_id: int | None
    cycle: int
    expires_on: str


class FederationWithdrawnPayload(TypedDict):
    proposal_id: int
    auto: NotRequired[bool]


class FederationAnsweredPayload(TypedDict):
    proposal_id: int
    accepted: bool
    federation_id: int | None
    in_force_from: str
    ends_on: str
    auto: NotRequired[bool]


class FederationLeftPayload(TypedDict):
    federation_id: int
    party_id: int


class FederationEndedPayload(TypedDict):
    federation_ids: list[int]
