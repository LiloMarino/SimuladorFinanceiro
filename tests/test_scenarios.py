from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.core import repository
from backend.core.daily_stats import Balance, DailyStats
from backend.core.dto.scenario import (
    MedalConditionDTO,
    MedalTierDTO,
    ScenarioDTO,
    validate_medals,
)
from backend.core.enum import MedalConditionKind, MedalTier
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.user_manager import UserManager
from backend.features.statistics.medals import best_medal, condition_met
from backend.features.statistics.score import DayMarket, first_day
from backend.routes import simulation as simulation_routes
from backend.routes.dependencies import get_client_id, get_current_user, verify_host
from backend.routes.scenarios import scenarios_router
from backend.routes.simulation import simulation_router
from tests.fakes import client, open_players, simulation_settings


def stats(
    *, quota: str = "1", cdi_growth: str = "1", max_drawdown: str = "0", returns=10
) -> DailyStats:
    """O estado do último dia com a cota, o CDI acumulado e a queda máxima dados."""
    start = first_day(
        Balance(date(2020, 1, 2), Decimal(100000), Decimal(0)),
        DayMarket(cdi=Decimal(0), cdi_log=Decimal(0), ibov=None),
    )
    return replace(
        start,
        returns=returns,
        quota=Decimal(quota),
        cdi_growth=Decimal(cdi_growth),
        max_drawdown=Decimal(max_drawdown),
    )


ABOVE_100K = MedalConditionDTO(
    kind=MedalConditionKind.NETWORTH_ABOVE, value=Decimal(100000)
)
BEATS_CDI = MedalConditionDTO(kind=MedalConditionKind.BEATS_CDI)
DRAWDOWN_20 = MedalConditionDTO(
    kind=MedalConditionKind.MAX_DRAWDOWN_BELOW, value=Decimal("0.20")
)
CRISIS_MEDALS = [
    MedalTierDTO(tier=MedalTier.BRONZE, conditions=[ABOVE_100K]),
    MedalTierDTO(tier=MedalTier.SILVER, conditions=[BEATS_CDI]),
    MedalTierDTO(tier=MedalTier.GOLD, conditions=[BEATS_CDI, DRAWDOWN_20]),
]


# --------------------------------------------------
# Catálogo de condições e avaliação
# --------------------------------------------------


def test_networth_above_is_strict() -> None:
    assert condition_met(ABOVE_100K, Decimal("100000.01"), stats())
    assert not condition_met(ABOVE_100K, Decimal(100000), stats())


def test_beats_cdi_compares_the_quota_with_the_accumulated_cdi() -> None:
    assert condition_met(BEATS_CDI, Decimal(0), stats(quota="1.30", cdi_growth="1.26"))
    assert not condition_met(
        BEATS_CDI, Decimal(0), stats(quota="1.26", cdi_growth="1.26")
    )
    # Sem nenhum dia com rendimento não há cota para comparar
    assert not condition_met(BEATS_CDI, Decimal(0), stats(quota="1", returns=0))


def test_max_drawdown_accepts_up_to_the_limit() -> None:
    assert condition_met(DRAWDOWN_20, Decimal(0), stats(max_drawdown="0.20"))
    assert not condition_met(DRAWDOWN_20, Decimal(0), stats(max_drawdown="0.21"))


def test_best_medal_is_the_highest_tier_with_every_condition() -> None:
    gold = stats(quota="1.40", cdi_growth="1.26", max_drawdown="0.15")
    silver = stats(quota="1.40", cdi_growth="1.26", max_drawdown="0.45")
    bronze = stats(quota="1.10", cdi_growth="1.26", max_drawdown="0.05")

    assert best_medal(CRISIS_MEDALS, Decimal(140000), gold) is MedalTier.GOLD
    assert best_medal(CRISIS_MEDALS, Decimal(140000), silver) is MedalTier.SILVER
    assert best_medal(CRISIS_MEDALS, Decimal(110000), bronze) is MedalTier.BRONZE
    assert best_medal(CRISIS_MEDALS, Decimal(90000), stats()) is None


def test_a_tier_with_max_drawdown_needs_a_gain_condition() -> None:
    with pytest.raises(ValidationError, match="condição de ganho"):
        MedalTierDTO(tier=MedalTier.GOLD, conditions=[DRAWDOWN_20])

    MedalTierDTO(tier=MedalTier.GOLD, conditions=[ABOVE_100K, DRAWDOWN_20])


def test_conditions_carry_a_value_only_when_they_need_one() -> None:
    with pytest.raises(ValidationError):
        MedalConditionDTO(kind=MedalConditionKind.NETWORTH_ABOVE)
    with pytest.raises(ValidationError):
        MedalConditionDTO(kind=MedalConditionKind.BEATS_CDI, value=Decimal(1))
    with pytest.raises(ValidationError):
        MedalConditionDTO(kind=MedalConditionKind.MAX_DRAWDOWN_BELOW, value=Decimal(20))


def test_a_scenario_has_bronze_silver_and_gold_in_order() -> None:
    with pytest.raises(ValueError, match="bronze"):
        validate_medals(list(reversed(CRISIS_MEDALS)))


# --------------------------------------------------
# Os cenários que vêm com o app
# --------------------------------------------------


@pytest.fixture
def scenarios(database: object) -> list[ScenarioDTO]:
    return repository.scenario.list()


