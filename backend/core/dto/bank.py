"""O banco de um jogador: o plano do dono, o balanço, as emissões e o fechamento de cada mês."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, StringConstraints

from backend.core.dto.base import BaseDTO
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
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
    BankBreakReason,
    BankCreditLine,
    BankProduct,
    CreditGrade,
    FixedIncomeType,
)

# Quatro letras e o 3 das ações ordinárias
BANK_TICKER_PATTERN = r"^[A-Z]{4}3$"
# Quantos bots da sala a regra da partida deixa fundar banco
MAX_BOT_BANKS = 3
BankTicker = Annotated[str, StringConstraints(pattern=BANK_TICKER_PATTERN)]
BankName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=40)
]
# Fração entre 0 e 1: 0,40 é 40%
Share = Annotated[Decimal, Field(ge=0, le=1, decimal_places=4)]

# O que prende o crédito novo do pregão: a Basileia, o caixa livre ou a procura
type BankLendingLimit = Literal["basel", "cash", "demand"]
# O que o dono pode pausar
type BankPauseArea = Literal["credit", "capture"]


class BankCaptureDTO(BaseDTO):
    """A captação de um título: se está à venda, quanto paga e quanto pode entrar por mês."""

    enabled: bool
    # Fração do CDI: 1,10 é 110%
    rate: Annotated[Decimal, Field(ge=0, decimal_places=4)]
    # Em reais
    monthly_volume: Annotated[Decimal, Field(ge=0, decimal_places=2)]


class BankPlanDTO(BaseDTO):
    """As três alavancas do dono: a captação, o crédito e a retirada do lucro."""

    capture: dict[BankProduct, BankCaptureDTO]
    # A parte do crédito novo em cada nota e em cada linha
    grades: dict[CreditGrade, Share]
    lines: dict[BankCreditLine, Share]
    target_basel: Share
    # O caixa que fica guardado, em fração do CDB de liquidez diária
    cash_reserve: Share
    # A parte do lucro do mês que o dono tira
    payout: Share
    # O juro do banco: pontos ao ano, em fração, somados ao juro de mercado de todo crédito
    # novo, ao público e a quem joga; 0,01 é 1 ponto acima do mercado
    credit_adjustment: Decimal = Decimal(0)
    # Com o crédito pausado nenhum empréstimo novo sai; com a captação pausada nenhum título
    # novo é vendido. As escolhas acima ficam guardadas para a retomada
    credit_paused: bool = False
    capture_paused: bool = False


class BankCellDTO(BaseDTO):
    """O crédito de uma linha a uma nota: o que está em dia e o atrasado por idade."""

    line: BankCreditLine
    grade: CreditGrade
    current: Decimal = Decimal(0)
    # O atrasado em meses de atraso, do mais antigo ao mais novo
    overdue: list[Decimal] = Field(default_factory=list)
    # Os pontos ao ano, em fração, que o saldo em dia paga acima (ou abaixo) do juro de
    # mercado: a média do que foi contratado, ponderada pelo saldo
    adjustment: Decimal = Decimal(0)


class BankDepositDTO(BaseDTO):
    """O que o público de fora da sala tem aplicado num título."""

    product: BankProduct
    balance: Decimal = Decimal(0)
    # Fração do CDI
    rate: Decimal = Decimal(0)


class BankPlayerLoanDTO(BaseDTO):
    """Um empréstimo do banco a um jogador ou a uma gestora; o contrato mora no crédito."""

    loan_id: UUID
    # O que o contrato vale no balanço do banco
    carried: Decimal
    # O saldo já virou perda: a dívida segue, e o que entrar é resultado
    written_off: bool = False


class BankMonthTotalsDTO(BaseDTO):
    """O que o mês corrente já somou."""

    interest_income: Decimal = Decimal(0)
    cash_interest: Decimal = Decimal(0)
    operating_cost: Decimal = Decimal(0)
    # Juros ao público de fora e aos títulos em carteira de jogador
    deposit_interest: Decimal = Decimal(0)
    securities_interest: Decimal = Decimal(0)
    losses: Decimal = Decimal(0)
    lent: Decimal = Decimal(0)
    raised: Decimal = Decimal(0)
    withdrawn: Decimal = Decimal(0)


class BankStateDTO(BaseDTO):
    """O balanço do banco e o que o mês corrente já somou; o caixa mora na conta dele."""

    cells: list[BankCellDTO] = Field(default_factory=list)
    deposits: list[BankDepositDTO] = Field(default_factory=list)
    # Quanto os títulos em carteira de jogador valem hoje, para o banco
    securities: Decimal = Decimal(0)
    # O prejuízo acumulado que abate o imposto dos lucros seguintes
    tax_loss: Decimal = Decimal(0)
    month: BankMonthTotalsDTO = Field(default_factory=BankMonthTotalsDTO)
    limit: BankLendingLimit | None = None
    # Até que dia o banco abaixo da Basileia crítica tem para voltar a ela
    deadline: date | None = None
    # Os degraus que já viraram notícia
    minimum_reported: bool = False
    critical_reported: bool = False
    # Por que quebrou, e o dia do FGC e do rateio enquanto ele não sai
    break_reason: BankBreakReason | None = None
    payday: date | None = None
    player_loans: list[BankPlayerLoanDTO] = Field(default_factory=list)


class BankDTO(VentureDTO):
    """Um banco da partida, como `ventures` e `banks` o guardam."""

    plan: BankPlanDTO
    # A captação mudou desde a última emissão
    capture_changed: bool = False
    state: BankStateDTO


class BankIssuanceDTO(BaseDTO):
    """A emissão de um título: o volume que o público e os jogadores disputam."""

    id: int
    bank_id: int
    product: BankProduct
    asset: FixedIncomeAssetDTO
    issued_on: date
    # Fração do CDI
    rate: Decimal
    volume: Decimal
    sold: Decimal = Decimal(0)
    # O pregão em que saiu da venda; nulo na que está à venda
    closed_on: date | None = None


class BankMonthDTO(BankMonthTotalsDTO):
    """O fechamento de um mês de um banco."""

    # O primeiro dia do mês fechado e o pregão do fechamento
    month: date
    closed_on: date
    tax: Decimal
    # O lucro do mês já sem o imposto
    profit: Decimal
    payout: Decimal
    # O balanço depois do fechamento
    credit: Decimal
    deposits: Decimal
    securities: Decimal
    equity: Decimal
    cash: Decimal
    basel: Decimal | None
    # O crédito atrasado; nulo no mês que não o guardou
    overdue: Decimal | None = None


class BankMarketDTO(BaseDTO):
    """O tamanho do mercado do público dos bancos e o aportado de cada jogador já contado nele;
    o id 0 guarda o caixa dos lugares vazios."""

    total: Decimal = Decimal(0)
    counted: dict[int, Decimal] = Field(default_factory=dict)


# ==================

# Rotas e tempo real
# ==================


Amount = Annotated[Decimal, Field(gt=0, decimal_places=2)]


class BankFoundRequest(BaseDTO):
    ticker: BankTicker
    name: BankName
    # O capital inicial, que sai do caixa pessoal do dono
    capital: Amount


class BankContributionRequest(BaseDTO):
    cash: Amount


class BankContributionResponse(BaseDTO):
    # As ações emitidas ao dono
    quotas: Decimal


class BankCaptureRequest(BaseDTO):
    capture: dict[BankProduct, BankCaptureDTO]


class BankCreditRequest(BaseDTO):
    grades: dict[CreditGrade, Share]
    lines: dict[BankCreditLine, Share]
    target_basel: Share
    cash_reserve: Share
    # Pontos ao ano em fração: -0,01 é 1 ponto abaixo do juro de mercado
    credit_adjustment: Decimal


class BankPayoutRequest(BaseDTO):
    payout: Share


class BankPauseRequest(BaseDTO):
    area: BankPauseArea
    paused: bool


class BankSummaryDTO(BaseDTO):
    """O que a sala vê de um banco."""

    id: int
    ticker: str
    name: str
    owner_player_id: int
    owner: str
    # O índice de Basileia; nulo sem crédito dado
    basel: Decimal | None
    # O crédito dado, atrasado incluído
    credit: Decimal
    capture: dict[BankProduct, BankCaptureDTO]
    # O juro do banco: pontos ao ano, em fração, acima (ou abaixo) do juro de mercado
    credit_adjustment: Decimal
    # O patrimônio, as ações em circulação e o patrimônio por ação
    equity: Decimal
    quotas: Decimal
    nav: Decimal | None
    # O último preço da bolsa; nulo com a ação fora dela
    price: Decimal | None
    # As ações de quem consulta e a fração que elas são das em circulação (0 a 1)
    my_quotas: Decimal
    viewer_share: Decimal
    # O dia em que o banco abriu o capital; nulo no banco fechado
    listed_on: date | None
    # A oferta de abertura em andamento: as ações à venda, as que restam, o preço fixo e o dia
    # em que ela fecha; tudo nulo sem oferta aberta
    offer_quotas: Decimal | None
    offer_remaining: Decimal | None
    offer_price: Decimal | None
    offer_ends_on: date | None
    # O último dia do mandato do dono, quando ele governa: o banco segue no automático e as
    # alavancas e o aporte voltam no dia seguinte; nulo fora do mandato
    frozen_until: date | None = None


class BankClaimDTO(BaseDTO):
    """O que uma conta tem a receber de um banco quebrado por um título."""

    # Nulo antes de gravado
    id: int | None = None
    bank_id: int
    player_id: int
    client_id: UUID
    asset_id: int
    asset_name: str
    investment_type: FixedIncomeType
    # O que o título valia no dia da quebra, o que foi aplicado nele e desde quando
    value: Decimal
    applied: Decimal
    applied_since: date
    # A parte de `value` que o FGC garante
    covered: Decimal
    broken_on: date
    payday: date


class BankClaimViewDTO(BaseDTO):
    """Um valor a receber, como quem aplicou o vê."""

    id: int
    bank_name: str
    title_name: str
    value: Decimal
    # A parte que o FGC paga; o resto depende do rateio
    covered: Decimal
    broken_on: date
    payday: date


class BrokenBankDTO(BaseDTO):
    """Um banco quebrado que ainda não pagou quem aplicou nele."""

    id: int
    name: str
    ticker: str
    owner_player_id: int
    owner: str
    reason: BankBreakReason
    broken_on: date
    payday: date


class BankGuaranteeQuoteDTO(BaseDTO):
    """O que a boleta de um título de banco diz sobre o risco de quem aplica."""

    # O que o FGC cobre por conta em cada banco, e quanto do aplicado nele passa disso
    limit: Decimal
    excess: Decimal
    # Quem aplica é o dono do banco, sem cobertura
    owner: bool
    # O banco está abaixo da Basileia mínima
    at_risk: bool


class BankRankDTO(BaseDTO):
    """Uma linha do ranking de crédito: o banco de um jogador ou um bancão."""

    position: int
    name: str
    # Nulos no bancão, que não tem balanço nem dono
    bank_id: int | None
    owner_player_id: int | None
    owner: str | None
    # O crédito dado, na escala da sala
    credit: Decimal
    # A fatia do mercado de crédito da sala, em fração
    share: Decimal


class BankRoomDTO(BaseDTO):
    """Os bancos da sala e o que vale para quem consulta fundar um."""

    banks: list[BankSummaryDTO]
    ranking: list[BankRankDTO]
    minimum_capital: Decimal
    # O último dia em que quem consulta ainda não pode fundar; nulo quando pode
    blocked_until: date | None = None
    broken: list[BrokenBankDTO] = Field(default_factory=list)


class BankCellViewDTO(BaseDTO):
    """O crédito de uma linha a uma nota, como o dono o vê."""

    line: BankCreditLine
    grade: CreditGrade
    current: Decimal
    overdue: Decimal
    # O juro de mercado ao ano da linha e nota hoje, sem o que cada banco soma a ele
    rate: Decimal
    # O juro ao ano que o saldo em dia deste banco rende hoje, com o contratado
    contract_rate: Decimal
    # O calote esperado ao ano na economia de hoje, em fração
    default_rate: Decimal
    # Quanto o público toma ao juro de mercado, somando os bancos, e quanto os bancos já
    # emprestaram. Ao preço de procura `demand` ainda cabe max(0, market_cap x demand -
    # market_lent)
    market_cap: Decimal
    market_lent: Decimal


class BankCreditPriceDTO(BaseDTO):
    """Uma escolha de juro do banco e a procura que ela atrai."""

    # Pontos ao ano, em fração, sobre o juro de mercado
    adjustment: Decimal
    # Quantas vezes a procura ao juro de mercado: 1 sem ajuste, 0,5 é a metade
    demand: Decimal


class BankIssuanceViewDTO(BaseDTO):
    """A emissão à venda de um título."""

    product: BankProduct
    issued_on: date
    rate: Decimal
    volume: Decimal
    sold: Decimal
    # Quanto ainda se pode aplicar: na LCI e na LCA, limitado pelo crédito que as lastreia
    available: Decimal


class BankProductViewDTO(BaseDTO):
    """O que as regras fixam de um título."""

    product: BankProduct
    # O teto da taxa, em fração do CDI
    rate_cap: Decimal
    # O prazo; nulo na liquidez diária
    term_months: int | None
    # A linha de crédito que lastreia a LCI e a LCA; nulo nos CDBs
    backing_line: BankCreditLine | None


class BankDebtorDTO(BaseDTO):
    """Quem deve ao banco, um contrato por linha."""

    loan_id: UUID
    # O jogador ou a gestora
    name: str
    # O saldo de hoje, com as parcelas em atraso dentro dele
    balance: Decimal
    annual_rate: Decimal
    # A próxima parcela; nulas depois da última
    next_due: date | None
    installment: Decimal | None
    # Dias da parcela vencida há mais tempo; zero em dia
    days_late: int
    # O saldo já virou perda no resultado do banco
    written_off: bool


class BankPanelDTO(BankSummaryDTO):
    """O painel do dono: o balanço de agora, o crédito, a captação e o mês corrente."""

    plan: BankPlanDTO
    cash: Decimal
    # O caixa que as ordens de recompra deixam livre
    free_cash: Decimal
    # O caixa que o plano manda guardar, em reais
    reserved_cash: Decimal
    credit_current: Decimal
    credit_overdue: Decimal
    # O que os jogadores e as gestoras devem, pelo valor do balanço
    player_loans: Decimal
    debtors: list[BankDebtorDTO]
    # O quanto cada pessoa pode dever ao banco
    player_loan_limit: Decimal
    # As escolhas de juro do banco, da mais barata à mais cara, com a procura de cada uma
    credit_prices: list[BankCreditPriceDTO]
    # O que o público de fora tem aplicado e o que os jogadores e as gestoras têm, por título
    public_deposits: dict[BankProduct, Decimal]
    player_securities: dict[BankProduct, Decimal]
    securities: Decimal
    # O imposto sobre o resultado do mês até agora
    tax: Decimal
    risk_assets: Decimal
    minimum_basel: Decimal
    # Quanto o patrimônio pode cair antes de a Basileia ficar abaixo do mínimo
    equity_above_minimum: Decimal
    cells: list[BankCellViewDTO]
    products: list[BankProductViewDTO]
    issuances: list[BankIssuanceViewDTO]
    month: BankMonthTotalsDTO
    # O lucro do mês até agora, antes do imposto
    month_result: Decimal
    # O que prende o crédito novo; nulo antes do primeiro pregão do banco e com o crédito
    # pausado
    limit: BankLendingLimit | None
    critical_basel: Decimal
    # A fração do CDB de liquidez diária que o público saca ao dia por medo, e em reais hoje
    run_rate: Decimal
    run_amount: Decimal
    # O aporte que leva a Basileia de volta ao mínimo; zero em quem está nele
    capital_to_minimum: Decimal
    # Até que dia voltar à Basileia crítica; nulo fora do prazo
    deadline: date | None
    # O caixa guardado para os títulos de jogador que vencem logo
    maturing_securities: Decimal
    maturity_window_days: int


class BankCapturePreviewDTO(BaseDTO):
    """O que uma taxa traria do público de fora a um título, sem contar o volume do plano."""

    # Quanto o público quer ter no título a esta taxa, com os outros bancos de hoje disputando
    target: Decimal
    # Quanto ele já tem
    held: Decimal
    # O que entra (positivo) ou sai (negativo) em um mês a esse ritmo
    first_month: Decimal


class BankHistoryDTO(BaseDTO):
    """Os meses fechados de um banco e o retorno sobre o patrimônio deles."""

    months: list[BankMonthDTO]
    # O lucro dos últimos meses fechados dividido pelo patrimônio médio deles, sem anualizar;
    # nulo sem mês fechado
    roe: Decimal | None
    # Quantos meses entram no retorno
    roe_months: int


# ==================
# Ações na bolsa
# ==================


class BankShareRulesDTO(BaseDTO):
    """Os prazos da venda de ações e os números da conta do preço, que a tela explica."""

    offer_sessions: int
    preference_sessions: int
    leftover_sessions: int
    # Prêmio = fator x (retorno sobre o patrimônio - SELIC), até o limite para cima ou para baixo
    premium_factor: Decimal
    premium_limit: Decimal
    # Com menos meses fechados que isto, o prêmio é zero
    premium_min_months: int


class BankSharesDTO(BaseDTO):
    """As ações de um banco como quem consulta as vê."""

    id: int
    ticker: str
    name: str
    owner_player_id: int
    owner: str
    # Até quando o banco segue no automático porque o dono governa; nulo fora disso
    frozen_until: date | None
    basel: Decimal | None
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
    rules: BankShareRulesDTO
    holders: list[FundHolderDTO]
    my_quotas: Decimal
    # A oferta de abertura; tudo nulo antes de o banco abrir o capital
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
    # Até quanto uma recompra gasta hoje, a Basileia abaixo da qual não há recompra e se o
    # dono pausou o crédito, que dizem o que fazer para abrir folga
    buyback_room: Decimal
    minimum_basel: Decimal
    credit_paused: bool
    investor_money: FundInvestorMoneyDTO
    assembly: VentureAssemblyPanelDTO


class BankOfferPreviewDTO(BaseDTO):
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
    # A Basileia de hoje, a do dia da abertura e a com a oferta toda vendida
    basel: Decimal | None
    basel_on_opening: Decimal | None
    basel_after: Decimal | None


class BankIssuancePreviewDTO(VentureIssuancePreviewDTO):
    """O que uma emissão do banco faz, com a Basileia depois e a procura do público de fora."""

    basel: Decimal | None
    basel_after: Decimal | None
    # Quantas ações da sobra o público de fora compra se ninguém da sala comprar
    public_quotas: Decimal


class BankBuybackPreviewDTO(FundBuybackPreviewDTO):
    """O que uma recompra do banco faz, com a Basileia depois e o quanto ele pode gastar."""

    basel: Decimal | None
    basel_after: Decimal | None
    room: Decimal
    within_room: bool
