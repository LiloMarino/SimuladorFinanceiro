"""As contas puras das opções e dos contratos futuros: preço, séries, vencimentos e imposto."""

import math
from datetime import date, timedelta
from decimal import Decimal

import pytest

from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.dto.events.derivative import DerivativeEventDTO
from backend.core.enum import (
    CorporateEventKind,
    DerivativeEventType,
    FutureContract,
    OptionKind,
)
from backend.features.derivatives import contracts, pricing, series, views
from backend.features.derivatives.book import DerivativeBook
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
    ("expiry", "since"),
    [
        (date(2004, 3, 19), date(2003, 12, 19)),
        (date(2004, 4, 16), date(2004, 1, 16)),
        (date(2004, 5, 21), date(2004, 2, 20)),
    ],
)
def test_the_expiry_enters_the_list_when_the_third_one_before_it_expires(
    expiry: date, since: date
):
    assert series.listed_since(expiry, _always) == since
    assert expiry in series.option_expiries(since, _always)
    assert expiry not in series.option_expiries(since - timedelta(days=1), _always)


@pytest.mark.parametrize(
    ("distance", "label"),
    [
        ("-0.044", "\N{MINUS SIGN}4%"),
        ("0.25", "+25%"),
        ("0.0033", "+0,3%"),
        ("-0.001", "\N{MINUS SIGN}0,1%"),
    ],
)
def test_the_distance_that_would_read_as_zero_gains_a_digit(distance: str, label: str):
    assert series.distance_label(Decimal(distance)) == label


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


def _outcomes(payoff):
    return {outcome.kind: outcome for outcome in payoff.outcomes}


@pytest.mark.parametrize(
    ("spot", "strike", "entry", "kind"),
    [
        ("6.70", "7.00", "0.56", CALL),
        ("6.70", "6.40", "0.43", PUT),
        ("6.70", "7.40", "0.42", CALL),
        ("40", "36", "0.30", PUT),
        ("0.10", "0.11", "0.01", CALL),
        ("0.10", "0.09", "0.01", PUT),
    ],
)
@pytest.mark.parametrize("quantity", [100, -100])
def test_the_ends_of_the_expiry_pass_the_break_even(
    spot: str, strike: str, entry: str, kind: OptionKind, quantity: int
):
    payoff = views.option_payoff(
        Decimal(spot), kind, Decimal(strike), Decimal(quantity), Decimal(entry)
    )
    results = [payoff.outcomes[0].result, payoff.outcomes[-1].result]

    # Comprar mostra uma ponta com lucro e vender uma com prejuízo
    assert (max(results) > 0) if quantity > 0 else (min(results) < 0)
    assert [o.price for o in payoff.outcomes] == sorted(
        o.price for o in payoff.outcomes
    )
    assert payoff.line[0].price == payoff.outcomes[0].price >= 0
    assert payoff.line[-1].price == payoff.outcomes[-1].price
    for outcome in payoff.outcomes:
        assert outcome.result == outcome.option + outcome.premium


def test_the_ends_are_the_same_distance_from_today_in_steps_of_five_percent():
    """Call de R$ 7,00 a R$ 0,56 com a ação a R$ 6,70: o empate está a 12,8% e a ponta a 20%."""
    payoff = views.option_payoff(
        Decimal("6.70"), CALL, Decimal(7), Decimal(100), Decimal("0.56")
    )

    assert [(o.kind, o.price, o.result) for o in payoff.outcomes] == [
        ("fall", Decimal("5.36"), Decimal(-56)),
        ("today", Decimal("6.70"), Decimal(-56)),
        ("strike", Decimal("7.00"), Decimal(-56)),
        ("break_even", Decimal("7.56"), Decimal(0)),
        ("rise", Decimal("8.04"), Decimal(48)),
    ]
    assert payoff.outcomes[-1].change == Decimal("0.2")


def test_the_ends_are_at_least_ten_percent_away_and_stop_at_zero():
    near = views.option_payoff(
        Decimal(40), CALL, Decimal(40), Decimal(100), Decimal("0.10")
    )
    far = views.option_payoff(
        Decimal(10), CALL, Decimal(19), Decimal(100), Decimal("0.01")
    )

    assert [near.outcomes[0].price, near.outcomes[-1].price] == [36, 44]
    # O empate em 19,01 está a 90% de hoje: a ponta vai a 140%, e a de baixo para no zero
    assert [far.outcomes[0].price, far.outcomes[-1].price] == [0, 24]


def test_the_endings_at_the_same_price_become_one():
    """O combinado no preço de hoje fica como combinado, e o empate colado nele vence os dois."""
    at_the_money = views.option_payoff(
        Decimal(40), CALL, Decimal(40), Decimal(100), Decimal(2)
    )
    glued = views.option_payoff(
        Decimal(40), CALL, Decimal(40), Decimal(100), Decimal("0.10")
    )

    assert [o.kind for o in at_the_money.outcomes] == [
        "fall",
        "strike",
        "break_even",
        "rise",
    ]
    assert [o.kind for o in glued.outcomes] == ["fall", "break_even", "rise"]


@pytest.mark.parametrize("quantity", [300, -300])
def test_the_account_with_the_shares_closes_in_cents(quantity: int):
    kind = PUT if quantity > 0 else CALL
    both = views.shares_payoff(
        Decimal("6.70"), kind, Decimal("6.40"), Decimal(quantity), Decimal("0.43")
    )

    for outcome in both.with_option.outcomes:
        assert outcome.shares is not None
        assert outcome.result == outcome.option + outcome.premium + outcome.shares
    assert _outcomes(both.with_option)["break_even"].result == 0
    assert [p.price for p in both.shares_only] == [
        both.with_option.outcomes[0].price,
        both.with_option.outcomes[-1].price,
    ]


@pytest.mark.parametrize(
    ("long", "available", "move"),
    [
        # R$ 600 de garantia e R$ 170 livres num contrato de R$ 4.000: 170 ÷ 3.400
        (True, "170", "0.05"),
        (False, "230", "0.05"),
        (True, "0", "0.0000"),
        (False, "-500", "0.0000"),
    ],
)
def test_the_move_the_cash_bears_counts_the_new_guarantee(
    long: bool, available: str, move: str
):
    assert views.bearable_move(
        Decimal(available), Decimal(600), Decimal(0), Decimal(4000), long=long
    ) == Decimal(move)


@pytest.mark.parametrize(("shortfall", "margin_cut"), [(-50, True), (0, False)])
def test_the_forced_close_of_an_open_call_is_a_margin_cut(
    shortfall: int, margin_cut: bool
):
    def event(kind: DerivativeEventType, **amounts: int) -> DerivativeEventDTO:
        return DerivativeEventDTO(
            simulation_id=1,
            player_id=1,
            event_date=date(2004, 3, 1),
            event_type=kind,
            ticker=None,
            option_kind=None,
            contract=FutureContract.INDEX,
            expiry=date(2004, 4, 14),
            strike=None,
            code="WINJ04",
            price=Decimal(20000),
            **{name: Decimal(value) for name, value in amounts.items()},
        )

    book = DerivativeBook(
        [
            event(
                DerivativeEventType.FUTURE_TRADE,
                quantity=1,
                cost=20000,
                mark=20000,
                shortfall=-shortfall,
            ),
            event(
                DerivativeEventType.FUTURE_FORCED_CLOSE,
                quantity=-1,
                cost=-20000,
                mark=-20000,
                shortfall=shortfall,
            ),
        ]
    )

    [closed] = book.closed
    assert closed.margin_cut is margin_cut
