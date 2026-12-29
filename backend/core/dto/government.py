"""A eleição da expansão Governo & Política, como a página a mostra e como as ações chegam."""

import re
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import Field, StringConstraints

from backend.core.dto.base import BaseDTO
from backend.core.dto.budget import BudgetEffectDTO, QueueBudgetDTO
from backend.core.dto.political_capital import PoliticalCapitalDTO
from backend.core.dto.promises import (
    PromiseDTO,
    PromiseOptionDTO,
    PromiseRecordDTO,
    TermPromisesDTO,
)
from backend.core.enum import (
    ApprovalFactorKind,
    CampaignActionKind,
    DealStatus,
    EffectPhase,
    ElectionPhase,
    GroupReading,
    GroupVerdict,
    MeasureKind,
    MeasureStatus,
    MilestoneKind,
    Ministry,
    PlaceKind,
    Region,
    StateCompanySize,
    StateLever,
    TimelinePointKind,
    TimelineYearStatus,
    VicePhase,
    VoterGroup,
    VoterValue,
)

PARTY_NAME_MAX_LENGTH = 60
# Nome de programa de governo (auxílio, obras)
PROGRAM_NAME_MAX_LENGTH = 30
# A sigla do partido tem de 2 a 8 letras
PARTY_ABBR_MIN_LENGTH = 2
PARTY_ABBR_MAX_LENGTH = 8
PARTY_ABBR_PATTERN = re.compile(
    rf"^[A-ZÀ-Ý]{{{PARTY_ABBR_MIN_LENGTH},{PARTY_ABBR_MAX_LENGTH}}}$"
)
PARTY_COLOR_PATTERN = r"^#[0-9A-Fa-f]{6}$"

PartyName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=2, max_length=PARTY_NAME_MAX_LENGTH
    ),
]
PartyAbbr = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        to_upper=True,
        min_length=PARTY_ABBR_MIN_LENGTH,
        max_length=PARTY_ABBR_MAX_LENGTH,
    ),
]
Contribution = Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)]


# Resposta


class ValueScoreDTO(BaseDTO):
    value: VoterValue
    score: Decimal


class GroupScoreDTO(BaseDTO):
    group: VoterGroup
    score: Decimal


class ValueMoveDTO(BaseDTO):
    value: VoterValue
    # Pontos de perfil que o valor ganha (positivo) ou perde
    points: Decimal


class ProfileMoveDTO(BaseDTO):
    """Uma medida aprovada que moveu o perfil do partido."""

    date: date
    description: str
    moves: list[ValueMoveDTO]


class VoterGroupDTO(BaseDTO):
    """Um grupo de eleitores: o tamanho, o que ele quer e o que ele lê do governo."""

    group: VoterGroup
    # Fatia do eleitorado, de 0 a 1
    weight: Decimal
    # Margem de erro da pesquisa no grupo, em pontos
    margin: int
    readings: list[GroupReading]
    # O que o grupo quer em cada valor, de 0 (rejeita) a 100 (quer); 50 é indiferente
    wants: list[ValueScoreDTO]
    # Quanto cada bandeira soma (ou tira) da afinidade inicial com o grupo
    flag_affinity: list[ValueScoreDTO]


class ElectorateRowDTO(BaseDTO):
    """O que um grupo acha do partido de quem vê, exato: só os filiados recebem."""

    group: VoterGroup
    affinity: Decimal
    support: Decimal
    rejection: Decimal
    # Diferença entre as duas últimas pesquisas; nula antes da segunda
    support_change: Decimal | None
    rejection_change: Decimal | None


class PartyMemberDTO(BaseDTO):
    nickname: str
    # Chave da paleta (chart-N): a cor do jogador na partida
    color: str
    contribution: Decimal
    # A parte da contribuição que vai para a campanha do Congresso
    congress: Decimal
    is_founder: bool
    is_candidate: bool
    vice: VicePhase


class PartyCandidateDTO(BaseDTO):
    """Quem vai à urna pelo partido; o do computador não é jogador."""

    # Apelido do jogador; nulo no partido do computador
    nickname: str | None
    name: str
    color: str | None


class PartyDTO(BaseDTO):
    id: int
    name: str
    abbr: str
    # Cor escolhida pelo fundador (#RRGGBB); nula no partido do computador
    color: str | None
    is_computer: bool
    # As 3 bandeiras do partido
    flags: list[VoterValue]
    # O perfil de hoje e o da fundação, de 0 a 100 em cada valor
    radar: list[ValueScoreDTO]
    founding_radar: list[ValueScoreDTO]
    # Afinidade de cada grupo com o perfil de hoje e com o da fundação, de 0 a 100
    affinity: list[GroupScoreDTO]
    founding_affinity: list[GroupScoreDTO]
    # O que moveu o perfil, do mais recente ao mais antigo
    moves: list[ProfileMoveDTO]
    founder: str | None
    founded: date
    members: list[PartyMemberDTO]
    # Verba por mês (soma das contribuições) e o que já saiu na campanha
    budget: Decimal
    spent: Decimal
    # Em cada 100 eleitores, quantos votariam no partido na última pesquisa publicada
    intention_points: Decimal
    # Fatia nos votos válidos dessa pesquisa, de 0 a 1
    valid_share: Decimal
    candidate: PartyCandidateDTO | None
    vice: PartyCandidateDTO | None
    vice_phase: VicePhase
    # A chapa foi escolhida pela fundadora; falso quando é a padrão
    ticket_chosen: bool
    # As promessas da campanha em curso e as das eleições que passaram
    promises: list[PromiseDTO]
    past_promises: list[PromiseRecordDTO]


class PollEntryDTO(BaseDTO):
    party_id: int
    points: Decimal


class GroupPollDTO(BaseDTO):
    group: VoterGroup
    entries: list[PollEntryDTO]
    undecided: Decimal
    # Pontos para mais ou para menos; zero quando a sala desligou a margem
    margin: int


class PollDTO(BaseDTO):
    """A pesquisa como foi publicada: com o erro sorteado dentro da margem, se ela vale."""

    date: date
    entries: list[PollEntryDTO]
    undecided: Decimal
    margin: int
    groups: list[GroupPollDTO]


class TransferGroupDTO(BaseDTO):
    """O voto de um partido eliminado dentro de um grupo e para onde ele foi, em cada 100 do grupo."""

    group: VoterGroup
    voted: Decimal
    # O que cada finalista recebeu no 1º turno
    sent: list[PollEntryDTO]
    # Os que ficaram indecisos na hora, e os que ainda estão
    undecided: Decimal
    undecided_now: Decimal
    # Confiança do grupo no partido eliminado (de 0 a 1), que decide quantos indecisos a declaração leva
    trust: Decimal
    # Quantos eleitores do grupo (em cada 100) mudariam do indeciso para o finalista apoiado se o partido declarasse hoje
    would_follow: Decimal


