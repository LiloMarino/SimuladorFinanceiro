from dataclasses import dataclass
from datetime import date
from decimal import ROUND_FLOOR, Decimal
from typing import Protocol

from backend.core.enum import (
    FundAudience,
    FundAudienceDrag,
    FundInvestorGroup,
    FundRiskType,
)

# O maior preço de uma compra automática de cota, em múltiplo do patrimônio por cota (P/VP)
MAX_PREMIUM = 1.2

# O prêmio da cota é duas vezes o desempenho sobre o CDI, limitado a esta fração do PL por cota
PREMIUM_LEVERAGE = 2
PREMIUM_LIMIT = 0.20

# O desempenho sobre o CDI que a tela supõe para a gestora que ainda não foi ao mercado
ASSUMED_PERFORMANCE = 0.05

# Os meses fechados de rendimento que o público de renda olha, e o mínimo para ele julgar
INCOME_WINDOW_MONTHS = 12
INCOME_MIN_MONTHS = 3

# A parte do público de renda no dinheiro: (SELIC ao ano, parte) nas duas pontas, linear entre elas
LOW_SELIC = (0.02, 0.65)
HIGH_SELIC = (0.14, 0.35)

# O maior fator que um público dá a uma gestora
BEST_FACTOR = 1.5

# As casas com que a soma das cotas pedidas é lida antes de arredondar para baixo
_QUOTA_PRECISION = Decimal("0.000001")


@dataclass(frozen=True)
class InvestorGroup:
    """Um grupo do dinheiro dos investidores: o público, a fração do dinheiro dele que o grupo é e os tipos de gestora que aceita."""

    audience: FundAudience
    audience_part: Decimal
    risk_types: tuple[FundRiskType, ...]


# Quanto mais a gestora pode alavancar, menos gente de renda aceita comprar dela
INVESTOR_GROUPS: dict[FundInvestorGroup, InvestorGroup] = {
    FundInvestorGroup.GROWTH: InvestorGroup(
        FundAudience.GROWTH, Decimal(1), tuple(FundRiskType)
    ),
    FundInvestorGroup.INCOME_ANY: InvestorGroup(
        FundAudience.INCOME, Decimal("0.5"), tuple(FundRiskType)
    ),
    FundInvestorGroup.INCOME_STOCK: InvestorGroup(
        FundAudience.INCOME,
        Decimal("0.25"),
        (FundRiskType.CONSERVATIVE, FundRiskType.STOCK),
    ),
    FundInvestorGroup.INCOME_CONSERVATIVE: InvestorGroup(
        FundAudience.INCOME, Decimal("0.25"), (FundRiskType.CONSERVATIVE,)
    ),
}


def income_share(selic: float) -> float:
    """A parte do público de renda no dinheiro com a SELIC `selic` ao ano; o resto é do de crescimento."""
    (low, most), (high, least) = LOW_SELIC, HIGH_SELIC
    position = max(0.0, min(1.0, (selic - low) / (high - low)))
    return most + (least - most) * position


def group_weights(income: float) -> dict[FundInvestorGroup, Decimal]:
    """A fração de todo o dinheiro que é de cada grupo, com a parte `income` do público de renda; a soma é 1."""
    share = Decimal(str(round(income, 6)))
    return {
        group: profile.audience_part
        * (share if profile.audience is FundAudience.INCOME else 1 - share)
        for group, profile in INVESTOR_GROUPS.items()
    }


def reached_groups(risk_type: FundRiskType) -> list[FundInvestorGroup]:
    """Os grupos que compram de uma gestora do tipo."""
    return [
        group
        for group, profile in INVESTOR_GROUPS.items()
        if risk_type in profile.risk_types
    ]


def income_reach(risk_type: FundRiskType) -> float:
    """A fração do dinheiro de quem busca renda que o tipo alcança."""
    return float(
        sum(
            (
                INVESTOR_GROUPS[group].audience_part
                for group in reached_groups(risk_type)
                if INVESTOR_GROUPS[group].audience is FundAudience.INCOME
            ),
            Decimal(0),
        )
    )


