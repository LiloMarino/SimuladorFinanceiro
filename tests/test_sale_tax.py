"""O lucro que uma venda põe na conta do imposto do mês, por alíquota."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.sector import StockSegmentDTO
from backend.core.enum import MeasureKind
from backend.core.money import CENT
from backend.features.government.measures import PolicyTimeline
from backend.features.tax_policy import PolicyOn, default_policy_on
from backend.features.variable_income.income_tax import (
    SaleTax,
    assess,
    sale_tax,
    sector_rule_of,
)
from tests.test_government_rules import measure
from tests.test_income_tax import CLASSES, _buy, _sell

SECTORS = {
    "ABCD3": StockSegmentDTO(sector="Energia", segment="Transmissão"),
    "WXYZ3": StockSegmentDTO(sector="Bancos", segment="Bancos"),
}
EARLIER = date(2024, 2, 5)
TODAY = date(2024, 3, 11)


def _sale(
    *history: EquityEventDTO,
    sale: EquityEventDTO,
    profit: str = "1",
    policy_on: PolicyOn = default_policy_on,
) -> SaleTax:
    """A venda de hoje sobre o histórico, como a prévia da ordem a apura."""

    def month(events: list[EquityEventDTO]):
        months = assess(events, CLASSES, TODAY, policy_on, SECTORS)
        return next(m for m in months if (m.year, m.month) == (2024, 3))

    events = sorted(history, key=lambda e: e.event_date)
    rule = sector_rule_of(sale.ticker, policy_on(TODAY), SECTORS)
    change = sale_tax(
        month(events),
        month([*events, sale]),
        profit=Decimal(profit),
        exempt_sector=rule is not None and rule.exempt,
    )
    if change.parts:
        total = sum((part.rate * part.profit for part in change.parts), Decimal(0))
        assert total.quantize(CENT, ROUND_HALF_UP) == change.tax
    return change


def _parts(change: SaleTax) -> list[tuple[Decimal, Decimal]]:
    return [(part.rate, part.profit) for part in change.parts]


def _rate(value: str) -> Decimal:
    return Decimal(value)


def _approved(kind: MeasureKind, value: str | None = None, sector: str | None = None):
    return PolicyTimeline(
        [measure(kind, value, sector=sector, effective=date(2024, 1, 1))]
    ).on


def test_a_common_sale_above_the_limit_pays_on_its_profit():
    change = _sale(
        _buy("ABCD3", EARLIER, 1000, "26"),
        sale=_sell("ABCD3", TODAY, 1000, "30"),
    )

    assert change.tax == Decimal("600.00")
    assert _parts(change) == [(_rate("0.15"), Decimal(4000))]
    assert change.free_cause is None


def test_a_sale_within_the_limit_has_no_parts():
    change = _sale(
        _buy("ABCD3", EARLIER, 100, "26"),
        sale=_sell("ABCD3", TODAY, 100, "30"),
        profit="400",
    )

    assert (change.tax, change.parts, change.free_cause) == (0, [], "exempt_sales")


def test_the_sale_that_crosses_the_limit_brings_the_exempt_profit_of_the_month():
    change = _sale(
        _buy("ABCD3", EARLIER, 1000, "25"),
        _sell("ABCD3", date(2024, 3, 4), 500, "30"),
        sale=_sell("ABCD3", TODAY, 500, "30"),
    )

    assert change.tax == Decimal("750.00")
    assert _parts(change) == [(_rate("0.15"), Decimal(5000))]


def test_a_day_trade_pays_the_day_trade_rate():
    change = _sale(
        _buy("ABCD3", TODAY, 100, "10"),
        sale=_sell("ABCD3", TODAY, 100, "15"),
    )

    assert change.tax == Decimal("100.00")
    assert _parts(change) == [(_rate("0.20"), Decimal(500))]


def test_a_sale_with_day_trade_and_old_shares_has_one_part_per_rate():
    change = _sale(
        _buy("ABCD3", EARLIER, 1000, "20"),
        _buy("ABCD3", TODAY, 100, "22"),
        sale=_sell("ABCD3", TODAY, 1100, "30"),
    )

    assert _parts(change) == [
        (_rate("0.20"), Decimal(800)),
        (_rate("0.15"), Decimal(10000)),
    ]
    assert change.tax == Decimal("1660.00")


def test_the_loss_carried_covers_part_of_the_profit():
    change = _sale(
        _buy("ABCD3", date(2024, 1, 8), 2000, "26"),
        _sell("ABCD3", EARLIER, 1000, "25"),
        sale=_sell("ABCD3", TODAY, 1000, "30"),
    )

    assert _parts(change) == [(_rate("0.15"), Decimal(3000))]
    assert change.tax == Decimal("450.00")


def test_the_loss_carried_that_covers_the_whole_profit_is_the_cause():
    change = _sale(
        _buy("ABCD3", date(2024, 1, 8), 2000, "35"),
        _sell("ABCD3", EARLIER, 1000, "25"),
        sale=_sell("ABCD3", TODAY, 1000, "40"),
        profit="5000",
    )

    assert (change.tax, change.parts, change.free_cause) == (0, [], "loss")


def test_selling_what_was_bought_today_for_less_is_a_day_trade_loss():
    change = _sale(
        _buy("ABCD3", EARLIER, 4000, "8.71"),
        _buy("ABCD3", TODAY, 500, "9.94"),
        sale=_sell("ABCD3", TODAY, 300, "9.92"),
        profit="322",
    )

    assert (change.tax, change.parts, change.free_cause) == (0, [], "day_trade_loss")


def test_the_exemption_explains_the_old_shares_sold_along_with_a_day_trade_loss():
    change = _sale(
        _buy("ABCD3", EARLIER, 4000, "8.71"),
        _buy("ABCD3", TODAY, 500, "9.94"),
        sale=_sell("ABCD3", TODAY, 800, "9.92"),
        profit="858",
    )

    assert (change.tax, change.parts, change.free_cause) == (0, [], "exempt_sales")


def test_a_sale_without_profit_says_so():
    change = _sale(
        _buy("ABCD3", EARLIER, 1000, "31"),
        sale=_sell("ABCD3", TODAY, 1000, "30"),
        profit="-1000",
    )

    assert (change.tax, change.parts, change.free_cause) == (0, [], "no_profit")


def test_a_sector_with_its_own_rate_pays_it():
    change = _sale(
        _buy("ABCD3", EARLIER, 1000, "26"),
        sale=_sell("ABCD3", TODAY, 1000, "30"),
        policy_on=_approved(MeasureKind.SECTOR_TAX, "0.10", "Energia"),
    )

    assert _parts(change) == [(_rate("0.25"), Decimal(4000))]
    assert change.tax == Decimal("1000.00")


def test_an_exempt_sector_is_the_cause():
    change = _sale(
        _buy("ABCD3", EARLIER, 1000, "26"),
        sale=_sell("ABCD3", TODAY, 1000, "30"),
        profit="4000",
        policy_on=_approved(MeasureKind.SECTOR_EXEMPT, sector="Energia"),
    )

    assert (change.tax, change.parts, change.free_cause) == (0, [], "exempt_sector")


@pytest.mark.parametrize(("ticker", "rate"), [("EFGH11", "0.20"), ("IJKL11", "0.15")])
def test_fii_and_etf_pay_their_rate_without_exemption(ticker: str, rate: str):
    change = _sale(
        _buy(ticker, EARLIER, 10, "100"),
        sale=_sell(ticker, TODAY, 10, "150"),
    )

    assert _parts(change) == [(_rate(rate), Decimal(500))]


def test_the_rate_the_government_changed_is_the_one_in_the_part():
    change = _sale(
        _buy("ABCD3", EARLIER, 1000, "26"),
        sale=_sell("ABCD3", TODAY, 1000, "30"),
        policy_on=_approved(MeasureKind.STOCK_PROFIT_RATE, "0.30"),
    )

    assert _parts(change) == [(_rate("0.30"), Decimal(4000))]
    assert change.tax == Decimal("1200.00")


def test_a_negative_part_beside_a_positive_one_empties_the_list():
    """A venda no prejuízo estoura o teto e traz o lucro do setor a 25%: a geral fica negativa."""
    change = _sale(
        _buy("ABCD3", EARLIER, 100, "40"),
        _buy("WXYZ3", EARLIER, 1000, "30.40"),
        _sell("ABCD3", date(2024, 3, 4), 100, "50"),
        sale=_sell("WXYZ3", TODAY, 1000, "30"),
        profit="-400",
        policy_on=_approved(MeasureKind.SECTOR_TAX, "0.10", "Energia"),
    )

    assert change.tax == Decimal("190.00")
    assert change.parts == []


def test_a_sale_that_lowers_the_tax_has_no_parts():
    change = _sale(
        _buy("ABCD3", EARLIER, 2000, "26"),
        _sell("ABCD3", date(2024, 3, 4), 1000, "30"),
        sale=_sell("ABCD3", TODAY, 1000, "25"),
        profit="-1000",
    )

    assert (change.tax, change.parts) == (Decimal("-150.00"), [])


def test_the_parts_close_with_the_tax_when_the_month_already_has_fractions_of_cents():
    """R$ 3.000,10 já no mês dão R$ 450,015 de imposto: a venda soma R$ 150,015 e as partes fecham."""
    change = _sale(
        _buy("ABCD3", EARLIER, 1000, "26"),
        _buy("WXYZ3", EARLIER, 1000, "26.9999"),
        _sell("WXYZ3", date(2024, 3, 4), 1000, "30"),
        sale=_sell("ABCD3", TODAY, 1000, "27.0001"),
    )

    assert _parts(change) == [(_rate("0.15"), Decimal("1000.1"))]
    assert change.tax == Decimal("150.02")
