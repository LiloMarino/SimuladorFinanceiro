"""A classificação gravada a cada pregão: a linha do dia é a que o reconstrutor calcula sobre o histórico."""

# As fixtures da sala e da equipe vêm dos módulos dos testes vizinhos
# ruff: noqa: F401, F811
from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine, delete
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.dto.fund import FundAssemblyDTO
from backend.core.dto.simulation import SimulationResultDTO
from backend.core.enum import (
    FundAssemblyAgenda,
    FundAssemblyStatus,
    GameType,
    VoterValue,
)
from backend.core.models.models import SimulationResults
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.utils import next_business_day
from backend.features.government.standings import party_ranking
from backend.features.simulation.saved_simulation import (
    compute_result,
    is_finished,
    resume_point,
    saved_result,
)
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from tests.test_bots import person, room, rules
from tests.test_fund_takeover_teams import accept, found, lobby, team_rules
from tests.test_simulation_loader import in_match, started


def replaced_assembly(manager_id: int, day: date) -> FundAssemblyDTO:
    """A assembleia que afastou o fundador da própria gestora no `day`."""
    return FundAssemblyDTO(
        id=0,
        agenda=FundAssemblyAgenda.REPLACE_MANAGER,
        convener_player_id=manager_id,
        candidate_player_id=manager_id,
        previous_manager_player_id=manager_id,
        status=FundAssemblyStatus.REPLACED,
        called_on=day,
        started_on=day,
        ends_on=day,
        closed_on=day,
        in_favor_quotas=None,
        against_quotas=None,
        abstention_quotas=None,
    )


def stored_row(simulation_id: int) -> tuple[date | None, SimulationResultDTO]:
    stored = repository.simulation.get_result(simulation_id)
    assert stored is not None
    return stored


def assert_row_matches_reconstructor(simulation_id: int) -> None:
    assert stored_row(simulation_id) == (
        resume_point(simulation_id),
        compute_result(simulation_id),
    )


def play(days: int, every: int = 1) -> int:
    """Joga até `days` pregões (a meta alcançada encerra antes) conferindo, a cada um, a linha gravada contra o reconstrutor."""
    sim = SimulationManager.get_active_simulation()
    simulation_id = SimulationManager.get_active_simulation_id()
    for day in range(1, days + 1):
        try:
            sim.next_tick()
        except StopIteration:
            break
        EventManager.flush()
        if day % every == 0:
            assert_row_matches_reconstructor(simulation_id)
    return simulation_id


def test_the_row_of_each_day_is_what_the_reconstructor_calculates(room):
    person("Ana")
    person("Bia")
    SimulationLoader.create(rules(starting_cash=Decimal(10000)))

    simulation_id = play(25)

    _, result = stored_row(simulation_id)
    assert result.players_count == 2
    assert result.leader_name in {"Ana", "Bia"}


def test_the_row_follows_the_goal_of_each_day(room):
    person("Ana")
    person("Bia")
    SimulationLoader.create(
        rules(
            game_type=GameType.GOAL_RACE,
            starting_cash=Decimal(10000),
            monthly_contribution=Decimal(5000),
            goal_net_worth=Decimal(20000),
        )
    )

    simulation_id = play(70)

    _, result = stored_row(simulation_id)
    assert result.leader_reached_goal


def test_the_row_of_the_teams_of_a_takeover_match(lobby):
    ana, bia, caio, dani = (person(n) for n in ("Ana", "Bia", "Caio", "Dani"))
    found(ana, "Aurora", "AURA11")
    found(bia, "Brisa", "BRIS11")
    accept(ana, caio)
    accept(bia, dani)
    SimulationLoader.create(team_rules())

    simulation_id = play(25)

    _, result = stored_row(simulation_id)
    assert result.players_count == 4
    assert result.leader_name in {"Aurora", "Brisa"}


def test_the_row_after_a_team_is_eliminated_is_the_one_the_reconstructor_calculates(
    lobby,
):
    ana, bia, caio = (person(n) for n in ("Ana", "Bia", "Caio"))
    found(ana, "Aurora", "AURA11")
    found(bia, "Brisa", "BRIS11")
    accept(ana, caio)
    SimulationLoader.create(team_rules())
    sim = SimulationManager.get_active_simulation()
    simulation_id = play(10)
    assert sim._funds is not None
    fund = sim._funds.get("AURA11")
    founder_id = fund.terms.founder_player_id
    # A assembleia que afasta o fundador fecha no próximo pregão e elimina a equipe dele
    day = next_business_day(sim._current_date)
    repository.fund.create_assembly(fund.terms.id, replaced_assembly(founder_id, day))
    sim._funds._eliminate(founder_id, fund, day)

    play(5)

    _, result = stored_row(simulation_id)
    assert founder_id in sim._funds.eliminated
    assert result.last_standing
    assert result.leader_name == "Bia"


