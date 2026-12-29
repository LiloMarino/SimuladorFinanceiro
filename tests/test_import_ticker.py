"""O código da B3 fica na base sem o `.SA`, que só entra ao falar com o yfinance."""

from __future__ import annotations

from typing import Any, ClassVar

import pandas as pd
import pytest

from backend.features.import_data import importer_service
from backend.routes import importer


@pytest.mark.parametrize(
    ("typed", "stored"),
    [("PETR4", "PETR4"), (" petr4.sa ", "PETR4"), ("BTC-USD", "BTC-USD")],
)
def test_bare_ticker_drops_the_suffix(typed: str, stored: str) -> None:
    assert importer_service.bare_ticker(typed) == stored


@pytest.mark.parametrize(
    ("ticker", "symbol"),
    [
        ("PETR4", "PETR4.SA"),
        ("KNRI11", "KNRI11.SA"),
        ("BTC-USD", "BTC-USD"),
        ("AAPL", "AAPL"),
        ("^BVSP", "^BVSP"),
    ],
)
def test_yfinance_symbol_adds_the_suffix_only_to_b3_codes(
    ticker: str, symbol: str
) -> None:
    assert importer_service.yfinance_symbol(ticker) == symbol


def _prices() -> pd.DataFrame:
    return pd.DataFrame(
        {"Open": [1.0], "High": [1.0], "Low": [1.0], "Close": [1.0], "Volume": [1.0]},
        index=pd.to_datetime(["2024-01-02"]),
    )


def test_download_asks_yfinance_for_the_symbol(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[Any] = []

    def download(symbol: Any, **_kwargs: object) -> pd.DataFrame:
        asked.append(symbol)
        return _prices()

    monkeypatch.setattr(importer_service.yf, "download", download)
    importer_service.from_yfinance("PETR4")
    importer_service.from_yfinance("BTC-USD", "2024-01-01", "2024-02-01")
    assert asked == ["PETR4.SA", "BTC-USD"]


def test_batch_asks_for_symbols_and_answers_by_stored_code(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[Any] = []
    columns = pd.MultiIndex.from_product(
        [["PETR4.SA", "BTC-USD"], ["Open", "High", "Low", "Close", "Volume"]]
    )
    frame = pd.DataFrame(
        [[1.0] * 10], columns=columns, index=pd.to_datetime(["2024-01-02"])
    )

    def download(symbols: Any, **_kwargs: object) -> pd.DataFrame:
        asked.append(symbols)
        return frame

    monkeypatch.setattr(importer_service.yf, "download", download)
    result = importer_service.from_yfinance_batch(["PETR4", "BTC-USD"])
    assert asked == [["PETR4.SA", "BTC-USD"]]
    assert list(result) == ["PETR4", "BTC-USD"]


def test_session_without_close_stays_out(monkeypatch: pytest.MonkeyPatch) -> None:
    """O pregão em andamento chega sem fechamento: os dois caminhos o deixam de fora."""
    days = pd.to_datetime(["2026-11-26", "2026-11-27"])
    prices = {"Open": [1.0, 1.0], "High": [1.0, 1.0], "Low": [1.0, 1.0]}
    single = pd.DataFrame(
        {**prices, "Close": [1.0, float("nan")], "Volume": [10, 10]}, index=days
    )
    columns = pd.MultiIndex.from_product(
        [["AAPL", "MSFT"], ["Open", "High", "Low", "Close", "Volume"]]
    )
    batch = pd.DataFrame(
        [[*row, *row] for row in single.to_numpy()], columns=columns, index=days
    )
    frames = iter([single, batch])
    monkeypatch.setattr(importer_service.yf, "download", lambda *_a, **_k: next(frames))

    alone = importer_service.from_yfinance("AAPL")
    together = importer_service.from_yfinance_batch(["AAPL", "MSFT"])["AAPL"]
    assert list(alone.index) == list(together.index) == [days[0]]


def test_profile_is_requested_by_symbol(monkeypatch: pytest.MonkeyPatch) -> None:
    asked: list[str] = []

    class Ticker:
        info: ClassVar[dict[str, Any]] = {"longName": "Petrobras"}

        def __init__(self, symbol: str) -> None:
            asked.append(symbol)

    monkeypatch.setattr(importer_service.yf, "Ticker", Ticker)
    profile = importer_service._download_profile("PETR4")
    assert (asked, profile.ticker) == (["PETR4.SA"], "PETR4")


def test_requests_carry_the_code_without_the_suffix() -> None:
    """`PETR4.SA` digitado chega ao serviço como `PETR4`, no lote também."""
    single = importer.ImportYFinanceRequest(ticker="PETR4.SA")
    batch = importer.ImportYFinanceBatchRequest(tickers=["vale3.sa", "BTC-USD"])
    assert (single.ticker, batch.tickers) == ("PETR4", ["VALE3", "BTC-USD"])


class _NotFoundError(OSError):
    """O erro de HTTP do yfinance: carrega a resposta que o originou."""

    def __init__(self) -> None:
        super().__init__("404 Not Found")
        self.response = type("Response", (), {"status_code": 404})()


def _profile_source(monkeypatch: pytest.MonkeyPatch, error: Exception) -> list[object]:
    """Perfil sem cópia guardada e fonte que levanta `error`; devolve o que foi gravado."""
    saved: list[object] = []

    def download(_ticker: str) -> object:
        raise error

    monkeypatch.setattr(
        importer_service.repository.stock, "get_ticker_profile", lambda _t: None
    )
    monkeypatch.setattr(
        importer_service.repository.stock, "save_ticker_profile", saved.append
    )
    monkeypatch.setattr(importer_service, "_download_profile", download)
    return saved


@pytest.mark.parametrize("error", [ConnectionError("sem rede"), _NotFoundError()])
def test_a_source_failure_returns_nothing_and_saves_nothing(
    monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    saved = _profile_source(monkeypatch, error)

    assert importer_service.fetch_profile("PETR4") is None
    assert saved == []


def test_a_bug_in_reading_the_profile_surfaces(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    saved = _profile_source(monkeypatch, ValueError("campo inesperado"))

    with pytest.raises(ValueError, match="campo inesperado"):
        importer_service.fetch_profile("PETR4")
    assert saved == []


def test_a_session_with_only_the_close_waits_for_the_next_import() -> None:
    nan = float("nan")
    frame = pd.DataFrame(
        {
            "Open": [163.3, nan, 0.0],
            "High": [165.0, nan, 0.0],
            "Low": [163.0, nan, 0.0],
            "Close": [164.7, nan, 164.6],
            "Volume": [100.0, nan, 0.0],
        },
        index=pd.to_datetime(["2026-12-23", "2026-12-24", "2026-12-28"]),
    )

    complete = importer_service.complete_sessions(frame)

    assert list(complete.index) == [pd.Timestamp("2026-12-23")]