class TransferDTO(BaseDTO):
    """Para onde foram os votos de um partido eliminado, grupo a grupo e no eleitorado todo."""

    party_id: int
    groups: list[TransferGroupDTO]
    # Em cada 100 eleitores do país: os que votaram nele, os que foram a cada finalista e os que ficaram indecisos
    voted: Decimal
    sent: list[PollEntryDTO]
    undecided: Decimal
    # A declaração de apoio dele, quando houve; `declared` distingue neutralidade de silêncio
    declared: bool
    endorsed_party_id: int | None


class DeclarationDTO(BaseDTO):
    date: date
    party_id: int
    # Quem declarou; nulo no partido do computador
    nickname: str | None
    # Nulo é neutralidade
    endorsed_party_id: int | None


class RunoffContributionDTO(BaseDTO):
    date: date
    # Nulo no finalista do computador
    nickname: str | None
    party_id: int
    amount: Decimal


class RunoffRaceDTO(BaseDTO):
    """O 2º turno em andamento: pesquisa semanal, transferência dos eliminados e o que os partidos podem fazer."""

    finalists: list[int]
    # As pesquisas semanais publicadas, com a margem de cada grupo
    polls: list[PollDTO]
    next_poll: date | None
    transfers: list[TransferDTO]
    declarations: list[DeclarationDTO]
    contributions: list[RunoffContributionDTO]
    # O que o filiado de quem vê já contribuiu; nulo se ainda não contribuiu
    my_contribution: Decimal | None
    can_declare: bool
    can_contribute: bool
    can_add_promise: bool
    promise_limit: int


class RoundPartyDTO(BaseDTO):
    party_id: int
    abbr: str
    name: str
    color: str | None
    is_computer: bool
    candidate: PartyCandidateDTO | None
    vice: PartyCandidateDTO | None
    points: Decimal
    share: Decimal
    # As promessas que a chapa levou à urna
    promises: list[PromiseDTO]


class RoundDonationDTO(BaseDTO):
    party_id: int
    amount: Decimal


class RoundResultDTO(BaseDTO):
    date: date
    election_year: int
    round: int
    # A manchete e a linha de apoio que o jornal publicou sobre o turno
    headline: str | None
    dek: str | None
    parties: list[RoundPartyDTO]
    finalists: list[int]
    # Nulo quando o 1º turno não decidiu
    winner: int | None
    # No 2º turno: o voto de cada grupo entre os finalistas, exato, e quem não votou (em pontos do eleitorado)
    groups: list[GroupPollDTO]
    not_voted: Decimal
    # No 2º turno: os apoios que os partidos eliminados declararam entre os turnos
    declarations: list[DeclarationDTO]
    # O que se doou a cada finalista entre os turnos
    donations: list[RoundDonationDTO]


class DonationDTO(BaseDTO):
    date: date
    nickname: str
    party_id: int
    amount: Decimal


class TermDTO(BaseDTO):
    party_id: int | None
    president: PartyCandidateDTO | None
    vice: PartyCandidateDTO | None
    start: date
    consecutive: int
    # Assumiu depois de um impeachment: o vice ou, sem ele, o partido do computador
    succession: bool
    # As promessas da chapa, cobradas no fim do mandato
    promises: list[PromiseDTO]


class PlayerStandingDTO(BaseDTO):
    nickname: str
    color: str
    party_id: int | None
    total_networth: Decimal


class PartyStandingDTO(BaseDTO):
    """O partido de jogador com o capital político que ele acumulou na partida."""

    party_id: int
    abbr: str
    name: str
    color: str | None
    members: list[str]
    capital: PoliticalCapitalDTO


class ElectionDatesDTO(BaseDTO):
    campaign_start: date
    # Quem se filia depois deste dia é filiado, mas não concorre nesta eleição
    affiliation_deadline: date
    ticket_deadline: date
    first_round: date
    runoff: date
    donation_deadline: date
    inauguration: date


class GuidanceRuleDTO(BaseDTO):
    """A orientação padrão do partido para um valor: Sim ou Não nas medidas que mais puxam esse valor."""

    value: VoterValue
    yes: bool


class MyPartyDTO(BaseDTO):
    party_id: int
    is_founder: bool
    is_candidate: bool
    contribution: Decimal
    # A parte da contribuição que vai para a campanha do Congresso
    congress: Decimal
    # O caixa do partido, de onde saem as ações, e o fundo público que ele recebe no mês
    cash: Decimal
    fund: Decimal
    # A orientação padrão da bancada, um valor por vez; só o líder muda
    guidance: list[GuidanceRuleDTO]
    # As cadeiras do partido na casa de hoje; o partido fundado no mandato espera a eleição
    seats: int


class MyViceDTO(BaseDTO):
    """Uma chapa, de qualquer partido, em que quem vê foi indicado vice."""

    party_id: int
    phase: VicePhase


class ViceOptionDTO(BaseDTO):
    """Um jogador da sala que a fundadora pode convidar para vice."""

    nickname: str
    color: str
    # Sigla do partido dele; nula para quem não tem partido
    party_abbr: str | None
    # Por que não pode ser convidado ("já é vice do ABC"); nulo quando pode
    blocked: str | None


class FederationDTO(BaseDTO):
    """Uma federação de pé: dois partidos numa lista e numa chapa só, presos pelo mandato."""

    id: int
    name: str
    # Quem propôs e quem aceitou, nesta ordem
    parties: list[int]
    # O partido do candidato é o líder da chapa
    candidate_party_id: int
    candidate: str
    # O ano do 1º turno da eleição em que concorre junta
    election_year: int
    formed_on: date
    # Vale no Congresso de `in_force_from` a `ends_on`
    in_force_from: date
    ends_on: date
    # O partido que orienta a bancada pelas cadeiras de hoje; o outro segue
    orienting_party_id: int


class FederationProposalDTO(BaseDTO):
    """A proposta de federação aberta: vence em 7 dias, ou antes se o outro partido se federar."""

    id: int
    from_party_id: int
    to_party_id: int
    name: str
    candidate_party_id: int
    candidate: str
    election_year: int
    sent_on: date
    expires_on: date
    # Até quando a federação vale se for aceita
    ends_on: date
    # O partido que orienta a bancada: o de mais cadeiras, ou o proponente em empate
    orienting_party_id: int


class FederationOptionDTO(BaseDTO):
    """Um partido a quem o do fundador pode propor federação."""

    party_id: int
    # Por que não pode ("o NOV já tem federação"); nulo quando pode
    blocked: str | None
    # Sozinho, o partido ficaria abaixo da barreira da casa hoje
    below_barrier: bool


class FederationRejectionDTO(BaseDTO):
    """A rejeição de um grupo: a do proponente hoje, a do parceiro e a que o proponente sente federado."""

    group: VoterGroup
    own: Decimal
    partner: Decimal
    federated: Decimal


