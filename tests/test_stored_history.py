"""O histórico patrimonial em memória enxerga o mesmo que o banco devolve."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine

from backend.core import repository
from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.enum import AssetClass
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.credit.stored_history import StoredHistory
from tests.fakes import (
    client,
    open_players,
    simulation_settings,
    snapshot_row,
    stats_for,
)

DAYS = [date(2020, 1, 6 + n) for n in range(5)]


@pytest.fixture
def match(database: Engine, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    """Um jogador numa partida ativa; devolve `(simulation_id, player_id)`."""
    user = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    monkeypatch.setattr(SimulationManager, "_active_simulation", object())
    monkeypatch.setattr(SimulationManager, "_simulation_id", simulation_id)
    return simulation_id, open_players(simulation_id, [user.id])[user.id]


class Loads:
    """O leitor do banco da memória, contando quantas vezes foi chamado."""

    def __init__(self, simulation_id: int):
        self.simulation_id = simulation_id
        self.count = 0

    def __call__(self, player_id: int) -> list[PatrimonialHistoryDTO]:
        self.count += 1
        return repository.portfolio.get_patrimonial_history(
            self.simulation_id, player_id
        )


def _snapshots(player_id: int) -> list[SnapshotDTO]:
    """Valores com mais casas que a coluna guarda, empates de arredondamento e parcelas negativas."""
    return [
        snapshot_row(
            player_id,
            DAYS[0],
            equity=Decimal("300.0000005"),
            fixed=Decimal("10.1234565"),
            cash=Decimal("1000.9999995"),
            contribution=Decimal("500.1234565"),
            debt=Decimal("20.0000015"),
            locked=Decimal("5.5555555"),
            equity_by_class={
                AssetClass.STOCK: Decimal("100.1234565"),
                AssetClass.FII: Decimal("200.0000005"),
            },
            short_value=Decimal("-30.0000005"),
            collateral_cash=Decimal("12.3456785"),
            margin_loan=Decimal("1.0000005"),
        ),
        snapshot_row(player_id, DAYS[1], cash=Decimal("1000")),
        snapshot_row(
            player_id,
            DAYS[2],
            equity=Decimal("50"),
            equity_by_class={AssetClass.CRYPTO: Decimal("50")},
            cash=Decimal("900.5"),
        ),
    ]


def _write(simulation_id: int, snapshots: list[SnapshotDTO]) -> None:
    repository.snapshot.create_many(
        simulation_id, snapshots, stats_for(snapshots, simulation_id)
    )


def _dump(points: list[PatrimonialHistoryDTO]) -> list[str]:
    """Cada ponto com a escala e as chaves como saem: a igualdade exige as mesmas casas."""
    return [point.model_dump_json() for point in points]


def test_the_memory_returns_what_the_database_returns(match: tuple[int, int]):
    simulation_id, player_id = match
    history = StoredHistory(Loads(simulation_id))
    history.read(player_id, None, None)

    snapshots = _snapshots(player_id)
    _write(simulation_id, snapshots)
    history.record(snapshots)

    for before, last in [(None, None), (DAYS[2], None), (None, 2), (DAYS[2], 1)]:
        stored = repository.portfolio.get_patrimonial_history(
            simulation_id, player_id, before, last
        )
        assert _dump(history.read(player_id, before, last)) == _dump(stored)


def test_a_day_written_again_replaces_the_earlier_one(match: tuple[int, int]):
    simulation_id, player_id = match
    history = StoredHistory(Loads(simulation_id))
    history.read(player_id, None, None)
    first = [snapshot_row(player_id, DAYS[0], cash=Decimal("100"))]
    again = [snapshot_row(player_id, DAYS[0], cash=Decimal("150.123456789"))]

    repository.snapshot.upsert_many(
        simulation_id, first, stats_for(first, simulation_id)
    )
    history.record(first)
    repository.snapshot.upsert_many(
        simulation_id, again, stats_for(again, simulation_id)
    )
    history.record(again)

    stored = repository.portfolio.get_patrimonial_history(simulation_id, player_id)
    assert len(stored) == 1
    assert _dump(history.read(player_id, None, None)) == _dump(stored)


def test_the_second_read_does_not_query_the_database(match: tuple[int, int]):
    simulation_id, player_id = match
    _write(simulation_id, _snapshots(player_id))
    loads = Loads(simulation_id)
    history = StoredHistory(loads)

    first = history.read(player_id, None, None)
    second = history.read(player_id, DAYS[2], 1)

    assert loads.count == 1
    assert [point.snapshot_date for point in first] == DAYS[:3]
    assert [point.snapshot_date for point in second] == [DAYS[1]]


def test_the_memory_is_read_again_after_a_rollback(match: tuple[int, int]):
    simulation_id, player_id = match
    loads = Loads(simulation_id)
    history = StoredHistory(loads)
    history.read(player_id, None, None)

    snapshots = _snapshots(player_id)
    with pytest.raises(RuntimeError), unit_of_work():
        _write(simulation_id, snapshots)
        history.record(snapshots)
        assert len(history.read(player_id, None, None)) == 3
        raise RuntimeError

    assert history.read(player_id, None, None) == []
    assert loads.count == 2


def test_a_player_not_read_yet_comes_from_the_database_with_what_was_written(
    match: tuple[int, int],
):
    simulation_id, player_id = match
    loads = Loads(simulation_id)
    history = StoredHistory(loads)

    snapshots = _snapshots(player_id)
    _write(simulation_id, snapshots)
    history.record(snapshots)

    assert [p.snapshot_date for p in history.read(player_id, None, None)] == DAYS[:3]
    assert loads.count == 1


def test_a_player_loaded_ahead_is_not_read_again_by_the_first_read(
    match: tuple[int, int],
):
    simulation_id, player_id = match
    loads = Loads(simulation_id)
    history = StoredHistory(loads)

    history.load([player_id])
    history.load([player_id])
    snapshots = _snapshots(player_id)
    history.record(snapshots)

    assert loads.count == 1
    assert len(history.read(player_id, None, None)) == len(snapshots)
    assert loads.count == 1
