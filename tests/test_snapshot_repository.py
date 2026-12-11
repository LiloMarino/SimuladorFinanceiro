"""A renda variável por tipo no snapshot, gravada e lida pelo histórico da carteira."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine

from backend.core import repository
from backend.core.enum import AssetClass
from backend.core.runtime.simulation_manager import SimulationManager
from tests.fakes import (
    client,
    open_players,
    simulation_settings,
    snapshot_row,
    stats_for,
)

DAY = date(2020, 1, 6)
NEXT_DAY = date(2020, 1, 7)


@pytest.fixture
def match(database: Engine, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    """Um jogador numa partida ativa; devolve `(simulation_id, player_id)`."""
    user = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    monkeypatch.setattr(SimulationManager, "_active_simulation", object())
    monkeypatch.setattr(SimulationManager, "_simulation_id", simulation_id)
    return simulation_id, open_players(simulation_id, [user.id])[user.id]


def test_history_returns_the_equity_by_class_that_was_recorded(match: tuple[int, int]):
    simulation_id, player_id = match
    by_class = {AssetClass.STOCK: Decimal("120.5"), AssetClass.FII: Decimal("190")}
    snapshots = [
        snapshot_row(player_id, DAY, equity=Decimal("310.5"), equity_by_class=by_class),
        snapshot_row(player_id, NEXT_DAY),
    ]
    repository.snapshot.create_many(
        simulation_id, snapshots, stats_for(snapshots, simulation_id)
    )

    history = repository.portfolio.get_patrimonial_history(simulation_id, player_id)

    # Um dia sem renda variável é `{}`, não nulo: a divisão foi gravada e está vazia
    assert [point.equity_by_class for point in history] == [by_class, {}]