def test_the_row_of_a_political_match_ranks_the_parties_and_leaves_out_who_has_none(
    room,
):
    ana, bia = person("Ana"), person("Bia")
    # O Caio fica sem partido
    person("Caio")
    SimulationLoader.create(
        rules(
            game_type=GameType.POLITICAL,
            government_enabled=True,
            end_date=date(2009, 12, 31),
            first_election=date(2004, 10, 3),
        )
    )
    sim = SimulationManager.get_active_simulation()
    assert sim._government is not None
    for user, abbr, color in ((ana, "AAA", "#dc2626"), (bia, "BBB", "#2563eb")):
        sim._government.found_party(
            in_match(user),
            sim.get_current_date(),
            name=f"Partido {abbr}",
            abbr=abbr,
            color=color,
            flags=[
                VoterValue.STABILITY,
                VoterValue.DEVELOPMENT,
                VoterValue.SAVER_PROTECTION,
            ],
            contribution=Decimal(0),
        )

    simulation_id = play(260, every=10)

    _, result = stored_row(simulation_id)
    # Com a casa eleita empossada, as cadeiras já pontuam
    assert all(p.capital.total > 0 for p in party_ranking(simulation_id))
    assert set(result.positions) == {"Ana", "Bia"}
    assert result.players_count == 3


def resume_and_play(days: int) -> None:
    """Retoma a partida ativa do último dia gravado e joga `days` pregões na instância nova."""
    sim = SimulationManager.get_active_simulation()
    simulation_id = SimulationManager.get_active_simulation_id()
    resumed = Simulation(
        sim.settings, resume_point(simulation_id), random_seed=sim._random_seed
    )
    assert_row_matches_reconstructor(simulation_id)
    for _ in range(days):
        try:
            resumed.next_tick()
        except StopIteration:
            break
        EventManager.flush()
        assert_row_matches_reconstructor(simulation_id)


def test_the_row_after_the_resume_goes_on_from_the_stored_days(room):
    person("Ana")
    person("Bia")
    SimulationLoader.create(rules(starting_cash=Decimal(10000)))
    play(12)

    resume_and_play(8)


def test_the_row_after_the_resume_keeps_who_was_eliminated_frozen(lobby):
    ana, bia, caio = (person(n) for n in ("Ana", "Bia", "Caio"))
    found(ana, "Aurora", "AURA11")
    found(bia, "Brisa", "BRIS11")
    accept(ana, caio)
    SimulationLoader.create(team_rules())
    sim = SimulationManager.get_active_simulation()
    play(8)
    assert sim._funds is not None
    fund = sim._funds.get("AURA11")
    founder_id = fund.terms.founder_player_id
    day = next_business_day(sim._current_date)
    repository.fund.create_assembly(fund.terms.id, replaced_assembly(founder_id, day))
    sim._funds._eliminate(founder_id, fund, day)
    play(1)

    # Na retomada, quem foi eliminado volta eliminado e fica na linha do dia em que caiu
    resumed = Simulation(
        sim.settings,
        resume_point(sim.settings.id),
        random_seed=sim._random_seed,
    )
    assert resumed._funds is not None
    assert founder_id in resumed._funds.eliminated
    assert_row_matches_reconstructor(sim.settings.id)


def test_the_reconstructor_fills_a_missing_row_but_not_for_the_running_match(
    room, market: Engine
):
    person("Ana")
    person("Bia")
    SimulationLoader.create(rules(starting_cash=Decimal(10000)))
    simulation_id = play(5)
    stored = repository.simulation.get_result(simulation_id)
    with Session(market) as session:
        session.execute(delete(SimulationResults))
        session.commit()

    assert saved_result(simulation_id) == stored
    assert repository.simulation.get_result(simulation_id) is None

    SimulationManager.clear_simulation()
    assert saved_result(simulation_id) == stored
    assert repository.simulation.get_result(simulation_id) == stored


def test_a_finished_match_keeps_the_final_row(room):
    person("Ana")
    person("Bia")
    settings = rules(starting_cash=Decimal(10000), end_date=date(2004, 4, 2))
    SimulationLoader.create(settings)

    simulation_id = play(20)

    as_of, _ = stored_row(simulation_id)
    assert as_of == settings.end_date
    assert is_finished(settings.end_date, as_of)
    assert_row_matches_reconstructor(simulation_id)
