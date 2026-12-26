"""Toda mudança da Central de dados chega à sala pelo aviso `import_assets_update`; ler não avisa."""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any

import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from backend.core import repository
from backend.core.dto.generated_future import FutureParamsDTO, GeneratedFutureDTO
from backend.core.dto.price_correction import PriceCorrectionResultDTO
from backend.core.dto.series_coverage import SeriesCoverageDTO, SeriesKind
from backend.core.enum import AssetClass, Currency, IndicatorSeries
from backend.features.import_data import announcement, importer_service
from backend.features.import_data.indicators import SeriesRefresh
from backend.routes import importer
from backend.routes.dependencies.simulation import require_no_active_simulation
from tests.fakes import as_host

BASE = "/api/import-assets"
NOTICE = ("import_assets_update", {})
STATE = {"government_share": "0.36", "shares": 1000, "lever": "FUEL"}
FUTURE = {
    "until": "2005-06-30",
    "seed": 1,
    "temperature": 1,
    "inflation_level": 0,
    "surge_frequency": 0,
    "surge_intensity": 6,
}


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, Any]]:
    """Os avisos que o servidor publicou na sala, na ordem."""
    events: list[tuple[str, Any]] = []
    monkeypatch.setattr(
        announcement, "notify", lambda event, payload: events.append((event, payload))
    )
    return events


@pytest.fixture
def api(database: Engine) -> TestClient:
    app = FastAPI()
    app.include_router(importer.import_router)
    app.dependency_overrides[require_no_active_simulation] = lambda: None
    as_host(app)
    return TestClient(app, raise_server_exceptions=False)


@pytest.fixture
def stock(database: Engine) -> str:
    repository.stock.add_stock("PETR4", "Petrobras", AssetClass.STOCK)
    return "PETR4"


def coverage(ticker: str) -> SeriesCoverageDTO:
    return SeriesCoverageDTO(
        kind=SeriesKind.STOCK,
        key=ticker,
        name=ticker,
        provider=None,
        start=date(2024, 1, 2),
        real_end=date(2024, 1, 2),
        generated_end=None,
        corrected_days=0,
        has_generated_future=True,
        asset_class=AssetClass.STOCK,
        origin=None,
        segment=None,
    )


def test_changing_class_origin_and_segment_notifies_each_time(
    api: TestClient, sent: list, stock: str
) -> None:
    changes = [
        api.put(f"{BASE}/stocks/{stock}/asset-class", json={"asset_class": "FII"}),
        api.put(f"{BASE}/stocks/{stock}/origin", json={"origin": "FOREIGN"}),
        api.put(
            f"{BASE}/stocks/{stock}/segment",
            json={"sector": "Energia", "segment": "Petróleo"},
        ),
        api.delete(f"{BASE}/stocks/{stock}/segment"),
    ]

    assert [r.status_code for r in changes] == [204] * 4
    assert sent == [NOTICE] * 4


def test_marking_and_unmarking_a_state_company_notifies(
    api: TestClient, sent: list, stock: str
) -> None:
    marked = api.put(f"{BASE}/stocks/{stock}/state", json=STATE)
    unmarked = api.delete(f"{BASE}/stocks/{stock}/state")

    assert (marked.status_code, unmarked.status_code) == (204, 204)
    assert sent == [NOTICE] * 2


def test_deleting_a_stock_notifies(api: TestClient, sent: list, stock: str) -> None:
    assert api.delete(f"{BASE}/stocks/{stock}").status_code == 204
    assert sent == [NOTICE]


def test_a_change_that_is_refused_does_not_notify(api: TestClient, sent: list) -> None:
    refused = [
        api.put(f"{BASE}/stocks/NADA3/asset-class", json={"asset_class": "FII"}),
        api.put(f"{BASE}/stocks/NADA3/state", json=STATE),
        api.delete(f"{BASE}/stocks/NADA3"),
    ]

    assert [r.status_code for r in refused] == [404] * 3
    assert sent == []


def test_saving_the_settings_notifies(api: TestClient, sent: list) -> None:
    response = api.put(f"{BASE}/settings", json={"correct_price_errors": False})

    assert response.status_code == 200
    assert sent == [NOTICE]


def test_correcting_price_errors_notifies(
    api: TestClient, sent: list, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        importer,
        "correct_stored_prices",
        lambda: PriceCorrectionResultDTO(corrected_days=2, stocks=1),
    )

    assert api.post(f"{BASE}/correct-price-errors").status_code == 200
    assert sent == [NOTICE]


