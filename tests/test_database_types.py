"""Tipos do banco: quantidade com oito casas, patrimônio somado pelo próprio banco e o vazio do JSON."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.snapshot import DayBalanceDTO
from backend.core.enum import AssetClass, CashflowEventType
from backend.core.models.models import SNAPSHOT_EQUITY_COLUMNS, Simulations
from backend.core.runtime.simulation_manager import SimulationManager
from tests.fakes import client, open_players, simulation_settings

DAY = date(2020, 1, 6)
# O total gravado soma partes arredondadas em seis casas: a diferença cabe na quinta
TOLERANCE = Decimal("0.00001")


@pytest.fixture
def match(database: Engine, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    """Um jogador numa partida ativa; devolve `(simulation_id, player_id)`."""
    user = repository.user.create_user(client("Ana"), "Ana")
    repository.stock.add_stock("BTC", "Bitcoin", AssetClass.CRYPTO)
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    monkeypatch.setattr(SimulationManager, "_active_simulation", object())
    monkeypatch.setattr(SimulationManager, "_simulation_id", simulation_id)
    return simulation_id, open_players(simulation_id, [user.id])[user.id]


def test_crypto_order_cash_leg_keeps_eight_decimals(match: tuple[int, int]):
    simulation_id, player_id = match
    repository.event.insert_many(
        [
            CashflowEventDTO(
                simulation_id=simulation_id,
                player_id=player_id,
                event_date=DAY,
                event_type=CashflowEventType.STOCK_BUY,
                amount=Decimal("-99.9999"),
                ticker="BTC",
                quantity=Decimal("0.00333333"),
            )
        ]
    )

    (event,) = repository.event.get_cashflow_events(simulation_id, player_id)

    assert event.quantity == Decimal("0.00333333")


def test_stored_totals_match_the_engine_with_short_selling_and_margin(
    match: tuple[int, int],
):
    simulation_id, player_id = match
    repository.event.insert_many(
        [
            CashflowEventDTO(
                simulation_id=simulation_id,
                player_id=player_id,
                event_date=DAY,
                event_type=CashflowEventType.CAPITAL_INCOME,
                amount=Decimal("12345.678912345"),
            )
        ]
    )
    by_class = {
        AssetClass.STOCK: Decimal("1000.1234567"),
        AssetClass.CRYPTO: Decimal("250.9876543"),
    }
    short_value = Decimal("-300.3333333")
    collateral_cash = Decimal("450.4444444")
    margin_loan = Decimal("120.1212121")
    equity = sum(by_class.values()) + short_value + collateral_cash - margin_loan
    balance = DayBalanceDTO(
        equity,
        Decimal("800.5555555"),
        Decimal("60.6666666"),
        by_class,
        Decimal("40.7777777"),
        short_value,
        collateral_cash,
        margin_loan,
    )

    engine_snapshot = repository.snapshot.create_snapshots(
        simulation_id, DAY, {player_id: balance}
    )[player_id]

    (stored,) = repository.portfolio.get_patrimonial_history(simulation_id, player_id)
    assert abs(stored.total_equity - engine_snapshot.total_equity) < TOLERANCE
    assert abs(stored.total_networth - engine_snapshot.total_networth) < TOLERANCE


def test_equity_by_class_reads_back_only_the_positive_classes(match: tuple[int, int]):
    simulation_id, player_id = match
    by_class = {AssetClass.STOCK: Decimal("120.5"), AssetClass.FII: Decimal("190")}
    zero = Decimal(0)
    repository.snapshot.create_snapshots(
        simulation_id,
        DAY,
        {
            player_id: DayBalanceDTO(
                Decimal("310.5"), zero, zero, by_class, zero, zero, zero, zero
            )
        },
    )

    (stored,) = repository.portfolio.get_patrimonial_history(simulation_id, player_id)

    assert stored.equity_by_class == by_class


def test_snapshot_totals_are_generated_by_the_database(database: Engine):
    """Os totais do snapshot nascem de expressões do banco sobre as partes."""
    with database.connect() as connection:
        expressions = dict(
            connection.execute(
                text(
                    "SELECT column_name, generation_expression "
                    "FROM information_schema.columns "
                    "WHERE table_name = 'snapshots' AND is_generated = 'ALWAYS'"
                )
            ).all()
        )

    assert set(expressions) == {"total_equity", "total_networth"}
    parts = [*SNAPSHOT_EQUITY_COLUMNS.values(), "short_value", "collateral_cash"]
    for column in [*parts, "margin_loan", "total_cash", "total_debt"]:
        assert column in expressions["total_networth"]
    for column in [*parts, "margin_loan"]:
        assert column in expressions["total_equity"]


def test_optional_json_columns_refuse_the_json_null(database: Engine):
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    with Session(database) as session:
        simulation = session.get(Simulations, simulation_id)
        assert simulation is not None
        simulation.result = None
        session.commit()
        # O vazio é o NULL do SQL: o SQL escrito à mão com o `null` do JSON é recusado
        with pytest.raises(IntegrityError, match="simulations_result_not_json_null"):
            session.execute(
                text("UPDATE simulations SET result = 'null'::jsonb WHERE id = :id"),
                {"id": simulation_id},
            )
        session.rollback()
        stored = session.execute(
            text("SELECT result IS NULL FROM simulations WHERE id = :id"),
            {"id": simulation_id},
        ).scalar_one()
    assert stored is True