class FederationPreviewDTO(BaseDTO):
    """O que a federação muda para o partido do fundador, antes de enviar a proposta."""

    election_year: int
    # A fatia de cada um nos votos válidos da casa, sem federação, e a barreira (frações de 0 a 1)
    own_share: Decimal
    partner_share: Decimal
    barrier: Decimal
    orienting_party_id: int
    # Promessas do partido que não lidera: saem sem custo
    leaving_promises: int
    own_budget: Decimal
    partner_budget: Decimal
    in_force_from: date
    ends_on: date
    # O último dia para o outro partido responder
    answer_until: date
    rejection: list[FederationRejectionDTO]


class ElectionPanelDTO(BaseDTO):
    today: date
    phase: ElectionPhase
    election_year: int
    dates: ElectionDatesDTO
    groups: list[VoterGroupDTO]
    # Afinidade de partida de toda bandeira com todo grupo, antes do que cada bandeira soma
    affinity_base: Decimal
    # No perfil de 0 a 100: onde fica o valor que o partido não defende e onde fica a bandeira
    radar_neutral: Decimal
    radar_flag: Decimal
    # A pesquisa mostra a margem de erro; desligada, mostra o número exato
    poll_margin: bool
    parties: list[PartyDTO]
    # Indecisos na última pesquisa publicada
    undecided: Decimal
    polls: list[PollDTO]
    # Apoio e rejeição do partido de quem vê em cada grupo; vazio para quem não é filiado
    electorate: list[ElectorateRowDTO]
    # Entre os turnos: a disputa do 2º turno
    runoff_race: RunoffRaceDTO | None
    # Entre os turnos: os finalistas e as doações já feitas
    finalists: list[int]
    donations: list[DonationDTO]
    my_party: MyPartyDTO | None
    # Os convites de vice de quem vê, um por chapa e em qualquer partido
    my_vices: list[MyViceDTO]
    # Só para quem funda: os jogadores da sala e quem pode ser convidado
    vice_options: list[ViceOptionDTO]
    can_found_or_join: bool
    can_edit_ticket: bool
    can_donate: bool
    # O último turno apurado e o histórico de todas as eleições
    last_result: RoundResultDTO | None
    results: list[RoundResultDTO]
    term: TermDTO | None
    pending_term: TermDTO | None
    # O ranking de partidos decide a partida quando a vitória é política
    decides_match: bool
    player_standings: list[PlayerStandingDTO]
    party_standings: list[PartyStandingDTO]
    # Quantas vezes o fundo público dele cada partido do computador gasta
    computer_budget_factor: Decimal
    # As federações de pé (em vigor ou agendadas) e as propostas do partido de quem vê
    federations: list[FederationDTO]
    sent_proposal: FederationProposalDTO | None
    received_proposals: list[FederationProposalDTO]
    # Só para quem funda: com quem o partido pode se federar
    federation_options: list[FederationOptionDTO]
    can_federate: bool
    # O partido de quem vê saiu de uma federação e só volta depois da eleição seguinte
    federation_block: str | None


# Congresso


class BlocDTO(BaseDTO):
    """A bancada de um partido na casa."""

    key: int
    party_id: int | None
    abbr: str
    name: str
    color: str | None
    is_computer: bool
    # Em cada 100 votos válidos da eleição da casa
    votes: Decimal
    seats: int
    # Cadeiras por região; vazio na casa apurada no país inteiro
    region_seats: dict[Region, int]
    # Cadeiras por região; vazio na casa apurada no país inteiro
    region_seats: dict[Region, int]
    # Cadeiras na casa anterior; nulo na primeira casa eleita
    previous_seats: int | None
    # A bancada é do partido do presidente
    governing: bool
    # Votações em que a bancada já votou, e dessas em quantas por cento ela votou Sim e quantos deputados desobedeceram
    votes_cast: int
    yes_share: Decimal | None
    defection_share: Decimal | None
    # Quem vê é o líder desta bancada
    is_mine: bool
    # A federação cuja lista a bancada integra no Congresso de hoje, e o partido que a orienta
    federation_id: int | None
    orienting_party_id: int | None


class SlateDTO(BaseDTO):
    """A lista de uma federação na eleição da casa: o que os dois partidos somaram juntos."""

    keys: list[int]
    name: str
    # Em cada 100 votos válidos
    votes: Decimal
    seats: int


class HouseRegionDTO(BaseDTO):
    """Uma região e quantas cadeiras ela elege."""

    region: Region
    name: str
    seats: int


class HouseDTO(BaseDTO):
    # O dia da eleição e o da posse; nulos na casa inicial do computador
    elected: date | None
    takes_office: date | None
    seats: int
    majority: int
    impeachment_votes: int
    # Piso de votos válidos para ter cadeira, em fração
    barrier: Decimal
    blocs: list[BlocDTO]
    # Siglas que ficaram abaixo da barreira
    below: list[str]
    # O quociente da última cadeira dada e o da primeira que ficou de fora (D'Hondt), na
    # região `next_region`, em % dos votos válidos dela
    last_quotient: Decimal
    next_quotient: Decimal
    # A região em que a próxima cadeira está mais perto; nula na casa apurada no país inteiro
    next_region: Region | None
    # Vazia na casa apurada no país inteiro
    regions: list[HouseRegionDTO]
    # As listas das federações que disputaram a eleição desta casa
    slates: list[SlateDTO]
    # As federações cuja lista vale no Congresso de hoje
    federations: list[FederationDTO]


class BlocVoteDTO(BaseDTO):
    """Como a bancada vota numa medida ou num pedido de impeachment."""

    key: int
    abbr: str
    color: str | None
    seats: int
    # A orientação: Sim (verdadeiro) ou Não
    orientation: bool
    # O líder orientou, ou o partido dele é o que propôs; falso quando vale a orientação padrão
    guided: bool
    # Na fila: quantos deputados devem votar contra a orientação (o esperado, arredondado para cima); o sorteio pode dar mais ou menos
    expected_defectors: int
    # Votada: o Sim, o Não e quantos foram contra a orientação
    yes: int | None
    no: int | None
    defected: int | None
    # O grupo do eleitorado da bancada que mais queria o voto contrário e quanto ele pesa nos eleitores dela, de 0 a 1
    cause: VoterGroup | None
    cause_share: Decimal | None
    # A bancada tem acordo de apoio em vigor: orienta Sim pelo acordo
    by_deal: bool


class GuideScenarioDTO(BaseDTO):
    """O que muda no placar se o líder orientar a bancada dele assim."""

    orientation: bool
    # A faixa provável do Sim
    low: int
    high: int
    expected_defectors: int
    # A chance de a votação passar, de 0 a 1
    pass_chance: float
    cause: VoterGroup | None
    cause_share: Decimal | None


class GuideDTO(BaseDTO):
    """O que o líder vê para orientar a bancada dele numa votação."""

    bloc_key: int
    abbr: str
    seats: int
    # Até quando muda: o fim do dia da votação
    deadline: date
    # Na federação, a sigla do partido que orienta a bancada quando não é o do líder: ele só vê
    led_by: str | None
    # A orientação que vale sem ele, e o valor da medida que a decide
    default_orientation: bool
    pulled_value: VoterValue | None
    scenarios: list[GuideScenarioDTO]
    # Quanto orientar Sim move o perfil do partido dele; vazio no governo e nas medidas de gasto
    yes_moves: list[ValueMoveDTO]
    # A bancada dele tem acordo em vigor: orientar Não numa medida do governo rompe o acordo
    by_deal: bool


