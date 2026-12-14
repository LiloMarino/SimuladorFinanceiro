"""A renda variável por tipo no snapshot, gravada e lida pelo histórico da carteira."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.daily_stats import DailyStats
from backend.core.enum import AssetClass
from backend.core.models.models import PlayerDailyStats, Snapshots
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


def test_a_batch_keeps_the_values_rounded_and_the_daily_stats_of_each_snapshot(
    database: Engine, match: tuple[int, int]
):
    simulation_id, player_id = match
    days = [date(2020, 1, 6 + n) for n in range(3)]
    snapshots = [
        snapshot_row(
            player_id,
            day,
            cash=Decimal("100.1234565"),
            equity=Decimal("50.5"),
            equity_by_class={AssetClass.STOCK: Decimal("50.5")},
            contribution=Decimal(1000 * (n + 1)),
        )
        for n, day in enumerate(days)
    ]
    stats = stats_for(snapshots, simulation_id)

    repository.snapshot.create_many(simulation_id, snapshots, stats)

    with Session(database) as session:
        stored = list(
            session.scalars(select(Snapshots).order_by(Snapshots.snapshot_date))
        )
        stored_stats = list(
            session.scalars(select(PlayerDailyStats).order_by(PlayerDailyStats.day))
        )
    # As colunas Numeric arredondam na gravação, e os totais saem da soma das parcelas
    assert [row.snapshot_date for row in stored] == days
    assert {row.total_cash for row in stored} == {Decimal("100.123457")}
    assert {row.total_equity for row in stored} == {Decimal("50.500000")}
    assert {row.total_networth for row in stored} == {Decimal("150.623457")}
    assert [row.total_contribution for row in stored] == [
        Decimal(1000),
        Decimal(2000),
        Decimal(3000),
    ]
    assert [DailyStats.from_row(row) for row in stored_stats] == stats
