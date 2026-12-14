"""Os eventos de uma partida que grava só no fim esperam na fila; as demais gravam a cada flush."""

from __future__ import annotations

from collections.abc import Generator
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine

from backend.core import repository
from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.events.strategy import StrategyEventDTO
from backend.core.enum import (
    AssetClass,
    EquityEventType,
    StrategyLogKind,
    StrategyOrderStatus,
)
from backend.core.runtime.event_manager import EventManager
from tests.fakes import client, open_players, simulation_settings

DAYS = [date(2020, 1, 6 + n) for n in range(3)]


@pytest.fixture
def match(database: Engine) -> Generator[tuple[int, int]]:
    """Um jogador numa partida, com um ativo; devolve `(simulation_id, player_id)`."""
    user = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    repository.stock.add_stock("AAA", "AAA", AssetClass.STOCK)
    yield simulation_id, open_players(simulation_id, [user.id])[user.id]
    EventManager.discard()
    EventManager.drop_deferred(simulation_id)


def _buy(match: tuple[int, int], day: date) -> EquityEventDTO:
    simulation_id, player_id = match
    return EquityEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=day,
        ticker="AAA",
        event_type=EquityEventType.BUY,
        quantity=Decimal(1),
        price=Decimal(10),
        impact_factor=Decimal(1),
    )


def _order(match: tuple[int, int], order_id: str) -> StrategyEventDTO:
    simulation_id, player_id = match
    return StrategyEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=DAYS[0],
        kind=StrategyLogKind.ORDER,
        order_id=order_id,
        status=StrategyOrderStatus.OPEN,
    )


def _stored_days(match: tuple[int, int]) -> list[date]:
    simulation_id, player_id = match
    events = repository.portfolio.get_equity_events(simulation_id, player_id)
    return [event.event_date for event in events]


def test_a_match_without_a_queue_writes_at_every_flush(match: tuple[int, int]):
    for day in DAYS[:2]:
        EventManager.push_event(_buy(match, day))
        EventManager.flush()
        assert _stored_days(match)[-1] == day

    assert _stored_days(match) == DAYS[:2]


def test_the_queue_holds_the_events_until_they_are_written_in_order(
    match: tuple[int, int],
):
    simulation_id, _ = match
    EventManager.defer(simulation_id)

    for day in DAYS:
        with unit_of_work():
            EventManager.push_event(_buy(match, day))
            EventManager.flush()
        assert _stored_days(match) == []

    EventManager.write_deferred(simulation_id)

    assert _stored_days(match) == DAYS
    assert simulation_id not in EventManager._deferred


def test_a_day_undone_takes_its_events_out_of_the_queue(match: tuple[int, int]):
    simulation_id, _ = match
    EventManager.defer(simulation_id)
    with unit_of_work():
        EventManager.push_event(_buy(match, DAYS[0]))
        EventManager.flush()

    with pytest.raises(RuntimeError), unit_of_work():
        EventManager.push_event(_buy(match, DAYS[1]))
        EventManager.push_event(_buy(match, DAYS[2]))
        EventManager.flush()
        raise RuntimeError

    EventManager.write_deferred(simulation_id)
    assert _stored_days(match) == DAYS[:1]


def test_a_dropped_queue_writes_nothing(match: tuple[int, int]):
    simulation_id, _ = match
    EventManager.defer(simulation_id)
    EventManager.push_event(_buy(match, DAYS[0]))
    EventManager.flush()

    EventManager.drop_deferred(simulation_id)
    EventManager.write_deferred(simulation_id)

    assert _stored_days(match) == []


def test_the_queued_order_takes_the_new_status_and_gets_it_back_when_undone(
    match: tuple[int, int],
):
    simulation_id, _ = match
    EventManager.defer(simulation_id)
    EventManager.push_event(_order(match, "a"))
    EventManager.push_event(_order(match, "b"))
    EventManager.flush()

    with unit_of_work():
        closed = EventManager.close_queued_order(
            simulation_id, "b", StrategyOrderStatus.EXECUTED
        )
    assert closed is not None
    assert closed.status is StrategyOrderStatus.EXECUTED
    with pytest.raises(RuntimeError), unit_of_work():
        EventManager.close_queued_order(
            simulation_id, "a", StrategyOrderStatus.CANCELED
        )
        raise RuntimeError

    queue = EventManager._deferred[simulation_id]
    assert [(e.order_id, e.status) for e in queue] == [  # type: ignore[attr-defined]
        ("a", StrategyOrderStatus.OPEN),
        ("b", StrategyOrderStatus.EXECUTED),
    ]


def test_an_order_not_in_a_queue_is_left_to_the_database(match: tuple[int, int]):
    simulation_id, _ = match

    assert (
        EventManager.close_queued_order(
            simulation_id, "a", StrategyOrderStatus.EXECUTED
        )
        is None
    )
    EventManager.defer(simulation_id)
    assert (
        EventManager.close_queued_order(
            simulation_id, "a", StrategyOrderStatus.EXECUTED
        )
        is None
    )