class OwnBlocDTO(BaseDTO):
    """A bancada do partido de quem vê numa medida da fila, e quem decide o voto dela."""

    bloc_key: int
    # Na federação, a sigla do partido que decide quando não é o de quem vê
    led_by: str | None
    # Quem lidera o partido que decide, e quem de fato orientou (nulo enquanto ninguém orientou)
    leader: str | None
    guided_by: str | None


class VoteDTO(BaseDTO):
    """O placar de uma votação: previsto em faixa na fila, exato depois de votada."""

    blocs: list[BlocVoteDTO]
    # Votos Sim para passar
    needed: int
    yes: int | None
    no: int | None
    defected: int | None
    # Na fila: a faixa provável, do Sim com os que devem desobedecer votando contra até o Sim sem nenhum
    low: int | None
    high: int | None
    # Na fila: a chance de a votação chegar aos votos necessários, de 0 a 1
    pass_chance: float | None
    # Presente quando quem vê é o líder de uma bancada e ainda dá tempo de orientar
    guide: GuideDTO | None
    # Na fila de medidas: presente quando o partido de quem vê tem cadeira
    own_bloc: OwnBlocDTO | None


class ImpeachmentRequestDTO(BaseDTO):
    opened: date
    vote_day: date
    president: str | None
    # A sigla do partido que pediu; nula quando o piso de aprovação abriu o pedido
    party: str | None
    vote: VoteDTO


class PastVoteDTO(BaseDTO):
    """Uma votação já feita pela casa, para o histórico."""

    day: date
    title: str
    approved: bool
    yes: int
    no: int
    defected: int
    is_impeachment: bool


class CongressDTO(BaseDTO):
    # A casa em exercício e, depois da eleição e antes da posse, a que vai assumir
    house: HouseDTO
    elected: HouseDTO | None
    impeachment_request: ImpeachmentRequestDTO | None
    history: list[PastVoteDTO]
    # Meses seguidos abaixo do piso e quantos faltam para abrir o pedido
    low_streak: int
    # Quem vê é o líder de um partido que pode pedir o impeachment hoje; se é líder e não
    # pode, `impeachment_block` diz por quê
    can_request_impeachment: bool
    impeachment_block: str | None


# Base no Congresso


class DealDTO(BaseDTO):
    """Um acordo de apoio por emenda, da proposta ao fim."""

    id: int
    bloc_key: int
    party_id: int | None
    abbr: str
    name: str
    color: str | None
    seats: int
    status: DealStatus
    # O líder do partido aliado, pelo apelido; nulo no partido do computador
    leader: str | None
    is_computer: bool
    centrao: bool
    # A emenda em fração do PIB por ano e em reais por mês
    ratio: Decimal
    monthly: Decimal
    # O endereço da emenda: o setor (e o segmento) cujas ações sobem enquanto o acordo vale;
    # na proposta ao partido do computador, o setor que ele escolheu
    sector: str | None
    segment: str | None
    # A alta cheia que a emenda dá às ações do setor endereçado, em fração (0.03 = 3%); com ou sem setor escolhido, é a que o preço dá
    sector_boost: Decimal
    # Quanto o apoio mensal do acordo custaria em verba de campanha, em reais por mês
    campaign_equivalent: Decimal
    # Proposta: o prazo da resposta do partido de jogador
    answer_by: date | None
    # Em vigor: o último dia do acordo e quantos dias faltam
    start: date | None
    end: date | None
    days_left: int | None
    # A cobrança aberta (governo fraco): o preço novo por mês, o último dia para responder e quantos dias faltam
    demand_monthly: Decimal | None
    demand_by: date | None
    demand_days_left: int | None
    # Medidas do governo votadas durante o acordo e quantas a bancada orientou Sim
    votes: int
    yes: int
    # As cadeiras da base depois da mudança: sem o acordo em vigor, ou com a proposta aceita
    base_after: int
    # Os grupos mais fortes do aliado (que recebem a emenda e, na quebra do governo, culpam o presidente) e os do governo (que, na saída do aliado, culpam o aliado)
    ally_groups: list[VoterGroup]
    government_groups: list[VoterGroup]
    # A pasta que vai junto do apoio; nula no acordo sem ministério e depois que o ministro sai
    ministry: Ministry | None


class BaseBlocDTO(BaseDTO):
    """Uma bancada no hemiciclo da base: a situação dela e o que impede propor."""

    key: int
    party_id: int | None
    abbr: str
    name: str
    color: str | None
    seats: int
    is_computer: bool
    centrao: bool
    # O partido de jogador tem líder; o apelido dele
    leader: str | None
    # O partido do presidente
    governing: bool
    # Tem acordo em vigor
    in_base: bool
    # Espera a resposta de uma proposta
    pending: bool
    # A emenda em fração do PIB por ano e em reais por mês, pelo preço de hoje
    ratio: Decimal
    monthly: Decimal
    # O setor para onde o partido do computador leva a emenda (nulo no partido de jogador, que
    # escolhe ao aceitar) e a alta cheia que o preço de hoje dá às ações dele, em fração
    sector: str | None
    sector_boost: Decimal
    # Por que não dá para propor agora e, quando é espera, o dia em que abre
    blocker: str | None
    retry_from: date | None
    # O dia da última recusa; nulo sem recusa
    declined_on: date | None


class BaseVoteDTO(BaseDTO):
    """A última votação de medida do governo e quantos deputados da base votaram contra a orientação."""

    day: date
    defected: int


class AmendmentSummaryDTO(BaseDTO):
    """O que os acordos em vigor pagam: em fração do PIB por ano e em reais por mês."""

    ratio: Decimal
    monthly: Decimal


class MinistryDTO(BaseDTO):
    """Uma pasta e quem a comanda."""

    ministry: Ministry
    # O ministro, pelo apelido, o partido dele e o acordo que leva a pasta; nulos com a pasta
    # nas mãos do presidente
    minister: str | None
    abbr: str | None
    color: str | None
    deal_id: int | None
    # Por que a pasta não entra numa proposta hoje; nulo quando entra
    blocker: str | None


class CongressBaseDTO(BaseDTO):
    """A base do governo no Congresso: o partido do presidente mais os aliados pagos com emenda."""

    # O partido do presidente; nulo sem governo
    governing_abbr: str | None
    governing_seats: int
    seats: int
    majority: int
    # Os votos Sim que tiram o presidente
    impeachment_votes: int
    # O presidente, pelo apelido
    president: str | None
    # Quem vê é o presidente
    is_president: bool
    # Quem vê é o líder de um partido aliado, e o acordo dele
    my_deal: DealDTO | None
    # A proposta que espera a resposta de quem vê
    my_proposal: DealDTO | None
    deals: list[DealDTO]
    blocs: list[BaseBlocDTO]
    ministries: list[MinistryDTO]
    # A fração dos pontos do mês que cada ministério leva do partido do presidente, e
    # quantos pontos são com a aprovação de hoje
    ministry_share: Decimal
    ministry_points: Decimal
    amendments: AmendmentSummaryDTO
    last_vote: BaseVoteDTO | None
    # Sem permissão de propor para ninguém: o motivo (impeachment em votação)
    blocker: str | None
    # As propostas ao partido de jogador contam 15 dias, e o do computador responde no pregão seguinte
    answer_days: int


