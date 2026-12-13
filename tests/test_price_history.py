from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from backend.core import repository
from backend.features.strategy.price_history import PriceHistory
from backend.features.technical_analysis.streaming import Bar


class FixedFactor:
    """Impacto que multiplica todos os dias pelo mesmo fator."""

    def __init__(self, factor: float):
        self.factor = factor
        self.requested: list[list[date]] = []

    def priced_by_book(self, ticker: str) -> bool:
        return False

    def factors_on(self, ticker: str, days: list[date]) -> dict[date, float]:
        self.requested.append(list(days))
        return {day: self.factor for day in days}


@pytest.fixture
def frame(monkeypatch: pytest.MonkeyPatch) -> pd.DataFrame:
    index = pd.bdate_range("2020-01-01", periods=10)
    prices = pd.DataFrame(
        {
            "open": [10.0 + i for i in range(10)],
            "high": [11.0 + i for i in range(10)],
            "low": [9.0 + i for i in range(10)],
            "close": [10.5 + i for i in range(10)],
            "volume": list(range(100, 110)),
        },
        index=index,
    )
    loads: list[list[str]] = []

    def _get_price_frame(tickers, end_date, simulation_id):
        loads.append(list(tickers))
        return {t: prices for t in tickers}

    monkeypatch.setattr(repository.stock, "get_price_frame", _get_price_frame)
    prices.attrs["loads"] = loads
    return prices


def _history(factor: float = 1.0) -> PriceHistory:
    return PriceHistory(1, date(2020, 12, 31), FixedFactor(factor))  # pyright: ignore[reportArgumentType]


def test_window_ends_on_the_requested_day(frame: pd.DataFrame):
    window = _history().window("ABCD", date(2020, 1, 8), 3)

    assert list(window.index) == list(frame.index[3:6])
    assert window["close"].tolist() == [13.5, 14.5, 15.5]
    assert window["volume"].tolist() == [103, 104, 105]


def test_window_scales_prices_by_the_factor_and_keeps_volume(frame: pd.DataFrame):
    window = _history(1.02).window("ABCD", date(2020, 1, 3), 5)

    assert window["open"].tolist() == [10.2, 11.22, 12.24]
    assert window["close"].tolist() == [10.71, 11.73, 12.75]
    assert window["volume"].tolist() == [100, 101, 102]


def test_window_on_a_non_trading_day_ends_on_the_previous_session(frame: pd.DataFrame):
    saturday = date(2020, 1, 4)

    window = _history().window("ABCD", saturday, 2)

    assert list(window.index) == list(frame.index[1:3])


def test_window_before_the_history_is_empty(frame: pd.DataFrame):
    window = _history().window("ABCD", date(2019, 12, 1), 5)

    assert window.empty
    assert list(window.columns) == ["open", "high", "low", "close", "volume"]


def test_each_ticker_is_read_from_the_database_once(frame: pd.DataFrame):
    history = _history()

    for day in (date(2020, 1, 3), date(2020, 1, 6), date(2020, 1, 7)):
        history.window("ABCD", day, 2)

    assert frame.attrs["loads"] == [["ABCD"]]


class Closes:
    """Indicador que guarda os fechamentos que entraram."""

    def __init__(self) -> None:
        self.closes: list[float] = []

    def push(self, bar: Bar) -> None:
        self.closes.append(bar.close)


class Switchable(FixedFactor):
    """Impacto que passa a precificar o ativo pelo livro de ofertas, e então vale 1 em todos os dias."""

    def __init__(self, factor: float):
        super().__init__(factor)
        self.by_book = False

    def priced_by_book(self, ticker: str) -> bool:
        return self.by_book

    def factors_on(self, ticker: str, days: list[date]) -> dict[date, float]:
        self.requested.append(list(days))
        return {day: 1.0 if self.by_book else self.factor for day in days}


def _tracked_history(impact: FixedFactor) -> PriceHistory:
    return PriceHistory(1, date(2020, 12, 31), impact)  # pyright: ignore[reportArgumentType]


def test_track_holds_the_sessions_before_today_and_the_candle_of_today(
    frame: pd.DataFrame,
):
    tracked = _history(1.02).track("ABCD", Closes, today=date(2020, 1, 6))

    assert tracked is not None
    closes, bar = tracked
    assert closes.closes == [10.71, 11.73, 12.75]
    assert bar.close == 13.77
    assert bar.volume == 103


def test_track_is_shared_and_does_not_repeat_a_session(frame: pd.DataFrame):
    history = _history()
    today = date(2020, 1, 6)

    first = history.track("ABCD", Closes, today=today)
    second = history.track("ABCD", Closes, today=today)

    assert first is not None and second is not None
    assert first[0] is second[0]
    assert second[0].closes == [10.5, 11.5, 12.5]


def test_track_advances_one_session_at_a_time(frame: pd.DataFrame):
    history = _history()

    history.track("ABCD", Closes, today=date(2020, 1, 3))
    tracked = history.track("ABCD", Closes, today=date(2020, 1, 6))

    assert tracked is not None
    assert tracked[0].closes == [10.5, 11.5, 12.5]
    # O segundo pedido lê só o pregão que passou a ser anterior e o de hoje
    assert history._price_impact.requested[-1] == [date(2020, 1, 3), date(2020, 1, 6)]  # pyright: ignore[reportAttributeAccessIssue]


def test_track_before_the_history_is_empty(frame: pd.DataFrame):
    assert _history().track("ABCD", Closes, today=date(2019, 12, 1)) is None


def test_track_restarts_from_the_whole_series_when_the_ticker_is_priced_by_the_book(
    frame: pd.DataFrame,
):
    impact = Switchable(1.02)
    history = _tracked_history(impact)
    history.track("ABCD", Closes, today=date(2020, 1, 3))

    impact.by_book = True
    tracked = history.track("ABCD", Closes, today=date(2020, 1, 6))

    assert tracked is not None
    assert tracked[0].closes == [10.5, 11.5, 12.5]
    assert tracked[1].close == 13.5


def test_track_restarts_when_the_day_goes_back(frame: pd.DataFrame):
    history = _history()
    history.track("ABCD", Closes, today=date(2020, 1, 8))

    tracked = history.track("ABCD", Closes, today=date(2020, 1, 3))

    assert tracked is not None
    assert tracked[0].closes == [10.5, 11.5]
    assert tracked[1].close == 12.5


def test_track_of_a_resumed_game_reaches_the_state_of_a_continuous_one(
    frame: pd.DataFrame,
):
    continuous = _history(1.02)
    for day in frame.index[:8]:
        continuous.track("ABCD", Closes, today=day.date())
    resumed = _history(1.02).track("ABCD", Closes, today=frame.index[7].date())
    advanced = continuous.track("ABCD", Closes, today=frame.index[7].date())

    assert resumed is not None and advanced is not None
    assert resumed[0].closes == advanced[0].closes
    assert resumed[1] == advanced[1]
