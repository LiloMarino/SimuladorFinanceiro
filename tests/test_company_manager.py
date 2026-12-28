"""A decisão do mês do empresário bot: o preço, a produção, a retirada, a fábrica, a dívida,
a abertura de capital e o contrato de fornecimento, nos três estilos."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from backend.core.dto.company import CompanyMonthDTO
from backend.core.enum import CompanySalesLimit, CompanySector
from backend.features.companies import manager
from backend.features.companies.manager import (
    CAUTIOUS,
    MANAGER_STYLES,
    PRICE_FIGHTER,
    QUALITY_BUILDER,
    ManagerRules,
    ManagerState,
    accepts_purchase,
    accepts_supply,
    decide,
    sector_climate,
    unit_cost,
)
from backend.features.companies.market import (
    Economy,
    average_price,
    computer_supply_price,
    factory_capacity,
    factory_wages,
    material_price,
    material_ratio,
)
from backend.features.companies.month import MonthCosts
from backend.features.companies.supply import market_price

RETAIL = CompanySector.RETAIL
EXPORTER = CompanySector.EXPORTER
INDUSTRY = CompanySector.INDUSTRY
CAPITAL = Decimal(50_000)

NORMAL = Economy(
    unemployment=Decimal("0.09"),
    selic=Decimal("0.10"),
    ipca=Decimal("0.05"),
    gdp=Decimal("0.02"),
    dollar=Decimal(5),
    start_dollar=Decimal(5),
)
AVERAGE = average_price(RETAIL, NORMAL)
# Desemprego de 12%: a procura do varejo cai a 80% da normal
BAD_RETAIL = replace(NORMAL, unemployment=Decimal("0.12"))

# Uma regra simples para ler os passos sem os detalhes de cada estilo
PLAIN = ManagerRules(expand_ratio=Decimal(1), expand_after_months=3)


def costs(sector: CompanySector = RETAIL) -> MonthCosts:
    capacity = factory_capacity(sector, CAPITAL, NORMAL.start_dollar)
    return MonthCosts(
        material_ratio=material_ratio(sector),
        material_price=material_price(sector, NORMAL),
        factory_wages=factory_wages(sector, capacity, NORMAL),
        factory_capacity=capacity,
    )


def month(
    produced: int, sold: int, stock: int, price: Decimal = AVERAGE
) -> CompanyMonthDTO:
    zero = Decimal(0)
    return CompanyMonthDTO(
        month=date(2026, 3, 1),
        produced=produced,
        sold=sold,
        stock_units=stock,
        price=price,
        material_cost_per_unit=zero,
        revenue=zero,
        cost_of_goods=zero,
        quality_cost=zero,
        depreciation=zero,
        interest=zero,
        fines=zero,
        severance=zero,
        tax=zero,
        profit=zero,
        cash_change=zero,
        equity=zero,
        payout=zero,
        market_share=zero,
        limit=CompanySalesLimit.DEMAND,
    )


def state(
    sector: CompanySector = RETAIL,
    history: tuple[CompanyMonthDTO, ...] = (),
    cash: Decimal = Decimal(30_000),
    stock: int = 0,
    economy: Economy = NORMAL,
    year_ago: Economy | None = NORMAL,
    **changes: object,
) -> ManagerState:
    base = ManagerState(
        sector=sector,
        economy=economy,
        economy_year_ago=year_ago,
        cash=cash,
        stock_units=stock,
        equity=Decimal(50_000),
        debt=Decimal(0),
        quality=Decimal(1),
        ready_factories=1,
        building_factories=0,
        costs=costs(sector),
        quality_reference=Decimal(1_000),
        factory_cost=Decimal(20_000),
        history=history,
        last_average_price=average_price(sector, economy) if history else None,
        closed_months=len(history),
        yearly_profit=Decimal(10_000),
        shares=CAPITAL,
        listed=False,
        debt_room=Decimal(50_000),
        debt_rate=Decimal("0.12"),
    )
    return replace(base, **changes)


def full_months(
    count: int, price: Decimal = AVERAGE * Decimal("1.25")
) -> tuple[CompanyMonthDTO, ...]:
    capacity = costs().factory_capacity
    return tuple(month(capacity, capacity, 0, price) for _ in range(count))


def test_first_month_starts_at_the_style_price_and_a_full_factory() -> None:
    capacity = costs().factory_capacity
    for rules in MANAGER_STYLES:
        decision = decide(state(), rules)
        assert decision.plan.production == capacity
        assert decision.plan.price == (AVERAGE * rules.start_ratio).quantize(
            Decimal("0.01")
        )
    assert (
        PRICE_FIGHTER.start_ratio < CAUTIOUS.start_ratio < QUALITY_BUILDER.start_ratio
    )


def test_price_rises_when_the_full_factory_sells_out() -> None:
    decision = decide(state(history=full_months(1, AVERAGE)), PLAIN)
    assert decision.plan.price == AVERAGE * Decimal("1.02")


def test_price_falls_with_stock_left_over() -> None:
    capacity = costs().factory_capacity
    history = (month(capacity, 50, 25),)
    decision = decide(state(history=history, stock=25), PLAIN)
    assert decision.plan.price == AVERAGE * Decimal("0.98")


def test_price_holds_with_a_little_stock_left() -> None:
    capacity = costs().factory_capacity
    history = (month(capacity, 50, 15),)
    assert decide(state(history=history, stock=15), PLAIN).plan.price == AVERAGE


def test_where_price_weighs_most_an_idle_factory_lowers_the_price() -> None:
    capacity = costs(EXPORTER).factory_capacity
    average = average_price(EXPORTER, NORMAL)
    history = (month(capacity - 5, capacity - 5, 0, average),)
    exporter = decide(state(EXPORTER, history), PLAIN)
    assert exporter.plan.price == (average * Decimal("0.98")).quantize(Decimal("0.01"))
    # No varejo a unidade a mais quase não paga o material: o preço fica
    capacity = costs().factory_capacity
    history = (month(capacity - 5, capacity - 5, 0),)
    assert decide(state(RETAIL, history), PLAIN).plan.price == AVERAGE


def test_price_never_falls_below_the_unit_cost() -> None:
    floor = unit_cost(costs()) * (1 + PLAIN.min_margin)
    history = (month(100, 100, 90, AVERAGE * Decimal("0.7")),)
    decision = decide(
        state(history=history, stock=90), replace(PLAIN, min_ratio=Decimal("0.5"))
    )
    assert decision.plan.price == floor.quantize(Decimal("0.01"))


def test_production_follows_the_sales_and_the_stock() -> None:
    capacity = costs().factory_capacity
    # Vendeu tudo: a fábrica cheia
    assert decide(state(history=full_months(1)), PLAIN).plan.production == capacity
    # Sobrou estoque: o que vendeu mais um quinto, menos o estoque
    history = (month(capacity, 50, 15),)
    assert decide(state(history=history, stock=15), PLAIN).plan.production == 45


def test_worse_sector_holds_cash_and_produces_only_what_sold() -> None:
    history = (month(costs().factory_capacity, 50, 15),)
    normal = decide(state(history=history, stock=15), PLAIN)
    worse = decide(state(history=history, stock=15, economy=BAD_RETAIL), PLAIN)
    assert normal.plan.payout == 1
    assert worse.plan.payout == 0
    assert worse.plan.production == 35


def test_worse_sector_still_grows_when_the_stock_sold_out() -> None:
    # Vendeu as 50 que tinha, sem sobra: produzir só 50 prenderia a venda nesse volume
    history = (month(50, 50, 0),)
    worse = decide(state(history=history, economy=BAD_RETAIL), PLAIN)
    assert worse.plan.payout == 0
    assert worse.plan.production == 60


def test_demand_falling_in_the_year_counts_as_worse() -> None:
    # Desemprego de 9% hoje e de 7% um ano atrás: a procura caiu de 105% para 95%
    year_ago = replace(NORMAL, unemployment=Decimal("0.07"))
    history = (month(costs().factory_capacity, 50, 15),)
    decision = decide(state(history=history, stock=15, year_ago=year_ago), PLAIN)
    assert decision.plan.payout == 0


def test_payout_waits_for_the_cash_reserve() -> None:
    history = (month(costs().factory_capacity, 50, 15),)
    assert (
        decide(state(history=history, stock=15, cash=Decimal(100)), PLAIN).plan.payout
        == 0
    )


def test_exporter_climate_is_the_real_dollar() -> None:
    weak = replace(NORMAL, dollar=Decimal(4), price_index=Decimal("1.1"))
    assert sector_climate(EXPORTER, weak) == Decimal(4) / 5 / Decimal("1.1")


def test_new_factory_only_with_the_current_one_full_for_months() -> None:
    rich = Decimal(40_000)
    assert decide(state(history=full_months(3), cash=rich), PLAIN).open_factory
    assert not decide(state(history=full_months(2), cash=rich), PLAIN).open_factory
    # Com fábrica em obra, espera
    building = state(history=full_months(3), cash=rich, building_factories=1)
    assert not decide(building, PLAIN).open_factory


def test_new_factory_needs_demand_to_fill_it() -> None:
    # Vendendo tudo a 2% acima do médio, a procura ao preço médio não enche duas fábricas
    history = full_months(3, AVERAGE)
    rules = replace(PLAIN, price_step=Decimal(0))
    assert not decide(state(history=history, cash=Decimal(40_000)), rules).open_factory


def test_new_factory_waits_when_the_sector_gets_worse() -> None:
    worse = state(history=full_months(3), cash=Decimal(40_000), economy=BAD_RETAIL)
    assert not decide(worse, PLAIN).open_factory


def test_styles_pay_the_factory_from_cash_debt_or_partners() -> None:
    # Com R$ 12 mil, o caixa não paga a fábrica e guarda a reserva
    history = full_months(12, AVERAGE * Decimal("1.3"))
    poor = Decimal(12_000)
    fighter = decide(
        state(history=history, cash=poor), replace(PRICE_FIGHTER, expand_after_months=3)
    )
    assert fighter.open_factory
    assert fighter.debenture > 0
    quality = decide(state(history=history, cash=poor), QUALITY_BUILDER)
    assert not quality.open_factory
    assert quality.offer == (
        CAPITAL * Decimal("0.4") / Decimal("0.6")
    ).to_integral_value(rounding="ROUND_FLOOR")
    cautious = decide(state(history=history, cash=poor), CAUTIOUS)
    assert not cautious.open_factory
    assert cautious.debenture == 0 and cautious.offer == 0


def test_debt_stays_within_the_leverage_and_the_rate() -> None:
    history = full_months(12, AVERAGE * Decimal("1.3"))
    rules = replace(PRICE_FIGHTER, expand_after_months=3)
    cash = Decimal(12_000)
    assert decide(state(history=history, cash=cash), rules).debenture > 0
    dear = decide(state(history=history, cash=cash, debt_rate=Decimal("0.25")), rules)
    assert dear.debenture == 0 and not dear.open_factory
    owing = decide(state(history=history, cash=cash, debt=Decimal(20_000)), rules)
    assert owing.debenture == 0


def test_listed_company_or_one_without_a_year_of_profit_does_not_open_capital() -> None:
    history = full_months(12, AVERAGE * Decimal("1.3"))
    listed = decide(
        state(history=history, cash=Decimal(5_000), listed=True), QUALITY_BUILDER
    )
    assert listed.offer == 0
    loss = decide(
        state(history=history, cash=Decimal(5_000), yearly_profit=Decimal(-1)),
        QUALITY_BUILDER,
    )
    assert loss.offer == 0


def test_factory_closes_when_the_sales_fit_in_the_others() -> None:
    capacity = costs().factory_capacity
    idle = tuple(month(capacity, int(capacity * 0.8), capacity) for _ in range(6))
    assert decide(
        state(history=idle, ready_factories=2, stock=capacity), PLAIN
    ).close_factory
    busy = tuple(month(capacity, int(capacity * 0.9), capacity) for _ in range(6))
    assert not decide(
        state(history=busy, ready_factories=2, stock=capacity), PLAIN
    ).close_factory
    assert not decide(state(history=idle, stock=capacity), PLAIN).close_factory


def test_quality_budget_is_the_sector_start_times_the_style() -> None:
    for rules in MANAGER_STYLES:
        budget = decide(state(), rules).plan.quality_budget
        expected = Decimal(1_000) * manager.SECTOR_QUALITY[RETAIL] * rules.quality_share
        assert budget == expected.quantize(Decimal("0.01"))
    assert (
        PRICE_FIGHTER.quality_share
        < CAUTIOUS.quality_share
        < QUALITY_BUILDER.quality_share
    )


def test_buyer_takes_a_contract_cheaper_than_the_computer() -> None:
    capacity = costs().factory_capacity
    need = int(material_ratio(RETAIL) * capacity)
    computer = computer_supply_price(NORMAL)
    assert accepts_purchase(RETAIL, computer - 1, need, capacity, NORMAL)
    assert not accepts_purchase(RETAIL, computer, need, capacity, NORMAL)
    assert not accepts_purchase(RETAIL, computer - 1, need + 1, capacity, NORMAL)


def test_supplier_takes_a_contract_paying_the_market() -> None:
    price = market_price(NORMAL)
    assert accepts_supply(price, 100, 100, NORMAL)
    assert not accepts_supply(price - 1, 100, 100, NORMAL)
    assert not accepts_supply(price, 101, 100, NORMAL)


def test_every_style_rolls_the_debt_the_cash_does_not_pay() -> None:
    history = (month(costs().factory_capacity, 50, 15),)
    for rules in MANAGER_STYLES:
        due = state(
            history=history, stock=15, cash=Decimal(15_000), debt=Decimal(20_000)
        )
        decision = decide(replace(due, debt_due=Decimal(20_000)), rules)
        spare = max(
            Decimal(0), Decimal(15_000) - rules.cash_months * manager.month_costs(due)
        )
        assert decision.debenture == (Decimal(20_000) - spare).quantize(Decimal("0.01"))
    # Com caixa para o vencimento, nada a rolar; sem espaço na dívida, também não
    paid = state(history=history, stock=15, cash=Decimal(60_000))
    assert decide(replace(paid, debt_due=Decimal(20_000)), CAUTIOUS).debenture == 0
    full = state(history=history, stock=15, cash=Decimal(15_000), debt_room=Decimal(0))
    assert decide(replace(full, debt_due=Decimal(20_000)), CAUTIOUS).debenture == 0