def test_refreshing_a_profile_notifies(
    api: TestClient, sent: list, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(importer, "refresh_profile", lambda _ticker: None)

    assert api.post(f"{BASE}/stocks/PETR4/profile/refresh").status_code == 204
    assert sent == [NOTICE]


def test_importing_from_yfinance_and_from_csv_notifies(
    api: TestClient, sent: list, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(importer, "update_from_yfinance", lambda *_a: None)
    monkeypatch.setattr(importer, "update_from_csv", lambda *_a: None)
    monkeypatch.setattr(importer, "imported_series", coverage)

    from_yfinance = api.post(f"{BASE}/yfinance", json={"ticker": "PETR4"})
    from_csv = api.post(
        f"{BASE}/csv",
        data={"ticker": "VALE3"},
        files={"csv_file": ("vale3.csv", b"Date,Close\n")},
    )

    assert (from_yfinance.status_code, from_csv.status_code) == (200, 200)
    assert sent == [NOTICE] * 2


def test_an_import_that_finds_no_session_does_not_notify(
    api: TestClient, sent: list, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(importer, "update_from_yfinance", lambda *_a: None)
    monkeypatch.setattr(importer, "get_series_coverage", lambda: [])

    assert api.post(f"{BASE}/yfinance", json={"ticker": "ZZZZ3"}).status_code == 404
    assert sent == []


def test_refreshing_one_indicator_notifies_only_when_it_arrives(
    api: TestClient, sent: list, monkeypatch: pytest.MonkeyPatch
) -> None:
    results = iter([SeriesRefresh(succeeded=True), SeriesRefresh(succeeded=False)])
    monkeypatch.setattr(importer, "refresh_series", lambda *_a: next(results))

    arrived = api.post(f"{BASE}/indicators/CDI")
    failed = api.post(f"{BASE}/indicators/CDI")

    assert (arrived.status_code, failed.status_code) == (200, 502)
    assert sent == [NOTICE]


def test_refreshing_all_indicators_notifies_even_when_one_fails(
    api: TestClient, sent: list, monkeypatch: pytest.MonkeyPatch
) -> None:
    results = iter([[], [IndicatorSeries.CDI]])
    monkeypatch.setattr(importer, "refresh_indicators", lambda **_k: next(results))

    complete = api.post(f"{BASE}/indicators")
    partial = api.post(f"{BASE}/indicators")

    assert (complete.status_code, partial.status_code) == (204, 502)
    assert sent == [NOTICE] * 2


def test_recording_the_future_notifies(
    api: TestClient, sent: list, monkeypatch: pytest.MonkeyPatch
) -> None:
    recorded = GeneratedFutureDTO(
        **FutureParamsDTO.model_validate(FUTURE).model_dump(),
        generated_at=datetime.now(UTC),
        real_advanced_until=None,
        saved_simulations_on_future=0,
    )
    monkeypatch.setattr(importer, "record", lambda _params: recorded)

    assert api.post(f"{BASE}/future", json=FUTURE).status_code == 200
    assert sent == [NOTICE]


def stub_batch(monkeypatch: pytest.MonkeyPatch, failing: set[str]) -> list[str]:
    """Lote de três ativos em que os de `failing` quebram ao gravar; devolve os gravados."""
    saved: list[str] = []

    def upsert(_df: pd.DataFrame, ticker: str, **_kwargs: object) -> None:
        if ticker in failing:
            raise RuntimeError(ticker)
        saved.append(ticker)

    monkeypatch.setattr(
        importer_service,
        "from_yfinance_batch",
        lambda tickers: {ticker: pd.DataFrame() for ticker in tickers},
    )
    monkeypatch.setattr(importer_service, "fetch_currency", lambda _t: Currency.BRL)
    monkeypatch.setattr(importer_service, "upsert_dataframe", upsert)
    monkeypatch.setattr(
        importer,
        "get_series_coverage",
        lambda: [coverage(ticker) for ticker in ("AAA3", "BBB3", "CCC3")],
    )
    return saved


def test_a_batch_refresh_notifies_once_when_everything_arrives(
    api: TestClient, sent: list, monkeypatch: pytest.MonkeyPatch
) -> None:
    saved = stub_batch(monkeypatch, failing=set())

    response = api.post(
        f"{BASE}/yfinance/batch", json={"tickers": ["AAA3", "BBB3", "CCC3"]}
    )

    assert response.status_code == 200
    assert saved == ["AAA3", "BBB3", "CCC3"]
    assert sent == [NOTICE]


def test_a_batch_refresh_notifies_even_when_one_asset_fails(
    api: TestClient, sent: list, monkeypatch: pytest.MonkeyPatch
) -> None:
    saved = stub_batch(monkeypatch, failing={"BBB3"})

    response = api.post(
        f"{BASE}/yfinance/batch", json={"tickers": ["AAA3", "BBB3", "CCC3"]}
    )

    assert response.status_code == 200
    assert [(i["ticker"], i["outcome"]) for i in response.json()] == [
        ("AAA3", "imported"),
        ("BBB3", "failed"),
        ("CCC3", "imported"),
    ]
    assert saved == ["AAA3", "CCC3"]
    assert sent == [NOTICE]


def test_reading_and_previewing_never_notify(
    api: TestClient, sent: list, monkeypatch: pytest.MonkeyPatch, stock: str
) -> None:
    monkeypatch.setattr(importer, "get_future", lambda: None)
    monkeypatch.setattr(importer, "preview", lambda _request: None)
    monkeypatch.setattr(importer, "cancel_recording", lambda: None)

    reads = [
        api.get(f"{BASE}/coverage"),
        api.get(f"{BASE}/settings"),
        api.get(f"{BASE}/sectors"),
        api.get(f"{BASE}/stocks/{stock}/state"),
        api.get(f"{BASE}/future"),
        api.post(f"{BASE}/future/cancel"),
    ]

    assert [r.status_code for r in reads] == [200, 200, 200, 200, 200, 204]
    assert sent == []
