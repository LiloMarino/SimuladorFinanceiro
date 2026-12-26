from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend import config
from backend.core import repository
from backend.core.dto.life import DEFAULT_LIFE_EVENTS
from backend.core.dto.simulation import SimulationSettingsDTO
from backend.core.enum import GameType, SalaryMode
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.runtime.settings_manager import SettingsManager
from backend.routes import simulation as simulation_routes
from backend.routes.dependencies import get_client_id, verify_host
from backend.routes.simulation import restore_simulation_settings, simulation_router
from tests.conftest import Join
from tests.fakes import client, simulation_settings


@pytest.fixture
def pending_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(SettingsManager, "_settings", None)
    monkeypatch.setattr(SettingsManager, "_selected_simulation_id", None)
    monkeypatch.setattr(repository.simulation, "generate_default_name", lambda: "Nova")


@pytest.mark.usefixtures("database")
def test_repository_keeps_one_last_settings_row() -> None:
    repository.last_simulation_settings.clear()
    assert repository.last_simulation_settings.get() is None

    repository.last_simulation_settings.save({"start_date": "2012-01-01"})
    repository.last_simulation_settings.save({"start_date": "2013-01-01"})

    assert repository.last_simulation_settings.get() == {"start_date": "2013-01-01"}

    repository.last_simulation_settings.clear()
    assert repository.last_simulation_settings.get() is None


@pytest.mark.usefixtures("database")
def test_manager_remembers_rules_but_generates_a_new_name(
    pending_settings: None,
) -> None:
    rules = simulation_settings().model_copy(
        update={
            "name": "Não deve sobreviver",
            "start_date": date(2012, 1, 2),
            "game_type": GameType.GOAL_RACE,
            "goal_net_worth": Decimal(250000),
        }
    )

    SettingsManager.update(rules)
    stored = repository.last_simulation_settings.get()
    assert stored is not None
    assert "name" not in stored

    SettingsManager._settings = None
    restored = SettingsManager.get()

    assert restored.name == "Nova"
    assert restored.start_date == date(2012, 1, 2)
    assert restored.game_type is GameType.GOAL_RACE
    assert restored.goal_net_worth == Decimal(250000)


@pytest.mark.usefixtures("database")
def test_a_new_room_starts_with_one_profession_per_player(
    pending_settings: None,
) -> None:
    rules = SettingsManager.restore_defaults()

    assert rules.salary_mode is SalaryMode.PROFESSIONS
    # Sem a expansão de vida o modo de salário não vale: ninguém escolhe profissão
    assert rules.life_enabled is False
    assert rules.uses_professions is False


def test_rules_saved_without_the_salary_mode_read_as_equal_salary() -> None:
    saved = simulation_settings().model_dump(mode="json")
    saved.pop("salary_mode")

    assert SimulationSettingsDTO.model_validate(saved).salary_mode is SalaryMode.EQUAL


@pytest.mark.usefixtures("database")
def test_manager_falls_back_for_missing_or_invalid_persisted_fields(
    pending_settings: None,
) -> None:
    saved = simulation_settings().model_dump(mode="json", exclude={"name"})
    saved.pop("show_equivalent_rate")
    repository.last_simulation_settings.save(saved)

    restored = SettingsManager.get()
    assert restored.show_equivalent_rate is True

    repository.last_simulation_settings.save({"start_date": "não é uma data"})
    SettingsManager._settings = None
    assert SettingsManager.get().start_date == date.fromisoformat(
        config.toml.simulation.start_date
    )

    repository.last_simulation_settings.save({"starting_cash": "-1"})
    SettingsManager._settings = None
    assert SettingsManager.get().starting_cash == Decimal(
        str(config.toml.simulation.starting_cash)
    )


