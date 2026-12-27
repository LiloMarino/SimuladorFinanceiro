"""Eventos de caixa e de renda variável gravados e lidos de volta do banco."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.events.strategy import StrategyEventDTO
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    EquityEventType,
    StrategyAction,
    StrategyKey,
    StrategyLogKind,
    StrategyOrderStatus,
)
from backend.core.models.models import EventCashflow, EventEquity, StrategyLog
from tests.fakes import client, open_players, simulation_settings

DAY = date(2020, 1, 6)


@pytest.fixture
def match(database: object) -> tuple[int, int]:
    """Um jogador, uma ação e uma partida no banco; devolve `(player_id, simulation_id)`."""
    user = repository.user.create_user(client("Ana"), "Ana")
    repository.stock.add_stock("ABCD", "ABCD", AssetClass.STOCK)
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    player_id = open_players(simulation_id, [user.id])[user.id]
    return player_id, simulation_id


def test_dividend_keeps_the_stock_it_came_from(match: tuple[int, int]):
    player_id, simulation_id = match
    dividend = CashflowEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=DAY,
        event_type=CashflowEventType.DIVIDEND,
        amount=Decimal("67.50"),
        ticker="ABCD",
    )
    deposit = CashflowEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=DAY,
        event_type=CashflowEventType.CAPITAL_INCOME,
        amount=Decimal(100),
    )

    repository.event.insert_many([dividend, deposit])

    read = repository.event.get_cashflow_events(simulation_id, player_id)
    assert [(e.event_type, e.amount, e.ticker) for e in read] == [
        (CashflowEventType.DIVIDEND, Decimal("67.50"), "ABCD"),
        (CashflowEventType.CAPITAL_INCOME, Decimal("100.00"), None),
    ]


def test_split_and_fraction_sale_are_not_market_flow(match: tuple[int, int]):
    player_id, simulation_id = match

    def equity(kind: EquityEventType, quantity: str) -> EquityEventDTO:
        return EquityEventDTO(
            simulation_id=simulation_id,
            player_id=player_id,
            event_date=DAY,
            ticker="ABCD",
            event_type=kind,
            quantity=Decimal(quantity),
            price=Decimal(0),
            impact_factor=Decimal(1),
        )

    repository.event.insert_many(
        [
            equity(EquityEventType.BUY, "10"),
            equity(EquityEventType.SPLIT, "10"),
            equity(EquityEventType.FRACTION_SELL, "0.5"),
        ]
    )

    flow = repository.event.get_daily_equity_flow(simulation_id)

    # Só a compra de 10 é pressão de mercado; o desdobramento e a fração ficam de fora
    assert [(f.ticker, f.quantity) for f in flow] == [("ABCD", Decimal(10))]


def test_fund_shares_are_not_market_flow(match: tuple[int, int]):
    """O preço da cota nasce do livro de ofertas: a compra dela não entra no fluxo do impacto."""
    player_id, simulation_id = match
    repository.stock.add_stock("FNDA", "FNDA", AssetClass.FUND)

    def buy(ticker: str) -> EquityEventDTO:
        return EquityEventDTO(
            simulation_id=simulation_id,
            player_id=player_id,
            event_date=DAY,
            ticker=ticker,
            event_type=EquityEventType.BUY,
            quantity=Decimal(10),
            price=Decimal(1),
            impact_factor=Decimal(1),
        )

    repository.event.insert_many([buy("ABCD"), buy("FNDA")])

    flow = repository.event.get_daily_equity_flow(simulation_id)

    assert [f.ticker for f in flow] == ["ABCD"]


def order_line(
    simulation_id: int, player_id: int, ticker: str, **fields: object
) -> StrategyEventDTO:
    return StrategyEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=DAY,
        kind=StrategyLogKind.ORDER,
        strategy_key=StrategyKey.MOVING_AVERAGE_CROSS,
        action=StrategyAction.BUY,
        ticker=ticker,
        quantity=Decimal(10),
        status=StrategyOrderStatus.EXECUTED,
        **fields,  # type: ignore[arg-type]
    )


def test_each_match_strategy_line_points_to_the_stock_its_match_created(
    database: Engine, match: tuple[int, int]
):
    player_id, simulation_id = match
    other_simulation = repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": "Outra"})
    )
    other_user = repository.user.create_user(client("Bia"), "Bia")
    other_player = open_players(other_simulation, [other_user.id])[other_user.id]
    mine = repository.venture.claim_stock(
        simulation_id, "NOVA11", "Nova", AssetClass.FUND
    )
    theirs = repository.venture.claim_stock(
        other_simulation, "NOVA11", "Nova", AssetClass.FUND
    )
    assert mine is not None and theirs is not None

    repository.event.insert_many(
        [
            order_line(simulation_id, player_id, "NOVA11"),
            order_line(other_simulation, other_player, "NOVA11"),
            order_line(simulation_id, player_id, "ABCD"),
        ]
    )

    stored = {(row.simulation_id, row.stock_id) for row in _strategy_rows(database)}
    assert stored == {
        (simulation_id, mine.id),
        (other_simulation, theirs.id),
        (simulation_id, repository.stock.get_by_ticker("ABCD").id),  # type: ignore[union-attr]
    }
    rows, _ = repository.strategy.log_page(simulation_id, player_id, "all", 0, 10)
    assert sorted(row.ticker or "" for row in rows) == ["ABCD", "NOVA11"]


def test_a_refused_line_with_an_unknown_ticker_keeps_the_reason_without_the_stock(
    database: Engine, match: tuple[int, int]
):
    player_id, simulation_id = match
    refused = order_line(
        simulation_id,
        player_id,
        "ZZZZ3",
        detail="O ativo ZZZZ3 não existe",
    ).model_copy(update={"status": StrategyOrderStatus.REFUSED})

    repository.event.insert_many([refused])

    (row,) = _strategy_rows(database)
    assert row.stock_id is None
    assert row.detail == "O ativo ZZZZ3 não existe"
    assert row.status == StrategyOrderStatus.REFUSED.value
    (line,), _ = repository.strategy.log_page(simulation_id, player_id, "all", 0, 10)
    assert line.ticker is None
    assert line.detail == "O ativo ZZZZ3 não existe"


def _strategy_rows(database: Engine) -> list[StrategyLog]:
    with Session(database) as session:
        return list(session.scalars(select(StrategyLog).order_by(StrategyLog.id)))


def test_a_batch_is_stored_in_the_given_order_with_the_columns_rounded(
    database: Engine, match: tuple[int, int]
):
    player_id, simulation_id = match
    days = [date(2020, 1, 6 + n) for n in range(3)]
    cashflows = [
        CashflowEventDTO(
            simulation_id=simulation_id,
            player_id=player_id,
            event_date=day,
            event_type=CashflowEventType.CAPITAL_INCOME,
            amount=Decimal("100.1234565"),
        )
        for day in days
    ]
    equities = [
        EquityEventDTO(
            simulation_id=simulation_id,
            player_id=player_id,
            event_date=day,
            ticker="ABCD",
            event_type=EquityEventType.BUY,
            quantity=Decimal("1.123456785"),
            price=Decimal("10.1234565"),
            impact_factor=Decimal("1.000000000000000001"),
        )
        for day in days
    ]
    params = {"fast": 9, "slow": 21, "bands": [1.5, 2]}
    mode = StrategyEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=DAY,
        kind=StrategyLogKind.ENABLED,
        strategy_key=StrategyKey.MOVING_AVERAGE_CROSS,
        params=params,
        quantity=Decimal(0),
    )

    repository.event.insert_many([*reversed(cashflows), *equities, mode])

    with Session(database) as session:
        stored_cashflows = list(
            session.scalars(select(EventCashflow).order_by(EventCashflow.id))
        )
        stored_equities = list(
            session.scalars(select(EventEquity).order_by(EventEquity.id))
        )
    # O id segue a ordem do lote, e os nulos ficam nulos
    assert [row.event_date for row in stored_cashflows] == list(reversed(days))
    assert [row.event_date for row in stored_equities] == days
    assert {row.amount for row in stored_cashflows} == {Decimal("100.123457")}
    assert {row.stock_id for row in stored_cashflows} == {None}
    assert {row.quantity for row in stored_cashflows} == {None}
    # As colunas Numeric arredondam na gravação, como no INSERT
    assert {row.quantity for row in stored_equities} == {Decimal("1.12345679")}
    assert {row.price for row in stored_equities} == {Decimal("10.123457")}
    assert {row.impact_factor for row in stored_equities} == {
        Decimal("1.000000000000000001")
    }
    (log,) = _strategy_rows(database)
    assert log.params == params
    assert log.stock_id is None