def test_the_three_scenarios_exist_in_a_new_database(
    scenarios: list[ScenarioDTO],
) -> None:
    assert [s.name for s in scenarios] == [
        "Crise de 2008",
        "Pandemia",
        "Juros nas alturas",
    ]
    assert [s.difficulty for s in scenarios] == [1, 2, 3]
    assert all(s.opening for s in scenarios)


def test_staying_in_cash_never_gives_gold(scenarios: list[ScenarioDTO]) -> None:
    for scenario in scenarios:
        rules = SettingsManager.rules_of(scenario.config, "Teste")
        # No caixa, o patrimônio não sai do lugar e a cota não rende, enquanto o CDI anda
        idle = stats(quota="1", cdi_growth="1.20", max_drawdown="0")
        medal = best_medal(scenario.medals, rules.starting_cash, idle)
        assert medal is not MedalTier.GOLD, scenario.name
        assert medal is None, scenario.name


def test_the_scenario_rules_are_valid_and_without_rumors(
    scenarios: list[ScenarioDTO],
) -> None:
    for scenario in scenarios:
        rules = SettingsManager.rules_of(scenario.config, "Teste")
        assert rules.rumors_enabled is False
        assert rules.monthly_contribution == 0


# --------------------------------------------------
# Rotas: escolher o cenário, a trava e a lista com medalha
# --------------------------------------------------


@pytest.fixture
def api(database: object, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Rotas de cenário e de regras com o host liberado e a sala sem partida salva."""
    monkeypatch.setattr(SettingsManager, "_settings", None)
    monkeypatch.setattr(SettingsManager, "_selected_simulation_id", None)
    monkeypatch.setattr(SettingsManager, "_applied_preset_id", None)
    monkeypatch.setattr(repository.simulation, "generate_default_name", lambda: "Nova")
    monkeypatch.setattr(UserManager, "reset_teams", lambda: None)
    monkeypatch.setattr(simulation_routes, "notify", lambda *_a, **_k: None)
    user = repository.user.create_user(client("host"), "host")

    app = FastAPI()
    app.include_router(scenarios_router)
    app.include_router(simulation_router)
    app.dependency_overrides[get_client_id] = lambda: client("host")
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[verify_host] = lambda: None
    return TestClient(app)


def crisis(api: TestClient) -> dict:
    return next(s for s in api.get("/api/scenarios").json() if s["difficulty"] == 1)


def test_loading_a_scenario_fixes_the_rules_and_keeps_name_and_aids(
    api: TestClient,
) -> None:
    SettingsManager.update(
        simulation_settings().model_copy(
            update={"name": "Minha", "show_chart_hints": False}
        )
    )
    scenario = crisis(api)

    loaded = api.post(f"/api/scenarios/{scenario['id']}/load")

    assert loaded.status_code == 200
    settings = loaded.json()["settings"]
    assert settings["scenario_id"] == scenario["id"]
    assert settings["name"] == "Minha"
    assert settings["show_chart_hints"] is False
    assert settings["start_date"] == "2008-09-01"
    assert Decimal(settings["starting_cash"]) == 100000
    assert SettingsManager.applied_preset() is None


def test_settings_in_a_scenario_refuse_a_changed_fixed_rule(api: TestClient) -> None:
    scenario = crisis(api)
    settings = api.post(f"/api/scenarios/{scenario['id']}/load").json()["settings"]

    changed = api.put(
        "/api/simulation/settings", json={**settings, "starting_cash": "200000"}
    )
    assert changed.status_code == 400
    assert "fixas" in changed.json()["detail"]

    renamed = api.put(
        "/api/simulation/settings",
        json={
            **settings,
            "name": "Outro nome",
            "show_equivalent_rate": False,
            "show_maturity_projection": False,
            "show_chart_hints": False,
        },
    )
    assert renamed.status_code == 200
    assert renamed.json()["scenario_id"] == scenario["id"]

    # Sair do cenário libera as regras
    left = api.put(
        "/api/simulation/settings",
        json={**settings, "scenario_id": None, "starting_cash": "200000"},
    )
    assert left.status_code == 200


def test_create_refuses_rules_that_differ_from_the_scenario(api: TestClient) -> None:
    scenario = crisis(api)
    settings = api.post(f"/api/scenarios/{scenario['id']}/load").json()["settings"]

    refused = api.post(
        "/api/simulation/create", json={**settings, "end_date": "2012-12-31"}
    )
    assert refused.status_code == 400


def test_a_medal_only_goes_up_and_shows_in_the_list(api: TestClient) -> None:
    user = repository.user.get_by_nickname("host")
    assert user is not None
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    open_players(simulation_id, [user.id])
    scenario_id = crisis(api)["id"]

    assert repository.scenario.save_medal(
        user.id, scenario_id, MedalTier.SILVER, simulation_id
    )
    assert not repository.scenario.save_medal(
        user.id, scenario_id, MedalTier.BRONZE, simulation_id
    )
    assert crisis(api)["best_medal"] == "SILVER"

    assert repository.scenario.save_medal(
        user.id, scenario_id, MedalTier.GOLD, simulation_id
    )
    assert crisis(api)["best_medal"] == "GOLD"
    others = [s for s in api.get("/api/scenarios").json() if s["id"] != scenario_id]
    assert all(s["best_medal"] is None for s in others)
