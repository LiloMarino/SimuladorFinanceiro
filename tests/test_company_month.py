"""A conta do mês de uma empresa: a produção, o estoque pelo custo médio, a venda dividida
pelo mercado do setor e o contrato de fornecimento."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core.dto.company import CompanyPlanDTO
from backend.core.enum import CompanySalesLimit, CompanySector
from backend.features.companies.market import (
    Economy,
    Offer,
    average_price,
    computer_supply_price,
    demand_factor,
    factory_capacity,
    factory_wages,
    market_units,
    material_price,
    material_ratio,
    quality_target,
    share_sales,
    step_quality,
    weight,
)
from backend.features.companies.month import (
    CompanyState,
    Delivery,
    Factory,
    MonthCharges,
    MonthCosts,
    close_factory,
    close_month,
    open_factory,
    produce,
    sales_limit,
    sell,
)
from backend.features.companies.rules import (
    COMPUTER_WEIGHT,
    FACTORY_LIFE_MONTHS,
    MAX_DEMAND,
    MIN_DEMAND,
    QUALITY_CEILING,
    QUALITY_FLOOR,
    SECTORS,
    SUPPLIER_MARKUP,
)
from backend.features.companies.supply import (
    Contract,
    break_fine,
    can_supply,
    price_band,
    settle,
    valid_price,
)
from backend.features.tax_policy import DEFAULT_TAX_POLICY
from backend.features.ventures.profit_tax import profit_tax

MONTH = date(2026, 3, 1)
CORPORATE_RATE = DEFAULT_TAX_POLICY.corporate_rate
RETAIL = CompanySector.RETAIL
BUILDER = CompanySector.BUILDER
EXPORTER = CompanySector.EXPORTER
INDUSTRY = CompanySector.INDUSTRY

NORMAL = Economy(
    unemployment=Decimal("0.08"),
    selic=Decimal("0.12"),
    ipca=Decimal("0.05"),
    gdp=Decimal("0.015"),
    dollar=Decimal(5),
    start_dollar=Decimal(5),
)


def factory(cost: Decimal = Decimal(600_000), ready_on: date = MONTH) -> Factory:
    return Factory(1, date(2025, 9, 1), ready_on, cost, cost)


def plan(
    price: int = 100, production: int = 1_000, quality: int = 8_000, payout: str = "0"
) -> CompanyPlanDTO:
    return CompanyPlanDTO(
        price=Decimal(price),
        production=production,
        quality_budget=Decimal(quality),
        payout=Decimal(payout),
    )


EXAMPLE_COSTS = MonthCosts(
    material_ratio=Decimal(1),
    material_price=Decimal(40),
    factory_wages=Decimal(25_000),
    factory_capacity=1_200,
)


def example_month(payout: str = "0"):
    opening = CompanyState(cash=Decimal(100_000), factories=(factory(),))
    state, production = produce(opening, plan(payout=payout), EXAMPLE_COSTS, MONTH)
    state, sale = sell(state, 900, Decimal(100))
    return opening, close_month(
        opening,
        state,
        plan(payout=payout),
        production,
        sale,
        MONTH,
        quality_target=Decimal(1),
        charges=MonthCharges(interest=Decimal(3_500)),
        tax_rate=CORPORATE_RATE,
    )


def test_example_closes_to_the_cent() -> None:
    opening, close = example_month()
    month = close.month
    assert month.produced == 1_000
    assert month.sold == 900
    assert month.revenue == Decimal(90_000)
    assert month.cost_of_goods == Decimal(58_500)
    assert month.quality_cost == Decimal(8_000)
    assert month.depreciation == Decimal(5_000)
    assert month.interest == Decimal(3_500)
    assert close.pretax == Decimal(15_000)
    assert month.tax == Decimal(5_100)
    assert month.profit == Decimal(9_900)
    assert month.stock_units == 100
    assert close.state.stock_value == Decimal(6_500)
    assert month.cash_change == Decimal(11_900)
    assert close.state.debt == Decimal(3_500)
    assert month.material_cost_per_unit == Decimal(40)
    assert month.equity - opening.equity == Decimal(9_900)


def test_profit_less_payout_is_the_change_in_equity() -> None:
    opening, close = example_month(payout="0.5")
    assert close.payout == Decimal("4950.00")
    assert close.state.equity - opening.equity == close.month.profit - close.payout
    assert close.month.cash_change == Decimal(11_900) - close.payout


def test_interest_lowers_the_profit_and_raises_the_debt_without_cash() -> None:
    opening = CompanyState(cash=Decimal(100_000), factories=(factory(),))
    state, production = produce(opening, plan(), EXAMPLE_COSTS, MONTH)
    state, sale = sell(state, 900, Decimal(100))

    without, charged = (
        close_month(
            opening,
            state,
            plan(),
            production,
            sale,
            MONTH,
            quality_target=Decimal(1),
            charges=MonthCharges(interest=interest),
            tax_rate=CORPORATE_RATE,
        )
        for interest in (Decimal(0), Decimal(3_500))
    )

    saved_tax = without.month.tax - charged.month.tax
    assert charged.state.debt == without.state.debt + Decimal(3_500)
    assert charged.state.cash == without.state.cash + saved_tax
    assert without.month.profit - charged.month.profit == Decimal(3_500) - saved_tax
    assert charged.state.equity - opening.equity == charged.month.profit


def test_idle_factory_makes_each_unit_dearer() -> None:
    opening = CompanyState(cash=Decimal(100_000), factories=(factory(),))
    full, _ = produce(opening, plan(production=1_000), EXAMPLE_COSTS, MONTH)
    half, _ = produce(opening, plan(production=500), EXAMPLE_COSTS, MONTH)
    assert full.stock_value / full.stock_units == Decimal(65)
    assert half.stock_value / half.stock_units == Decimal(90)


def test_month_without_production_pays_the_wages_as_cost() -> None:
    opening = CompanyState(cash=Decimal(100_000), factories=(factory(),))
    state, production = produce(opening, plan(production=0), EXAMPLE_COSTS, MONTH)
    assert production.idle_wages == Decimal(25_000)
    assert state.stock_value == 0
    close = close_month(
        opening,
        state,
        plan(production=0, quality=0),
        production,
        sell(state, 0, Decimal(1))[1],
        MONTH,
        Decimal(1),
        tax_rate=CORPORATE_RATE,
    )
    assert close.month.cost_of_goods == Decimal(25_000)
    assert close.state.equity - opening.equity == close.month.profit


def test_stock_leaves_at_average_cost() -> None:
    opening = CompanyState(
        cash=Decimal(100_000),
        stock_units=100,
        stock_value=Decimal(8_500),
        factories=(factory(),),
    )
    state, _ = produce(opening, plan(), EXAMPLE_COSTS, MONTH)
    assert state.stock_units == 1_100
    state, sale = sell(state, 550, Decimal(100))
    # 100 a R$ 85 e 1.000 a R$ 65: metade do estoque sai por metade do valor
    assert sale.cost == Decimal(36_750)
    assert state.stock_value == Decimal(36_750)


def test_sale_stops_at_the_stock() -> None:
    state = CompanyState(cash=Decimal(0), stock_units=10, stock_value=Decimal(500))
    state, sale = sell(state, 30, Decimal(80))
    assert sale.units == 10
    assert sale.cost == Decimal(500)
    assert state.stock_units == 0 and state.stock_value == 0


def test_production_holds_at_capacity_and_cash() -> None:
    opening = CompanyState(cash=Decimal(100_000), factories=(factory(),))
    _, production = produce(opening, plan(production=5_000), EXAMPLE_COSTS, MONTH)
    assert production.produced == 1_200
    assert production.held_by is CompanySalesLimit.CAPACITY

    poor = CompanyState(cash=Decimal(45_000), factories=(factory(),))
    state, production = produce(poor, plan(), EXAMPLE_COSTS, MONTH)
    # Depois da folha sobram R$ 20.000: 500 unidades de material a R$ 40
    assert production.produced == 500
    assert production.held_by is CompanySalesLimit.CASH
    assert state.cash == 0


def test_factory_under_construction_does_not_produce() -> None:
    opening = CompanyState(
        cash=Decimal(100_000), factories=(factory(ready_on=date(2026, 4, 1)),)
    )
    state, production = produce(opening, plan(), EXAMPLE_COSTS, MONTH)
    assert production.produced == 0
    assert production.wages == 0
    assert state.cash == opening.cash


def test_factory_wears_out_in_its_life_and_stops_at_zero() -> None:
    cost = Decimal(120_000)
    state = CompanyState(cash=Decimal(0), factories=(factory(cost),))
    for _ in range(FACTORY_LIFE_MONTHS + 5):
        close = close_month(
            state,
            state,
            plan(production=0, quality=0),
            produce(state, plan(production=0, quality=0), EXAMPLE_COSTS, MONTH)[1],
            sell(state, 0, Decimal(1))[1],
            MONTH,
            Decimal(1),
            tax_rate=CORPORATE_RATE,
        )
        state = CompanyState(cash=Decimal(0), factories=close.state.factories)
    assert state.factories_value == 0


def test_opening_and_closing_a_factory() -> None:
    state = CompanyState(cash=Decimal(100_000))
    state = open_factory(state, 7, MONTH, date(2026, 9, 1), Decimal(40_000))
    assert state.cash == Decimal(60_000)
    assert state.factories_value == Decimal(40_000)
    assert not state.factories[0].ready(MONTH)

    # Pronta, fecha: metade do valor volta e paga 3 folhas
    later = date(2026, 9, 1)
    closed, closing = close_factory(state, 7, Decimal(5_000), later)
    assert closing.refund == Decimal(20_000)
    assert closing.write_off == Decimal(20_000)
    assert closing.severance == Decimal(15_000)
    assert closed.cash == Decimal(65_000)
    assert closed.factories == ()

    # Em obra, não há folha a rescindir
    _, early = close_factory(state, 7, Decimal(5_000), MONTH)
    assert early.severance == 0


def test_closing_a_factory_goes_through_the_profit() -> None:
    opening = CompanyState(cash=Decimal(100_000), factories=(factory(Decimal(60_000)),))
    state, closing = close_factory(opening, 1, Decimal(5_000), MONTH)
    _, production = produce(state, plan(production=0, quality=0), EXAMPLE_COSTS, MONTH)
    close = close_month(
        opening,
        state,
        plan(production=0, quality=0),
        production,
        sell(state, 0, Decimal(1))[1],
        MONTH,
        Decimal(1),
        charges=MonthCharges(write_off=closing.write_off, severance=closing.severance),
        tax_rate=CORPORATE_RATE,
    )
    assert close.month.depreciation == Decimal(30_000)
    assert close.month.severance == Decimal(15_000)
    assert close.month.profit == Decimal(-45_000)
    assert close.state.equity - opening.equity == close.month.profit


def test_loss_carried_forward_offsets_part_of_the_tax() -> None:
    assert profit_tax(Decimal(-10_000), Decimal(0), CORPORATE_RATE) == (
        Decimal(0),
        Decimal(10_000),
    )
    # O prejuízo abate até 30% do lucro
    tax, left = profit_tax(Decimal(20_000), Decimal(10_000), CORPORATE_RATE)
    assert tax == Decimal(14_000) * Decimal("0.34")
    assert left == Decimal(4_000)


def test_sales_limit() -> None:
    _, production = produce(
        CompanyState(cash=Decimal(100_000), factories=(factory(),)),
        plan(production=5_000),
        EXAMPLE_COSTS,
        MONTH,
    )
    assert sales_limit(production, 1_200, 900) is CompanySalesLimit.DEMAND
    assert sales_limit(production, 1_200, 1_200) is CompanySalesLimit.CAPACITY


# ----------------------------------------------------------------------
# O mercado do setor


def test_demand_follows_each_sector_driver() -> None:
    assert demand_factor(RETAIL, NORMAL) == 1
    jobless = Economy(**{**NORMAL.__dict__, "unemployment": Decimal("0.12")})
    assert demand_factor(RETAIL, jobless) == Decimal("0.80")
    tight = Economy(**{**NORMAL.__dict__, "selic": Decimal("0.16")})
    # Juro real de 11%: quatro pontos acima de 7%
    assert demand_factor(BUILDER, tight) == Decimal("0.76")
    boom = Economy(**{**NORMAL.__dict__, "gdp": Decimal("0.05")})
    assert demand_factor(INDUSTRY, boom) == Decimal("1.35")
    assert demand_factor(EXPORTER, boom) == 1


def test_demand_stays_in_its_band() -> None:
    crash = Economy(**{**NORMAL.__dict__, "unemployment": Decimal("0.40")})
    assert demand_factor(RETAIL, crash) == MIN_DEMAND
    boom = Economy(**{**NORMAL.__dict__, "gdp": Decimal("0.30")})
    assert demand_factor(INDUSTRY, boom) == MAX_DEMAND


def test_prices_follow_the_ipca_and_the_exporter_the_dollar() -> None:
    later = Economy(
        **{**NORMAL.__dict__, "price_index": Decimal("1.1"), "dollar": Decimal(6)}
    )
    assert average_price(RETAIL, later) == Decimal(22)
    assert average_price(EXPORTER, later) == Decimal(24)
    # A exportadora gasta em real: o custo segue o IPCA, não o dólar
    assert material_price(EXPORTER, later) == Decimal("0.40") * 20 * Decimal("1.1")


def test_material_share_of_the_sectors_that_buy_from_industry() -> None:
    for sector in (RETAIL, BUILDER):
        rule = SECTORS[sector]
        cost = material_ratio(sector) * material_price(sector, NORMAL)
        assert cost == pytest.approx(rule.material_share * rule.average_price)
    assert computer_supply_price(NORMAL) == Decimal(10) * (1 + SUPPLIER_MARKUP)


def test_factory_numbers() -> None:
    capacity = factory_capacity(RETAIL, Decimal(50_000), Decimal(5))
    rule = SECTORS[RETAIL]
    assert capacity == int(rule.factory_turnover * Decimal("0.4") * 50_000 / 20)
    wages = factory_wages(RETAIL, capacity, NORMAL)
    assert wages == rule.wage_share * 20 * capacity


def test_market_follows_the_room_and_the_real_gdp() -> None:
    small = market_units(RETAIL, Decimal(400_000), NORMAL)
    assert market_units(RETAIL, Decimal(800_000), NORMAL) == 2 * small
    grown = Economy(**{**NORMAL.__dict__, "real_index": Decimal("1.5")})
    assert market_units(RETAIL, Decimal(400_000), grown) == small * 3 // 2
    # A exportadora vende sempre o mesmo volume
    assert market_units(EXPORTER, Decimal(400_000), grown) == market_units(
        EXPORTER, Decimal(400_000), NORMAL
    )


def test_weight_is_quality_and_price() -> None:
    average = Decimal(100)
    assert weight(RETAIL, Decimal(1), average, average) == pytest.approx(1)
    assert weight(RETAIL, Decimal(4), average, average) == pytest.approx(2)
    assert weight(RETAIL, Decimal(1), Decimal(50), average) == pytest.approx(16)


def test_share_is_the_weight_over_the_sum() -> None:
    sold = share_sales(1_200, [Offer(Decimal(1), 10_000), Offer(Decimal(1), 10_000)])
    total = COMPUTER_WEIGHT + 2
    assert sold == [int(1_200 / total)] * 2


def test_demand_left_by_one_goes_to_the_others() -> None:
    plenty = 10_000
    without = share_sales(1_200, [Offer(Decimal(1), plenty), Offer(Decimal(1), plenty)])
    short = share_sales(1_200, [Offer(Decimal(1), 20), Offer(Decimal(1), plenty)])
    assert short[0] == 20
    assert short[1] > without[1]
    # O que sobrou dividido entre a outra e o computador, pelo peso
    assert short[1] == int((1_200 - 20) / (COMPUTER_WEIGHT + 1))


def test_quality_moves_a_tenth_toward_what_the_budget_holds() -> None:
    assert quality_target(Decimal(0), Decimal(1_000)) == QUALITY_FLOOR
    assert quality_target(Decimal(1_000), Decimal(1_000)) == 1
    assert quality_target(Decimal(100_000), Decimal(1_000)) == QUALITY_CEILING
    assert step_quality(Decimal(1), QUALITY_FLOOR) == Decimal("0.93")


# ----------------------------------------------------------------------
# O contrato


def test_only_industry_supplies_retail_and_builders() -> None:
    assert can_supply(INDUSTRY, RETAIL)
    assert can_supply(INDUSTRY, BUILDER)
    assert not can_supply(INDUSTRY, EXPORTER)
    assert not can_supply(RETAIL, INDUSTRY)


def test_the_default_room_gives_every_sector_a_working_factory() -> None:
    # Saldo inicial de R$ 10 mil: metade é o capital mínimo
    for sector in CompanySector:
        assert factory_capacity(sector, Decimal(5_000), Decimal(5)) >= 10


def test_contract_price_band() -> None:
    assert price_band(NORMAL) == (Decimal(7), Decimal(13))
    assert valid_price(Decimal(7), NORMAL)
    assert not valid_price(Decimal("6.99"), NORMAL)
    assert not valid_price(Decimal("13.01"), NORMAL)


def test_break_fine_example() -> None:
    contract = Contract(units_per_month=500, price=Decimal(40), months_left=4)
    assert break_fine(contract) == Decimal(16_000)


def test_missing_delivery_pays_a_fine() -> None:
    contract = Contract(units_per_month=500, price=Decimal(40), months_left=6)
    settlement = settle(contract, 300, Decimal(12_000))
    assert settlement.delivered == 300
    assert settlement.missing == 200
    assert settlement.fine == Decimal(1_600)
    assert settlement.contract.months_left == 5
    assert settlement.buyer_fine == 0
    assert settle(contract, 900, Decimal(20_000)).fine == 0


def test_the_buyer_pays_the_delivery_with_the_cash_it_has() -> None:
    contract = Contract(units_per_month=500, price=Decimal(40), months_left=6)
    # R$ 12 mil compram 250 unidades e pagam os 20% das outras 250
    short = settle(contract, 900, Decimal(12_000))
    assert (short.delivered, short.buyer_fine) == (250, Decimal(2_000))
    assert short.paid == Decimal(12_000)
    assert (short.missing, short.fine, short.buyer_broke) == (0, Decimal(0), False)
    # R$ 1 mil não paga nem a multa de R$ 4 mil: vai tudo ao fornecedor
    broke = settle(contract, 900, Decimal(1_000))
    assert (broke.delivered, broke.buyer_fine) == (0, Decimal(1_000))
    assert broke.buyer_broke
    assert settle(contract, 900, Decimal(-5)).paid == 0


def test_contract_material_comes_first_and_the_rest_from_the_computer() -> None:
    costs = MonthCosts(
        material_ratio=Decimal(2),
        material_price=Decimal("43.20"),
        factory_wages=Decimal(10_000),
        factory_capacity=1_000,
    )
    opening = CompanyState(cash=Decimal(100_000), factories=(factory(),))
    state, production = produce(
        opening,
        plan(production=400),
        costs,
        MONTH,
        deliveries=[Delivery(500, Decimal(40))],
    )
    # 800 unidades de material: 500 do contrato a R$ 40 e 300 do computador a R$ 43,20
    assert production.material_used == Decimal(20_000) + Decimal(12_960)
    assert state.material_units == 0

    # Produzindo menos do que o contrato entrega, o material sobra para o mês seguinte
    state, production = produce(
        opening,
        plan(production=100),
        costs,
        MONTH,
        deliveries=[Delivery(500, Decimal(40))],
    )
    assert production.material_used == Decimal(8_000)
    assert state.material_units == 300
    assert state.material_value == Decimal(12_000)
    assert state.equity == opening.equity - 0