class DealPreviewDTO(BaseDTO):
    """O que a proposta faz antes de enviar: o preço, a base, a dívida e a chance de aceitar."""

    bloc_key: int
    abbr: str
    name: str
    color: str | None
    seats: int
    leader: str | None
    is_computer: bool
    centrao: bool
    ratio: Decimal
    monthly: Decimal
    # O setor que o partido do computador escolheu (nulo no partido de jogador) e a alta cheia
    # que o preço dá às ações do setor endereçado, em fração
    sector: str | None
    sector_boost: Decimal
    # Quanto o apoio mensal do acordo custaria em verba de campanha, em reais por mês
    campaign_equivalent: Decimal
    start: date
    end: date
    base_before: int
    base_after: int
    # A dívida em fração do PIB no fim do mandato, sem e com o acordo, e o dia da conta
    debt_before: Decimal | None
    debt_after: Decimal | None
    debt_end: date | None
    # Os grupos do aliado: ganham apoio a ele com a emenda e, se o governo romper, somam rejeição ao partido do presidente
    ally_groups: list[VoterGroup]
    # O partido do computador deve aceitar; nulo no partido de jogador
    likely: bool | None
    shared_flags: int | None
    blocker: str | None


# Governo


class MeasureDTO(BaseDTO):
    id: int
    kind: MeasureKind
    title: str
    sector: str | None
    segment: str | None
    # Obra com endereço: a fatia da carteira do presidente no setor (0 a 1) quando ele propôs
    stake: Decimal | None
    value: Decimal | None
    proposer: str
    proposed: date
    status: MeasureStatus
    # Na fila: o dia do próximo voto. Decidida: o dia em que foi votada
    vote_date: date | None
    # Na fila: o placar previsto e a orientação de cada bancada. Decidida: o placar da votação
    vote: VoteDTO | None
    # Aprovada: o dia em que passa a valer
    effective: date | None
    # Aprovada: dias de espera já cumpridos e os que faltam
    waiting_days: int | None
    days_left: int | None
    # Pontos no alvo da aprovação geral quando a medida vale cheia
    impact: int
    # Quanto a medida muda o resultado do governo (receita menos gasto), em fração do PIB por ano
    budget_effect: Decimal
    # O mesmo em reais por ano, pelo PIB do último fechamento
    budget_amount: Decimal
    # Pontos de IPCA que a medida soma no pico, em 12 meses; negativo é corte. Zero nos impostos
    inflation_effect: Decimal
    # A medida cumpre uma promessa da chapa que governa
    fulfills_promise: bool
    can_withdraw: bool
    can_repropose: bool


class ApprovalFactorDTO(BaseDTO):
    kind: ApprovalFactorKind
    # Pontos que o fator soma ao alvo do grupo (ou o ponto neutro, no BASE)
    points: Decimal
    description: str
    measure_id: int | None


class ApprovalPointDTO(BaseDTO):
    date: date
    value: int


class GroupApprovalDTO(BaseDTO):
    """A satisfação de um grupo com o governo, o alvo dela e o que a puxa."""

    group: VoterGroup
    # Fatia do grupo no eleitorado
    weight: Decimal
    readings: list[GroupReading]
    satisfaction: int
    # Onde a satisfação para se nada mudar
    target: int
    verdict: GroupVerdict
    # A satisfação no fechamento anterior, para a seta
    previous: int | None
    history: list[ApprovalPointDTO]
    factors: list[ApprovalFactorDTO]


class UpcomingEffectDTO(BaseDTO):
    """Medida aprovada que ainda não vale e vai pesar no alvo dos grupos quando valer."""

    measure_id: int
    description: str
    effective: date
    impact: int


class ClosingDTO(BaseDTO):
    """O que o último fechamento fez com o apoio e a rejeição do partido do presidente."""

    month: date
    party_abbr: str
    approved: list[VoterGroup]
    reproved: list[VoterGroup]
    neutral: list[VoterGroup]


class ApprovalDTO(BaseDTO):
    # A aprovação geral: a média das satisfações pesada pelo tamanho dos grupos
    value: int
    # Aprovação do fechamento anterior, para a seta
    previous: int | None
    # Alvo da aprovação geral
    target: int
    # Do dia da posse ao último fechamento
    history: list[ApprovalPointDTO]
    groups: list[GroupApprovalDTO]
    upcoming: list[UpcomingEffectDTO]
    # Quando a satisfação anda um terço até o alvo
    closes_on: date
    # Satisfação abaixo da qual o grupo reprova o mês e acima da qual aprova
    reproves_below: int
    approves_above: int
    floor: int
    # O piso vale para o governo em curso: o do computador fica até o fim do mandato sem ele
    floor_applies: bool
    # Fechamentos seguidos abaixo do piso e quantos levam ao impeachment
    low_streak: int
    impeachment_months: int
    # O piso não conta até o fim da carência
    grace_until: date
    in_grace: bool
    # Só para os filiados do partido do presidente
    closing: ClosingDTO | None


class ApprovalSummaryDTO(BaseDTO):
    """A aprovação geral sem os grupos: o que o selo do topo mostra e desenha."""

    value: int
    # Aprovação do fechamento anterior, para a seta
    previous: int | None
    floor: int
    # Do dia da posse ao último fechamento
    history: list[ApprovalPointDTO]


class TaxRowDTO(BaseDTO):
    kind: MeasureKind
    # O valor em vigor hoje: alíquota, teto em reais ou, na renda fixa, a alíquota mínima
    value: Decimal
    # Na renda fixa, a alíquota do prazo mais curto
    top_value: Decimal | None
    # O mesmo valor e o mesmo topo na política padrão, a de antes da expansão
    default_value: Decimal
    default_top_value: Decimal | None
    # O que o imposto arrecada e quanto isso difere da política padrão, em fração do PIB por ano; nulos no teto da isenção, que não é um imposto com receita própria
    revenue: Decimal | None
    difference: Decimal | None
    # A medida da fila ou esperando a vigência que muda esta linha
    pending: MeasureDTO | None
    # A chapa que governa prometeu mexer nesta linha, e o valor que ela prometeu
    promised: bool
    promised_target: Decimal | None
    # O menor e o maior valor que a medida da linha aceita, em fração; o maior é nulo no teto da isenção, que não tem limite
    floor: Decimal
    limit: Decimal | None


