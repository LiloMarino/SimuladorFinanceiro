"""O caixa e o aporte do motor seguem a soma dos eventos gravados, e o snapshot do dia leva os dois."""

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.enum import CashflowEventType, GameType
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.simulation.simulation_engine import SimulationEngine
from backend.features.simulation.simulation_loader import SimulationLoader
from tests.test_bots import person, room, rules, started  # noqa: F401
from tests.test_simulation_loader import in_match

MONTHLY_CONTRIBUTION = Decimal(1000)


# O aporte mensal da partida clássica e o salário, a despesa e o imprevisto da de independência
MODES = {
    "monthly-contribution": (
        GameType.CLASSIC,
        {CashflowEventType.CONTRIBUTION},
    ),
    "salary-expense-unexpected": (
        GameType.FINANCIAL_INDEPENDENCE,
        {CashflowEventType.SALARY, CashflowEventType.EXPENSE},
    ),
}


@pytest.fixture(params=MODES.values(), ids=list(MODES))
def lived_match(request, room):  # noqa: F811
    """Uma partida com 5 meses de pregões vividos; devolve a partida, o jogador e os eventos que o modo gera."""
    game_type, expected = request.param
    ana = person("Ana")
    SimulationLoader.create(
        rules(
            game_type=game_type,
            life_enabled=game_type.has_independence_goal,
            starting_cash=Decimal(10000),
            monthly_contribution=MONTHLY_CONTRIBUTION,
            unexpected_per_year=12,
        )
    )
    sim = SimulationManager.get_active_simulation()
    for _ in range(110):
        sim.next_tick()
    EventManager.flush()
    return sim, ana, expected


def test_the_engine_cash_and_contribution_equal_the_sum_of_the_recorded_events(
    lived_match,
):
    sim, ana, expected = lived_match
    simulation_id = SimulationManager.get_active_simulation_id()
    player_id = in_match(ana).id

    kinds = {
        event.event_type
        for event in repository.event.get_cashflow_events(simulation_id, player_id)
    }
    assert expected <= kinds

    engine = sim._engine
    assert engine.get_cash(ana.client_id) == repository.user.get_user_balance(
        simulation_id, player_id
    )
    assert engine.contributed(ana.client_id) == repository.user.get_total_contribution(
        simulation_id, player_id
    )


def test_the_last_snapshot_carries_the_cash_and_the_contribution_of_the_engine(
    lived_match,
):
    sim, ana, _ = lived_match
    simulation_id = SimulationManager.get_active_simulation_id()
    player_id = in_match(ana).id

    stored = repository.portfolio.get_patrimonial_history(simulation_id, player_id)[-1]

    assert stored.total_cash == sim._engine.get_cash(ana.client_id)
    assert stored.total_contribution == sim._engine.contributed(ana.client_id)


def test_a_resumed_engine_reads_the_contribution_from_the_recorded_events(lived_match):
    sim, ana, _ = lived_match
    simulation_id = SimulationManager.get_active_simulation_id()
    recorded = repository.user.get_total_contribution(simulation_id, in_match(ana).id)
    assert recorded != 0

    resumed = SimulationEngine(
        sim.get_current_date(),
        simulation_id=simulation_id,
        end_date=sim.settings.end_date,
        random_seed=1,
    )

    assert resumed.contributed(ana.client_id) == recorded
    assert resumed.get_cash(ana.client_id) == sim._engine.get_cash(ana.client_id)
