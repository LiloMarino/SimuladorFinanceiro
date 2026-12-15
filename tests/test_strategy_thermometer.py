"""Termômetro do mercado: quatro votos de -1 a +1, a nota é a média e decide a compra e a venda."""

from __future__ import annotations

from decimal import Decimal
from typing import cast

import pandas as pd
import pytest

from backend.core.dto.strategy import ThermometerViewDTO
from backend.core.enum import StrategyAction, StrategyView
from backend.features.strategy.context import Holding
from backend.features.strategy.market_thermometer import (
    MarketThermometer,
    Reading,
    ThermometerState,
    bollinger_vote,
    macd_vote,
    rsi_vote,
    trend_vote,
)
from backend.features.technical_analysis import indicators
from backend.features.technical_analysis.streaming import Bar
from tests.strategy_helpers import closes, context, first_day_with_intents, replay

PARAMS = {
    "buy_limit": 30,
    "sell_limit": -30,
    "cash_pct": 20,
    "asset_rule": "custom",
    "tickers": ["AAA"],
    "leverage": False,
    "target_debt": 20,
}


def pullback(days_down: int) -> list[float]:
    """Alta firme por 300 pregões e uma queda de 1% ao dia: o IFR e a banda pedem compra, o MACD pede venda."""
    up = [100 * 1.002**i for i in range(300)]
    return up + [up[-1] * (1 - 0.01 * k) for k in range(1, days_down + 1)]


def rally() -> list[float]:
    """Queda firme por 300 pregões e uma alta de 1% ao dia: a nota despenca com o IFR e a banda."""
    down = [100 * 0.998**i for i in range(300)]
    return down + [down[-1] * 1.01**k for k in range(1, 6)]


def reading_of(prices: list[float]) -> Reading | None:
    tracked = replay(closes(prices), ThermometerState)
    assert tracked is not None
    state, bar = tracked
    return state.reading_with(bar.close)


@pytest.mark.parametrize(
    ("rsi", "vote"),
    [(30, 1.0), (10, 1.0), (40, 0.5), (50, 0.0), (60, -0.5), (70, -1.0), (95, -1.0)],
)
def test_the_rsi_votes_plus_one_at_30_minus_one_at_70_and_zero_at_50(
    rsi: float, vote: float
):
    assert rsi_vote(rsi) == pytest.approx(vote)


@pytest.mark.parametrize(
    ("close", "vote"),
    [
        (110, 1.0),
        (125, 1.0),
        (105, 0.5),
        (100, 0.0),
        (95, -0.5),
        (90, -1.0),
        (70, -1.0),
    ],
)
def test_the_long_average_votes_plus_one_ten_percent_above_and_minus_one_ten_percent_below(
    close: float, vote: float
):
    assert trend_vote(close, 100.0) == pytest.approx(vote)


@pytest.mark.parametrize(
    ("close", "vote"),
    [(18, 1.0), (15, 1.0), (19, 0.5), (20, 0.0), (21, -0.5), (22, -1.0), (30, -1.0)],
)
def test_bollinger_votes_plus_one_at_the_lower_band_minus_one_at_the_upper_and_zero_at_the_average(
    close: float, vote: float
):
    # Média de R$ 20 e desvio de R$ 1: a banda de 2 desvios vai de R$ 18 a R$ 22
    assert bollinger_vote(close, 20.0, 1.0) == pytest.approx(vote)


def test_bollinger_with_no_oscillation_votes_by_the_side_of_the_average():
    assert bollinger_vote(20.0, 20.0, 0.0) == 0.0
    assert bollinger_vote(19.0, 20.0, 0.0) == 1.0
    assert bollinger_vote(21.0, 20.0, 0.0) == -1.0


@pytest.mark.parametrize(
    ("gap", "vote"),
    [(1.0, 1.0), (3.0, 1.0), (0.5, 0.5), (0.0, 0.0), (-0.5, -0.5), (-2.0, -1.0)],
)
def test_macd_votes_plus_one_when_the_line_is_one_percent_of_the_price_above_the_signal(
    gap: float, vote: float
):
    # Preço de R$ 100: 1% são R$ 1 de diferença entre a linha e o sinal
    assert macd_vote(gap, 0.0, 100.0) == pytest.approx(vote)


def test_the_score_is_the_mean_of_the_four_votes():
    reading = Reading(rsi=1.0, trend=0.5, bollinger=0.0, macd=-0.5)

    assert reading.score == pytest.approx(0.25)