class SpendingRowDTO(BaseDTO):
    """Uma medida de gasto no cartão Gasto público: o valor em vigor, o que pesa e o que soma à inflação."""

    kind: MeasureKind
    # O valor em vigor: fração do PIB por ano (auxílio, obras) ou ganho real ao ano (reajustes)
    value: Decimal
    # O programa em vigor, com o nome que o presidente deu; nulo sem programa nomeado
    name: str | None
    # O dia em que esse valor passou a valer; nulo no valor de largada
    since: date | None
    # Quanto a medida pesa no gasto do país, em fração do PIB por ano e em reais por ano
    cost: Decimal
    cost_amount: Decimal
    # O quanto o valor anda por passo de referência (também o máximo de uma medida), o piso e o teto
    step: Decimal
    floor: Decimal
    limit: Decimal
    # Pontos de IPCA que a última mudança soma hoje, a fase dela e o desenho mês a mês
    inflation: Decimal
    phase: EffectPhase | None
    curve: list[Decimal]
    elapsed_months: int | None
    # A medida da fila ou esperando a vigência que muda esta linha
    pending: MeasureDTO | None
    # A chapa que governa prometeu mexer nesta medida, e o valor que ela prometeu
    promised: bool
    promised_target: Decimal | None


class SpendingCardDTO(BaseDTO):
    rows: list[SpendingRowDTO]
    # O resto do gasto, que as medidas não mexem, o gasto total e quanto ele passa do de largada
    rest: Decimal
    total: Decimal
    total_difference: Decimal
    # Pontos de IPCA que todas as medidas somam hoje
    inflation: Decimal


class SectorMeasureDTO(BaseDTO):
    measure: MeasureDTO
    assets: int


class FrozenSliceDTO(BaseDTO):
    label: str
    tickers: list[str]
    # Fatia do patrimônio, de 0 a 1
    share: Decimal


class InterestDTO(BaseDTO):
    """Um setor em que o presidente tem carteira e que tem medida na fila ou esperando a vigência."""

    sector: str
    share: Decimal
    measure_id: int
    vote_date: date | None
    effective: date | None


class FrozenPortfolioDTO(BaseDTO):
    nickname: str
    total_networth: Decimal
    frozen_until: date
    slices: list[FrozenSliceDTO]
    interests: list[InterestDTO]


class PresidencyDTO(BaseDTO):
    """O que o cargo paga ao presidente: o salário mensal e o legado que a aprovação acumula no mandato."""

    # O salário líquido de hoje, em reais: o múltiplo do salário da partida
    monthly_salary: Decimal
    salary_multiple: Decimal
    # O legado do mandato em salários e em reais pelo salário de hoje
    legacy_salaries: Decimal
    legacy_amount: Decimal
    # Aprovação a partir da qual o mês soma ao legado, e os salários por ponto acima dela
    legacy_floor: int
    legacy_per_point: Decimal
    # O que o último fechamento somou, em salários; 0 antes do primeiro
    last_month_salaries: Decimal


class SegmentOptionDTO(BaseDTO):
    name: str
    assets: int
    # A alíquota de IR das vendas com lucro dele hoje: a geral, a da regra do setor ou 0 se isento
    rate: Decimal


class SectorOptionDTO(BaseDTO):
    name: str
    assets: int
    # A alíquota de IR das vendas com lucro do setor inteiro hoje, como em `SegmentOptionDTO.rate`
    rate: Decimal
    tickers: list[str]
    segments: list[SegmentOptionDTO]


class ImpeachmentHeirDTO(BaseDTO):
    """O partido do computador que assume sem vice."""

    abbr: str
    color: str | None
    candidate: PartyCandidateDTO
    # As cadeiras dele na casa do dia da queda
    seats: int


class ImpeachmentDTO(BaseDTO):
    # O fim do mandato que o sucessor completa e o 1º turno seguinte
    term_end: date
    next_election: date
    date: date
    # A manchete e a linha de apoio que o jornal publicou sobre a queda
    headline: str | None
    dek: str | None
    president: PartyCandidateDTO | None
    # A sigla do partido do presidente que caiu
    party_abbr: str | None
    # O vice que assumiu; nulo sem vice
    successor: PartyCandidateDTO | None
    # Nulo com vice ou no governo neutro
    heir: ImpeachmentHeirDTO | None
    # A regra que o abriu: fechamentos seguidos abaixo do piso de aprovação
    months: int
    floor: int
    # O placar da votação que derrubou o presidente e os votos Sim que ela pedia
    yes: int
    no: int
    votes_needed: int


class MonetaryDTO(BaseDTO):
    """A SELIC nas mãos do governo: a taxa de hoje, a próxima reunião do Copom e a credibilidade."""

    # As reuniões já são do governo; antes da posse do primeiro presidente jogador a SELIC
    # segue o Banco Central autônomo
    by_government: bool
    # Taxas anuais em fração (0.1075): a SELIC em vigor, o IPCA em 12 meses e a diferença
    selic: Decimal
    ipca: Decimal
    real_rate: Decimal
    # A SELIC que o mercado espera para a próxima reunião (o Focus): a bolsa já a tem no
    # preço e reage só ao que a decisão tiver de diferente
    focus: Decimal
    # O juro real que nem acelera nem freia a economia
    neutral_real_rate: Decimal
    target: Decimal
    tolerance: Decimal
    next_meeting: date
    # O quanto a SELIC anda na próxima reunião para cada lado, e o passo; a janela também
    # alcança a SELIC da história de hoje
    cap: Decimal
    history_selic: Decimal
    step: Decimal
    # O menor valor da SELIC hoje: 0, ou -0,005 com o IPCA de 12 meses negativo
    floor: Decimal
    # A SELIC que o presidente marcou para a próxima reunião
    plan: Decimal | None
    # De 0 a 100, e o prêmio de risco que a dívida paga a mais pelo que se perdeu
    credibility: float
    credibility_premium: Decimal


class MinisterDTO(BaseDTO):
    """O ministro e a carteira dele, pública enquanto está no cargo."""

    ministry: Ministry
    nickname: str
    total_networth: Decimal
    slices: list[FrozenSliceDTO]


class GovernmentPanelDTO(BaseDTO):
    today: date
    term: TermDTO | None
    # O governo do computador vale até a primeira posse
    computer_until_inauguration: bool
    is_president: bool
    # Fim do mandato: a carteira do presidente congelada vai até aqui
    term_end: date | None
    # As medidas que quem vê propõe hoje: o ministro, as da pasta dele; o presidente, as que
    # não têm ministro
    proposable: list[MeasureKind]
    # A pasta de quem vê; nula sem ministério
    my_ministry: Ministry | None
    ministers: list[MinisterDTO]
    next_election: date
    # A posse da próxima eleição: 1º de janeiro do ano seguinte ao 1º turno
    next_inauguration: date
    congress: CongressDTO
    approval: ApprovalDTO | None
    taxes: list[TaxRowDTO]
    spending: SpendingCardDTO
    sector_measures: list[SectorMeasureDTO]
    queue: list[MeasureDTO]
    # A fila inteira do Congresso, se passar
    queue_budget: QueueBudgetDTO
    next_vote: date
    portfolio: FrozenPortfolioDTO | None
    # Nulo sem presidente jogador
    presidency: PresidencyDTO | None
    sectors: list[SectorOptionDTO]
    # O máximo de pontos que a alíquota de um setor fica acima da geral, em fração
    sector_extra_limit: Decimal
    last_impeachment: ImpeachmentDTO | None
    # Quantos dias a medida aprovada espera para valer
    vigence_days: int
    # As promessas da chapa que governa; nulo no governo do computador e sem promessas
    promises: TermPromisesDTO | None
    # Nulo quando a SELIC é do Banco Central autônomo
    monetary: MonetaryDTO | None


