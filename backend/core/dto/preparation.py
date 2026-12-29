"""A preparação de cada jogador no lobby, o Meu partido e os Meus negócios salvos no perfil."""

from decimal import Decimal
from typing import Annotated

from pydantic import Field, StringConstraints, field_validator

from backend.core.dto.bank import BankName, BankTicker
from backend.core.dto.base import BaseDTO
from backend.core.dto.company import CompanyName, CompanyTicker
from backend.core.dto.fund import (
    DEFAULT_MAX_MANAGEMENT_FEE,
    DEFAULT_MAX_PERFORMANCE_FEE,
    ComanagerShare,
    FeeRate,
    FundName,
    FundTicker,
)
from backend.core.dto.government import (
    PARTY_COLOR_PATTERN,
    Contribution,
    PartyAbbr,
    PartyName,
)
from backend.core.enum import (
    CompanySector,
    FundPreparationComanagerStatus,
    FundPreparationKind,
    FundRiskType,
    PreparationKind,
    VentureKind,
    VoterValue,
)

# As taxas de quem ainda não escolheu as suas: metade dos tetos padrão, como o formulário de fundar abre
DEFAULT_MANAGEMENT_FEE = DEFAULT_MAX_MANAGEMENT_FEE / 2
DEFAULT_PERFORMANCE_FEE = DEFAULT_MAX_PERFORMANCE_FEE / 2
# O capital do banco ou da empresa como parte do caixa inicial da sala: 0,5 é a metade, o mínimo
CapitalShare = Annotated[
    Decimal, Field(ge=Decimal("0.5"), le=Decimal(1), decimal_places=4)
]
# O da gestora pode ser zero: ela nasce vazia e recebe dinheiro depois
FundCapitalShare = Annotated[
    Decimal, Field(ge=Decimal(0), le=Decimal(1), decimal_places=4)
]


class PartyIdentityDTO(BaseDTO):
    """A identidade do partido que o jogador funda, guardada no perfil; o histórico recomeça a cada partida."""

    name: PartyName
    abbr: PartyAbbr
    color: Annotated[str, StringConstraints(pattern=PARTY_COLOR_PATTERN)]
    flags: list[VoterValue]


class FundIdentityDTO(BaseDTO):
    """A gestora que o jogador funda, guardada no perfil: nome e sigla ficam fixos na partida."""

    name: FundName
    ticker: FundTicker
    # O tipo com que a gestora nasce; a partida ainda deixa trocar
    risk_type: FundRiskType = FundRiskType.CONSERVATIVE
    # Valem desde o 1º dia; acima do teto da sala, entram no teto
    management_fee: FeeRate = DEFAULT_MANAGEMENT_FEE
    performance_fee: FeeRate = DEFAULT_PERFORMANCE_FEE
    # O caixa que vira cotas do jogador no 1º dia, como parte do caixa inicial da sala
    capital_share: FundCapitalShare = Decimal(0)


class BankIdentityDTO(BaseDTO):
    """O banco que o jogador funda, guardado no perfil."""

    name: BankName
    ticker: BankTicker
    capital_share: CapitalShare


class CompanyIdentityDTO(BaseDTO):
    """A empresa que o jogador funda, guardada no perfil."""

    name: CompanyName
    ticker: CompanyTicker
    sector: CompanySector
    capital_share: CapitalShare


class FundPreparationRequest(BaseDTO):
    kind: FundPreparationKind


class VenturePreparationRequest(BaseDTO):
    """Liga ou desliga o "Fundar no 1º dia" do banco ou da empresa; a gestora tem a escolha própria."""

    venture: VentureKind
    found: bool

    @field_validator("venture")
    @classmethod
    def _bank_or_company(cls, venture: VentureKind) -> VentureKind:
        if venture is VentureKind.FUND:
            raise ValueError("A gestora se prepara pela rota dela.")
        return venture


class FundComanagerPreparationRequest(BaseDTO):
    """O convite de co-gestão que o fundador da gestora faz no lobby; sem `share`, retira o convite, o co-gestor ou a marca de recusa."""

    # O apelido do jogador convidado
    nickname: str
    share: ComanagerShare | None = None


class FundComanagerAnswerRequest(BaseDTO):
    # O fundador da gestora que convidou
    owner: str
    accept: bool


class PartyContributionDTO(BaseDTO):
    """A contribuição mensal que o jogador leva a cada partido em que funda ou entra."""

    amount: Contribution


class PreparationRequest(BaseDTO):
    kind: PreparationKind
    # Quem fundou o partido em que entra; só para JOIN
    founder: str | None = None
    # Quem encabeça a chapa (o próprio fundador ou um filiado); só para FOUND
    candidate: str | None = None
    # O jogador convidado para vice; só para INVITE_VICE
    vice: str | None = None


class PreparationViceAnswerRequest(BaseDTO):
    # O fundador que convidou
    owner: str
    accept: bool


class FederationOfferRequest(BaseDTO):
    """A federação que o fundador propõe a outro fundador da sala; sem `partner`, retira a proposta."""

    partner: str | None = None
    name: PartyName | None = None
    # Quem encabeça a chapa dos dois: o próprio fundador, o do parceiro ou um filiado de qualquer um dos dois; vazio é o próprio fundador
    candidate: str | None = None


