"""
Regras do banco de jogador num lugar só: o capital, a Basileia, o crédito por linha e
nota, o calote, a captação e o mercado do público. Os números daqui valem para o pregão,
as telas e o protótipo de calibração.

Taxas e frações em fração (0.015 = 1,5%); o que é "ao ano" vira diária por juros
compostos nos pregões do ano.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import timedelta
from decimal import Decimal

from backend.core.enum import (
    BankCreditLine,
    BankProduct,
    BigBank,
    CreditGrade,
    FixedIncomeType,
    FundRiskType,
)
from backend.core.periods import BUSINESS_DAYS_PER_YEAR, MONTHS_PER_YEAR
from backend.features.credit.rules import FIXED_INCOME_MARGIN, LADDER

SESSIONS_PER_MONTH = BUSINESS_DAYS_PER_YEAR // MONTHS_PER_YEAR

# Capital mínimo para fundar: fração do caixa inicial da sala
MIN_CAPITAL_SHARE = Decimal("0.5")
# Os meses fechados que entram no retorno sobre o patrimônio
ROE_MONTHS = 12

# O preço de referência da ação passa do patrimônio por ação este múltiplo do que o ROE dos
# meses fechados passa da SELIC, até o teto para cada lado; com menos meses que o mínimo, o
# preço é o patrimônio por ação
SHARE_PREMIUM_LEVERAGE = Decimal(2)
SHARE_PREMIUM_LIMIT = Decimal("0.20")
SHARE_PREMIUM_MIN_MONTHS = 3
# Os investidores de fora da sala compram ação de banco como compram o tipo de gestora de
# risco mais alto: os que buscam crescimento e os de renda que aceitam qualquer risco
SHARE_INVESTOR_RISK = FundRiskType.MULTIMARKET

# Basileia: o patrimônio sobre o crédito pesado pelo risco. Abaixo do mínimo o banco não
# empresta, não distribui e não recebe dinheiro novo do público
BASEL_MINIMUM = Decimal("0.105")
# Meses seguidos com o PIB de 12 meses negativo que fazem uma recessão
RECESSION_MIN_MONTHS = 3

# Os dois degraus do fechamento: abaixo do mínimo e abaixo do crítico o público saca, por medo,
# esta fração ao dia do CDB de liquidez diária que tem no banco
BASEL_CRITICAL = Decimal("0.08")
RUN_PER_DAY = Decimal("0.01")
CRITICAL_RUN_PER_DAY = Decimal("0.05")
# Meses que o banco tem, do primeiro fechamento abaixo do crítico, para voltar a ele
CRITICAL_MONTHS = 3

# O FGC cobre até este valor por conta em cada banco e paga neste prazo depois da quebra
FGC_LIMIT = Decimal("250000")
PAYDAY_MONTHS = 2
# A fração do saldo que a venda do crédito em dia do banco quebrado rende
ESTATE_LOAN_PRICE = Decimal("0.8")
# O crédito novo guarda o caixa dos títulos de jogador que vencem nestes dias
MATURITY_WINDOW = timedelta(days=30)


@dataclass(frozen=True)
class LineRule:
    # Quanto de cada real emprestado pesa na Basileia
    risk_weight: Decimal
    # Multiplicam o spread e o calote da nota
    spread_factor: Decimal
    default_factor: Decimal
    # Prazo médio, que dá o ritmo da amortização
    term_months: int
    # Fatia da procura de crédito do público
    demand_share: Decimal
    # Quanto do calote volta quando ele vira perda
    recovery: Decimal


LINES: dict[BankCreditLine, LineRule] = {
    BankCreditLine.PERSONAL: LineRule(
        risk_weight=Decimal("0.75"),
        spread_factor=Decimal("1.0"),
        default_factor=Decimal("1.0"),
        term_months=24,
        demand_share=Decimal("0.4"),
        recovery=Decimal("0.3"),
    ),
    BankCreditLine.MORTGAGE: LineRule(
        risk_weight=Decimal("0.30"),
        spread_factor=Decimal("0.6"),
        default_factor=Decimal("0.3"),
        term_months=120,
        demand_share=Decimal("0.4"),
        recovery=Decimal("0.7"),
    ),
    BankCreditLine.RURAL: LineRule(
        risk_weight=Decimal("0.75"),
        spread_factor=Decimal("0.8"),
        default_factor=Decimal("0.6"),
        term_months=12,
        demand_share=Decimal("0.2"),
        recovery=Decimal("0.5"),
    ),
}

# O crédito dado a jogadores pesa e se recupera como o crédito pessoal
PLAYER_LOAN_WEIGHT = LINES[BankCreditLine.PERSONAL].risk_weight
PLAYER_LOAN_RECOVERY = LINES[BankCreditLine.PERSONAL].recovery


@dataclass(frozen=True)
class GradeRule:
    # Calote por ano em economia normal, e quantas vezes ele fica na recessão forte
    default_rate: Decimal
    recession_peak: Decimal
    # Fatia da procura de crédito do público
    demand_share: Decimal


GRADES: dict[CreditGrade, GradeRule] = {
    CreditGrade.AAA: GradeRule(Decimal("0.003"), Decimal("1.5"), Decimal("0.10")),
    CreditGrade.AA: GradeRule(Decimal("0.007"), Decimal("1.65"), Decimal("0.12")),
    CreditGrade.A: GradeRule(Decimal("0.013"), Decimal("1.8"), Decimal("0.18")),
    CreditGrade.BBB: GradeRule(Decimal("0.025"), Decimal("1.95"), Decimal("0.22")),
    CreditGrade.BB: GradeRule(Decimal("0.045"), Decimal("2.15"), Decimal("0.18")),
    CreditGrade.B: GradeRule(Decimal("0.08"), Decimal("2.3"), Decimal("0.12")),
    CreditGrade.CCC: GradeRule(Decimal("0.14"), Decimal("2.5"), Decimal("0.08")),
}

# O spread ao ano de cada nota é o da escada do crédito comum
GRADE_SPREAD: dict[CreditGrade, Decimal] = {
    tier.grade: tier.spread for tier in LADDER if tier.spread is not None
}

# Empréstimo aos jogadores: o juro começa na SELIC mais este spread, cada pessoa deve ao
# banco no máximo esta fração do patrimônio dele, e a parcela vencida há mais dias que o
# prazo faz o saldo do contrato virar perda
PLAYER_LOAN_MIN_SPREAD = Decimal("0.02")
PLAYER_LOAN_SHARE = Decimal("0.25")
PLAYER_LOAN_WRITE_OFF_DAYS = 90

# O juro do banco: pontos ao ano, em fração, somados ao juro de mercado de todas as notas e
# linhas. O maior para cima ou para baixo e o passo entre as escolhas
MAX_CREDIT_ADJUSTMENT = Decimal("0.02")
CREDIT_ADJUSTMENT_STEP = Decimal("0.0025")
# Quanto a procura de crédito sente o preço: quanto menor, mais um ponto de juro a muda
CREDIT_PRICE_WIDTH = Decimal("0.005")


def player_loan_floor(
    selic: Decimal, best_fixed_income_rate: Decimal | None
) -> Decimal:
    """O juro mínimo do empréstimo de um banco a um jogador: a SELIC mais o spread mínimo, e
    nunca abaixo da renda fixa mais cara do dia mais a margem do crédito comum."""
    floor = selic + PLAYER_LOAN_MIN_SPREAD
    if best_fixed_income_rate is None:
        return floor
    return max(floor, best_fixed_income_rate + FIXED_INCOME_MARGIN)


@dataclass(frozen=True)
class ProductRule:
    # Fatia do bolso do público que o título disputa
    pool_share: Decimal
    # Taxa (fração do CDI) em que o público quer metade do que pode
    rate_midpoint: Decimal
    # Teto da taxa, em fração do CDI
    rate_cap: Decimal
    # Prazo em meses; nulo no título de liquidez diária
    term_months: int | None
    # O tipo do título na renda fixa, que dá o imposto dele
    investment_type: FixedIncomeType


PRODUCTS: dict[BankProduct, ProductRule] = {
    BankProduct.DAILY_CDB: ProductRule(
        Decimal("0.35"), Decimal("1.00"), Decimal("1.30"), None, FixedIncomeType.CDB
    ),
    BankProduct.TERM_CDB: ProductRule(
        Decimal("0.35"), Decimal("1.08"), Decimal("1.30"), 24, FixedIncomeType.CDB
    ),
    BankProduct.LCI: ProductRule(
        Decimal("0.15"), Decimal("0.90"), Decimal("1.10"), 12, FixedIncomeType.LCI
    ),
    BankProduct.LCA: ProductRule(
        Decimal("0.15"), Decimal("0.90"), Decimal("1.10"), 12, FixedIncomeType.LCA
    ),
}

# A linha cujo crédito lastreia o título: só se emite até o saldo dela
BACKING_LINE: dict[BankProduct, BankCreditLine] = {
    BankProduct.LCI: BankCreditLine.MORTGAGE,
    BankProduct.LCA: BankCreditLine.RURAL,
}

# Suavidade da curva de procura dos títulos, em fração do CDI
RATE_WIDTH = Decimal("0.05")
# Fração do que falta (ou sobra) que o público compra (ou saca) por mês
DEPOSIT_SPEED = Decimal("0.25")
# Fração do que resta de uma emissão que o público compra em um mês
ISSUANCE_FILL = Decimal("0.95")

# O mercado do público: o estoque máximo de crédito e o bolso dos depósitos para cada real
# aportado na sala
CREDIT_DEMAND_MULTIPLE = 10
DEPOSIT_MULTIPLE = 5
# Os lugares que o mercado do público conta no mínimo: cada um que falta na sala vale um
# caixa inicial, para o banco de sala pequena ter a quem emprestar e de quem captar
MIN_MARKET_SEATS = 4
# Meses para o banco originar do zero a procura inteira de uma nota e linha
ORIGINATION_MONTHS = 12
ORIGINATION_SESSIONS = ORIGINATION_MONTHS * SESSIONS_PER_MONTH

# A carteira de crédito real de cada banco grande, em bilhões de reais (IF.data do Banco
# Central, setembro de 2026). No ranking da sala eles dividem, nesta proporção, o crédito
# do mercado que os bancos dos jogadores não emprestaram
BIG_BANK_CREDIT: dict[BigBank, Decimal] = {
    BigBank.CAIXA: Decimal("1412.32"),
    BigBank.ITAU: Decimal("1259.92"),
    BigBank.BANCO_DO_BRASIL: Decimal("1119.63"),
    BigBank.BRADESCO: Decimal("942.40"),
    BigBank.SANTANDER: Decimal("552.07"),
    BigBank.SICREDI: Decimal("283.37"),
    BigBank.BTG_PACTUAL: Decimal("194.72"),
    BigBank.NUBANK: Decimal("159.68"),
    BigBank.SAFRA: Decimal("130.40"),
    BigBank.C6: Decimal("105.31"),
    BigBank.INTER: Decimal("48.83"),
    BigBank.XP: Decimal("43.59"),
    BigBank.PAN: Decimal("34.63"),
    BigBank.PICPAY: Decimal("29.19"),
}

# Custo de operar, ao ano, sobre o crédito
OPERATING_COST = Decimal("0.015")
# Imposto sobre o lucro do mês, e a parte dele que o prejuízo acumulado abate
TAX_RATE = Decimal("0.45")
LOSS_OFFSET_LIMIT = Decimal("0.3")
# Meses que o calote fica em atraso antes de virar perda
WRITE_OFF_MONTHS = 3

# A recessão forte: o desemprego e o PIB em que o calote chega ao pico, e o peso do
# desemprego nela
PEAK_UNEMPLOYMENT = Decimal("0.14")
PEAK_GDP = Decimal("-0.04")
UNEMPLOYMENT_WEIGHT = Decimal("0.6")
# A bonança: quanto o calote cai, e a distância do desemprego e do PIB em relação ao
# normal em que ela é plena
BOOM_RELIEF = Decimal("0.2")
BOOM_UNEMPLOYMENT_SPAN = Decimal("0.03")
BOOM_GDP_SPAN = Decimal("0.02")

# As escolhas com que o banco nasce
DEFAULT_TARGET_BASEL = Decimal("0.15")
# Caixa guardado, em fração do CDB de liquidez diária
DEFAULT_CASH_RESERVE = Decimal("0.35")
# Parte do lucro do mês que o dono retira
DEFAULT_PAYOUT = Decimal("0.4")
DEFAULT_GRADE_SPLIT: dict[CreditGrade, Decimal] = {
    CreditGrade.AAA: Decimal("0.10"),
    CreditGrade.AA: Decimal("0.15"),
    CreditGrade.A: Decimal("0.25"),
    CreditGrade.BBB: Decimal("0.30"),
    CreditGrade.BB: Decimal("0.20"),
    CreditGrade.B: Decimal(0),
    CreditGrade.CCC: Decimal(0),
}
DEFAULT_LINE_SPLIT: dict[BankCreditLine, Decimal] = {
    BankCreditLine.PERSONAL: Decimal("0.4"),
    BankCreditLine.MORTGAGE: Decimal("0.4"),
    BankCreditLine.RURAL: Decimal("0.2"),
}

# Os bots somados compram no máximo esta fatia de cada emissão; por banco, cada um para no
# limite do FGC
BOT_ISSUANCE_SHARE = Decimal("0.2")


@dataclass(frozen=True)
class BankerRules:
    """Como o banqueiro bot decide a cada virada de mês."""

    target_basel: Decimal = DEFAULT_TARGET_BASEL
    # Acima deste desemprego, ou quando ele sobe mais que isto em um ano, só notas melhores
    high_unemployment: Decimal = Decimal("0.10")
    unemployment_rise: Decimal = Decimal("0.005")
    safe_grades: Mapping[CreditGrade, Decimal] = field(
        default_factory=lambda: {
            CreditGrade.AAA: Decimal("0.15"),
            CreditGrade.AA: Decimal("0.20"),
            CreditGrade.A: Decimal("0.30"),
            CreditGrade.BBB: Decimal("0.35"),
        }
    )
    normal_grades: Mapping[CreditGrade, Decimal] = field(
        default_factory=lambda: DEFAULT_GRADE_SPLIT
    )
    lines: Mapping[BankCreditLine, Decimal] = field(
        default_factory=lambda: DEFAULT_LINE_SPLIT
    )
    # Parte do lucro que o dono retira no mês comum; faltando capital ele guarda tudo, e
    # sobrando tira tudo
    payout: Decimal = Decimal("0.3")
    cash_reserve: Decimal = Decimal("0.25")
    # A faixa e o passo da taxa de cada título, em fração do CDI
    rate_floor: Mapping[BankProduct, Decimal] = field(
        default_factory=lambda: {
            BankProduct.DAILY_CDB: Decimal("0.97"),
            BankProduct.TERM_CDB: Decimal("1.05"),
            BankProduct.LCI: Decimal("0.88"),
            BankProduct.LCA: Decimal("0.88"),
        }
    )
    rate_ceiling: Mapping[BankProduct, Decimal] = field(
        default_factory=lambda: {
            BankProduct.DAILY_CDB: Decimal("1.03"),
            BankProduct.TERM_CDB: Decimal("1.11"),
            BankProduct.LCI: Decimal("0.93"),
            BankProduct.LCA: Decimal("0.93"),
        }
    )
    rate_step: Decimal = Decimal("0.005")
    # Falta de captação, em fração do que o banco pediu, a partir da qual ele paga mais
    short_capture: Decimal = Decimal("0.1")
    # Parte do CDB que se pede na liquidez diária
    daily_share: Decimal = Decimal("0.4")
    # Abaixo deste índice o dono aporta, até voltar à meta, no máximo esta fração do capital
    # mínimo por mês
    contribute_below: Decimal = Decimal("0.125")
    contribution_cap: Decimal = Decimal("0.1")
    # Com tantos meses fechados e lucro somado positivo, o banco abre o capital
    offer_after_months: int = 12
    # Parte das ações que a oferta de abertura põe à venda, contando as novas: o dono segue
    # com a maioria
    offer_share: Decimal = Decimal("0.4")
    # A emissão, como fração das ações em circulação, e os meses entre uma venda de ações
    # novas e a seguinte
    issuance_share: Decimal = Decimal("0.25")
    issuance_interval_months: int = 12


# Os três estilos de banqueiro: o equilibrado, o cauteloso e o ousado
BANKER = BankerRules()
CAUTIOUS_BANKER = BankerRules(
    normal_grades=BANKER.safe_grades,
    target_basel=Decimal("0.17"),
    cash_reserve=Decimal("0.35"),
)
BOLD_BANKER = BankerRules(
    safe_grades=DEFAULT_GRADE_SPLIT,
    target_basel=Decimal("0.13"),
    contribute_below=Decimal("0.115"),
)
# Os bots sorteados recebem os estilos pela ordem do sorteio
BANKER_STYLES = (BANKER, CAUTIOUS_BANKER, BOLD_BANKER)