def test_the_reading_matches_the_batch_indicators_on_the_same_series():
    prices = pullback(3)
    series = cast(pd.Series, closes(prices)["close"])
    bands = indicators.bollinger(series, 20, 2)
    macd = indicators.macd(series)
    close = prices[-1]

    reading = reading_of(prices)

    assert reading is not None
    assert reading.rsi == pytest.approx(
        rsi_vote(float(indicators.rsi(series, 14).iloc[-1]))
    )
    assert reading.trend == pytest.approx(
        trend_vote(close, float(indicators.sma(series, 200).iloc[-1]))
    )
    std = float(bands.upper.iloc[-1] - bands.middle.iloc[-1]) / 2
    assert reading.bollinger == pytest.approx(
        bollinger_vote(close, float(bands.middle.iloc[-1]), std)
    )
    assert reading.macd == pytest.approx(
        macd_vote(float(macd.line.iloc[-1]), float(macd.signal.iloc[-1]), close)
    )


def test_the_reading_of_the_last_pushed_day_equals_the_reading_with_that_close():
    prices = pullback(3)
    state = ThermometerState()
    for price in prices[:-1]:
        state.push(Bar(price, price, price, price, 1000))
    expected = state.reading_with(prices[-1])
    state.push(Bar(prices[-1], prices[-1], prices[-1], prices[-1], 1000))

    assert state.reading() == expected


def test_a_stock_without_the_200_sessions_of_the_long_average_does_not_vote():
    assert reading_of(pullback(0)[:199]) is None
    assert reading_of(pullback(0)[:200]) is not None


def test_buys_on_the_day_the_score_passes_the_buy_limit():
    prices = pullback(3)

    ctx = first_day_with_intents(MarketThermometer(), prices, PARAMS, start=250)

    [intent] = ctx.intents
    price = Decimal(str(ctx.quotes["AAA"].close))
    assert intent.action is StrategyAction.BUY
    # 20% de R$ 10.000
    assert intent.quantity == int(Decimal(2000) // price)
    assert "+0,30" in intent.reason


def test_waits_while_the_score_has_not_passed_the_buy_limit():
    ctx = first_day_with_intents(MarketThermometer(), pullback(2), PARAMS, start=250)

    assert ctx.intents == []


def test_a_higher_buy_limit_waits_for_a_stronger_score():
    prices = pullback(7)
    strict = {**PARAMS, "buy_limit": 60}

    default = first_day_with_intents(MarketThermometer(), prices, PARAMS, start=250)
    waiting = first_day_with_intents(MarketThermometer(), prices, strict, start=250)

    assert [i.action for i in default.intents] == [StrategyAction.BUY]
    assert waiting.intents == []


def test_buys_only_on_the_day_of_the_cross_and_not_on_the_days_after():
    prices = pullback(4)

    ctx = first_day_with_intents(MarketThermometer(), prices, PARAMS, start=len(prices))

    # No quarto dia a nota segue acima do limite, mas ela já passou dele no terceiro
    assert ctx.intents == []


def test_sells_the_free_part_on_the_day_the_score_falls_below_the_sell_limit():
    ctx = first_day_with_intents(
        MarketThermometer(),
        rally(),
        PARAMS,
        start=250,
        holdings={"AAA": Holding("AAA", Decimal(100), Decimal(30), Decimal(50))},
    )

    [intent] = ctx.intents
    assert intent.action is StrategyAction.SELL
    # A parte presa em ordens abertas não é vendida
    assert intent.quantity == 70
    assert "-0,30" in intent.reason


def test_a_stock_without_enough_history_gets_no_order():
    ctx = first_day_with_intents(
        MarketThermometer(), pullback(3)[:150], PARAMS, start=1
    )

    assert ctx.intents == []


def test_the_view_lists_the_stocks_by_score_with_the_votes_and_leaves_the_one_without_score_last():
    ctx = context(
        history={"AAA": closes(pullback(3)), "BBB": closes([10.0] * 100)},
        holdings={"AAA": Holding("AAA", Decimal(5), Decimal(0), Decimal(50))},
    )
    ctx_params = {**PARAMS, "tickers": ["BBB", "AAA"]}

    view = MarketThermometer().view(ctx, ctx_params)

    assert isinstance(view, ThermometerViewDTO)
    assert (view.buy_limit, view.sell_limit) == (0.3, -0.3)
    assert view.needed_days == 201
    first, second = view.rows
    assert (first.ticker, first.verdict, first.held) == ("AAA", "buy", True)
    assert first.votes is not None
    assert first.score == pytest.approx(
        (first.votes.rsi + first.votes.trend + first.votes.bollinger + first.votes.macd)
        / 4,
        abs=0.01,
    )
    assert (second.ticker, second.score, second.votes, second.verdict) == (
        "BBB",
        None,
        None,
        None,
    )


def test_the_strategy_shows_the_thermometer_block():
    assert MarketThermometer.view_kind is StrategyView.THERMOMETER


def test_refuses_the_limits_out_of_range_in_portuguese():
    errors = MarketThermometer.validate(
        {**PARAMS, "buy_limit": 101, "sell_limit": 5}, {"AAA"}
    )

    assert (
        errors["buy_limit"]
        == "Comprar com nota acima de precisa ser de 0 a 100 centésimos."
    )
    assert (
        errors["sell_limit"]
        == "Vender com nota abaixo de precisa ser de -100 a 0 centésimos."
    )