class GovernmentStatusDTO(BaseDTO):
    """O resumo do governo para quem vê: o selo do topo e o congelamento do presidente, presentes em toda página."""

    # O governo do computador vale até a primeira posse
    computer_until_inauguration: bool
    is_president: bool
    # Quem governa; nulo até a primeira posse
    president: PartyCandidateDTO | None
    # Nulo sem governo em curso ou sem presidente
    approval: ApprovalSummaryDTO | None
    # As medidas que esperam o próximo voto do Congresso
    queued_measures: int
    next_vote: date
    # Até quando a carteira do presidente fica congelada; nulo sem presidente
    frozen_until: date | None
    # O salário líquido de hoje do cargo, em reais; nulo sem presidente
    monthly_salary: Decimal | None


class PromisesPanelDTO(BaseDTO):
    """O diálogo das promessas da chapa: o que a fundadora pode prometer e até quando."""

    party_id: int
    party_abbr: str
    is_founder: bool
    # Se a lista aceita mudança hoje; fechada, `closed_reason` explica
    open: bool
    closed_reason: str | None
    # A lista trava quando as chapas fecham
    ticket_deadline: date
    max_promises: int
    # Entre os turnos as promessas só se acrescentam: nenhuma sai nem muda
    add_only: bool
    promises: list[PromiseDTO]
    options: list[PromiseOptionDTO]
    sectors: list[SectorOptionDTO]


# Requisições do governo


class SelicRequest(BaseDTO):
    # A SELIC anual da próxima reunião (0.1075); nula desmarca. O limite do DTO é o piso
    # mais baixo possível (-0,5%); o piso do dia, 0% ou -0,5%, é regra do livro
    selic: (
        Annotated[Decimal, Field(ge=-0.005, le=1, max_digits=6, decimal_places=4)]
        | None
    )


class ProposeMeasureRequest(BaseDTO):
    kind: MeasureKind
    # Alíquota (0.20), teto em reais ou pontos somados, conforme o tipo; o reajuste real
    # pode ser negativo (o piso de cada tipo é validado pelo governo). Os 16 dígitos
    # comportam o maior aporte no Fundo Soberano, R$ 500 bi, com 4 casas decimais
    value: Annotated[Decimal, Field(ge=-1, max_digits=16, decimal_places=4)] | None = (
        None
    )
    sector: str | None = None
    segment: str | None = None
    # Só o auxílio, as obras e a estatal fundada têm nome; o nome em branco vale como sem nome
    name: (
        Annotated[
            str,
            StringConstraints(
                strip_whitespace=True, max_length=PROGRAM_NAME_MAX_LENGTH
            ),
        ]
        | None
    ) = None
    # Só a medida de estatal leva o código da ação (PNOV3), o porte e a alavanca de preço;
    # fundar usa o `name` como o nome da empresa
    ticker: str | None = None
    size: StateCompanySize | None = None
    lever: StateLever | None = None


class InflationCurvePointDTO(BaseDTO):
    month: int
    points: Decimal


class InflationEffectDTO(BaseDTO):
    """O que uma medida de gasto faz com a inflação, a SELIC e a bolsa, estimado."""

    # Pontos de IPCA em 12 meses no pico (negativo é corte) e o mês em que o efeito vale cheio
    peak: Decimal
    peak_month: int
    curve: list[InflationCurvePointDTO]
    # IPCA em 12 meses e SELIC de hoje e no pico, em fração ao ano, se nada mais mudar
    ipca_before: Decimal
    ipca_after: Decimal
    selic_before: Decimal
    selic_after: Decimal
    # O Banco Central autônomo reage à inflação da medida; com a SELIC do governo, a SELIC
    # e a bolsa ficam paradas até o presidente decidir no Copom
    central_bank_reacts: bool
    # Variação da bolsa (fração) no trimestre da alta da SELIC; mais nas ações de beta alto
    stocks: Decimal
    # Pontos de crescimento do PIB que a medida soma no pico (as obras)
    growth: Decimal


class GroupReactionDTO(BaseDTO):
    group: VoterGroup
    # Pontos no alvo de apoio do grupo quando a medida vale cheia
    points: Decimal


class MeasurePreviewDTO(BaseDTO):
    title: str
    # Quanto a medida, aprovada, move o perfil do partido do presidente
    profile_moves: list[ValueMoveDTO]
    # Pontos no alvo da aprovação geral quando a medida vale cheia, pesados pelo tamanho dos grupos
    impact: int
    vote_date: date
    effective: date
    assets: int | None
    # Obra com endereço: a alta cheia das ações do setor, em fração (0.0175 = 1,75%), e os
    # pontos de aprovação que o favorecimento tira de todos os grupos; nulos sem endereço
    sector_boost: Decimal | None
    favoritism: Decimal | None
    # O que a medida faz com a conta do governo, estimado
    budget: BudgetEffectDTO
    # A inflação, a SELIC e a bolsa esperadas; só nas medidas de gasto
    inflation: InflationEffectDTO | None
    # Como cada grupo de eleitores reage
    reactions: list[GroupReactionDTO]


# Requisições


class FoundPartyRequest(BaseDTO):
    name: PartyName
    abbr: PartyAbbr
    color: Annotated[str, StringConstraints(pattern=PARTY_COLOR_PATTERN)]
    flags: list[VoterValue]
    contribution: Contribution = Decimal(0)
    congress: Contribution = Decimal(0)


class JoinPartyRequest(BaseDTO):
    contribution: Contribution = Decimal(0)
    congress: Contribution = Decimal(0)


class ContributionRequest(BaseDTO):
    contribution: Contribution
    # A parte que vai para o Congresso; o resto vai para a presidência
    congress: Contribution = Decimal(0)


class GuidanceRequest(BaseDTO):
    """A orientação do líder numa votação: a medida, ou o pedido de impeachment quando `measure_id` é nulo."""

    measure_id: int | None = None
    yes: bool
    # Orientar Não numa medida com acordo em vigor rompe o acordo: o líder confirma
    break_deal: bool = False


class ProposeDealRequest(BaseDTO):
    bloc_key: int
    # A pasta oferecida junto do apoio, só a partido de jogador
    ministry: Ministry | None = None


class AnswerDealRequest(BaseDTO):
    accept: bool
    # O endereço da emenda, só ao aceitar: o setor (e o segmento) cujas ações sobem
    sector: str | None = None
    segment: str | None = None


