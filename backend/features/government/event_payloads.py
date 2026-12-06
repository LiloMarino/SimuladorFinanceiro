"""
O payload de cada evento do governo, como fica gravado no JSON da partida: o dinheiro vai
como texto, a data como ISO e o dicionário por id com a chave em texto. A chave que o
replay lê com valor padrão é `NotRequired`, porque o evento gravado numa versão antiga da
partida pode não tê-la. `state.apply` entrega cada payload tipado ao handler do evento.
"""

from typing import NotRequired, TypedDict

from backend.features.government.preparation import PreparedPayload
from backend.features.government.promises import EffectPayload, PromisePayload

# Satisfação por grupo, em texto
GroupAmounts = dict[str, str]
# Valor em dinheiro por id de partido (a chave é o id em texto)
PartyAmounts = dict[str, str]


class PartyFoundedPayload(TypedDict):
    party_id: int
    name: str
    abbr: str
    color: str
    flags: NotRequired[list[str] | None]
    founder_id: int
    contribution: str
    congress: NotRequired[str | None]


class PartyValuesSetPayload(TypedDict):
    party_id: int
    flags: list[str]


class ComputerPartyAddedPayload(TypedDict):
    party_id: int
    name: str
    abbr: str
    candidate_name: str
    flags: NotRequired[list[str] | None]


class ComputerPartyRemovedPayload(TypedDict):
    party_id: int


class PartyJoinedPayload(TypedDict):
    party_id: int
    user_id: int
    contribution: str
    congress: NotRequired[str | None]


class PartyLeftPayload(TypedDict):
    user_id: int


class MemberExpelledPayload(TypedDict):
    user_id: int
    by: int


class ContributionSetPayload(TypedDict):
    user_id: int
    contribution: str
    congress: NotRequired[str | None]


class PartiesPreparedPayload(TypedDict):
    players: list[PreparedPayload]


class TicketSetPayload(TypedDict):
    party_id: int
    candidate_id: int
    vice_id: NotRequired[int | None]
    vice_accepted: NotRequired[bool]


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
    spent: NotRequired[PartyAmounts]
    # A verba do Congresso: ausente nas partidas de antes da campanha do Congresso
    house: NotRequired[PartyAmounts]
    unpaid: NotRequired[PartyAmounts]
    # Com o mapa, o partido de jogador recebe contribuições e fundo no caixa; sem ele a verba vira apoio no ato
    fund: NotRequired[PartyAmounts]


class CampaignLeftoverPayload(TypedDict):
    converted: NotRequired[PartyAmounts]


class DonationMadePayload(TypedDict):
    user_id: int
    party_id: int
    amount: str


class CampaignActionPayload(TypedDict):
    user_id: NotRequired[int | None]
    party_id: int
    action: str
    group: NotRequired[str | None]
    rival_id: NotRequired[int | None]
    price: str
    rolls: list[int]
    # A ação do jogador sai do caixa do partido: o evento a marca
    from_cash: NotRequired[bool]


class RunoffEndorsedPayload(TypedDict):
    party_id: int
    user_id: NotRequired[int | None]
    endorsed_id: NotRequired[int | None]


class RunoffContributionPayload(TypedDict):
    party_id: int
    user_id: NotRequired[int | None]
    amount: str


class TicketPayload(TypedDict):
    candidate_id: NotRequired[int | None]
    vice_id: NotRequired[int | None]
    abbr: str
    name: str
    color: NotRequired[str | None]
    is_computer: bool
    candidate_name: NotRequired[str | None]
    promises: NotRequired[list[PromisePayload]]


class GroupVotePayload(TypedDict):
    shares: NotRequired[PartyAmounts]
    undecided: str


class ElectionRoundPayload(TypedDict):
    cycle: int
    round: int
    tickets: dict[str, TicketPayload]
    points: NotRequired[PartyAmounts]
    shares: NotRequired[PartyAmounts]
    finalists: list[int]
    winner_id: NotRequired[int | None]
    # No 2º turno: o partido eliminado (chave) e o finalista que recebeu os eleitores dele
    transfers: dict[str, int]
    donations: NotRequired[PartyAmounts]
    winner_satisfaction: NotRequired[GroupAmounts]
    # Ausente nos eventos antigos
    groups: NotRequired[dict[str, GroupVotePayload]]
    not_voted: NotRequired[str]


class TermStartedPayload(TypedDict):
    party_id: NotRequired[int | None]
    president_id: NotRequired[int | None]
    vice_id: NotRequired[int | None]
    consecutive: int


class MeasureProposedPayload(TypedDict):
    measure_id: int
    kind: str
    value: NotRequired[str | None]
    before: NotRequired[str | None]
    sector: NotRequired[str | None]
    segment: NotRequired[str | None]
    proposer_id: NotRequired[int | None]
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
    cause: NotRequired[str | None]


class TallyPayload(TypedDict):
    """O placar de uma votação; ausente nos eventos de antes da casa existir."""

    yes: NotRequired[int]
    no: NotRequired[int]
    defected: NotRequired[int]
    blocs: NotRequired[dict[str, BlocVotePayload]]


class MeasureVotedPayload(TallyPayload):
    measure_id: int
    approved: bool


class ApprovalMeasuredPayload(TypedDict):
    value: int
    demand: NotRequired[bool]
    satisfaction: NotRequired[GroupAmounts]
    low_streak: int
    month: str


class ImpeachedPayload(TypedDict):
    successor_id: NotRequired[int | None]
    party_id: NotRequired[int | None]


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
    impeached: NotRequired[bool]


class SlatePayload(TypedDict):
    keys: list[int]
    name: str
    votes: str
    seats: int


class BlocPayload(TypedDict):
    key: int
    party_id: NotRequired[int | None]
    abbr: str
    name: str
    color: NotRequired[str | None]
    is_computer: bool
    votes: str
    seats: int
    mix: GroupAmounts


class HouseElectedPayload(TypedDict):
    cycle: int
    takes_office: str
    # Ausente nas casas de antes das federações
    slates: NotRequired[list[SlatePayload]]
    blocs: list[BlocPayload]
    below: list[int]
    last: str
    upcoming: str


class BlocGuidedPayload(TypedDict):
    ref: str
    party_id: int
    yes: bool
    user_id: int


class GuidanceRuleSetPayload(TypedDict):
    party_id: int
    value: str
    yes: bool
    user_id: int


class ImpeachmentRequestedPayload(TypedDict):
    vote_day: str
    party_id: NotRequired[int | None]


class ImpeachmentVotedPayload(TallyPayload):
    approved: bool


class DealProposedPayload(TypedDict):
    deal_id: int
    bloc_key: int
    party_id: NotRequired[int | None]
    abbr: str
    seats: int
    ratio: str
    proposer_id: int
    answer_by: NotRequired[str | None]


class DealAnsweredPayload(TypedDict):
    deal_id: int
    accepted: bool
    by: int | None
    end: str | None
    sector: NotRequired[str | None]
    segment: NotRequired[str | None]


class DealWithdrawnPayload(TypedDict):
    deal_id: int


class DealBrokenPayload(TypedDict):
    deal_id: int
    by: str
    oriented_no: bool


class SelicSetPayload(TypedDict):
    selic: NotRequired[str | None]


class SelicDecidedPayload(TypedDict):
    selic: str
    previous: str
    credibility: str
    meeting: str


class StateOrderSetPayload(TypedDict):
    ticker: NotRequired[str | None]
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
    candidate_id: NotRequired[int | None]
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
