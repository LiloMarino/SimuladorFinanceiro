"""Os eventos de renda variável em memória enxergam o mesmo que o banco devolve."""

from __future__ import annotations

import gc
from collections.abc import Generator
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine

from backend.core import repository
from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.enum import AssetClass, EquityEventType
from backend.core.runtime.equity_event_log import EquityEventLog
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from tests.fakes import client, open_players, simulation_settings

DAYS = [date(2020, 1, 6 + n) for n in range(5)]


@pytest.fixture
def match(
    database: Engine, monkeypatch: pytest.MonkeyPatch
) -> Generator[tuple[int, int]]:
    """Um jogador numa partida ativa, com dois ativos; devolve `(simulation_id, player_id)`."""
    user = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    monkeypatch.setattr(SimulationManager, "_active_simulation", object())
    monkeypatch.setattr(SimulationManager, "_simulation_id", simulation_id)
    for ticker in ("AAA", "BBB"):
        repository.stock.add_stock(ticker, ticker, AssetClass.STOCK)
    yield simulation_id, open_players(simulation_id, [user.id])[user.id]
    EventManager.discard()


class Loads:
    """O leitor do banco da memória, contando quantas vezes foi chamado."""

    def __init__(self, simulation_id: int):
        self.simulation_id = simulation_id
        self.count = 0

    def __call__(self, player_id: int) -> list[EquityEventDTO]:
        self.count += 1
        return repository.portfolio.get_equity_events(self.simulation_id, player_id)


def _event(
    match: tuple[int, int],
    day: date,
    ticker: str,
    quantity: str,
    price: str,
    event_type: EquityEventType = EquityEventType.BUY,
) -> EquityEventDTO:
    simulation_id, player_id = match
    return EquityEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=day,
        ticker=ticker,
        event_type=event_type,
        quantity=Decimal(quantity),
        price=Decimal(price),
        impact_factor=Decimal("1.0375"),
    )


def _events(match: tuple[int, int]) -> list[EquityEventDTO]:
    """Casas além das colunas, empates de arredondamento, datas fora de ordem e duas no mesmo dia."""
    return [
        _event(match, DAYS[1], "AAA", "10.123456785", "20.1234565"),
        _event(match, DAYS[0], "BBB", "3", "7.5"),
        _event(match, DAYS[1], "BBB", "1.000000005", "9.9999995"),
        _event(match, DAYS[3], "AAA", "4", "21", EquityEventType.SELL),
        _event(match, DAYS[1], "AAA", "2", "20.5", EquityEventType.SELL),
    ]


def _push(events: list[EquityEventDTO]) -> None:
    for event in events:
        EventManager.push_event(event)


def _dump(events: list[EquityEventDTO]) -> list[str]:
    """Cada evento com a escala como sai: a igualdade exige as mesmas casas."""
    return [event.model_dump_json() for event in events]


def test_the_memory_returns_what_the_database_returns(match: tuple[int, int]):
    simulation_id, player_id = match
    log = EquityEventLog(simulation_id, Loads(simulation_id))
    EventManager.track(log)
    log.read(player_id)

    _push(_events(match))
    EventManager.flush()

    for since in (None, DAYS[1], DAYS[2], DAYS[4]):
        stored = repository.portfolio.get_equity_events(simulation_id, player_id, since)
        assert _dump(log.read(player_id, since)) == _dump(stored)
    assert len(log.read(player_id)) == 5


def test_the_second_read_does_not_query_the_database(match: tuple[int, int]):
    simulation_id, player_id = match
    loads = Loads(simulation_id)
    log = EquityEventLog(simulation_id, loads)
    EventManager.track(log)
    _push(_events(match))
    EventManager.flush()

    first = log.read(player_id)
    second = log.read(player_id, DAYS[2])

    assert loads.count == 1
    assert len(first) == 5
    assert [event.event_date for event in second] == [DAYS[3]]


def test_an_event_still_in_the_buffer_is_not_read(match: tuple[int, int]):
    simulation_id, player_id = match
    log = EquityEventLog(simulation_id, Loads(simulation_id))
    EventManager.track(log)
    log.read(player_id)

    _push(_events(match)[:2])

    assert log.read(player_id) == []
    EventManager.flush()
    assert len(log.read(player_id)) == 2


def test_the_memory_is_read_again_after_a_rollback(match: tuple[int, int]):
    simulation_id, player_id = match
    loads = Loads(simulation_id)
    log = EquityEventLog(simulation_id, loads)
    EventManager.track(log)
    log.read(player_id)

    _push(_events(match))
    with pytest.raises(RuntimeError), unit_of_work():
        EventManager.flush()
        assert len(log.read(player_id)) == 5
        raise RuntimeError

    assert log.read(player_id) == []
    assert loads.count == 2


def test_a_player_not_read_yet_comes_from_the_database_with_what_was_written(
    match: tuple[int, int],
):
    simulation_id, player_id = match
    loads = Loads(simulation_id)
    log = EquityEventLog(simulation_id, loads)
    EventManager.track(log)

    _push(_events(match))
    EventManager.flush()

    assert len(log.read(player_id)) == 5
    assert loads.count == 1


def test_the_event_manager_lets_go_of_the_log_when_the_simulation_ends(
    match: tuple[int, int],
):
    simulation_id, _ = match
    EventManager.track(EquityEventLog(simulation_id))

    gc.collect()

    assert simulation_id not in EventManager._equity_logs


def test_a_player_loaded_ahead_is_not_read_again_by_the_first_read(
    match: tuple[int, int],
):
    simulation_id, player_id = match
    loads = Loads(simulation_id)
    log = EquityEventLog(simulation_id, loads)
    EventManager.track(log)

    log.load([player_id])
    log.load([player_id])
    _push(_events(match))
    EventManager.flush()

    assert loads.count == 1
    assert len(log.read(player_id)) == 5
    assert loads.count == 1
