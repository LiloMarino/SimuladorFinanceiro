"""Bandas de Bollinger: compra ao cair para baixo da banda de baixo, vende ao subir acima da de cima."""

from __future__ import annotations

from decimal import Decimal

from backend.core.enum import SignalLineStyle, SignalPane, StrategyAction
from backend.features.strategy.bollinger import Bollinger
from backend.features.strategy.context import Holding
from tests.strategy_helpers import closes, first_day_with_intents

PARAMS = {
    "window": 20,
    "width": 20,
    "cash_pct": 20,
    "asset_rule": "custom",
    "tickers": ["AAA"],
    "leverage": False,
    "target_debt": 20,
}


def calm() -> list[float]:
    """30 pregões entre R$ 99 e R$ 101: a banda fica estreita, em torno de R$ 100."""
    return [100.0, 101.0, 99.0] * 10


def test_buys_with_the_configured_share_of_cash_when_the_close_falls_below_the_lower_band():
    prices = [*calm(), 85.0]

    ctx = first_day_with_intents(Bollinger(), prices, PARAMS, start=21)

    [intent] = ctx.intents
    assert intent.action is StrategyAction.BUY
    assert intent.ticker == "AAA"
    # 20% de R$ 10.000 a R$ 85
    assert intent.quantity == int(Decimal(2000) // Decimal(85))
    assert "2,0" in intent.reason


def test_buys_only_on_the_day_of_the_cross_and_not_on_the_days_after():
    # No dia seguinte à queda o fechamento segue abaixo, mas a banda já abriu e ele não cruzou
    prices = [*calm(), 85.0, 84.0]

    ctx = first_day_with_intents(Bollinger(), prices, PARAMS, start=len(prices))

    assert ctx.intents == []


def test_does_nothing_while_the_close_stays_inside_the_band():
    ctx = first_day_with_intents(Bollinger(), calm(), PARAMS, start=21)

    assert ctx.intents == []


def test_sells_the_free_part_when_the_close_rises_above_the_upper_band():
    prices = [*calm(), 115.0]

    ctx = first_day_with_intents(
        Bollinger(),
        prices,
        PARAMS,
        start=21,
        holdings={"AAA": Holding("AAA", Decimal(100), Decimal(30), Decimal(90))},
    )

    [intent] = ctx.intents
    assert intent.action is StrategyAction.SELL
    # A parte presa em ordens abertas não é vendida
    assert intent.quantity == 70


def test_a_wider_band_waits_for_a_deeper_fall():
    # Com a banda de 3,0 desvios, a queda para R$ 97,50 (2,4 desvios) ainda fica dentro dela
    wide = {**PARAMS, "width": 30}
    prices = [*calm(), 97.5]

    narrow = first_day_with_intents(Bollinger(), prices, PARAMS, start=21)
    wider = first_day_with_intents(Bollinger(), prices, wide, start=21)

    assert [i.action for i in narrow.intents] == [StrategyAction.BUY]
    assert wider.intents == []


def test_no_signal_without_enough_history():
    ctx = first_day_with_intents(Bollinger(), [10.0] * 10, PARAMS, start=1)

    assert ctx.intents == []
    assert Bollinger().signal(closes([10.0] * 10), PARAMS) is None


def test_the_signal_draws_the_price_with_the_average_and_the_two_bands():
    signal = Bollinger().signal(closes([*calm(), 85.0]), PARAMS)

    assert signal is not None
    price, middle, upper, lower = signal.lines
    assert price.style is SignalLineStyle.PRICE
    assert middle.style is SignalLineStyle.SLOW
    assert (upper.style, lower.style) == (SignalLineStyle.CHANNEL,) * 2
    assert {line.pane for line in signal.lines} == {SignalPane.PRICE}
    assert "20 dias" in middle.label
    assert all(
        lo.value < mid.value < up.value
        for lo, mid, up in zip(lower.points, middle.points, upper.points, strict=True)
        if lo.value != up.value
    )


def test_the_signal_marks_the_crossings_on_the_price():
    down = Bollinger().signal(closes([*calm(), 85.0]), PARAMS)
    up = Bollinger().signal(closes([*calm(), 115.0]), PARAMS)

    assert down is not None
    assert up is not None
    assert [m.side for m in down.markers] == ["buy"]
    assert [m.side for m in up.markers] == ["sell"]


def test_refuses_a_window_or_a_width_out_of_range_in_portuguese():
    errors = Bollinger.validate({**PARAMS, "window": 5, "width": 31}, {"AAA"})

    assert errors["window"] == "Janela da média precisa ser de 10 a 60 dias."
    assert (
        errors["width"] == "Largura da banda precisa ser de 10 a 30 décimos de desvio."
    )
