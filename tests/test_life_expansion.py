# ruff: noqa: F811
"""Expansão Vida e profissão: o salário e a despesa em qualquer tipo de partida e o 13º de quem o recebe."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from threading import Event, Thread

import pytest
from pydantic import ValidationError

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.simulation import SimulationSettingsDTO
from backend.core.enum import CashflowEventType, GameType, Profession, SalaryMode
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.money import cents
from backend.core.professions import PROFESSIONS
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.features.backtest.config import settings_of
from backend.features.simulation import simulation as simulation_module
from backend.features.simulation.room_fund_preparation import RoomFundPreparation
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from tests.fakes import simulation_settings
from tests.test_backtest import config
from tests.test_bots import person, professions_rules, room, rules, started  # noqa: F401
from tests.test_clt import turn_of_month
from tests.test_fund_preparation_loader import prepare
from tests.test_professions import budget
from tests.test_simulation_loader import in_match

PAID_BY_THE_LIFE = {CashflowEventType.SALARY, CashflowEventType.EXPENSE}


def create(
    monkeypatch: pytest.MonkeyPatch, settings: SimulationSettingsDTO
) -> Simulation:
    monkeypatch.setattr(SettingsManager, "_settings", settings)
    SimulationLoader.create(settings)
    return SimulationManager.get_active_simulation()


def events_of(
    sim: Simulation, user, *types: CashflowEventType
) -> list[CashflowEventDTO]:
    EventManager.flush()
    return [
        event
        for event in repository.event.get_cashflow_events(
            sim.settings.id, in_match(user).id
        )
        if event.event_type in types
    ]


def advance_to(sim: Simulation, month: int) -> None:
    while turn_of_month(sim).month != month:
        pass


def classic_professions(**changes: object) -> SimulationSettingsDTO:
    """Uma partida clássica com a expansão ligada e uma profissão para cada jogador."""
    return professions_rules(unexpected_per_year=0).model_copy(
        update={"game_type": GameType.CLASSIC, **changes}
    )


def professions_match(monkeypatch: pytest.MonkeyPatch) -> Simulation:
    return create(monkeypatch, classic_professions())


@pytest.mark.parametrize(
    ("game_type", "salary", "message"),
    [
        (
            GameType.FINANCIAL_INDEPENDENCE,
            Decimal(8000),
            "A vitória por viver de renda exige a expansão Vida e profissão.",
        ),
        (GameType.CLASSIC, Decimal(0), None),
    ],
)
def test_the_rules_without_the_expansion(game_type, salary, message):
    values = simulation_settings().model_dump() | {
        "game_type": game_type,
        "life_enabled": False,
        "monthly_salary": salary,
    }

    if message is None:
        assert not SimulationSettingsDTO.model_validate(values).uses_professions
    else:
        with pytest.raises(ValidationError, match=message):
            SimulationSettingsDTO.model_validate(values)


@pytest.mark.parametrize("field", ["monthly_salary", "monthly_expense"])
def test_the_expansion_asks_for_salary_and_expense(field):
    values = simulation_settings().model_dump() | {
        "life_enabled": True,
        field: Decimal(0),
    }

    with pytest.raises(ValidationError, match="precisam ser maiores que zero"):
        SimulationSettingsDTO.model_validate(values)


@pytest.mark.parametrize(
    ("game_type", "life_enabled"),
    [
        (game_type, life_enabled)
        for game_type in GameType
        for life_enabled in (True, False)
        if life_enabled or not game_type.has_independence_goal
    ],
)
def test_the_expansion_pays_the_salary_in_the_place_of_the_contribution(
    room, monkeypatch, game_type, life_enabled
):
    monkeypatch.setattr(RoomFundPreparation, "_entries", {})
    ana = person("Ana")
    changes: dict[str, object] = {}
    if game_type is GameType.POLITICAL:
        # O governo pede uma partida longa
        changes = {
            "government_enabled": True,
            "end_date": date(2009, 12, 31),
            "first_election": date(2006, 10, 1),
        }
    if game_type is GameType.FUND_TAKEOVER:
        # A aquisição hostil pede dois jogadores, cada um com a sua gestora
        changes = {"funds_enabled": True}
        prepare(ana, "Aurora", "AURA11")
        prepare(person("Bia"), "Brisa", "BRIS11")
    sim = create(
        monkeypatch,
        rules(
            game_type=game_type,
            life_enabled=life_enabled,
            monthly_contribution=Decimal(1000),
            unexpected_per_year=0,
            **changes,
        ),
    )

    turn_of_month(sim)

    paid = {
        event.event_type
        for event in events_of(
            sim, ana, CashflowEventType.CONTRIBUTION, *PAID_BY_THE_LIFE
        )
    }
    assert paid == (
        PAID_BY_THE_LIFE if life_enabled else {CashflowEventType.CONTRIBUTION}
    )
    assert (sim.get_life_status(ana.client_id) is not None) is life_enabled


def test_only_the_income_game_has_a_goal_in_the_life_status(room, monkeypatch):
    ana = person("Ana")
    sim = create(monkeypatch, rules(life_enabled=True))

    status = sim.get_life_status(ana.client_id)

    assert status is not None and status.goal is None


@pytest.mark.parametrize(
    ("game_type", "refused"),
    [(GameType.GOAL_RACE, True), (GameType.CLASSIC, False)],
)
def test_the_race_goal_stays_above_the_richest_of_the_room(
    room, monkeypatch, game_type, refused
):
    ana = person("Ana")
    monkeypatch.setattr(
        SettingsManager,
        "_settings",
        classic_professions(game_type=game_type, goal_net_worth=Decimal(1)),
    )
    UserManager.set_profession(ana.client_id, Profession.HEIR)

    if refused:
        with pytest.raises(UnprocessableEntityError, match="por causa de Ana"):
            SimulationLoader.create(SettingsManager.get())
    else:
        SimulationLoader.create(SettingsManager.get())


def test_the_thirteenth_salary_follows_the_employment_bond():
    paid = {
        profession for profession, rule in PROFESSIONS.items() if rule.thirteenth_salary
    }

    assert paid == {
        Profession.CLT,
        Profession.PUBLIC_SERVANT,
        Profession.RETIREE,
        Profession.ADMINISTRATOR,
        Profession.BANKER,
        Profession.OFFERS_BANKER,
    }


@pytest.mark.parametrize(
    ("since", "months"),
    [
        (date(2003, 7, 1), 12),
        (date(2004, 1, 1), 12),
        (date(2004, 8, 2), 5),
        (date(2004, 8, 17), 5),
        (date(2004, 8, 18), 4),
        (date(2004, 12, 20), 0),
    ],
)
def test_the_thirteenth_salary_is_proportional_to_the_months_in_the_profession(
    since, months
):
    life = budget(Profession.CLT).with_profession_start(since)
    day = date(2004, 12, 31)

    assert life.months_in_profession(2004) == months
    assert life.thirteenth_salary_on(day) == cents(
        life.net_salary_on(day) * months / 12
    )


def test_december_pays_the_thirteenth_salary_and_tells_the_player(room, monkeypatch):
    sent = []
    monkeypatch.setattr(
        simulation_module,
        "notify",
        lambda event, payload, to=None: sent.append((event, payload, to)),
    )
    ana = person("Ana")
    sim = professions_match(monkeypatch)

    advance_to(sim, 12)

    [thirteenth] = events_of(sim, ana, CashflowEventType.THIRTEENTH_SALARY)
    december = events_of(sim, ana, CashflowEventType.SALARY)[-1]
    # A partida começa no fim de março: o ano dela na profissão vai de abril a dezembro
    assert thirteenth.amount == cents(december.amount * 9 / 12)
    assert thirteenth.event_date == december.event_date
    [notice] = [
        (payload, to) for event, payload, to in sent if event == "thirteenth_salary"
    ]
    assert notice[0]["months"] == 9 and notice[1] == ana.client_id
    assert sim._engine.contributed(ana.client_id) >= thirteenth.amount


def test_a_switch_of_profession_counts_only_the_months_in_the_new_one(
    room, monkeypatch
):
    ana = person("Ana")
    sim = professions_match(monkeypatch)
    advance_to(sim, 8)
    sim.switch_profession(in_match(ana), Profession.PUBLIC_SERVANT)

    advance_to(sim, 12)

    [thirteenth] = events_of(sim, ana, CashflowEventType.THIRTEENTH_SALARY)
    december = events_of(sim, ana, CashflowEventType.SALARY)[-1]
    assert thirteenth.amount == cents(december.amount * 5 / 12)


def test_who_has_no_employment_bond_gets_no_thirteenth_salary(room, monkeypatch):
    ana = person("Ana")
    monkeypatch.setattr(SettingsManager, "_settings", classic_professions())
    UserManager.set_profession(ana.client_id, Profession.BROKER)
    sim = professions_match(monkeypatch)

    advance_to(sim, 12)

    assert events_of(sim, ana, CashflowEventType.SALARY)
    assert not events_of(sim, ana, CashflowEventType.THIRTEENTH_SALARY)


def test_the_same_salary_for_all_has_no_thirteenth_salary(room, monkeypatch):
    ana = person("Ana")
    sim = create(
        monkeypatch,
        rules(life_enabled=True, salary_mode=SalaryMode.EQUAL, unexpected_per_year=0),
    )

    advance_to(sim, 12)

    assert events_of(sim, ana, CashflowEventType.SALARY)
    assert not events_of(sim, ana, CashflowEventType.THIRTEENTH_SALARY)


def test_the_resumed_match_keeps_the_life_and_the_thirteenth_salary(room, monkeypatch):
    ana = person("Ana")
    sim = professions_match(monkeypatch)
    advance_to(sim, 10)
    summary = repository.simulation.get_simulation(sim.settings.id)
    assert summary is not None and summary.life_enabled
    SimulationManager.clear_simulation()

    SimulationLoader.load(summary)
    resumed = SimulationManager.get_active_simulation()
    advance_to(resumed, 12)

    [thirteenth] = events_of(resumed, ana, CashflowEventType.THIRTEENTH_SALARY)
    december = events_of(resumed, ana, CashflowEventType.SALARY)[-1]
    assert thirteenth.amount == cents(december.amount * 9 / 12)


def test_the_backtest_runs_without_the_life():
    assert settings_of(config()).life_enabled is False


def test_the_life_status_reads_nothing_before_the_session_ends(room, monkeypatch):
    ana = person("Ana")
    sim = create(monkeypatch, rules(life_enabled=True))
    budget_of = sim._life_budget
    reading = Event()

    def tracked(*args):
        reading.set()
        return budget_of(*args)

    monkeypatch.setattr(sim, "_life_budget", tracked)
    reader = Thread(target=sim.get_life_status, args=(ana.client_id,))
    with sim.lock:
        reader.start()
        assert not reading.wait(0.5)
    reader.join(timeout=10)

    assert reading.is_set()