class FederationAnswerRequest(BaseDTO):
    # O fundador que propôs
    owner: str
    accept: bool


class PreparationFederationDTO(BaseDTO):
    """A federação combinada no lobby, vista pelos dois fundadores e pela sala."""

    # O fundador do outro partido
    partner: str
    name: str
    candidate: str


class PlayerPreparationDTO(BaseDTO):
    nickname: str
    kind: PreparationKind
    # A identidade do partido, quando o jogador funda
    party: PartyIdentityDTO | None = None
    # O fundador do partido em que o jogador entra
    founder: str | None = None
    candidate: str | None = None
    # O vice que aceitou o convite; o convite sem resposta só os dois enxergam
    vice: str | None = None
    vice_accepted: bool = False
    # A federação que o partido combinou; a proposta sem resposta só os dois enxergam
    federation: PreparationFederationDTO | None = None


class PreparedVentureDTO(BaseDTO):
    """Um negócio que um jogador da sala vai fundar no 1º dia da partida."""

    nickname: str
    name: str
    ticker: str


class ReservedPartyDTO(BaseDTO):
    """Um partido do computador, cujo nome e sigla ninguém repete, com as bandeiras fixas dele."""

    name: str
    abbr: str
    flags: list[VoterValue]


class PreparationsDTO(BaseDTO):
    """A preparação da sala: a de cada jogador, os avisos de conflito e se o painel está travado."""

    players: list[PlayerPreparationDTO]
    reserved: list[ReservedPartyDTO]
    # Sigla, nome ou cor repetidos entre os partidos preparados e com os do computador
    conflicts: list[str]
    # Quem funda gestora; vazio com a expansão Gestoras desligada
    funds: list[PreparedVentureDTO] = Field(default_factory=list)
    # Nome ou sigla de gestora repetidos entre os jogadores, ou sigla com as letras de um ativo; cada frase começa pelos apelidos envolvidos
    fund_conflicts: list[str] = Field(default_factory=list)
    # Quem funda banco e quem funda empresa; vazios com a expansão desligada e na aquisição hostil
    banks: list[PreparedVentureDTO] = Field(default_factory=list)
    companies: list[PreparedVentureDTO] = Field(default_factory=list)
    # Sigla de banco ou empresa com as letras de um ativo ou de outro negócio da sala; cada frase começa pelos apelidos envolvidos
    venture_conflicts: list[str] = Field(default_factory=list)
    # Por que a escolha da gestora está travada (partida em andamento ou salva selecionada); nulo quando aberta
    fund_locked_reason: str | None = None
    # Convites de vice ainda sem resposta na sala, sem dizer de quem
    pending_invites: int = 0
    # No perfil de 0 a 100: onde fica o valor que o partido não defende e onde fica a bandeira
    radar_neutral: Decimal
    radar_flag: Decimal
    # Por que a preparação está travada (expansão desligada, partida salva ou em andamento); nulo quando aberta
    locked_reason: str | None = None


class ViceInviteDTO(BaseDTO):
    """Um convite de vice sem resposta: quem convidou, para a chapa de qual partido e de qual candidato."""

    owner: str
    abbr: str
    candidate: str


class FederationInviteDTO(BaseDTO):
    """Uma proposta de federação sem resposta: de quem veio, o nome e o candidato dos dois partidos."""

    owner: str
    abbr: str
    name: str
    candidate: str


class FundComanagerInviteDTO(BaseDTO):
    """Um convite de co-gestão que o jogador recebeu no lobby: de quem veio, para qual gestora e com qual parte das taxas."""

    owner: str
    fund_name: str
    # A parte das taxas como fração (0,2 é 20%)
    share: Decimal
    accepted: bool = False


class FundComanagerPreparationDTO(BaseDTO):
    """Um convidado a co-gestor da gestora que o jogador funda: o estado do convite e a parte das taxas."""

    nickname: str
    share: Decimal
    status: FundPreparationComanagerStatus


class MyPreparationDTO(BaseDTO):
    """O que da preparação só o próprio jogador vê."""

    # Os convites de vice que o jogador recebeu e ainda não respondeu, um por chapa
    invites: list[ViceInviteDTO]
    # Quem o jogador convidou para vice e ainda não respondeu
    invited: str | None = None
    # Quem recusou o convite do jogador, ou aceitou o de outra chapa
    vice_declined: str | None = None
    # A sigla do partido em que o jogador entrou e que saiu da preparação; some na próxima escolha
    left_party: str | None = None
    # As propostas de federação que o jogador recebeu e ainda não respondeu
    federation_invites: list[FederationInviteDTO]
    # O fundador a quem o jogador propôs federação e ainda não respondeu
    federation_invited: str | None = None
    # Os convites de co-gestão que o jogador recebeu: os sem resposta e os que ele aceitou
    fund_comanager_invites: list[FundComanagerInviteDTO] = Field(default_factory=list)
    # Os convidados a co-gestor da gestora que o jogador funda, com o estado de cada convite
    fund_comanagers: list[FundComanagerPreparationDTO] = Field(default_factory=list)
    # O caixa com que o jogador começa: o da sala, ajustado pela profissão dele
    first_day_cash: Decimal = Decimal(0)
    # O menor capital de um banco ou de uma empresa nesta sala
    minimum_capital: Decimal = Decimal(0)
