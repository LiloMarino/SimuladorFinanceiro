"""
A empresa de jogador da calibração: a economia mês a mês, as políticas de quem toca a
empresa e a conta de 10 anos com as funções de `backend/features/companies/`. O roteiro que
roda os futuros e lê o resultado é `scripts/calibrate_companies.py`.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from statistics import median

import numpy as np

from backend.core.dto.company import CompanyPlanDTO
from backend.core.enum import CompanySector
from backend.core.money import CENT
from backend.features.companies import market
from backend.features.companies.month import (
    CompanyState,
    Delivery,
    Factory,
    MonthCharges,
    MonthClose,
    MonthCosts,
    Production,
    Sale,
    close_month,
    open_factory,
    produce,
    sales_limit,
    sell,
)
from backend.features.companies.rules import (
    CONTRACT_MONTHS,
    FACTORY_BUILD_MONTHS,
    FACTORY_COST_SHARE,
    SECTORS,
)
from backend.features.companies.supply import Contract, market_price, settle

YEARS = 10
MONTHS = 12 * YEARS
ROOM = Decimal(40_000)
CAPITAL = Decimal(5_000)
CHECK_SEED_OFFSET = 1000
GROUPS = ("ajuste", "conferencia")
GROUP_LABELS = {"ajuste": "Futuros de ajuste", "conferencia": "Futuros de conferência"}
RECESSION_DEMAND = 0.85
START = date(2026, 1, 1)

# ----------------------------------------------------------------------
# A economia


@dataclass(frozen=True)
class Future:
    """A economia mês a mês, em fração ao ano; `ipca` e `gdp` são de 12 meses."""

    name: str
    group: str
    selic: list[float]
    ipca: list[float]
    gdp: list[float]
    unemployment: list[float]
    dollar: list[float]


def synthetic_future(seed: int, group: str) -> Future:
    """Um ciclo sorteado: a SELIC e o IPCA voltam ao normal devagar, o PIB anda até um alvo
    que o juro real e os choques movem, com uma recessão a cada cinco anos em média, o
    desemprego segue o PIB pela lei de Okun e o dólar anda ao acaso com a inflação."""
    rng = np.random.default_rng(seed)
    selic, ipca, gdp, unemployment, dollar = 0.105, 0.045, 0.02, 0.08, 5.0
    shock = 0
    rows: list[tuple[float, ...]] = []
    for _ in range(MONTHS):
        rows.append((selic, ipca, gdp, unemployment, dollar))
        if shock == 0 and rng.random() < 1 / 60:
            shock = int(rng.integers(9, 21))
        aim = 0.02 - 0.4 * (selic - ipca - 0.05) + rng.normal(0, 0.01)
        if shock:
            aim -= 0.07
            shock -= 1
        gdp = min(0.08, max(-0.06, gdp + 0.25 * (aim - gdp)))
        unemployment += -0.5 * (gdp - 0.02) / 12 + 0.02 * (0.09 - unemployment)
        unemployment = min(0.18, max(0.04, unemployment))
        ipca += 0.06 * (0.045 - ipca) + 0.004 * (gdp - 0.02) + rng.normal(0, 0.003)
        ipca = max(0.0, ipca)
        selic += 0.06 * (0.05 + ipca + 0.5 * (ipca - 0.045) - selic) + rng.normal(
            0, 0.004
        )
        selic = max(0.02, selic)
        dollar *= math.exp(rng.normal((ipca - 0.025) / 12, 0.15 / math.sqrt(12)))
    columns = [list(column) for column in zip(*rows, strict=True)]
    return Future(f"sintético {seed}", group, *columns)


def economies(future: Future) -> list[market.Economy]:
    """O mês a mês do futuro com o IPCA e o PIB real acumulados desde a data-base."""
    price, real = 1.0, 1.0
    months: list[market.Economy] = []
    for m in range(MONTHS):
        months.append(
            market.Economy(
                unemployment=_d(future.unemployment[m]),
                selic=_d(future.selic[m]),
                ipca=_d(future.ipca[m]),
                gdp=_d(future.gdp[m]),
                dollar=_d(future.dollar[m]),
                start_dollar=_d(future.dollar[0]),
                price_index=_d(price),
                real_index=_d(real),
            )
        )
        price *= (1 + future.ipca[m]) ** (1 / 12)
        real *= (1 + future.gdp[m]) ** (1 / 12)
    return months


def _d(value: float) -> Decimal:
    return Decimal(str(round(value, 8)))


# ----------------------------------------------------------------------
# A empresa


@dataclass(frozen=True)
class Memory:
    """O que a política lembra do mês anterior."""

    price_ratio: float = 1.0
    sold: int = 0
    # O estoque que sobrou depois da venda, e se a fábrica produziu tudo o que podia
    leftover: int = 0
    full: bool = False


@dataclass(frozen=True)
class Decision:
    plan: CompanyPlanDTO
    memory: Memory
    open_factory: bool = False


type Policy = Callable[[CompanyState, Memory, "Context"], Decision]


@dataclass(frozen=True)
class Context:
    sector: CompanySector
    economy: market.Economy
    capacity: int
    reference: Decimal
    month_costs: Decimal
    factory_cost: Decimal


def _plan(
    price: Decimal, production: int, quality: Decimal, payout: float
) -> CompanyPlanDTO:
    return CompanyPlanDTO(
        price=max(CENT, price.quantize(CENT)),
        production=max(0, production),
        quality_budget=quality.quantize(CENT),
        payout=Decimal(str(payout)),
    )


def careful(
    quality_share: float = 1.0, builds: bool = False, step: float = 0.02
) -> Policy:
    """A empresa bem cuidada: com a fábrica cheia e quase nada sobrando, sobe o preço; com
    muito estoque parado, baixa. Produz o que vendeu mais um quinto, gasta a qualidade de
    referência e tira o lucro quando o caixa cobre dois meses de custo."""

    def decide(state: CompanyState, memory: Memory, c: Context) -> Decision:
        ratio = memory.price_ratio
        sold_out = memory.leftover <= memory.sold // 10
        if memory.sold and sold_out and memory.full:
            ratio *= 1 + step
        elif memory.sold and memory.leftover > (2 * memory.sold) // 5:
            ratio *= 1 - step
        ratio = min(1.5, max(0.7, ratio))
        if not memory.sold or sold_out:
            production = c.capacity
        else:
            production = memory.sold + memory.sold // 5 - state.stock_units
        production = min(c.capacity, production)
        average = market.average_price(c.sector, c.economy)
        buffer = 2 * c.month_costs
        payout = 1.0 if state.cash > buffer else 0.0
        opens = builds and state.cash > c.factory_cost + buffer
        if builds:
            payout = 0.0
        return Decision(
            _plan(
                average * _d(ratio), production, c.reference * _d(quality_share), payout
            ),
            replace(memory, price_ratio=ratio, full=production >= c.capacity),
            opens,
        )

    return decide


def fixed_price(ratio: float) -> Policy:
    """O cuidadoso com o preço preso a uma fração do preço médio."""
    base = careful()

    def decide(state: CompanyState, memory: Memory, c: Context) -> Decision:
        decision = base(state, memory, c)
        price = market.average_price(c.sector, c.economy) * _d(ratio)
        plan = decision.plan.model_copy(update={"price": price.quantize(CENT)})
        return replace(decision, plan=plan)

    return decide


POLICIES: dict[str, Policy] = {
    "cuidadoso": careful(),
    "preço no chão": fixed_price(0.7),
    "preço no teto": fixed_price(1.3),
    "qualidade zero": careful(quality_share=0.0),
    "só fábrica": careful(builds=True),
}
CAREFUL = "cuidadoso"


@dataclass(frozen=True)
class Run:
    """Uma empresa do começo ao fim de um futuro."""

    roe: list[float]
    climates: list[str]
    wealth: float
    # O que ela e a parceira ganham juntas, e a margem do computador nas mesmas unidades
    pair_gain: float = 0.0
    supplier_margin: float = 0.0


def climate(sector: CompanySector, months: list[market.Economy]) -> str:
    if sector is CompanySector.EXPORTER:
        real_dollar = [float(e.dollar / e.start_dollar / e.price_index) for e in months]
        return "recessao" if np.mean(real_dollar) <= RECESSION_DEMAND else "normal"
    demand = [float(market.demand_factor(sector, e)) for e in months]
    return "recessao" if np.mean(demand) <= RECESSION_DEMAND else "normal"


def _month_date(m: int) -> date:
    return date(START.year + m // 12, m % 12 + 1, 1)


class Company:
    """Uma empresa andando mês a mês, com a política e o que ela lembra."""

    def __init__(
        self, sector: CompanySector, policy: Policy, start_dollar: Decimal
    ) -> None:
        self.sector = sector
        self.policy = policy
        self.capacity = market.factory_capacity(sector, CAPITAL, start_dollar)
        cost = FACTORY_COST_SHARE * CAPITAL
        first = Factory(1, START, START, cost, cost)
        self.state = CompanyState(cash=CAPITAL - cost, factories=(first,))
        self.opening = self.state
        self.memory = Memory()
        self.payouts = Decimal(0)
        self.decision: Decision | None = None
        self.production: Production | None = None
        self.reference = Decimal(0)
        self.supplied = Sale()

    def costs(self, economy: market.Economy) -> MonthCosts:
        return MonthCosts(
            material_ratio=market.material_ratio(self.sector),
            material_price=market.material_price(self.sector, economy),
            factory_wages=market.factory_wages(self.sector, self.capacity, economy),
            factory_capacity=self.capacity,
        )

    def begin_month(self) -> None:
        self.opening = self.state
        self.supplied = Sale()

    def supply(self, units: int, price: Decimal) -> None:
        """Entrega ao comprador do contrato, do estoque, antes de produzir."""
        self.state, self.supplied = sell(self.state, units, price)

    def start_month(
        self, m: int, economy: market.Economy, deliveries: list[Delivery]
    ) -> None:
        on = _month_date(m)
        costs = self.costs(economy)
        ready = len(self.state.ready_factories(on))
        capacity = ready * self.capacity
        reference = market.quality_reference(
            self.sector, max(capacity, self.capacity), economy
        )
        material = costs.material_price * costs.material_ratio * capacity
        month_costs = costs.factory_wages * ready + material
        cost = market.factory_cost(CAPITAL, economy)
        context = Context(self.sector, economy, capacity, reference, month_costs, cost)
        self.decision = self.policy(self.state, self.memory, context)
        if self.decision.open_factory:
            ready_on = _month_date(m + FACTORY_BUILD_MONTHS)
            self.state = open_factory(
                self.state, len(self.state.factories) + 1, on, ready_on, cost
            )
        self.reference = reference
        self.state, self.production = produce(
            self.state, self.decision.plan, costs, on, deliveries
        )

    def finish_month(
        self, m: int, sold_units: int, total: int, charges: MonthCharges
    ) -> MonthClose:
        assert self.decision is not None and self.production is not None
        offered = self.state.stock_units
        self.state, sale = sell(self.state, sold_units, self.decision.plan.price)
        sale = sale + self.supplied
        target = market.quality_target(
            self.decision.plan.quality_budget, self.reference
        )
        close = close_month(
            self.opening,
            self.state,
            self.decision.plan,
            self.production,
            sale,
            _month_date(m),
            target,
            charges,
            market.market_share(sold_units, total),
            sales_limit(self.production, offered, sold_units),
        )
        identity = close.state.equity - self.opening.equity
        assert abs(identity - (close.month.profit - close.payout)) < Decimal("0.01")
        self.state = close.state
        self.payouts += close.payout
        self.memory = replace(
            self.decision.memory,
            sold=sold_units,
            leftover=self.state.stock_units,
        )
        return close

    def offer(self, economy: market.Economy) -> market.Offer:
        assert self.decision is not None
        average = market.average_price(self.sector, economy)
        w = market.weight(
            self.sector, self.state.quality, self.decision.plan.price, average
        )
        return market.Offer(w, self.state.stock_units)


def simulate(sector: CompanySector, policy: Policy, future: Future) -> Run:
    """Uma empresa sozinha no setor, contra os concorrentes do computador."""
    months = economies(future)
    company = Company(sector, policy, months[0].start_dollar)
    roe: list[float] = []
    climates: list[str] = []
    year_profit = Decimal(0)
    year_equity = company.state.equity
    for m, economy in enumerate(months):
        company.begin_month()
        company.start_month(m, economy, [])
        units = market.market_units(sector, ROOM, economy)
        sold = market.share_sales(units, [company.offer(economy)])[0]
        close = company.finish_month(m, sold, units, MonthCharges())
        year_profit += close.month.profit
        if m % 12 == 11:
            roe.append(float(year_profit / year_equity) if year_equity > 0 else -1.0)
            climates.append(climate(sector, months[m - 11 : m + 1]))
            year_profit = Decimal(0)
            year_equity = company.state.equity
    return Run(roe, climates, float(company.state.equity + company.payouts))


def industry_unit_cost(economy: market.Economy) -> Decimal:
    """O custo de uma unidade da indústria com a fábrica cheia: o material e a folha."""
    rule = SECTORS[CompanySector.INDUSTRY]
    price = market.cost_price(CompanySector.INDUSTRY, economy)
    return (rule.material_share + rule.wage_share) * price


def simulate_pair(future: Future, contracted: bool) -> tuple[float, int, float]:
    """A indústria e o varejo, cuidadosos, com ou sem contrato renovado a cada 6 meses ao
    preço de mercado. Devolve o lucro somado, as unidades entregues e a margem que o
    fornecedor do computador cobraria por elas."""
    months = economies(future)
    dollar = months[0].start_dollar
    industry = Company(CompanySector.INDUSTRY, careful(), dollar)
    retail = Company(CompanySector.RETAIL, careful(), dollar)
    total = Decimal(0)
    delivered = 0
    margin = Decimal(0)
    contract: Contract | None = None
    for m, economy in enumerate(months):
        industry.begin_month()
        retail.begin_month()
        deliveries: list[Delivery] = []
        fine = Decimal(0)
        if contracted:
            if contract is None or contract.months_left == 0:
                need = market.material_ratio(CompanySector.RETAIL) * retail.capacity
                contract = Contract(
                    int(need / 2), market_price(economy), CONTRACT_MONTHS
                )
            settlement = settle(contract, industry.state.stock_units, retail.state.cash)
            contract = settlement.contract
            industry.supply(settlement.delivered, contract.price)
            deliveries = [Delivery(settlement.delivered, contract.price)]
            fine = settlement.fine - settlement.buyer_fine
            delivered += settlement.delivered
            margin += settlement.delivered * (
                market.computer_supply_price(economy) - industry_unit_cost(economy)
            )
        industry.start_month(m, economy, [])
        retail.start_month(m, economy, deliveries)
        for company, fines in ((industry, fine), (retail, -fine)):
            units = market.market_units(company.sector, ROOM, economy)
            sold = market.share_sales(units, [company.offer(economy)])[0]
            close = company.finish_month(m, sold, units, MonthCharges(fines=fines))
            total += close.month.profit
    return float(total), delivered, float(margin)


@dataclass(frozen=True)
class FutureResult:
    """As contas de um futuro: cada setor com cada política, e o par do contrato."""

    group: str
    runs: dict[tuple[CompanySector, str], Run]
    # O ganho do par com o contrato, a margem do fornecedor e as unidades entregues
    pair: tuple[float, float, int]


def run_future(future: Future) -> FutureResult:
    """Todas as contas de um futuro: cada setor com cada política, e o par do contrato."""
    runs = {
        (sector, name): simulate(sector, policy, future)
        for sector in CompanySector
        for name, policy in POLICIES.items()
    }
    with_contract, units, margin = simulate_pair(future, contracted=True)
    without, _, _ = simulate_pair(future, contracted=False)
    return FutureResult(future.group, runs, (with_contract - without, margin, units))


def percentiles(values: list[float]) -> str:
    if not values:
        return "-"
    low, mid, high = np.percentile(values, [10, 50, 90])
    return f"{mid:6.1%} ({low:6.1%}; {high:6.1%})"


def report(results: list[FutureResult], group: str) -> None:
    chosen = [r for r in results if r.group == group]
    print(f"\n{GROUP_LABELS[group]}: {len(chosen)} futuros de {YEARS} anos")
    print(f"  sala de R$ {ROOM // 1000} mil, capital de R$ {CAPITAL // 1000} mil")
    print(
        f"  {'':<14} {'retorno em ano normal':<28} {'em recessão do setor':<28}"
        f"{'anos de recessão no prejuízo'}"
    )
    for sector in CompanySector:
        normal: list[float] = []
        bad: list[float] = []
        for result in chosen:
            run = result.runs[(sector, CAREFUL)]
            for roe, kind in zip(run.roe, run.climates, strict=True):
                (bad if kind == "recessao" else normal).append(roe)
        losses = sum(value < 0 for value in bad)
        print(
            f"  {sector.name:<14} {percentiles(normal):<28} {percentiles(bad):<28}"
            f"{losses} de {len(bad)}"
        )
    print(f"\n  {'plano fixo':<16}" + "".join(f"{s.name:>12}" for s in CompanySector))
    for name in POLICIES:
        if name == CAREFUL:
            continue
        wins = []
        for sector in CompanySector:
            beat = sum(
                r.runs[(sector, name)].wealth > r.runs[(sector, CAREFUL)].wealth
                for r in chosen
            )
            wins.append(f"{beat / len(chosen):>12.0%}")
        print(f"  {name:<16}" + "".join(wins))
    ratios = [
        gain / margin for gain, margin, _ in (r.pair for r in chosen) if margin > 0
    ]
    if ratios:
        print(
            "\n  contrato entre a indústria e o varejo: ganho sobre a margem do "
            f"computador, mediana {median(ratios):.2f}, maior {max(ratios):.2f}"
        )
