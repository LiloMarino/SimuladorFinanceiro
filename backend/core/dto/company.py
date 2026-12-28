"""A empresa de um jogador: o plano do mês, o balanço, as fábricas, os contratos de
fornecimento, a dívida em debêntures e as ações na bolsa."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import Field, StringConstraints

from backend.core.dto.base import BaseDTO
from backend.core.dto.fund import (
    FundBuybackPreviewDTO,
    FundHolderDTO,
    FundInvestorMoneyDTO,
    FundIssuanceStatusDTO,
    FundOfferBuyerDTO,
    VentureAssemblyPanelDTO,
)
from backend.core.dto.venture import (
    FundBuybackDTO,
    VentureDTO,
    VentureIssuancePreviewDTO,
)
from backend.core.enum import (
    CompanySalesLimit,
    CompanySector,
    CreditGrade,
    SupplyContractStatus,
)

# Quatro letras e o 3 das ações ordinárias, como a do banco
COMPANY_TICKER_PATTERN = r"^[A-Z]{4}3$"
# Quantos bots da sala a regra da partida deixa fundar empresa
MAX_BOT_COMPANIES = 3
# O prazo das debêntures que a empresa emite, em meses
MIN_DEBENTURE_TERM_MONTHS = 24
MAX_DEBENTURE_TERM_MONTHS = 60

CompanyTicker = Annotated[str, StringConstraints(pattern=COMPANY_TICKER_PATTERN)]
CompanyName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=40)
]
# Fração entre 0 e 1: 0,40 é 40%
Share = Annotated[Decimal, Field(ge=0, le=1, decimal_places=4)]
Amount = Annotated[Decimal, Field(gt=0, decimal_places=2)]
Money = Annotated[Decimal, Field(ge=0, decimal_places=2)]


class CompanyPlanDTO(BaseDTO):
    """As alavancas do dono: o preço, a produção, o gasto com qualidade e a retirada."""

    # Em reais, por unidade
    price: Amount
    # Unidades por mês
    production: Annotated[int, Field(ge=0)]
    # Em reais, por mês
    quality_budget: Money
    # A parte do lucro do mês que o dono tira
    payout: Share


class CompanyFactoryDTO(BaseDTO):
    """Uma fábrica: quando abriu, quando fica pronta e o que vale no balanço."""

    factory_id: int
    opened_on: date
    ready_on: date
    book_value: Decimal
    ready: bool


class CompanyBalanceDTO(BaseDTO):
    """O balanço de hoje."""

    cash: Decimal
    stock_units: int
    # O estoque pelo custo médio
    stock_value: Decimal
    factories_value: Decimal
    debt: Decimal
    equity: Decimal


class CompanyMonthDTO(BaseDTO):
    """O fechamento de um mês: produção, venda, custos e o lucro."""

    # O primeiro dia do mês fechado
    month: date
    produced: int
    sold: int
    stock_units: int
    price: Decimal
    material_cost_per_unit: Decimal
    revenue: Decimal
    cost_of_goods: Decimal
    quality_cost: Decimal
    depreciation: Decimal
    interest: Decimal
    fines: Decimal
    severance: Decimal
    tax: Decimal
    # O lucro do mês já sem o imposto
    profit: Decimal
    # O que o dono retirou do lucro
    payout: Decimal
    cash_change: Decimal
    equity: Decimal
    # A fatia do setor, em fração
    market_share: Decimal
    # O que segurou a venda do mês
    limit: CompanySalesLimit


class CompanySummaryDTO(BaseDTO):
    """O que a sala vê de uma empresa."""

    company_id: int
    name: str
    ticker: str
    owner_nickname: str
    sector: CompanySector
    founded_on: date
    # As ações estão na bolsa
    listed: bool
    broken_on: date | None
    market_share: Decimal
    # A nota de risco; nula enquanto não há como dar nota
    grade: CreditGrade | None
    is_mine: bool


class CompanySectorDTO(BaseDTO):
    """O mercado de um setor hoje: o indicador, a procura, os preços e as fábricas."""

    sector: CompanySector
    # O indicador que move a procura do setor: desemprego, juro real, dólar ou PIB
    driver_value: Decimal
    # A procura sobre a normal: 1 é a normal
    demand_factor: Decimal
    # Unidades por mês que o setor vende
    market_units: int
    average_price: Decimal
    material_price: Decimal
    factory_cost: Decimal
    # Unidades por mês que uma fábrica produz
    factory_capacity: int
    # A folha de uma fábrica por mês
    factory_wages: Decimal
    # A fatia dos concorrentes do computador, em fração
    computer_share: Decimal


class CompanyRoomDTO(BaseDTO):
    """As empresas da sala, os setores e o que vale para quem consulta fundar uma."""

    companies: list[CompanySummaryDTO]
    sectors: list[CompanySectorDTO]
    min_capital: Decimal
    # O último dia em que quem consulta ainda não pode fundar; nulo quando pode
    blocked_until: date | None = None


class CompanyPanelDTO(CompanySummaryDTO):
    """O painel do dono: o plano, a qualidade, o balanço, as fábricas e o último mês."""

    plan: CompanyPlanDTO
    # O plano que vale no mês seguinte; nulo sem mudança marcada
    next_plan: CompanyPlanDTO | None
    # A qualidade do produto: 1 é a média do setor
    quality: Decimal
    balance: CompanyBalanceDTO
    factories: list[CompanyFactoryDTO]
    last_month: CompanyMonthDTO | None
    # Quantos meses o caixa paga no ritmo do último mês; nulo sem mês fechado ou sem queima
    months_of_cash: Decimal | None
    sector_info: CompanySectorDTO


class CompanyHistoryDTO(BaseDTO):
    """Os meses fechados de uma empresa, do mais antigo ao mais novo."""

    months: list[CompanyMonthDTO]


class CompanyPlanPreviewDTO(BaseDTO):
    """O que um plano faria no mês de hoje."""

    sold: int
    stock_units: int
    revenue: Decimal
    profit: Decimal
    cash_change: Decimal
    limit: CompanySalesLimit


class CompanyStateDTO(BaseDTO):
    """O que a empresa guarda entre um mês e outro; o caixa mora na conta dela."""

    founded_on: date
    stock_units: int = 0
    stock_value: Decimal = Decimal(0)
    material_units: Decimal = Decimal(0)
    material_value: Decimal = Decimal(0)
    quality: Decimal = Decimal(1)
    tax_loss: Decimal = Decimal(0)
    # O valor contábil de cada fábrica aberta, pelo id dela
    book_values: dict[int, Decimal] = Field(default_factory=dict)
    # O mês corrente: o caixa na abertura dele, as fábricas prontas fechadas nele (que
    # produzem e têm folha até o fim do mês) e o que fechar fábrica custa ao lucro dele
    opening_cash: Decimal = Decimal(0)
    closing: int = 0
    write_off: Decimal = Decimal(0)
    severance: Decimal = Decimal(0)
    # As multas de rompimento do mês, as pagas menos as recebidas
    break_fines: Decimal = Decimal(0)
    # Quanto a operação do último mês fechado queimou do caixa; zero quando ela deu caixa
    burn: Decimal = Decimal(0)


class CompanyDTO(VentureDTO):
    """Uma empresa da partida, como `ventures` e `companies` a guardam."""

    sector: CompanySector
    plan: CompanyPlanDTO
    # O plano que vale no mês seguinte; nulo sem mudança marcada
    next_plan: CompanyPlanDTO | None = None
    state: CompanyStateDTO


class CompanyFactoryRecordDTO(BaseDTO):
    """Uma fábrica como `company_factories` a guarda."""

    factory_id: int
    company_id: int
    opened_on: date
    ready_on: date
    cost: Decimal


class CompanyMonthRecordDTO(CompanyMonthDTO):
    """O mês fechado como `company_months` o guarda, com o balanço."""

    closed_on: date
    cash: Decimal
    stock_value: Decimal
    factories_value: Decimal
    debt: Decimal


class CompanyMarketDTO(BaseDTO):
    """O tamanho do mercado das empresas, em reais da data-base, e o aportado de cada
    jogador já contado nele."""

    total: Decimal = Decimal(0)
    counted: dict[int, Decimal] = Field(default_factory=dict)


# ==================
# Contratos de fornecimento
# ==================


class SupplyContractRecordDTO(BaseDTO):
    """Um contrato como `supply_contracts` o guarda."""

    contract_id: int
    supplier_id: int
    buyer_id: int
    # A empresa que fez a proposta
    proposed_by_id: int
    price: Decimal
    units_per_month: int
    status: SupplyContractStatus
    proposed_on: date
    # O prazo nasce no aceite
    starts_on: date | None = None
    ends_on: date | None = None
    # O dia da recusa, do rompimento ou do fim
    closed_on: date | None = None


class CompanyPartyDTO(BaseDTO):
    """Uma das pontas de um contrato de fornecimento."""

    company_id: int
    name: str
    owner_nickname: str


class SupplyContractDTO(BaseDTO):
    """Um contrato de fornecimento: preço e quantidade fixos por um prazo."""

    contract_id: int
    supplier: CompanyPartyDTO
    buyer: CompanyPartyDTO
    # Em reais por unidade
    price: Decimal
    units_per_month: int
    # O preço do material no mercado hoje, para comparar
    market_price: Decimal
    # Nulos na proposta e na recusada: o prazo nasce no aceite
    starts_on: date | None
    ends_on: date | None
    # O dia da recusa, do rompimento ou do fim; nulo enquanto espera resposta ou vale
    closed_on: date | None
    months_left: int
    status: SupplyContractStatus
    proposed_by_me: bool
    # A multa de romper hoje
    break_fine: Decimal


class CompanyContractsDTO(BaseDTO):
    """Os contratos de uma empresa, com quem ela pode fechar um e a faixa do preço."""

    contracts: list[SupplyContractDTO]
    partners: list[CompanyPartyDTO]
    market_price: Decimal
    # O que o fornecedor do computador cobra hoje por unidade, a alternativa ao contrato
    computer_price: Decimal
    min_price: Decimal
    max_price: Decimal


# ==================
# Dívida em debêntures
# ==================


class CompanyDebentureIssuanceDTO(BaseDTO):
    """Uma emissão de debêntures da empresa."""

    asset_uuid: UUID
    issued_on: date
    maturity_date: date
    # Adicional ao ano sobre o CDI, em fração
    spread: Decimal
    volume: Decimal
    sold: Decimal


class CompanyDebtDTO(BaseDTO):
    """A dívida da empresa: a nota, o quanto ela deve e o quanto ainda pode emitir."""

    grade: CreditGrade
    debt: Decimal
    limit: Decimal
    available: Decimal
    # O adicional ao ano sobre o CDI que a nota de hoje paga, em fração
    spread: Decimal
    issuances: list[CompanyDebentureIssuanceDTO]


class CompanyDebtPreviewDTO(BaseDTO):
    """O que uma emissão faria com a nota, a taxa e os juros do mês."""

    grade_after: CreditGrade
    spread: Decimal
    monthly_interest: Decimal


# ==================
# Ranking
# ==================


class CompanyRankDTO(BaseDTO):
    """Uma linha do ranking do setor: a empresa de um jogador ou os concorrentes do computador."""

    position: int
    # Nulo nos concorrentes do computador
    company_id: int | None
    name: str
    # A fatia do setor, em fração
    share: Decimal
    is_mine: bool


class CompanySectorRankingDTO(BaseDTO):
    """O ranking de um setor."""

    sector: CompanySector
    rows: list[CompanyRankDTO]


class CompanyRankingDTO(BaseDTO):
    """O ranking de cada setor."""

    sectors: list[CompanySectorRankingDTO]


# ==================
# Ações na bolsa
# ==================


class CompanyShareRulesDTO(BaseDTO):
    """Os prazos da venda de ações e os números da conta do preço, que a tela explica."""

    offer_sessions: int
    preference_sessions: int
    leftover_sessions: int
    # Prêmio = fator x (retorno sobre o patrimônio - SELIC), até o limite para cima ou para baixo
    premium_factor: Decimal
    premium_limit: Decimal
    # Com menos meses fechados que isto, o prêmio é zero
    premium_min_months: int


class CompanySharesDTO(BaseDTO):
    """As ações de uma empresa como quem consulta as vê."""

    id: int
    ticker: str
    name: str
    owner_player_id: int
    owner: str
    # Até quando a empresa segue no automático porque o dono governa; nulo fora disso
    frozen_until: date | None
    # As ações em circulação e o patrimônio por ação
    quotas: Decimal
    nav: Decimal | None
    # O último preço da bolsa e o preço de referência do dia; nulos com a ação fora da bolsa
    price: Decimal | None
    reference_price: Decimal | None
    # Quanto cada ação nova custa ao dono que aporta hoje (nulo sem patrimônio por ação) e
    # quanto cada real aportado soma a esse preço
    contribution_price: Decimal | None
    contribution_step: Decimal
    # A conta do prêmio: o retorno anualizado sobre o patrimônio (nulo com poucos meses
    # fechados), os meses que entram nele, a SELIC do ano e o prêmio sobre o patrimônio
    roe: Decimal | None
    roe_months: int
    selic: Decimal
    premium: Decimal
    rules: CompanyShareRulesDTO
    holders: list[FundHolderDTO]
    my_quotas: Decimal
    # A oferta de abertura; tudo nulo antes de a empresa abrir o capital
    listed_on: date | None
    offer_quotas: Decimal | None
    offer_sold: Decimal | None
    offer_price: Decimal | None
    offer_raised: Decimal | None
    offer_session: int | None
    offer_ends_on: date | None
    offer_closed_on: date | None
    # Quem comprou na oferta em andamento
    offer_buyers: list[FundOfferBuyerDTO] | None
    issuance: FundIssuanceStatusDTO | None
    buyback: FundBuybackDTO | None
    # Até quanto uma recompra gasta hoje
    buyback_room: Decimal
    investor_money: FundInvestorMoneyDTO
    assembly: VentureAssemblyPanelDTO


class CompanyOfferPreviewDTO(BaseDTO):
    """O que abrir o capital com `quotas` ações novas faz."""

    quotas: Decimal
    # O patrimônio por ação de hoje: o preço fixo da oferta
    price: Decimal
    # Se a sala comprar tudo, o que entra pelas ações dela, já sem a comissão
    raised: Decimal
    commission: Decimal
    # O que o formador de mercado subscreve no dia da abertura
    maker_quotas: Decimal
    maker_raised: Decimal
    total_after: Decimal
    share_now: Decimal
    share_after: Decimal
    keeps_control_after: bool


class CompanyIssuancePreviewDTO(VentureIssuancePreviewDTO):
    """O que uma emissão da empresa faz, com a procura do público de fora."""

    # Quantas ações da sobra o público de fora compra se ninguém da sala comprar
    public_quotas: Decimal


class CompanyBuybackPreviewDTO(FundBuybackPreviewDTO):
    """O que uma recompra da empresa faz e o quanto ela pode gastar."""

    room: Decimal
    within_room: bool


# ==================
# Pedidos
# ==================


class CompanyFoundRequest(BaseDTO):
    name: CompanyName
    ticker: CompanyTicker
    sector: CompanySector
    # O capital inicial, que sai do caixa pessoal do dono
    capital: Amount


class CompanyContributionRequest(BaseDTO):
    amount: Amount


class CompanyContributionResponse(BaseDTO):
    # As ações emitidas ao dono
    quotas: Decimal


class CompanyPlanRequest(CompanyPlanDTO):
    """O plano novo, que vale no mês seguinte."""


class SupplyContractRequest(BaseDTO):
    # A empresa da outra ponta
    partner_id: int
    # Em reais por unidade
    price: Amount
    units_per_month: Annotated[int, Field(gt=0)]


class CompanyDebentureRequest(BaseDTO):
    volume: Amount
    term_months: Annotated[
        int, Field(ge=MIN_DEBENTURE_TERM_MONTHS, le=MAX_DEBENTURE_TERM_MONTHS)
    ]
