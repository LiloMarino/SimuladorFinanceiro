from __future__ import annotations

import math
from typing import cast

import numpy as np
import pandas as pd
import pytest

from backend.features.strategy.breakout import Channel, _channel
from backend.features.strategy.moving_average import AverageGap, _crossings
from backend.features.technical_analysis import indicators
from backend.features.technical_analysis.streaming import (
    Bar,
    BollingerBands,
    SeededEma,
    StreamingMacd,
    WilderRsi,
    Window,
)

DAYS = 1500
TOLERANCE = 1e-9


@pytest.fixture(scope="module")
def candles() -> pd.DataFrame:
    """Uma série longa com dias de preço parado, que é onde a conta mais se confunde."""
    rng = np.random.default_rng(7)
    close = np.round(50 + np.cumsum(rng.normal(0, 1, DAYS)), 2)
    flat = rng.random(DAYS) < 0.09
    for day in range(1, DAYS):
        if flat[day]:
            close[day] = close[day - 1]
    high = np.round(close + rng.random(DAYS), 2)
    low = np.round(close - rng.random(DAYS), 2)
    volume = rng.integers(1_000, 50_000, DAYS)
    index = pd.bdate_range("2000-01-03", periods=DAYS)
    return pd.DataFrame(
        {"open": close, "high": high, "low": low, "close": close, "volume": volume},
        index=index,
    )


def _column(frame: pd.DataFrame, name: str) -> pd.Series:
    return cast(pd.Series, frame[name])


def _bars(frame: pd.DataFrame) -> list[Bar]:
    columns = ["open", "high", "low", "close", "volume"]
    return [Bar(*row) for row in frame[columns].itertuples(index=False, name=None)]


def _same(new: float, old: float) -> bool:
    if math.isnan(old):
        return math.isnan(new)
    return abs(new - old) < TOLERANCE


@pytest.mark.parametrize("period", [2, 5, 14, 30])
def test_wilder_rsi_follows_the_series_day_by_day(candles: pd.DataFrame, period: int):
    expected = indicators.rsi(_column(candles, "close"), period).tolist()
    state = WilderRsi(period)

    for bar, old in zip(_bars(candles), expected, strict=True):
        assert _same(state.value_with(bar.close), old)
        state.push(bar)
        assert _same(state.value(), old)


@pytest.mark.parametrize("size", [3, 20, 200])
def test_window_matches_the_rolling_mean_max_and_min(candles: pd.DataFrame, size: int):
    close = _column(candles, "close")
    mean = indicators.sma(close, size).tolist()
    top = close.rolling(size).max().tolist()
    bottom = close.rolling(size).min().tolist()
    window = Window(size)

    for value, old_mean, old_top, old_bottom in zip(
        close, mean, top, bottom, strict=True
    ):
        assert _same(window.mean_with(value), old_mean)
        window.push(value)
        assert _same(window.mean(), old_mean)
        assert _same(window.max(), old_top)
        assert _same(window.min(), old_bottom)


@pytest.mark.parametrize("size", [5, 20, 60])
def test_window_deviation_matches_the_bollinger_spread(
    candles: pd.DataFrame, size: int
):
    close = _column(candles, "close")
    expected = close.rolling(size).std(ddof=0).tolist()
    window = Window(size)

    for value, old in zip(close, expected, strict=True):
        assert _same(window.std_with(value), old)
        window.push(value)
        assert _same(window.std(), old)


@pytest.mark.parametrize(("period", "deviations"), [(20, 2.0), (10, 1.0), (60, 3.0)])
def test_bollinger_bands_match_the_series_day_by_day(
    candles: pd.DataFrame, period: int, deviations: float
):
    expected = indicators.bollinger(_column(candles, "close"), period, deviations)
    state = BollingerBands(period)

    for bar, lower, middle, upper in zip(
        _bars(candles),
        expected.lower.tolist(),
        expected.middle.tolist(),
        expected.upper.tolist(),
        strict=True,
    ):
        before = state.bands_with(bar.close, deviations)
        assert _same(before.lower, lower)
        assert _same(before.middle, middle)
        assert _same(before.upper, upper)
        state.push(bar)
        now = state.bands(deviations)
        assert _same(now.lower, lower)
        assert _same(now.upper, upper)


@pytest.mark.parametrize("period", [3, 12, 26])
def test_seeded_ema_matches_the_series(candles: pd.DataFrame, period: int):
    close = _column(candles, "close")
    expected = indicators.ema(close, period).tolist()
    state = SeededEma(period)

    for value, old in zip(close, expected, strict=True):
        assert _same(state.value_with(value), old)
        state.push(value)
        assert _same(state.value(), old)


def test_streaming_macd_matches_the_series_day_by_day(candles: pd.DataFrame):
    macd = indicators.macd(_column(candles, "close"))
    state = StreamingMacd()

    for bar, line, signal in zip(
        _bars(candles), macd.line.tolist(), macd.signal.tolist(), strict=True
    ):
        assert _same(state.line_with(bar.close), line)
        assert _same(state.signal_with(bar.close), signal)
        state.push(bar)
        assert _same(state.line(), line)
        assert _same(state.signal(), signal)


def test_average_gap_follows_the_series_as_the_window_slides(candles: pd.DataFrame):
    short, long_ = 20, 100
    short_avg, long_avg, _, _ = _crossings(_column(candles, "close"), short, long_)
    gap = (short_avg - long_avg).tolist()
    state = AverageGap(short, long_)

    for position, bar in enumerate(_bars(candles)):
        assert _same(state.with_close(bar.close), gap[position])
        if position:
            assert _same(state.before(), gap[position - 1])
        state.push(bar)


def test_channel_follows_the_series_as_the_window_slides(candles: pd.DataFrame):
    high_window, exit_window = 20, 10
    upper, lower, _, _ = _channel(candles, high_window, exit_window, 150)
    average_volume = (
        indicators.sma(_column(candles, "volume"), high_window).shift(1).tolist()
    )
    state = Channel(high_window, exit_window)

    for position, bar in enumerate(_bars(candles)):
        assert _same(state.upper(), upper.iloc[position])
        assert _same(state.lower(), lower.iloc[position])
        assert _same(state.average_volume(), average_volume[position])
        state.push(bar)


def test_a_flat_price_has_no_strength_for_either_side():
    state = WilderRsi(3)
    for _ in range(5):
        state.push(Bar(10.0, 10.0, 10.0, 10.0, 0))

    assert state.value() == 50.0
    assert state.value_with(10.0) == 50.0