def share_of_cap(fee: Decimal, cap: Decimal) -> float:
    """A taxa em fração do teto da sala, até 1; com o teto zero, 0."""
    return min(1.0, float(fee / cap)) if cap > 0 else 0.0


@dataclass(frozen=True)
class IncomeRecord:
    """O rendimento pago nos meses fechados que o público de renda olha."""

    months: int = 0
    paid_months: int = 0
    # O pago por cota no período sobre o PL por cota de hoje
    paid_yield: float = 0.0
    # O CDI acumulado no mesmo período, em fração
    cdi: float = 0.0

    @property
    def judged(self) -> bool:
        return self.months >= INCOME_MIN_MONTHS

    @property
    def yield_ratio(self) -> float:
        """O rendimento sobre o CDI do período, até 1; com o CDI zero, 1 se pagou algo."""
        if self.cdi <= 0:
            return 1.0 if self.paid_yield > 0 else 0.0
        return min(1.0, self.paid_yield / self.cdi)

    @property
    def regularity(self) -> float:
        """A fração dos meses fechados que pagaram."""
        return self.paid_months / self.months if self.months else 0.0

    @property
    def factor(self) -> float:
        """O fator do público de renda, de 0,5 a 1,5; 1 até haver meses para julgar."""
        if not self.judged:
            return 1.0
        return 0.5 + self.yield_ratio * self.regularity


@dataclass(frozen=True)
class GrowthCosts:
    """O que a gestora cobra e distribui hoje, de 0 a 1: cada taxa em fração do teto da sala e a parte do lucro distribuída."""

    management_fee: float
    performance_fee: float
    distribution: float

    @property
    def factor(self) -> float:
        """O fator do público de crescimento, de 0,5 a 1,5."""
        return (
            BEST_FACTOR
            - (self.management_fee + self.performance_fee + self.distribution) / 3
        )


@dataclass(frozen=True)
class FundAudiences:
    """Os dois públicos da sobra de uma emissão: a parte de cada um no dinheiro, o fator com que cada um vê a gestora e o tipo dela."""

    income_share: float
    income: IncomeRecord
    costs: GrowthCosts
    # O tipo decide quais grupos do dinheiro a gestora alcança
    risk_type: FundRiskType = FundRiskType.CONSERVATIVE

    def factor(self, audience: FundAudience) -> float:
        if audience is FundAudience.INCOME:
            return self.income.factor
        return self.costs.factor

    def drag(self, audience: FundAudience) -> FundAudienceDrag:
        """O que mais baixa o fator de `audience`; no empate entre os custos, a administração e depois a performance."""
        if audience is FundAudience.GROWTH:
            costs = (
                (self.costs.management_fee, FundAudienceDrag.MANAGEMENT_FEE),
                (self.costs.performance_fee, FundAudienceDrag.PERFORMANCE_FEE),
                (self.costs.distribution, FundAudienceDrag.DISTRIBUTION),
            )
            return max(costs, key=lambda cost: cost[0])[1]
        if not self.income.judged:
            return FundAudienceDrag.SHORT_HISTORY
        if self.income.regularity < 1 and (
            self.income.regularity <= self.income.yield_ratio
        ):
            return FundAudienceDrag.MISSED_MONTHS
        return FundAudienceDrag.LOW_YIELD


# O dinheiro meio a meio e os dois fatores em 1: cada público compra pela atratividade pura
NEUTRAL_AUDIENCES = FundAudiences(0.5, IncomeRecord(), GrowthCosts(0.5, 0.5, 0.5))


class QuotaRecords(Protocol):
    """O que o motor lê das gestoras para tratar a cota como um ativo que paga provento."""

    def paid_per_quota(self, after: date, until: date) -> dict[int, Decimal]:
        """O rendimento pago por cota, em reais da partida, de cada cota (por id do ativo) depois de `after` até `until`."""
        ...

    def listed_on(self, ticker: str) -> date | None:
        """O dia em que a cota foi listada; nulo sem listagem."""
        ...