class GuidanceRuleRequest(BaseDTO):
    value: VoterValue
    yes: bool


class ExpelRequest(BaseDTO):
    nickname: str


class TicketRequest(BaseDTO):
    candidate: str


class ViceInviteRequest(BaseDTO):
    vice: str


class ViceAnswerRequest(BaseDTO):
    # A chapa de quem convidou
    party_id: int
    accept: bool


class ProposeFederationRequest(BaseDTO):
    partner_id: int
    name: PartyName
    # O partido do candidato da chapa: o próprio ou o do parceiro
    candidate_party_id: int
    # Apelido de um filiado do partido do candidato; nulo quando o líder é o partido do computador
    candidate: str | None = None


class AnswerFederationRequest(BaseDTO):
    proposal_id: int
    accept: bool


class PreviewFederationRequest(BaseDTO):
    partner_id: int
    candidate_party_id: int


class DonationRequest(BaseDTO):
    party_id: int
    amount: Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)]


class RunoffContributionRequest(BaseDTO):
    amount: Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)]


class EndorsementRequest(BaseDTO):
    # Nulo é neutralidade
    party_id: int | None = None


# O mapa do Brasil


class MapSeatsDTO(BaseDTO):
    """As cadeiras de um partido numa região."""

    abbr: str
    color: str | None
    seats: int


class MapPlaceDTO(BaseDTO):
    """Um estado ou uma região: o tamanho, a margem da pesquisa e a mistura de grupos de eleitores."""

    code: str
    name: str
    kind: PlaceKind
    # A região do estado; nula na própria região
    region: Region | None
    electorate: int
    # Fatia do eleitorado do país, de 0 a 1
    electorate_share: Decimal
    # Pontos para mais ou para menos da pesquisa no lugar; zero quando a sala desligou a margem
    margin: int
    # Fatia de cada grupo no eleitorado do lugar, de 0 a 1
    groups: list[GroupScoreDTO]
    # Cadeiras que a região elege na Câmara; nulo no estado
    seats: int | None
    # Quantas delas cada partido tem na última casa eleita; vazia no estado e na casa
    # apurada no país inteiro
    blocs: list[MapSeatsDTO]


class MapPartyDTO(BaseDTO):
    id: int
    abbr: str
    name: str
    color: str | None


class MapPollPlaceDTO(BaseDTO):
    code: str
    entries: list[PollEntryDTO]
    undecided: Decimal
    # A pesquisa anterior no mesmo lugar; vazia quando é a primeira
    previous_entries: list[PollEntryDTO]


class MapPollDTO(BaseDTO):
    """A pesquisa atual em cada lugar, publicada com o erro de cada lugar; entre os turnos, só os finalistas."""

    previous_date: date | None
    next_date: date | None
    date: date
    runoff: bool
    places: list[MapPollPlaceDTO]


class MapResultEntryDTO(BaseDTO):
    party_id: int
    # Fatia nos votos válidos, de 0 a 100
    share: Decimal
    # Pontos em cada 100 eleitores
    points: Decimal


class MapResultPlaceDTO(BaseDTO):
    code: str
    entries: list[MapResultEntryDTO]
    # A última pesquisa antes do turno no mesmo lugar; vazia quando não houve
    previous_entries: list[PollEntryDTO]


class MapResultDTO(BaseDTO):
    """A apuração do último turno em cada lugar, sem margem."""

    round: int
    # O dia da última pesquisa antes do turno
    previous_date: date | None
    date: date
    national: list[MapResultEntryDTO]
    places: list[MapResultPlaceDTO]


class MapValueDTO(BaseDTO):
    code: str
    value: Decimal


class MapRejectionDTO(BaseDTO):
    """Em cada 100 eleitores do lugar, quantos não votam no partido de jeito nenhum."""

    party_id: int
    national: Decimal
    places: list[MapValueDTO]


class MapApprovalDTO(BaseDTO):
    """A aprovação do governo em cada lugar, de 0 a 100."""

    national: Decimal
    places: list[MapValueDTO]


class MapPanelDTO(BaseDTO):
    places: list[MapPlaceDTO]
    national_groups: list[GroupScoreDTO]
    parties: list[MapPartyDTO]
    viewer_party_id: int | None
    # Nulo antes da primeira pesquisa da campanha
    poll: MapPollDTO | None
    # Nulo sem turno apurado ou sem o voto por grupo
    result: MapResultDTO | None
    rejection: list[MapRejectionDTO]
    # Nulo quando o governo é o neutro do computador
    approval: MapApprovalDTO | None
    # O dia da eleição que formou as cadeiras das regiões; nulo na casa inicial do computador
    house_elected: date | None
    # O dia em que sai a primeira pesquisa da campanha
    opens_on: date
    first_round: date
    # O dia do 2º turno do ciclo, que só acontece se o 1º não decidir
    runoff: date
    phase: ElectionPhase


# A linha do tempo do mapa


class MapTimelineYearDTO(BaseDTO):
    """Um ano de eleição no seletor da linha do tempo."""

    year: int
    cycle: int
    status: TimelineYearStatus
    # O dia em que a campanha do ano abre
    opens_on: date
    # Quem venceu, com o nome e a cor da época; nulo no ano que não acabou
    winner: MapPartyDTO | None


class MapTimelinePointDTO(BaseDTO):
    """Um ponto da régua: o mapa daquele dia, como o painel do mapa o mostra."""

    date: date
    kind: TimelinePointKind
    # Já aconteceu; o ponto futuro não traz pesquisa nem resultado
    happened: bool
    # A cor do ponto: o líder nacional, os dois do empate técnico, os finalistas ou o vencedor
    leaders: list[int]
    # A pesquisa mensal só traz `poll`, o 1º turno e o 2º só `result`, e a pesquisa semanal os dois
    poll: MapPollDTO | None
    result: MapResultDTO | None


class MapMilestoneItemDTO(BaseDTO):
    day: date
    # Na ação de campanha, qual foi, o grupo mirado e o rival atacado
    action: CampaignActionKind | None
    group: VoterGroup | None
    rival_id: int | None
    # Na aliança, o parceiro da federação ou o apoiado no 2º turno
    partner_id: int | None
    # O nome da promessa ou da federação
    title: str | None


class MapMilestoneDTO(BaseDTO):
    """O que um partido fez entre duas pesquisas: promessas, ações de campanha ou alianças."""

    # Os dois pontos que cercam o marco
    after: date
    before: date
    party_id: int
    kind: MilestoneKind
    items: list[MapMilestoneItemDTO]
    # Só nas ações: a região onde o grupo mais mirado tem mais peso
    region: Region | None


class MapTimelineDTO(BaseDTO):
    years: list[MapTimelineYearDTO]
    # O ano mostrado
    year: int
    # Quem concorreu no ano
    parties: list[MapPartyDTO]
    points: list[MapTimelinePointDTO]
    milestones: list[MapMilestoneDTO]
