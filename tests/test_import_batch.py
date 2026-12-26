"""Importar vários códigos de uma vez: uma chamada à fonte e o resultado de cada código."""

from __future__ import annotations

import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from backend.core.enum import Currency
from backend.features.import_data import importer_service
from backend.routes import importer
from backend.routes.dependencies.simulation import require_no_active_simulation
from tests.fakes import as_host

URL = "/api/import-assets/yfinance/batch"
DAYS = pd.to_datetime(["2024-01-02", "2024-01-03"])
FIELDS = ["Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"]
INFO = {
    "BBDC4": {"sector": "Financial Services", "industry": "Banks - Regional"},
    "WEGE3": {"sector": "Industrials", "industry": "Specialty Industrial Machinery"},
}


@pytest.fixture
def api(database: Engine) -> TestClient:
    app = FastAPI()
    app.include_router(importer.import_router)
    app.dependency_overrides[require_no_active_simulation] = lambda: None
    as_host(app)
    return TestClient(app, raise_server_exceptions=False)


def _prices() -> pd.DataFrame:
    values = [100.0, 102.0, 99.0, 101.0, 1000.0, 0.0, 0.0]
    return pd.DataFrame([values] * len(DAYS), index=DAYS, columns=FIELDS)


def _source(monkeypatch: pytest.MonkeyPatch, available: list[str]) -> list[list[str]]:
    """O yfinance devolve preço só dos códigos de `available`; registra cada download."""
    downloads: list[list[str]] = []

    def download(symbols: list[str] | str, **_kwargs: object) -> pd.DataFrame:
        wanted = [symbols] if isinstance(symbols, str) else symbols
        downloads.append(wanted)
        found = [s for s in wanted if s.removesuffix(".SA") in available]
        if not found:
            return pd.DataFrame()
        if isinstance(symbols, str):
            return _prices()
        return pd.concat({s: _prices() for s in found}, axis=1)

    monkeypatch.setattr(importer_service.yf, "download", download)
    monkeypatch.setattr(importer_service, "fetch_currency", lambda _t: Currency.BRL)
    monkeypatch.setattr(
        importer_service, "fetch_shares_outstanding", lambda _ticker: None
    )
    monkeypatch.setattr(
        importer_service, "fetch_info", lambda ticker: INFO.get(ticker, {})
    )
    return downloads


def test_a_batch_imports_the_found_codes_and_reports_the_missing_one(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    downloads = _source(monkeypatch, ["BBDC4", "WEGE3"])

    response = api.post(URL, json={"tickers": ["BBDC4", "WEGE3", "XXXX9"]})

    assert response.status_code == 200
    assert len(downloads) == 1
    items = {item["ticker"]: item for item in response.json()}
    assert [(i["ticker"], i["outcome"]) for i in response.json()] == [
        ("BBDC4", "imported"),
        ("WEGE3", "imported"),
        ("XXXX9", "not_found"),
    ]
    assert items["BBDC4"]["imported"]["coverage"]["segment"] == {
        "sector": "Financeiro",
        "segment": "Banks - Regional",
    }
    assert items["WEGE3"]["imported"]["coverage"]["segment"] is not None
    assert items["BBDC4"]["imported"]["coverage"]["start"] == "2024-01-02"
    assert items["XXXX9"]["imported"] is None
    assert items["XXXX9"]["reason"]


def test_a_failing_code_does_not_stop_the_next_ones(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _source(monkeypatch, ["BBDC4", "WEGE3", "PETR4"])
    real_upsert = importer_service.upsert_dataframe

    def upsert(df: pd.DataFrame, ticker: str, **kwargs: object):
        if ticker == "WEGE3":
            raise RuntimeError("falha ao gravar")
        return real_upsert(df, ticker, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(importer_service, "upsert_dataframe", upsert)

    response = api.post(URL, json={"tickers": ["BBDC4", "WEGE3", "PETR4"]})

    assert response.status_code == 200
    assert [(i["ticker"], i["outcome"]) for i in response.json()] == [
        ("BBDC4", "imported"),
        ("WEGE3", "failed"),
        ("PETR4", "imported"),
    ]
    assert response.json()[1]["reason"] == "falha ao gravar"


def test_a_single_missing_code_is_not_found_instead_of_an_error(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _source(monkeypatch, [])

    response = api.post(URL, json={"tickers": ["XXXX9"]})

    assert response.status_code == 200
    assert [(i["ticker"], i["outcome"]) for i in response.json()] == [
        ("XXXX9", "not_found")
    ]


def test_a_repeated_code_is_imported_once(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _source(monkeypatch, ["BBDC4", "WEGE3"])

    response = api.post(URL, json={"tickers": ["BBDC4", "WEGE3", "BBDC4"]})

    assert [i["ticker"] for i in response.json()] == ["BBDC4", "WEGE3"]
