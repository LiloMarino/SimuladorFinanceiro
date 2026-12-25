"""
As profissões da vida financeira: quanto cada uma rende por mês (em múltiplos do salário
do host), o que a sorteia na demissão e qual medida do governo chega até ela. A tabela é
dado puro: quem calcula é o `LifeBudget`.
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum

from backend.core.enum import IncomeLoss, Profession
from backend.core.periods import IVG_R_START

# As alavancas do governo no padrão, sem medida aprovada. As alíquotas são as da lei
# (as mesmas de `DEFAULT_TAX_POLICY`) e o auxílio é o gasto de partida
REFERENCE_PERSONAL_RATE = Decimal("0.15")
REFERENCE_CORPORATE_RATE = Decimal("0.34")
REFERENCE_CONSUMPTION_RATE = Decimal("0.18")
REFERENCE_WELFARE_SPENDING = Decimal("0.015")

# Dias do ano médio, para contar os anos de uma carreira e de uma herança
DAYS_PER_YEAR = Decimal("365.25")
# A janela da variação do dólar que move a renda, em dias
DOLLAR_WINDOW_DAYS = 365

# A taxa ao ano que traz a herança do Herdeiro a valor presente: o patrimônio que rende
# os salários da partida inteira. Com correção pela inflação o salário sobe com o IPCA e
# o patrimônio rende juro real; sem ela o salário é fixo e o patrimônio rende o CDI nominal.
REAL_INHERITANCE_RATE = Decimal("0.048")
NOMINAL_INHERITANCE_RATE = Decimal("0.10")


def inheritance_rate(inflation_adjusted: bool) -> Decimal:
    return REAL_INHERITANCE_RATE if inflation_adjusted else NOMINAL_INHERITANCE_RATE


class RealRaise(Enum):
    """De onde vem o reajuste acima do IPCA no aniversário."""

    NONE = "NONE"
    # Parte do crescimento do PIB de 12 meses (o salário de carteira)
    GDP_SHARE = "GDP_SHARE"
    SERVANTS = "SERVANTS"
    RETIREES = "RETIREES"


class IncomeDriver(Enum):
    """A variável da partida que move a renda da profissão."""

    # O PIB de 12 meses
    GDP = "GDP"
    # A variação do dólar em 12 meses
    DOLLAR = "DOLLAR"
    # O nível da SELIC ao ano
    SELIC = "SELIC"


class StartingCapital(Enum):
    """O capital com que a profissão entra na partida."""

    ROOM = "ROOM"
    # O capital da sala mais a herança
    ROOM_PLUS_INHERITANCE = "ROOM_PLUS_INHERITANCE"
    ZERO = "ZERO"


class TaxBase(Enum):
    """O imposto cujo desvio contra a lei aumenta ou corta a renda líquida."""

    PERSONAL = "PERSONAL"
    CORPORATE = "CORPORATE"
    CONSUMPTION = "CONSUMPTION"


@dataclass(frozen=True)
class LifeLevers:
    """
    As medidas do governo que chegam à renda dos jogadores no dia. O padrão é o país sem
    medida aprovada: sem governo na partida, todas ficam nele.
    """

    # Reajuste real ao ano, acima do IPCA, dos servidores e dos aposentados
    servant_raise: Decimal = Decimal(0)
    retiree_raise: Decimal = Decimal(0)
    # Gasto com auxílio, em fração do PIB por ano
    welfare_spending: Decimal = REFERENCE_WELFARE_SPENDING
    personal_rate: Decimal = REFERENCE_PERSONAL_RATE
    corporate_rate: Decimal = REFERENCE_CORPORATE_RATE
    consumption_rate: Decimal = REFERENCE_CONSUMPTION_RATE

    def rate_of(self, tax: TaxBase) -> Decimal:
        match tax:
            case TaxBase.PERSONAL:
                return self.personal_rate
            case TaxBase.CORPORATE:
                return self.corporate_rate
            case TaxBase.CONSUMPTION:
                return self.consumption_rate

    def real_raise_of(self, source: RealRaise) -> Decimal:
        match source:
            case RealRaise.SERVANTS:
                return self.servant_raise
            case RealRaise.RETIREES:
                return self.retiree_raise
            case RealRaise.NONE | RealRaise.GDP_SHARE:
                return Decimal(0)


def no_levers(day: date) -> LifeLevers:
    return LifeLevers()


REFERENCE_RATES: dict[TaxBase, Decimal] = {
    TaxBase.PERSONAL: REFERENCE_PERSONAL_RATE,
    TaxBase.CORPORATE: REFERENCE_CORPORATE_RATE,
    TaxBase.CONSUMPTION: REFERENCE_CONSUMPTION_RATE,
}


@dataclass(frozen=True)
class DriverCurve:
    """
    Quanto a variável move a renda: o fator é `1 + sensibilidade x (valor - neutro)`, entre
    o piso e o teto. No valor neutro a renda vale o múltiplo da profissão.
    """

    sensitivity: Decimal
    neutral: Decimal
    floor: Decimal
    ceiling: Decimal | None = None


DRIVER_CURVES: dict[IncomeDriver, DriverCurve] = {
    # O PIB de 12 meses acima de 2% soma 3x ao fator; o empreendedor não tem teto
    IncomeDriver.GDP: DriverCurve(Decimal(3), Decimal("0.02"), Decimal("0.5")),
    IncomeDriver.DOLLAR: DriverCurve(
        Decimal("1.0"), Decimal(0), Decimal("0.5"), Decimal("2.0")
    ),
    IncomeDriver.SELIC: DriverCurve(
        Decimal("4.0"), Decimal("0.12"), Decimal("0.5"), Decimal("2.0")
    ),
}


@dataclass(frozen=True)
class CareerCurve:
    """
    A carreira de quem começa por baixo: o múltiplo da profissão sobe em linha reta até
    `final_multiple` em `years` anos de partida, e o peso da demissão cai de `layoff_weight`
    até 1 no mesmo prazo. O peso multiplica a chance de demissão da sala.
    """

    final_multiple: Decimal
    years: int
    layoff_weight: Decimal

    def progress(self, elapsed_days: int) -> Decimal:
        """A fração da carreira percorrida, de 0 a 1."""
        done = Decimal(max(elapsed_days, 0)) / (DAYS_PER_YEAR * self.years)
        return min(done, Decimal(1))


class Expansion(Enum):
    """As expansões da partida que liberam profissões próprias."""

    GOVERNMENT = "GOVERNMENT"
    FUNDS = "FUNDS"


@dataclass(frozen=True)
class ProfessionRule:
    # A renda do mês exposta ao sorteio da demissão, em múltiplos do salário do host
    income_multiple: Decimal
    tax: TaxBase
    # O que a demissão sorteada faz com ela; nulo quando a profissão ignora o sorteio
    loss: IncomeLoss | None = None
    real_raise: RealRaise = RealRaise.NONE
    # A variável que oscila a renda, pela curva dela em `DRIVER_CURVES`
    driver: IncomeDriver | None = None
    # A renda sobe pelo IPCA no aniversário; falso é a renda que a inflação corrói
    inflation_indexed: bool = True
    # A renda que sobe com a carreira e a demissão que pesa mais no começo
    career: CareerCurve | None = None
    starting_capital: StartingCapital = StartingCapital.ROOM
    # A profissão só existe na sala que corrige a renda e a despesa pela inflação
    requires_inflation_adjusted: bool = False
    # A profissão só existe na sala com esta expansão ligada
    requires_expansion: Expansion | None = None
    # A profissão só existe na sala que começa a partir deste dia
    min_start_date: date | None = None
    # O múltiplo da renda quando o partido escolhido está fora do governo; nulo quando a
    # renda não depende do partido. `income_multiple` vale para o partido no governo
    outside_multiple: Decimal | None = None
    # A parte da renda que o auxílio paga, em múltiplos do salário no gasto de referência;
    # a demissão não a tira
    benefit_multiple: Decimal = Decimal(0)
    # Quantas vezes o imprevisto de saúde pesa para esta profissão
    health_multiple: Decimal = Decimal(1)
    # A fração que a tarifa social tira da despesa paga todo mês; a meta e os imprevistos
    # ficam pela despesa cheia
    expense_discount: Decimal = Decimal(0)
    # A fração da renda que vem de aluguel, em imóveis que o jogador possui; o resto é
    # salário corrigido pelo IPCA. Zero nas profissões sem imóveis alugados
    rent_share: Decimal = Decimal(0)
    # O reajuste real ao ano que a profissão ganha de base, somado ao da fonte `real_raise`
    base_real_raise: Decimal = Decimal(0)
    # O vínculo de empregado ou de aposentado paga um salário a mais em dezembro
    thirteenth_salary: bool = False


_CLT_RULE = ProfessionRule(
    income_multiple=Decimal(1),
    tax=TaxBase.PERSONAL,
    loss=IncomeLoss.LAYOFF,
    real_raise=RealRaise.GDP_SHARE,
    thirteenth_salary=True,
)

PROFESSIONS: dict[Profession, ProfessionRule] = {
    Profession.CLT: _CLT_RULE,
    Profession.PUBLIC_SERVANT: ProfessionRule(
        income_multiple=Decimal("0.95"),
        tax=TaxBase.PERSONAL,
        real_raise=RealRaise.SERVANTS,
        base_real_raise=Decimal("0.01"),
        thirteenth_salary=True,
    ),
    Profession.ENTREPRENEUR: ProfessionRule(
        income_multiple=Decimal("1.1"),
        tax=TaxBase.CORPORATE,
        driver=IncomeDriver.GDP,
    ),
    Profession.RETIREE: ProfessionRule(
        income_multiple=Decimal("0.95"),
        tax=TaxBase.PERSONAL,
        real_raise=RealRaise.RETIREES,
        health_multiple=Decimal(2),
        thirteenth_salary=True,
    ),
    Profession.WELFARE: ProfessionRule(
        income_multiple=Decimal("0.5"),
        tax=TaxBase.CONSUMPTION,
        loss=IncomeLoss.GIG_LOSS,
        benefit_multiple=Decimal("0.45"),
        expense_discount=Decimal("0.15"),
    ),
    Profession.LANDLORD: ProfessionRule(
        income_multiple=Decimal("1.1"),
        tax=TaxBase.PERSONAL,
        rent_share=Decimal("0.2"),
        min_start_date=IVG_R_START,
    ),
    Profession.EXPORTER: ProfessionRule(
        income_multiple=Decimal("1.05"),
        tax=TaxBase.CORPORATE,
        driver=IncomeDriver.DOLLAR,
    ),
    Profession.BANKER: ProfessionRule(
        income_multiple=Decimal("1.1"),
        tax=TaxBase.PERSONAL,
        loss=IncomeLoss.LAYOFF,
        driver=IncomeDriver.SELIC,
        thirteenth_salary=True,
    ),
    Profession.FREELANCER: ProfessionRule(
        income_multiple=Decimal("1.4"),
        tax=TaxBase.PERSONAL,
        loss=IncomeLoss.NO_CLIENTS,
        inflation_indexed=False,
        requires_inflation_adjusted=True,
    ),
    # O salário fixo; a comissão sobre o volume da sala entra no pagamento do mês seguinte
    Profession.BROKER: ProfessionRule(
        income_multiple=Decimal("1.05"),
        tax=TaxBase.PERSONAL,
    ),
    Profession.HEIR: ProfessionRule(
        income_multiple=Decimal(0),
        tax=TaxBase.PERSONAL,
        starting_capital=StartingCapital.ROOM_PLUS_INHERITANCE,
    ),
    Profession.NEW_GRADUATE: ProfessionRule(
        income_multiple=Decimal("0.85"),
        tax=TaxBase.PERSONAL,
        loss=IncomeLoss.LAYOFF,
        real_raise=RealRaise.GDP_SHARE,
        career=CareerCurve(Decimal("1.3"), years=10, layoff_weight=Decimal(2)),
        starting_capital=StartingCapital.ZERO,
    ),
    # A regra de base do Administrador é a do CLT, o setor onde ele começa; a regra do
    # dia vem do setor que ele trabalha (`LifeBudget.rule`)
    Profession.ADMINISTRATOR: _CLT_RULE,
    # Rende 1,5x com o partido escolhido no governo (presidência ou base) e 0,6x fora dele
    Profession.COMMISSIONED: ProfessionRule(
        income_multiple=Decimal("1.5"),
        tax=TaxBase.PERSONAL,
        requires_expansion=Expansion.GOVERNMENT,
        outside_multiple=Decimal("0.6"),
    ),
    # O salário fixo; a comissão das ofertas e emissões entra pelo caixa, a cada captação
    Profession.OFFERS_BANKER: ProfessionRule(
        income_multiple=Decimal("1.05"),
        tax=TaxBase.PERSONAL,
        loss=IncomeLoss.LAYOFF,
        requires_expansion=Expansion.FUNDS,
        thirteenth_salary=True,
    ),
}


def driver_factor(curve: DriverCurve, value: Decimal) -> Decimal:
    """O quanto a variável move a renda: 1 no valor neutro, limitado pelo piso e pelo teto da curva."""
    factor = max(1 + curve.sensitivity * (value - curve.neutral), curve.floor)
    return factor if curve.ceiling is None else min(factor, curve.ceiling)


def available_professions(
    *,
    inflation_adjusted: bool,
    government_enabled: bool,
    funds_enabled: bool,
    start_date: date,
) -> list[Profession]:
    """As profissões que a sala pode escolher: somem as que exigem a correção pela inflação, uma expansão que a sala não tem ou um início de sala posterior ao dela."""
    expansions = {
        Expansion.GOVERNMENT: government_enabled,
        Expansion.FUNDS: funds_enabled,
    }
    return [
        profession
        for profession, rule in PROFESSIONS.items()
        if (inflation_adjusted or not rule.requires_inflation_adjusted)
        and (rule.requires_expansion is None or expansions[rule.requires_expansion])
        and (rule.min_start_date is None or start_date >= rule.min_start_date)
    ]


def is_party_bound(profession: Profession) -> bool:
    """A renda da profissão segue um partido que o jogador escolhe ao entrar."""
    return PROFESSIONS[profession].outside_multiple is not None


def available_bot_professions(
    *,
    inflation_adjusted: bool,
    government_enabled: bool,
    funds_enabled: bool,
    start_date: date,
) -> list[Profession]:
    """As profissões que o bot pode ter: as da sala, sem as presas a um partido (o bot não escolhe partido)."""
    return [
        profession
        for profession in available_professions(
            inflation_adjusted=inflation_adjusted,
            government_enabled=government_enabled,
            funds_enabled=funds_enabled,
            start_date=start_date,
        )
        if not is_party_bound(profession)
    ]
