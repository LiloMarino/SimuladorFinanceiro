"""Totais de proventos e somas do retorno lidos do banco."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.enum import AssetClass, CashflowEventType
from backend.core.runtime.simulation_manager import SimulationManager
from tests.fakes import client, open_players, simulation_settings, stats_for


@pytest.fixture
def match(database: object, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    """Um jogador, uma ação e uma partida ativa no banco; devolve `(player_id, simulation_id)`."""
    user = repository.user.create_user(client("Ana"), "Ana")
    repository.stock.add_stock("ABCD", "ABCD", AssetClass.STOCK)
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    monkeypatch.setattr(SimulationManager, "_simulation_id", simulation_id)
    player_id = open_players(simulation_id, [user.id])[user.id]
    return player_id, simulation_id


def _cashflow(
    match: tuple[int, int],
    day: date,
    event_type: CashflowEventType,
    amount: str,
    ticker: str | None = None,
) -> CashflowEventDTO:
    player_id, simulation_id = match
    return CashflowEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=day,
        event_type=event_type,
        amount=Decimal(amount),
        ticker=ticker,
    )


def test_dividend_totals_split_the_match_from_the_recent_window(
    match: tuple[int, int],
):
    player_id, simulation_id = match
    repository.event.insert_many(
        [
            _cashflow(
                match, date(2020, 1, 6), CashflowEventType.DIVIDEND, "40", "ABCD"
            ),
            _cashflow(
                match, date(2020, 8, 3), CashflowEventType.DIVIDEND, "25.50", "ABCD"
            ),
            _cashflow(match, date(2020, 8, 3), CashflowEventType.CAPITAL_INCOME, "999"),
        ]
    )

    totals = repository.portfolio.get_dividend_totals(
        simulation_id, player_id, date(2020, 7, 1)
    )

    # O depósito não é provento; a janela recente só pega o de agosto
    assert totals["ABCD"].total == Decimal("65.50")
    assert totals["ABCD"].recent == Decimal("25.50")


def test_dividend_payments_come_in_date_order_with_the_asset(match: tuple[int, int]):
    player_id, simulation_id = match
    repository.event.insert_many(
        [
            _cashflow(
                match, date(2020, 8, 3), CashflowEventType.DIVIDEND, "25", "ABCD"
            ),
            _cashflow(
                match, date(2020, 1, 6), CashflowEventType.DIVIDEND, "40", "ABCD"
            ),
        ]
    )

    payments = repository.portfolio.get_dividend_payments(simulation_id, player_id)

    assert [(p.ticker, p.event_date, p.amount) for p in payments] == [
        ("ABCD", date(2020, 1, 6), Decimal("40")),
        ("ABCD", date(2020, 8, 3), Decimal("25")),
    ]


def test_return_flows_stop_at_the_last_snapshot(match: tuple[int, int]):
    player_id, simulation_id = match
    last_day = date(2020, 3, 2)
    snapshots = [
        SnapshotDTO(
            player_id=player_id,
            snapshot_date=last_day,
            total_equity=Decimal(0),
            total_fixed=Decimal(0),
            total_cash=Decimal(0),
            total_contribution=Decimal(0),
            total_debt=Decimal(0),
            total_networth=Decimal(0),
            total_locked=Decimal(0),
            equity_by_class={},
            short_value=Decimal(0),
            collateral_cash=Decimal(0),
            margin_loan=Decimal(0),
        )
    ]
    repository.snapshot.create_many(
        simulation_id, snapshots, stats_for(snapshots, simulation_id)
    )
    repository.event.insert_many(
        [
            _cashflow(match, last_day, CashflowEventType.DIVIDEND, "10", "ABCD"),
            _cashflow(match, last_day, CashflowEventType.LOAN_PAYMENT, "300"),
            _cashflow(match, last_day, CashflowEventType.CAMPAIGN_DONATION, "20"),
            _cashflow(match, last_day, CashflowEventType.CAMPAIGN_ACTION, "5"),
            _cashflow(
                match, date(2020, 3, 3), CashflowEventType.DIVIDEND, "999", "ABCD"
            ),
        ]
    )

    flows = repository.statistics.get_players_return_flows([simulation_id])

    [flow] = flows.values()
    assert flow.dividends == Decimal(10)
    assert flow.loan_payment == Decimal(300)
    assert flow.campaign == Decimal(25)