@pytest.mark.usefixtures("database")
def test_restore_settings_deletes_the_saved_rules_and_notifies_the_room(
    pending_settings: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    SettingsManager.update(
        simulation_settings().model_copy(update={"start_date": date(2012, 1, 2)})
    )
    events: list[tuple[str, dict]] = []
    monkeypatch.setattr(
        simulation_routes,
        "notify",
        lambda event, payload: events.append((event, payload)),
    )

    restored = restore_simulation_settings(None)

    assert restored.name == "Nova"
    assert restored.start_date == date.fromisoformat(config.toml.simulation.start_date)
    assert repository.last_simulation_settings.get() is None
    assert events == [
        ("simulation_settings_update", restored.to_json()),
        ("preset_applied_update", {"applied": None}),
    ]


def test_restore_settings_is_refused_while_a_saved_match_is_selected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(SettingsManager, "_selected_simulation_id", 7)

    with pytest.raises(ConflictError):
        restore_simulation_settings(None)


def test_restore_settings_route_requires_a_host() -> None:
    app = FastAPI()
    app.include_router(simulation_router)
    response = TestClient(app).delete("/api/simulation/settings")

    assert response.status_code == 401


@pytest.mark.usefixtures("database")
def test_restore_settings_route_returns_defaults_for_the_host(
    pending_settings: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    app = FastAPI()
    app.include_router(simulation_router)
    app.dependency_overrides[get_client_id] = lambda: client("host")
    app.dependency_overrides[verify_host] = lambda: None
    SettingsManager.update(
        simulation_settings().model_copy(update={"start_date": date(2012, 1, 2)})
    )
    monkeypatch.setattr(simulation_routes, "notify", lambda *_args, **_kwargs: None)

    response = TestClient(app).delete("/api/simulation/settings")

    assert response.status_code == 200
    assert response.json()["start_date"] == config.toml.simulation.start_date


def test_settings_read_carries_the_factory_life_events_apart_from_the_room_rules(
    team_room: Join,
) -> None:
    team_room("Ana")
    edited = [
        DEFAULT_LIFE_EVENTS[0].model_copy(update={"enabled": False}),
        *DEFAULT_LIFE_EVENTS[1:],
    ]
    SettingsManager._settings = simulation_settings().model_copy(
        update={"life_events": edited}
    )
    app = FastAPI()
    app.include_router(simulation_router)
    app.dependency_overrides[get_client_id] = lambda: client("Ana")

    body = TestClient(app).get("/api/simulation/settings").json()

    assert body["factory_life_events"] == [
        event.to_json() for event in DEFAULT_LIFE_EVENTS
    ]
    assert body["simulation"]["life_events"][0]["enabled"] is False


@pytest.fixture
def host_api(
    database: None, team_room: Join, monkeypatch: pytest.MonkeyPatch
) -> TestClient:
    team_room("Ana")
    SettingsManager._settings = None
    monkeypatch.setattr(SettingsManager, "_selected_simulation_id", None)
    app = FastAPI()
    app.include_router(simulation_router)
    app.dependency_overrides[get_client_id] = lambda: client("Ana")
    app.dependency_overrides[verify_host] = lambda: None
    monkeypatch.setattr(simulation_routes, "notify", lambda *_args, **_kwargs: None)
    return TestClient(app)


def government_rules(**changes: object) -> dict[str, object]:
    body = simulation_settings().model_dump(mode="json")
    body.update(
        start_date="2001-01-01",
        end_date="2006-12-31",
        government_enabled=True,
        first_election="2001-10-07",
    )
    body.update(changes)
    return body


def test_the_government_intensity_goes_and_comes_back_through_the_settings(
    host_api: TestClient,
) -> None:
    put = host_api.put(
        "/api/simulation/settings",
        json=government_rules(government_intensity="SOFT"),
    )

    assert put.status_code == 200
    assert put.json()["government_intensity"] == "SOFT"
    body = host_api.get("/api/simulation/settings").json()
    assert body["simulation"]["government_intensity"] == "SOFT"


def test_the_government_intensity_is_real_by_default(host_api: TestClient) -> None:
    body = host_api.get("/api/simulation/settings").json()

    assert body["simulation"]["government_intensity"] == "REAL"


def test_an_intensity_outside_the_real_needs_the_government_expansion(
    host_api: TestClient,
) -> None:
    refused = host_api.put(
        "/api/simulation/settings",
        json=government_rules(
            government_enabled=False, government_intensity="EXAGGERATED"
        ),
    )
    accepted = host_api.put(
        "/api/simulation/settings",
        json=government_rules(government_enabled=False, government_intensity="REAL"),
    )

    assert refused.status_code == 422
    assert accepted.status_code == 200
    assert accepted.json()["government_intensity"] == "REAL"
