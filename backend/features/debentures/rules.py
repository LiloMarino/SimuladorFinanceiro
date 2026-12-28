"""
Regras das debêntures num lugar só: a régua da nota, o adicional de cada nota, o calote e as
emissões do mês. Os números daqui valem para o pregão, as telas e a calibração.

Taxas e frações em fração (0.015 = 1,5%); o que é "ao ano" se compõe com o índice.
"""

from decimal import Decimal

from backend.core.enum import CreditGrade

# As notas que uma debênture pode ter, da melhor para a pior. A nota D, a do crédito fechado,
# não existe aqui: quem dá calote deixa de ter título no mercado
GRADES = (
    CreditGrade.AAA,
    CreditGrade.AA,
    CreditGrade.A,
    CreditGrade.BBB,
    CreditGrade.BB,
    CreditGrade.B,
    CreditGrade.CCC,
)

# ------------------------------------------------- nota da empresa da bolsa

# O risco da ação, em pontos: a oscilação anual dos últimos 12 meses mais a queda desde o
# pico de 12 meses, em pontos percentuais (30% e 15% somam 45). Cada nota vai até o teto
# dela; acima do último teto, CCC
STOCK_SCORE_CEILINGS = (
    (Decimal(30), CreditGrade.AAA),
    (Decimal(40), CreditGrade.AA),
    (Decimal(55), CreditGrade.A),
    (Decimal(75), CreditGrade.BBB),
    (Decimal(100), CreditGrade.BB),
    (Decimal(125), CreditGrade.B),
)
# Pregões da janela da nota: 12 meses
STOCK_WINDOW_SESSIONS = 252
# Ação com menos pregões que isto (6 meses) não tem nota nem emite
STOCK_MIN_SESSIONS = 126
# Dias corridos de preço que o pregão lê para alcançar a janela da nota
STOCK_HISTORY_DAYS = 400
# Ação sem negócio há mais dias corridos que isto saiu da bolsa: sem nota
STOCK_STALE_DAYS = 30

# ------------------------------------------------- nota da empresa de jogador

# Quantas vezes o lucro operacional de 12 meses paga os juros de 12 meses. Cada nota pede o
# piso dela; abaixo do último piso, CCC
COVERAGE_FLOORS = (
    (Decimal(8), CreditGrade.AAA),
    (Decimal(6), CreditGrade.AA),
    (Decimal(4), CreditGrade.A),
    (Decimal("2.5"), CreditGrade.BBB),
    (Decimal("1.5"), CreditGrade.BB),
    (Decimal(1), CreditGrade.B),
)
# Com menos meses de vida que isto, a nota sai da dívida sobre o patrimônio
COVERAGE_MIN_MONTHS = 12
# A dívida sobre o patrimônio de quem é nova: cada nota vai até o teto dela; acima, B
LEVERAGE_CEILINGS = (
    (Decimal("0.25"), CreditGrade.A),
    (Decimal("0.5"), CreditGrade.BBB),
    (Decimal(1), CreditGrade.BB),
)
YOUNG_WORST_GRADE = CreditGrade.B

# ------------------------------------------------- taxas

# O adicional ao ano sobre o CDI de cada nota
GRADE_SPREAD = {
    CreditGrade.AAA: Decimal("0.005"),
    CreditGrade.AA: Decimal("0.009"),
    CreditGrade.A: Decimal("0.015"),
    CreditGrade.BBB: Decimal("0.025"),
    CreditGrade.BB: Decimal("0.035"),
    CreditGrade.B: Decimal("0.048"),
    CreditGrade.CCC: Decimal("0.06"),
}
# A incentivada paga, sobre o IPCA, a taxa do Tesouro IPCA de prazo parecido mais esta parte
# do adicional da nota: a isenção do imposto paga o resto
INCENTIVIZED_SPREAD_SHARE = Decimal("0.6")

# ------------------------------------------------- calote

# Só a nota CCC dá calote
DEFAULT_GRADE = CreditGrade.CCC
# A chance ao mês, da economia normal à recessão cheia
DEFAULT_MONTHLY_NORMAL = Decimal("0.02")
DEFAULT_MONTHLY_RECESSION = Decimal("0.05")
# A fração da dívida que o acordo paga, sorteada por igual entre os dois extremos: a média é
# 40%
RECOVERY_MIN = Decimal("0.10")
RECOVERY_MAX = Decimal("0.70")

# ------------------------------------------------- o crédito do calote

# A fração do devido que um comprador paga à vista pelo crédito, e que o crédito vale no
# patrimônio do calote até o pagamento
CASH_OFFER_SHARE = Decimal("0.20")
# A oferta à vista vale do dia do calote até tantos meses depois, inclusive
CASH_OFFER_MONTHS = 1
# O acordo paga no primeiro pregão a partir de tantos meses depois do calote, e o emissor
# volta a poder emitir
AGREEMENT_MONTHS = 12
# O crédito que o acordo pagou segue na tela por tantos meses
PAID_CLAIM_MONTHS = 1

# ------------------------------------------------- bots

# A pior nota que o bot compra; abaixo dela ele vende o que tem
BOT_WORST_GRADE = CreditGrade.BBB
# A fatia do volume de cada emissão que os bots somados compram
BOT_ISSUANCE_SHARE = Decimal("0.20")
# A fatia do patrimônio que cada bot tem em debêntures
BOT_WALLET_SHARE = Decimal("0.10")

# ------------------------------------------------- emissões do mês

# A menor compra de uma debênture, em reais: o que sobra abaixo disso é emissão esgotada
MIN_AMOUNT = Decimal(1000)
# Quantas debêntures de empresas da bolsa saem por mês
MONTHLY_ISSUES = 3
# As notas que emitem
ISSUER_GRADES = frozenset(GRADES[:-1])
# Quem tem título emitido nestes meses não emite de novo
ISSUER_COOLDOWN_MONTHS = 12
# O prazo, em anos inteiros
MIN_TERM_YEARS = 2
MAX_TERM_YEARS = 5
# O volume do mês, somado entre as emissões, sai desta faixa do que a sala aportou
MIN_VOLUME_SHARE = Decimal("0.05")
MAX_VOLUME_SHARE = Decimal("0.15")
# A menor emissão, em reais: a sala pequena também tem o que comprar
MIN_ISSUE_VOLUME = Decimal(5000)
# Palavras do setor e do segmento da ação que fazem a debênture incentivada: energia,
# saneamento e transporte, os setores de infraestrutura da lei
INCENTIVIZED_KEYWORDS = (
    # energia
    "electric",
    "elétric",
    "energia",
    "power",
    "renewable",
    "renovável",
    # saneamento
    "water",
    "água",
    "saneamento",
    # transporte
    "transport",
    "rodovi",
    "ferrovi",
    "railroad",
    "airport",
    "aeroport",
    "portuár",
    "marine shipping",
    "logístic",
)
