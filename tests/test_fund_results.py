"""Os meses fechados da gestora: o lucro por cota de cada ano e o retorno contra o CDI."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core.dto.fund import (
    FundDistributionDTO,
)
from backend.core.dto.venture import (
    VentureDayDTO,
)
from backend.core.exceptions.http_exceptions import NotFoundError
from backend.core.utils import next_month_turn
from backend.features.funds import results
from tests.test_fund_details import fund_with

LISTED = date(2004, 3, 2)


def month_row(
    cum_date: date,
    profit: str,
    quotas: str = "100",
    per_quota: str = "0",
    paid_per_quota: str | None = None,
) -> FundDistributionDTO:
    """O rendimento de um mês já pago: sem `paid_per_quota`, o pago é o apurado inteiro."""
    paid = Decimal(paid_per_quota if paid_per_quota is not None else per_quota)
    return FundDistributionDTO(
        cum_date=cum_date,
        realized_profit=Decimal(profit),
        rate=Decimal("0.95"),
        quotas=Decimal(quotas),
        per_quota=Decimal(per_quota),
        paid_per_quota=paid,
        paid=paid * Decimal(quotas),
        paid_on=next_month_turn(cum_date),
    )


def month_end(day: date, nav: str, quotas: str = "100") -> VentureDayDTO:
    return VentureDayDTO(
        day=day,
        nav=Decimal(nav),
        quotas=Decimal(quotas),
        traded_quantity=Decimal(0),
        traded_value=Decimal(0),
        ranking_price=Decimal(nav),
    )


def listed_terms():
    return fund_with(listed_on=LISTED, offer_price=Decimal(100)).terms


@pytest.fixture
def flat_cdi(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(results, "cdi_growth", lambda start, end: Decimal("1.01"))


def test_profit_and_paid_per_quota_use_the_quotas_of_their_own_month():
    rows = [
        month_row(date(2004, 3, 31), "500", quotas="100", per_quota="4.75"),
        month_row(date(2004, 4, 30), "500", quotas="200", per_quota="2.375"),
    ]

    year = results.year_result(rows, None)

    assert year is not None
    assert [(m.month, m.profit_per_quota, m.paid_per_quota) for m in year.months] == [
        (date(2004, 3, 1), 5, Decimal("4.75")),
        (date(2004, 4, 1), Decimal("2.5"), Decimal("2.375")),
    ]
    assert (year.totals.profit, year.totals.profit_per_quota) == (1000, Decimal("7.5"))
    assert (year.totals.paid, year.totals.paid_per_quota) == (950, Decimal("7.125"))


def test_a_losing_month_pays_nothing_and_counts_against_the_year():
    rows = [
        month_row(date(2004, 3, 31), "500", per_quota="4.75"),
        month_row(date(2004, 4, 30), "-200"),
    ]

    year = results.year_result(rows, 2004)

    assert year is not None
    assert (year.months[1].profit_per_quota, year.months[1].paid) == (-2, 0)
    assert year.months[1].cash_short is False
    assert year.totals.profit_per_quota == 3


def test_a_month_the_cash_did_not_cover_is_marked():
    rows = [month_row(date(2004, 3, 31), "500", per_quota="4.75", paid_per_quota="1")]

    year = results.year_result(rows, None)

    assert year is not None
    assert year.months[0].cash_short is True


def test_the_month_is_closed_only_after_its_payment():
    pending = month_row(date(2004, 4, 30), "500", per_quota="4.75").model_copy(
        update={"paid_per_quota": None, "paid": None, "paid_on": None}
    )

    assert results.closed_months([pending]) == []


def test_each_year_comes_with_the_totals_of_the_one_before():
    rows = [
        month_row(date(2004, 12, 31), "300"),
        month_row(date(2005, 1, 31), "500"),
    ]

    latest = results.year_result(rows, None)
    first = results.year_result(rows, 2004)

    assert latest is not None
    assert first is not None
    assert (latest.year, latest.years) == (2005, [2004, 2005])
    assert latest.previous is not None
    assert latest.previous.profit_per_quota == 3
    assert first.previous is None


def test_a_year_without_closed_month_is_not_found():
    with pytest.raises(NotFoundError, match="2003"):
        results.year_result([month_row(date(2004, 3, 31), "500")], 2003)


def test_a_fund_without_closed_month_has_no_year_and_no_return():
    assert results.year_result([], None) is None

    returns = results.fund_returns(listed_terms(), [], [])

    assert (returns.months, returns.profitable_months, returns.paid_per_quota) == (
        [],
        0,
        0,
    )
    assert returns.net_worth is None
    assert returns.twelve_months is None
    assert returns.since_listing is None


def test_the_return_adds_what_was_paid_to_the_nav(flat_cdi):
    rows = [
        month_row(date(2004, 3, 31), "700", per_quota="6"),
        month_row(date(2004, 4, 30), "-100"),
    ]
    ends = [
        month_end(date(2004, 3, 31), "110"),
        month_end(date(2004, 4, 30), "108", quotas="120"),
    ]

    returns = results.fund_returns(listed_terms(), rows, ends)

    period = returns.since_listing
    assert period is not None
    # O rendimento de março sai da cota em abril: conta só a partir do fim de abril
    assert [(p.day, p.fund) for p in period.points] == [
        (LISTED, 100),
        (date(2004, 3, 31), 110),
        (date(2004, 4, 30), 114),
    ]
    assert [p.cdi for p in period.points] == [100, 101, Decimal("102.01")]
    assert (period.fund_return, period.cdi_return) == (
        Decimal("0.14"),
        Decimal("0.0201"),
    )
    # Com menos de 12 meses, o período curto começa na oferta
    assert returns.twelve_months == period
    assert (returns.profitable_months, returns.paid_per_quota) == (1, 6)
    assert returns.net_worth == 12960


def test_the_twelve_months_start_at_the_month_end_one_year_back(flat_cdi):
    # 14 meses fechados, de março de 2004 a abril de 2005, com R$ 1 de rendimento cada
    days = [
        date(2004, 3, 31),
        date(2004, 4, 30),
        date(2004, 5, 31),
        date(2004, 6, 30),
        date(2004, 7, 30),
        date(2004, 8, 31),
        date(2004, 9, 30),
        date(2004, 10, 29),
        date(2004, 11, 30),
        date(2004, 12, 31),
        date(2005, 1, 31),
        date(2005, 2, 28),
        date(2005, 3, 31),
        date(2005, 4, 29),
    ]
    rows = [month_row(day, "100", per_quota="1") for day in days]
    ends = [month_end(day, "110" if day == days[1] else "121") for day in days]

    returns = results.fund_returns(listed_terms(), rows, ends)

    twelve = returns.twelve_months
    since = returns.since_listing
    assert twelve is not None
    assert since is not None
    assert (len(twelve.points), twelve.points[0].day) == (13, date(2004, 4, 30))
    assert (len(since.points), since.points[0].day) == (15, LISTED)
    # De R$ 110 a R$ 121 mais os 12 rendimentos pagos depois do começo do período
    assert twelve.fund_return == Decimal(133) / Decimal(110) - 1
    assert twelve.points[-1].fund == 100 * (twelve.fund_return + 1)
    assert (len(returns.months), returns.paid_per_quota) == (12, 12)