@dataclass(frozen=True)
class FundReference:
    """O que a estratégia e o runner sabem de uma cota de gestora listada, no pregão de hoje."""

    # O patrimônio líquido por cota do dia
    nav: float
    # O retorno da cota menos o do CDI na janela de pregões, em fração (0,03 é 3 pontos acima)
    performance: float
    # O preço da venda do emissor (oferta de abertura ou sobra da emissão); nulo sem venda aberta
    fixed_price: float | None
    # Se hoje é o último pregão da janela do preço fixo
    fixed_price_last_session: bool
    # A média dos fechamentos da cota nos 20 pregões antes do anúncio da emissão; nulo = sem ágio
    book_price: float | None = None
    # Os públicos da sobra, com a SELIC, as taxas e os rendimentos de hoje
    audiences: FundAudiences = NEUTRAL_AUDIENCES

    @property
    def premium(self) -> float:
        """O ágio da cota: o preço da foto sobre o PL por cota do dia, menos 1 (0,10 é 10% de ágio)."""
        if self.book_price is None or self.nav <= 0:
            return 0.0
        return self.book_price / self.nav - 1

    def interest(self, audience: FundAudience) -> float:
        """A fração, de 0 a 1, da parte dele que o público compra hoje: a atratividade vezes o fator dele, sobre `PREMIUM_LIMIT`."""
        return min(
            1.0,
            maker_attractiveness(self)
            * self.audiences.factor(audience)
            / PREMIUM_LIMIT,
        )

    @property
    def attracts(self) -> list[FundAudience]:
        """Os públicos de maior fator: um, os dois no empate, nenhum sem desempenho acima do CDI."""
        if self.performance <= 0:
            return []
        factors = {
            audience: round(self.audiences.factor(audience), 6)
            for audience in FundAudience
        }
        best = max(factors.values())
        return [audience for audience, factor in factors.items() if factor == best]


def price_ceiling(nav: float) -> float:
    """O preço máximo de compra automática da cota: `MAX_PREMIUM` vezes o patrimônio por cota."""
    return round(nav * MAX_PREMIUM, 2)


def performance_premium(performance: float) -> float:
    """O prêmio que o desempenho sobre o CDI dá à cota, em fração do PL por cota, entre -`PREMIUM_LIMIT` e +`PREMIUM_LIMIT`."""
    return max(-PREMIUM_LIMIT, min(PREMIUM_LIMIT, PREMIUM_LEVERAGE * performance))


def maker_attractiveness(fund: FundReference) -> float:
    """O quanto a cota atrai o formador de mercado na sobra da emissão: o maior entre o prêmio do desempenho e o ágio; zero sem desempenho acima do CDI."""
    if fund.performance <= 0:
        return 0.0
    return max(performance_premium(fund.performance), fund.premium)


def maker_demand(
    leftover: Decimal, fund: FundReference
) -> dict[FundInvestorGroup, Decimal]:
    """As cotas da sobra, com fração, que cada grupo alcançado pela gestora pede ao formador de mercado.

    Cada um leva a parte dele no dinheiro vezes o interesse do público dele.
    """
    if leftover <= 0:
        return {}
    audiences = fund.audiences
    weights = group_weights(audiences.income_share)
    return {
        group: leftover
        * weights[group]
        * Decimal(str(fund.interest(INVESTOR_GROUPS[group].audience)))
        for group in reached_groups(audiences.risk_type)
    }


def whole_quotas(quotas: Decimal) -> Decimal:
    """As cotas inteiras de um pedido com fração, para baixo."""
    return quotas.quantize(_QUOTA_PRECISION).to_integral_value(rounding=ROUND_FLOOR)


def maker_leftover(leftover: Decimal, fund: FundReference) -> Decimal:
    """As cotas da sobra que o formador de mercado compra quando o dinheiro não limita."""
    return whole_quotas(sum(maker_demand(leftover, fund).values(), Decimal(0)))
