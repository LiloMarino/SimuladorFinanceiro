"""Eventos de crédito e dívida do snapshot no banco."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.events.credit import CreditEventDTO, LoanDTO
from backend.core.enum import (
    CashflowEventType,
    CreditEventType,
    CreditGrade,
    LoanKind,
    PrepaymentMode,
)
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.credit.credit_book import replay
from tests.fakes import client, open_players, simulation_settings

DAY = date(2020, 1, 6)


@pytest.fixture
def match(database: object, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    """Um jogador numa partida ativa; devolve `(player_id, simulation_id)`."""
    user = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    monkeypatch.setattr(SimulationManager, "_active_simulation", object())
    monkeypatch.setattr(SimulationManager, "_simulation_id", simulation_id)
    player_id = open_players(simulation_id, [user.id])[user.id]
    return player_id, simulation_id


def credit_event(
    player_id: int,
    simulation_id: int,
    loan_id,
    kind: CreditEventType,
    amount: str,
    **fields,
) -> CreditEventDTO:
    return CreditEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        loan_id=loan_id,
        event_type=kind,
        amount=Decimal(amount),
        event_date=DAY,
        **fields,
    )


def credit_loan(
    player_id: int,
    simulation_id: int,
    loan_id,
    principal: str = "5000",
    months: int = 24,
) -> LoanDTO:
    return LoanDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=DAY,
        loan_id=loan_id,
        kind=LoanKind.CREDIT,
        principal=Decimal(principal),
        annual_rate=Decimal("0.0925"),
        term_months=months,
        grade=CreditGrade.A,
    )


def contract_history(player_id: int, simulation_id: int, loan_id) -> list:
    """O empréstimo, a contratação, uma amortização e uma parcela paga: a ordem em que a partida grava."""
    return [
        credit_loan(player_id, simulation_id, loan_id),
        credit_event(
            player_id, simulation_id, loan_id, CreditEventType.CONTRACT, "5000"
        ),
        credit_event(
            player_id,
            simulation_id,
            loan_id,
            CreditEventType.PREPAYMENT,
            "800",
            prepayment_mode=PrepaymentMode.SHORTEN_TERM,
        ),
        credit_event(
            player_id,
            simulation_id,
            loan_id,
            CreditEventType.INSTALLMENT_PAID,
            "228.15",
            installment_number=1,
        ),
    ]


def test_loan_terms_come_from_the_loans_table_and_events_in_order(
    match: tuple[int, int],
):
    player_id, simulation_id = match
    loan_id = uuid4()
    repository.event.insert_many(contract_history(player_id, simulation_id, loan_id))

    history = repository.credit.get_history(simulation_id, player_id)

    assert [e.event_type for e in history.events] == [
        CreditEventType.CONTRACT,
        CreditEventType.PREPAYMENT,
        CreditEventType.INSTALLMENT_PAID,
    ]
    loan = history.loans[loan_id]
    assert loan.grade is CreditGrade.A
    assert loan.annual_rate == Decimal("0.0925")
    assert loan.term_months == 24
    assert loan.principal == Decimal(5000)
    assert loan.event_date == DAY
    assert history.events[1].prepayment_mode is PrepaymentMode.SHORTEN_TERM
    assert history.events[2].installment_number == 1
    assert {e.loan_id for e in history.events} == {loan_id}
    assert repository.event.get_last_event_date(simulation_id) == DAY


def test_replay_from_loans_and_events_survives_a_transfer(match: tuple[int, int]):
    player_id, simulation_id = match
    other = repository.user.create_user(client("Bia"), "Bia")
    other_id = repository.player.create(simulation_id, {other.id: "chart-2"})[other.id]
    loan_id = uuid4()
    repository.event.insert_many(contract_history(player_id, simulation_id, loan_id))

    before = replay(repository.credit.get_history(simulation_id, player_id))
    repository.credit.move_loans(simulation_id, player_id, other_id, [loan_id])
    after = replay(repository.credit.get_history(simulation_id, other_id))

    loan, moved = before.loans[loan_id], after.loans[loan_id]
    assert loan.number == moved.number == 1
    assert loan.state == moved.state
    assert loan.state.cycles_done == 1
    assert loan.balance_on(DAY) == moved.balance_on(DAY) > 0
    assert replay(repository.credit.get_history(simulation_id, player_id)).loans == {}


def test_snapshot_networth_discounts_the_debt(match: tuple[int, int]):
    player_id, simulation_id = match
    repository.event.insert_many(
        [
            CashflowEventDTO(
                simulation_id=simulation_id,
                player_id=player_id,
                event_type=CashflowEventType.CAPITAL_INCOME,
                amount=Decimal(10000),
                event_date=DAY,
            ),
            CashflowEventDTO(
                simulation_id=simulation_id,
                player_id=player_id,
                event_type=CashflowEventType.LOAN_PROCEEDS,
                amount=Decimal(5000),
                event_date=DAY,
            ),
        ]
    )

    snapshot = repository.snapshot.create_snapshot(
        simulation_id,
        player_id,
        DAY,
        Decimal(0),
        Decimal(0),
        Decimal(5000),
        {},
        Decimal(0),
    )

    # Caixa de 15.000 menos a dívida de 5.000: tomar o empréstimo não muda o patrimônio
    assert snapshot.total_cash == Decimal(15000)
    assert snapshot.total_debt == Decimal(5000)
    assert snapshot.total_networth == Decimal(10000)
