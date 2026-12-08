"""O extrato nas linhas da alavancagem: lançamentos sem efeito no caixa e encargos do mês (juro da margem, aluguel recebido)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.enum import AssetClass, CashflowEventType, StatementDirection
from backend.core.repository.statement import StatementFilter
from tests.fakes import client, simulation_settings

Kind = CashflowEventType
MONDAY = date(2020, 1, 6)
TUESDAY = date(2020, 1, 7)
WEDNESDAY = date(2020, 1, 8)
THURSDAY = date(2020, 1, 9)

type Match = tuple[int, int]

NO_EFFECT_TYPES = [
    Kind.LEVERAGE_FI_BLOCK,
    Kind.LEVERAGE_FI_UNBLOCK,
    Kind.LEVERAGE_LOAN_CAPITALIZED,
    Kind.LEVERAGE_FORCED_BUYBACK,
    Kind.LEVERAGE_FORCED_SALE,
]


def _entry(
    simulation_id: int,
    portfolio_id: int,
    day: date,
    kind: CashflowEventType,
    amount: str,
    ticker: str | None = "ABCD",
    covered_type: CashflowEventType | None = None,
) -> CashflowEventDTO:
    return CashflowEventDTO(
        simulation_id=simulation_id,
        portfolio_id=portfolio_id,
        event_date=day,
        event_type=kind,
        amount=Decimal(amount),
        ticker=ticker,
        covered_type=covered_type,
    )


def _player(database: object) -> Match:
    ana = repository.user.create_user(client("Ana"), "Ana")
    repository.stock.add_stock("ABCD", "ABCD", AssetClass.STOCK)
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    mine = repository.portfolio.create(simulation_id, [ana.id])[ana.id]
    return simulation_id, mine


def _rows(match: Match, chosen: StatementFilter | None = None):
    simulation_id, mine = match
    return repository.statement.page(
        simulation_id, mine, chosen or StatementFilter(), 0, 50
    ).items


@pytest.mark.parametrize("kind", NO_EFFECT_TYPES)
def test_a_no_effect_row_has_zero_value_in_the_cash_and_repeats_the_balance_below(
    database: object, kind: CashflowEventType
):
    """Garantia bloqueada, garantia liberada, juro somado ao empréstimo e os dois lados do corte forçado não mexem no caixa."""
    simulation_id, mine = _player(database)
    repository.event.insert_many(
        [
            _entry(simulation_id, mine, MONDAY, Kind.INITIAL_DEPOSIT, "1000", None),
            _entry(simulation_id, mine, TUESDAY, kind, "250"),
            _entry(simulation_id, mine, WEDNESDAY, Kind.TAX, "10", None),
        ]
    )

    rows = _rows((simulation_id, mine))
    marker = next(row for row in rows if row.event_type is kind)
    below = rows[rows.index(marker) + 1]

    assert marker.delta == 0
    assert marker.amount == Decimal("250")
    assert marker.balance_after == below.balance_after == Decimal("1000")
    assert rows[0].balance_after == Decimal("990")


@pytest.mark.parametrize("kind", NO_EFFECT_TYPES)
def test_a_no_effect_row_is_not_counted_as_inflow_or_outflow(
    database: object, kind: CashflowEventType
):
    match = _player(database)
    simulation_id, mine = match
    repository.event.insert_many(
        [
            _entry(simulation_id, mine, MONDAY, Kind.INITIAL_DEPOSIT, "1000", None),
            _entry(simulation_id, mine, TUESDAY, kind, "250"),
        ]
    )

    inflow = _rows(match, StatementFilter(direction=StatementDirection.IN))
    outflow = _rows(match, StatementFilter(direction=StatementDirection.OUT))
    summary = repository.statement.summary(simulation_id, mine, StatementFilter())

    assert [row.event_type for row in inflow] == [Kind.INITIAL_DEPOSIT]
    assert outflow == []
    assert (summary.inflow, summary.outflow, summary.count) == (Decimal("1000"), 0, 2)


@pytest.fixture
def charges(database: object) -> Match:
    """
    Um mês de encargos de ABCD: juro da margem em dois pregões (2,00 + 3,00), aluguel recebido em
    dois (4,00 + 6,00), um aluguel pago de 1,00, dois resgates que cobriram o juro (7 + 3) e o
    juro de um pregão de fevereiro (1,00).
    """
    simulation_id, mine = _player(database)
    redeem = Kind.FIXED_INCOME_AUTO_REDEEM

    def add(*args, **kwargs) -> CashflowEventDTO:
        return _entry(simulation_id, mine, *args, **kwargs)

    repository.event.insert_many(
        [
            add(MONDAY, Kind.INITIAL_DEPOSIT, "1000", None),
            add(MONDAY, Kind.MARGIN_INTEREST, "2.00"),
            add(TUESDAY, Kind.MARGIN_INTEREST, "3.00"),
            add(TUESDAY, Kind.SHORT_RENTAL_INCOME, "4.00"),
            add(WEDNESDAY, Kind.SHORT_RENTAL_INCOME, "6.00"),
            add(WEDNESDAY, Kind.SHORT_RENTAL_PAID, "1.00"),
            add(WEDNESDAY, redeem, "7", None, covered_type=Kind.MARGIN_INTEREST),
            add(THURSDAY, redeem, "3", None, covered_type=Kind.MARGIN_INTEREST),
            add(date(2020, 2, 3), Kind.MARGIN_INTEREST, "1.00"),
        ]
    )
    return simulation_id, mine


def _of(match: Match, kind: CashflowEventType):
    return [row for row in _rows(match) if row.event_type is kind]


def test_the_margin_interest_of_the_month_is_one_row_with_the_sum_and_the_sessions(
    charges: Match,
):
    january, february = sorted(_of(charges, Kind.MARGIN_INTEREST), key=lambda r: r.date)

    assert (january.amount, january.delta, january.sessions) == (
        Decimal("5.00"),
        Decimal("-5.00"),
        2,
    )
    assert january.ticker == "ABCD"
    assert january.date == TUESDAY
    assert (february.amount, february.sessions) == (Decimal("1.00"), 1)


def test_the_rental_received_is_one_row_at_the_last_session_apart_from_the_rental_paid(
    charges: Match,
):
    (income,) = _of(charges, Kind.SHORT_RENTAL_INCOME)
    (paid,) = _of(charges, Kind.SHORT_RENTAL_PAID)

    assert (income.amount, income.delta, income.sessions) == (
        Decimal("10.00"),
        Decimal("10.00"),
        2,
    )
    assert income.date == WEDNESDAY
    assert (paid.amount, paid.sessions) == (Decimal("1.00"), 1)


def test_the_redeem_that_covered_the_margin_interest_groups_in_the_month(
    charges: Match,
):
    (redeem,) = _of(charges, Kind.FIXED_INCOME_AUTO_REDEEM)

    assert (redeem.amount, redeem.sessions, redeem.ticker) == (Decimal("10"), 2, None)
    assert redeem.date == THURSDAY


def test_the_balances_follow_the_grouped_rows_and_the_top_is_the_cash(charges: Match):
    simulation_id, mine = charges
    oldest_first = list(reversed(_rows(charges)))

    running = Decimal(0)
    for row in oldest_first:
        running += row.delta
        assert row.balance_after == running
    # Caixa: 1000 - 5 (juro) + 10 (aluguel recebido) - 1 (aluguel pago) + 10 (resgates) - 1 (fevereiro)
    assert oldest_first[-1].balance_after == Decimal("1013.00")
    assert oldest_first[-1].balance_after == repository.user.get_user_balance(
        simulation_id, mine
    )
