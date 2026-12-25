"""As contas puras das opções e dos contratos futuros: preço, séries, vencimentos e imposto."""

import math
from datetime import date
from decimal import Decimal

import pytest

from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.enum import CorporateEventKind, FutureContract, OptionKind
from backend.features.derivatives import contracts, pricing, series
from backend.features.variable_income.income_tax import ClosedResult, assess
from tests.test_income_tax import CLASSES, _buy, _sell

CALL = OptionKind.CALL
PUT = OptionKind.PUT


def _always(_: date) -> bool:
    return True


def test_black_scholes_matches_the_textbook_values():
    """Exemplo de Hull: ação a 42, preço combinado 40, juro 10%, 6 meses, oscilação 20%."""
    call = pricing.black_scholes(CALL, 42, 40, 0.5, 0.10, 0.20)
    put = pricing.black_scholes(PUT, 42, 40, 0.5, 0.10, 0.20)

    assert call == pytest.approx(4.759, abs=0.001)
    assert put == pytest.approx(0.808, abs=0.001)
    assert call - put == pytest.approx(42 - 40 * math.exp(-0.10 * 0.5))


@pytest.mark.parametrize(
    ("price", "quotes"),
    [
        ("5.00", ("4.90", "5.10")),
        ("0.10", ("0.09", "0.11")),
        ("0.01", ("0.01", "0.02")),
    ],
)
def test_the_market_maker_quotes_two_percent_with_one_cent_at_least(
    price: str, quotes: tuple[str, str]
):
    assert pricing.former_quotes(Decimal(price)) == tuple(map(Decimal, quotes))


def test_the_volatility_ignores_the_jump_of_split_and_dividend():
    closes = [
        (date(2024, 1, 2), Decimal(100)),
        (date(2024, 1, 3), Decimal(50)),
        (date(2024, 1, 4), Decimal(48)),
    ]
    events = [
        CorporateEventDTO(
            stock_id=1,
            ex_date=date(2024, 1, 3),
            kind=CorporateEventKind.SPLIT,
            value=2,
        ),
        CorporateEventDTO(
            stock_id=1,
            ex_date=date(2024, 1, 4),
            kind=CorporateEventKind.DIVIDEND,
            value=2,
        ),
    ]

    assert pricing.stock_volatility(closes, events) == 0


def test_the_series_expire_on_the_third_friday_of_the_next_three_months():
    assert series.option_expiries(date(2004, 3, 1), _always) == [
        date(2004, 3, 19),
        date(2004, 4, 16),
        date(2004, 5, 21),
    ]
    # No dia do vencimento a série dele já saiu; sem pregão na sexta, vale o anterior
    assert series.option_expiries(date(2004, 3, 19), lambda d: d != date(2004, 4, 16))[
        0
    ] == date(2004, 4, 15)


@pytest.mark.parametrize(
    ("spot", "strikes"),
    [
        ("100", ["90", "95", "100", "105", "110"]),
        ("40", ["36", "38", "40", "42", "44"]),
        ("10", ["9", "9.5", "10", "10.5", "11"]),
    ],
)
def test_the_five_strikes_sit_around_the_price_of_the_day(
    spot: str, strikes: list[str]
):
    found = series.strikes(Decimal(spot))

    assert [strike for _, strike in found] == list(map(Decimal, strikes))
    assert [series.distance_label(d) for d, _ in found] == [
        "\N{MINUS SIGN}10%",
        "\N{MINUS SIGN}5%",
        "preço de hoje",
        "+5%",
        "+10%",
    ]


def test_the_code_of_a_series_carries_the_month_and_the_strike():
    expiry = date(2004, 3, 19)

    assert series.option_code("PETR4", CALL, expiry, Decimal("38.50")) == "PETRC385"
    assert series.option_code("PETR4", PUT, expiry, Decimal("40")) == "PETRO400"


def test_the_contracts_expire_on_their_own_calendars():
    today = date(2004, 3, 1)

    assert contracts.future_expiries(FutureContract.INDEX, today, _always) == [
        date(2004, 4, 14),
        date(2004, 6, 16),
    ]
    assert contracts.future_expiries(FutureContract.DOLLAR, today, _always) == [
        date(2004, 4, 1),
        date(2004, 5, 3),
    ]
    assert contracts.future_code(FutureContract.INDEX, date(2004, 4, 14)) == "WINJ04"


def test_the_future_price_is_the_spot_carried_by_the_rate_on_the_price_step():
    today, expiry = date(2004, 3, 1), date(2004, 4, 14)
    years = pricing.years_to(today, expiry)

    index = contracts.future_price(
        FutureContract.INDEX, Decimal(20000), today, expiry, Decimal("0.16")
    )
    dollar = contracts.future_price(
        FutureContract.DOLLAR, Decimal(3000), today, expiry, Decimal(0)
    )

    assert index == round(20000 * 1.16**years / 5) * 5
    assert dollar == 3000


def _tax(closed: list[ClosedResult], *events):
    months = assess(list(events), CLASSES, date(2024, 3, 29), closed=closed)
    return {(m.year, m.month): m for m in months}


def test_the_loss_with_shares_reduces_the_gain_with_options():
    months = _tax(
        [ClosedResult(date(2024, 2, 9), Decimal(800), False)],
        _buy("ABCD3", date(2024, 1, 10), 100, "25"),
        _sell("ABCD3", date(2024, 2, 5), 100, "20"),
    )

    # 800 de ganho menos 500 de prejuízo, a 15%
    assert months[(2024, 2)].tax == Decimal("45.00")


def test_the_loss_with_options_reduces_the_taxed_gain_with_shares():
    months = _tax(
        [ClosedResult(date(2024, 2, 9), Decimal(-500), False)],
        _buy("ABCD3", date(2024, 1, 10), 1000, "25"),
        _sell("ABCD3", date(2024, 2, 5), 1000, "30"),
    )

    # Vendas acima de R$ 20.000: 5.000 menos 500, a 15%
    assert months[(2024, 2)].tax == Decimal("675.00")


def test_the_exempt_gain_with_shares_keeps_the_loss_with_options_for_later():
    months = _tax(
        [
            ClosedResult(date(2024, 2, 9), Decimal(-500), False),
            ClosedResult(date(2024, 3, 8), Decimal(800), False),
        ],
        _buy("ABCD3", date(2024, 1, 10), 100, "25"),
        _sell("ABCD3", date(2024, 2, 5), 100, "30"),
    )

    assert months[(2024, 2)].tax == 0
    assert months[(2024, 3)].tax == Decimal("45.00")


@pytest.mark.parametrize(
    ("day_trade", "tax"), [(False, Decimal("15.00")), (True, Decimal("20.00"))]
)
def test_the_option_gain_is_taxed_without_any_exemption(day_trade: bool, tax: Decimal):
    months = _tax([ClosedResult(date(2024, 3, 8), Decimal(100), day_trade)])

    assert months[(2024, 3)].tax == tax
