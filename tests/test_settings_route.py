"""`/api/settings` mostra o modo debug do servidor e nunca o grava no usuário; o perfil atravessa as preferências."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend import config
from backend.config.paths import app_files_dir
from backend.core import repository
from backend.core.dto.user import UserDTO
from backend.core.repository.settings import SettingsRepository
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.user_manager import UserManager
from backend.features.strategy import catalog
from backend.routes import settings as settings_route
from backend.routes.dependencies import get_client_id, get_current_user
from backend.routes.settings import settings_router
from tests.fakes import as_host

PREFERENCES = {
    "notifications": {
        "news_position": "STRIP",
        "news": {"TERM_STARTED": "WINDOW"},
        "toasts": {"ORDER_EXECUTED": False},
    },
}


class _FakeSettingsRepository(SettingsRepository):
    def __init__(self) -> None:
        self.stored: dict[str, Any] = {}

    def get_by_user_id(self, _user_id: int) -> dict[str, Any]:  # type: ignore[override]
        return self.stored

    def update_by_user_id(self, _user_id: int, settings: dict[str, Any]) -> None:  # type: ignore[override]
        self.stored = settings


@pytest.fixture
def stored(monkeypatch: pytest.MonkeyPatch) -> _FakeSettingsRepository:
    fake = _FakeSettingsRepository()
    monkeypatch.setattr(repository, "settings", fake)
    monkeypatch.setattr(UserManager, "get_user_id", classmethod(lambda *_: 1))
    return fake


@pytest.fixture
def client(stored: _FakeSettingsRepository) -> Iterator[TestClient]:
    app = FastAPI()
    app.include_router(settings_router)
    app.dependency_overrides[get_client_id] = uuid4
    yield TestClient(app)


@pytest.mark.parametrize("enabled", [False, True])
def test_get_reports_the_server_debug_mode(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, enabled: bool
) -> None:
    monkeypatch.setattr(config.toml.debug, "enabled", enabled)

    assert client.get("/api/settings").json()["debug"] is enabled


def test_put_does_not_store_a_debug_sent_by_the_client(
    client: TestClient, stored: _FakeSettingsRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(config.toml.debug, "enabled", False)

    response = client.put("/api/settings", json={**PREFERENCES, "debug": True})

    assert "debug" not in stored.stored
    assert response.json()["debug"] is False


def test_settings_stored_before_the_indicators_get_them_with_nothing_on(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    stored.stored = PREFERENCES

    indicators = client.get("/api/settings").json()["indicators"]

    assert indicators["visible"] == []
    assert indicators["params"]["rsi_period"] == 14


def test_indicators_stored_without_the_order_lines_get_them_on(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    stored.stored = {
        **PREFERENCES,
        "indicators": {"visible": ["rsi"], "patterns": False},
    }

    indicators = client.get("/api/settings").json()["indicators"]

    assert indicators["orders"] is True
    assert indicators["patterns"] is False


def test_indicators_stored_without_the_pattern_strength_show_the_main_ones(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    stored.stored = {
        **PREFERENCES,
        "indicators": {"visible": [], "indecision_patterns": True},
    }

    indicators = client.get("/api/settings").json()["indicators"]

    assert indicators["pattern_strength"] == "medium"
    assert indicators["indecision_patterns"] is True


def test_put_stores_the_order_lines_switch(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    client.put("/api/settings", json={**PREFERENCES, "indicators": {"orders": False}})

    assert stored.stored["indicators"]["orders"] is False
    assert client.get("/api/settings").json()["indicators"]["orders"] is False


def test_put_stores_the_chosen_indicators(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    chosen = {"visible": ["rsi"], "params": {"rsi_period": 9}}

    client.put("/api/settings", json={**PREFERENCES, "indicators": chosen})

    assert stored.stored["indicators"]["visible"] == ["rsi"]
    assert stored.stored["indicators"]["params"]["rsi_period"] == 9


def test_server_value_wins_over_a_stale_stored_one(
    client: TestClient, stored: _FakeSettingsRepository, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(config.toml.debug, "enabled", False)
    stored.stored = {**PREFERENCES, "debug": True}

    assert client.get("/api/settings").json()["debug"] is False


def test_contribution_starts_at_zero_and_keeps_the_saved_amount(
    client: TestClient,
) -> None:
    assert client.get("/api/settings/party/contribution").json() == {"amount": "0"}

    client.put("/api/settings/party/contribution", json={"amount": "2500"})

    assert client.get("/api/settings/party/contribution").json() == {"amount": "2500"}


def test_my_fund_starts_empty_and_keeps_the_saved_identity(client: TestClient) -> None:
    assert client.get("/api/settings/fund").json() is None

    saved = client.put(
        "/api/settings/fund", json={"name": "  Aurora ", "ticker": "AURA11"}
    )

    expected = {
        "name": "Aurora",
        "ticker": "AURA11",
        "risk_type": "CONSERVATIVE",
        "management_fee": "0.01",
        "performance_fee": "0.10",
        "capital_share": "0",
    }
    assert saved.json() == expected
    assert client.get("/api/settings/fund").json() == expected


def test_a_fund_saved_without_fees_or_capital_reads_the_standard_ones(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    stored.stored["my_fund"] = {
        "name": "Aurora",
        "ticker": "AURA11",
        "risk_type": "STOCK",
    }

    read = client.get("/api/settings/fund").json()

    assert (read["management_fee"], read["performance_fee"]) == ("0.01", "0.10")
    assert read["risk_type"] == "STOCK"
    assert read["capital_share"] == "0"


BANK = {"name": "Banco Aurora", "ticker": "AURB3", "capital_share": "0.5"}
COMPANY = {
    "name": "Aurora Têxtil",
    "ticker": "AURT3",
    "sector": "INDUSTRY",
    "capital_share": "0.75",
}


def test_the_three_businesses_are_saved_apart_and_read_back(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    assert client.get("/api/settings/bank").json() is None
    assert client.get("/api/settings/company").json() is None

    client.put(
        "/api/settings/fund",
        json={
            "name": "Aurora",
            "ticker": "AURA11",
            "management_fee": "0.015",
            "performance_fee": "0.2",
        },
    )
    client.put("/api/settings/bank", json=BANK)
    client.put("/api/settings/company", json=COMPANY)

    assert client.get("/api/settings/fund").json()["management_fee"] == "0.015"
    assert client.get("/api/settings/bank").json() == BANK
    assert client.get("/api/settings/company").json() == COMPANY


@pytest.mark.parametrize(
    ("route", "identity"),
    [
        ("bank", {**BANK, "ticker": "AURB11"}),
        ("bank", {**BANK, "capital_share": "0.4"}),
        ("company", {**COMPANY, "capital_share": "1.1"}),
        ("company", {**COMPANY, "sector": "MINING"}),
    ],
)
def test_a_bad_bank_or_company_is_refused(
    client: TestClient, route: str, identity: dict[str, str]
) -> None:
    assert client.put(f"/api/settings/{route}", json=identity).status_code == 422


@pytest.mark.parametrize(
    "identity",
    [
        {"name": "Au", "ticker": "AURA11"},
        {"name": "A" * 41, "ticker": "AURA11"},
        {"name": "Aurora", "ticker": "AURA4"},
        {"name": "Aurora", "ticker": "aura11"},
        {"name": "Aurora", "ticker": "AUR111"},
        {"name": "Aurora", "ticker": "AURAA11"},
    ],
)
def test_my_fund_refuses_a_bad_name_or_ticker(
    client: TestClient, stored: _FakeSettingsRepository, identity: dict[str, str]
) -> None:
    assert client.put("/api/settings/fund", json=identity).status_code == 422
    assert "my_fund" not in stored.stored


def test_put_of_the_preferences_keeps_the_profile(
    client: TestClient, stored: _FakeSettingsRepository, market: None
) -> None:
    client.put("/api/settings/party/contribution", json={"amount": "2500"})
    client.put("/api/settings/strategy-params/moving_average_cross", json=CROSS)
    client.put("/api/settings/fund", json={"name": "Aurora", "ticker": "AURA11"})
    client.put("/api/settings/bank", json=BANK)
    client.put("/api/settings/company", json=COMPANY)
    stored.stored["fund_choice"] = "FOUND"
    stored.stored["bank_choice"] = True
    stored.stored["company_choice"] = True

    client.put("/api/settings", json=PREFERENCES)

    assert stored.stored["party_contribution"] == "2500"
    assert stored.stored["my_fund"] == {
        "name": "Aurora",
        "ticker": "AURA11",
        "risk_type": "CONSERVATIVE",
        "management_fee": "0.01",
        "performance_fee": "0.10",
        "capital_share": "0",
    }
    assert stored.stored["fund_choice"] == "FOUND"
    assert stored.stored["my_bank"] == BANK
    assert stored.stored["my_company"] == COMPANY
    assert stored.stored["bank_choice"] is True
    assert stored.stored["company_choice"] is True
    assert stored.stored["strategy_params"] == {"moving_average_cross": CROSS}


CROSS = {"short_window": 20, "long_window": 100, "cash_pct": 30, "tickers": ["PETR4"]}


@pytest.fixture
def market(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(catalog, "known_tickers", lambda: {"PETR4", "VALE3"})
    monkeypatch.setattr(
        SettingsManager,
        "get",
        classmethod(lambda _cls: SimpleNamespace(start_date=date(2015, 1, 2))),
    )


def test_strategy_params_keep_the_last_saved_of_each_strategy(
    client: TestClient, market: None
) -> None:
    assert client.get("/api/settings/strategy-params").json() == {}

    client.put("/api/settings/strategy-params/moving_average_cross", json=CROSS)
    client.put("/api/settings/strategy-params/fixed_income", json={})

    assert client.get("/api/settings/strategy-params").json() == {
        "moving_average_cross": CROSS,
        "fixed_income": {},
    }


def test_a_param_the_form_did_not_show_stays_as_the_player_left_it(
    client: TestClient, market: None
) -> None:
    """A sala sem gestoras não mostra a opção das cotas, e a gestora não mostra a alavancagem."""
    route = "/api/settings/strategy-params/moving_average_cross"
    client.put(route, json={**CROSS, "include_fund_quotas": False})

    client.put(route, json={**CROSS, "cash_pct": 10})

    assert client.get("/api/settings/strategy-params").json() == {
        "moving_average_cross": {
            **CROSS,
            "cash_pct": 10,
            "include_fund_quotas": False,
        }
    }


@pytest.mark.parametrize(
    "params",
    [{**CROSS, "short_window": 1}, {**CROSS, "tickers": ["XPTO3"]}],
    ids=["fora da faixa", "ação que não existe"],
)
def test_strategy_params_out_of_the_rules_are_refused(
    client: TestClient, stored: _FakeSettingsRepository, market: None, params
) -> None:
    answer = client.put(
        "/api/settings/strategy-params/moving_average_cross", json=params
    )

    assert answer.status_code == 422
    assert "strategy_params" not in stored.stored


def test_notifications_fill_every_type_with_the_registry_default(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    stored.stored = PREFERENCES

    notifications = client.get("/api/settings").json()["notifications"]

    assert notifications["news_position"] == "STRIP"
    assert notifications["news"]["TERM_STARTED"] == "WINDOW"
    assert notifications["news"]["PARTY_LIFE"] == "JOURNAL"
    assert notifications["toasts"]["ORDER_EXECUTED"] is False
    assert notifications["toasts"]["ORDER_PARTIAL"] is True


def test_a_fixed_news_type_keeps_its_level(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    stored.stored = {"notifications": {"news": {"ELECTION_RESULT": "OFF"}}}

    news = client.get("/api/settings").json()["notifications"]["news"]

    assert news["ELECTION_RESULT"] == "WINDOW"


def test_put_stores_the_notification_choices_as_json(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    client.put("/api/settings", json=PREFERENCES)

    assert stored.stored["notifications"]["news"] == {"TERM_STARTED": "WINDOW"}
    assert stored.stored["notifications"]["toasts"] == {"ORDER_EXECUTED": False}


def test_notification_types_list_the_registry_in_importance_order(
    client: TestClient,
) -> None:
    catalog = client.get("/api/settings/notification-types").json()

    assert catalog["news"][0]["type"] == "COPOM_DECISION"
    fixed = {n["type"] for n in catalog["news"] if n["fixed"]}
    assert fixed == {"ELECTION_RESULT", "CAMPAIGN_OPENED"}
    held_only = {n["type"] for n in catalog["news"] if n["portfolio_filter"]}
    assert held_only == {
        "STRONG_MOVE",
        "WEEK_HIGH",
        "FUND_ISSUANCE_OPENED",
        "BANK_STOCK",
        "COMPANY_STOCK",
    }
    assert [s["section"] for s in catalog["sections"]] == [
        "ECONOMY",
        "COMPANIES",
        "POLITICS",
        "HISTORY",
        "RUMORS",
    ]
    assert catalog["default_position"] == "BOTTOM_LEFT"


class _FolderOpener:
    def __init__(self) -> None:
        self.opened: list[Path] = []
        self.succeeds = True

    def __call__(self, folder: Path) -> bool:
        self.opened.append(folder)
        return self.succeeds


@pytest.fixture
def opener(monkeypatch: pytest.MonkeyPatch) -> _FolderOpener:
    fake = _FolderOpener()
    monkeypatch.setattr(settings_route, "open_in_file_manager", fake)
    return fake


def _folder_client(host: str, *, is_host: bool = True) -> TestClient:
    app = FastAPI()
    app.include_router(settings_router)
    app.dependency_overrides[get_client_id] = uuid4
    if is_host:
        as_host(app)
    else:
        app.dependency_overrides[get_current_user] = lambda: UserDTO(
            id=1, client_id=uuid4(), nickname="convidado"
        )
    return TestClient(app, client=(host, 50000))


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        ("config", app_files_dir().resolve()),
        ("logs", (app_files_dir() / config.toml.logging.logs_path).resolve()),
    ],
)
def test_open_folder_opens_the_requested_folder(
    opener: _FolderOpener, target: str, expected: Path
) -> None:
    response = _folder_client("127.0.0.1").post(
        "/api/settings/open-folder", params={"target": target}
    )

    assert response.status_code == 204
    assert opener.opened == [expected]


def test_open_folder_accepts_ipv6_loopback(opener: _FolderOpener) -> None:
    response = _folder_client("::1").post("/api/settings/open-folder")

    assert response.status_code == 204


def test_open_folder_refuses_a_request_from_another_ip(opener: _FolderOpener) -> None:
    response = _folder_client("192.168.0.20").post("/api/settings/open-folder")

    assert response.status_code == 403
    assert opener.opened == []


def test_open_folder_refuses_who_is_not_the_host(
    opener: _FolderOpener, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(config.toml.host, "nickname", "dono")

    response = _folder_client("127.0.0.1", is_host=False).post(
        "/api/settings/open-folder"
    )

    assert response.status_code == 403
    assert opener.opened == []


def test_open_folder_answers_409_with_the_path_when_it_cannot_open(
    opener: _FolderOpener,
) -> None:
    opener.succeeds = False

    response = _folder_client("127.0.0.1").post("/api/settings/open-folder")

    assert response.status_code == 409
    assert str(app_files_dir().resolve()) in response.json()["detail"]


def test_folders_lists_the_paths_for_the_host(opener: _FolderOpener) -> None:
    response = _folder_client("127.0.0.1").get("/api/settings/folders")

    assert response.json() == {
        "config": str(app_files_dir().resolve()),
        "logs": str((app_files_dir() / config.toml.logging.logs_path).resolve()),
    }


def test_put_of_the_preferences_ignores_profile_keys_sent_by_the_client(
    client: TestClient, stored: _FakeSettingsRepository
) -> None:
    client.put("/api/settings/party/contribution", json={"amount": "2500"})

    sent = {**PREFERENCES, "party_contribution": "abc", "profession": "x"}
    assert client.put("/api/settings", json=sent).status_code == 200

    assert stored.stored["party_contribution"] == "2500"
    assert "profession" not in stored.stored
