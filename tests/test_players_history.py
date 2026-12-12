"""O histórico patrimonial de cada jogador sai do banco com os valores e os padrões de cada dia."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import Engine

from backend.core import repository
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.enum import AssetClass
from tests.fakes import client, simulation_settings, snapshot_row, stats_for

DAY = date(2020, 1, 6)
STARTING_CASH = Decimal(10000)


@pytest.fixture
def room(database: Engine) -> int:
    """Partida com um jogador de 3 dias: sem dívida e sem conta travada, só com dívida, com dívida e conta travada."""
    user = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    player_id = repository.player.open(
        simulation_id,
        {user.id: "chart-1"},
        DAY,
        STARTING_CASH,
        {user.id: STARTING_CASH},
    )[user.id]
    snapshots = [
        snapshot_row(player_id, DAY, cash=Decimal(10000), equity=Decimal(0)),
        snapshot_row(
            player_id,
            DAY + timedelta(days=1),
            cash=Decimal(8000),
            equity=Decimal(3000),
            equity_by_class={AssetClass.STOCK: Decimal(3000)},
            fixed=Decimal(500),
            contribution=Decimal(1000),
            debt=Decimal(2500),
        ),
        snapshot_row(
            player_id,
            DAY + timedelta(days=2),
            cash=Decimal("8100.55"),
            equity=Decimal("3200.25"),
            equity_by_class={AssetClass.STOCK: Decimal("3200.25")},
            fixed=Decimal(500),
            contribution=Decimal(1000),
            debt=Decimal(2500),
            locked=Decimal(1800),
        ),
    ]
    repository.snapshot.create_many(
        simulation_id, snapshots, stats_for(snapshots, simulation_id)
    )
    return simulation_id


def test_history_keeps_each_day_in_order_with_the_stored_values(room: int):
    (player,) = repository.statistics.get_players_history([room])

    assert [row.snapshot_date for row in player.history] == [
        DAY,
        DAY + timedelta(days=1),
        DAY + timedelta(days=2),
    ]
    assert player.stats.day == DAY + timedelta(days=2)
    last = player.history[-1]
    assert last.total_cash == Decimal("8100.55")
    assert last.total_equity == Decimal("3200.25")
    assert last.total_fixed == Decimal(500)
    assert last.total_contribution == Decimal(1000)
    assert last.total_networth == (
        last.total_cash
        + last.total_equity
        + last.total_fixed
        + last.total_locked
        - last.total_debt
    )


def test_history_carries_the_debt_and_the_locked_balance_of_each_day(room: int):
    (player,) = repository.statistics.get_players_history([room])

    assert [(row.total_debt, row.total_locked) for row in player.history] == [
        (Decimal(0), Decimal(0)),
        (Decimal(2500), Decimal(0)),
        (Decimal(2500), Decimal(1800)),
    ]


def test_history_rows_have_the_types_of_the_dto_and_no_breakdown_by_class(room: int):
    (player,) = repository.statistics.get_players_history([room])

    for row in player.history:
        assert isinstance(row, PatrimonialHistoryDTO)
        assert type(row.snapshot_date) is date
        for value in (
            row.total_networth,
            row.total_equity,
            row.total_fixed,
            row.total_cash,
            row.total_contribution,
            row.total_debt,
            row.total_locked,
        ):
            assert type(value) is Decimal
        assert row.equity_by_class is None


def test_history_rows_are_copied_like_any_dto(room: int):
    (player,) = repository.statistics.get_players_history([room])
    row = player.history[1]

    copy = row.model_copy(update={"total_debt": Decimal(0)})

    assert copy.total_debt == Decimal(0)
    assert copy.total_cash == row.total_cash
    assert row.total_debt == Decimal(2500)
