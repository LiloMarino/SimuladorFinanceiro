from backend.features.variable_income.entities.candle import Candle


class MarketData:
    """A última vela de cada ticker, a referência de preço do pregão."""

    def __init__(self) -> None:
        self._last: dict[str, Candle] = {}

    def add_candle(self, candle: Candle) -> None:
        self._last[candle.ticker] = candle

    def get_last(self, ticker: str) -> Candle | None:
        return self._last.get(ticker)
