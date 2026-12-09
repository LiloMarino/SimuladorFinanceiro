"""O empréstimo das ações na tabela da carteira: a devolução numa sexta, o rendimento do mês e quem não empresta."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.events.base_event import BaseEventDTO
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.features.variable_income.entities.position import Position
from tests.test_leverage import (
    PLAYER,
    TICKER,
    LeverageEngine,
    _next_session,
    open_short,
)

FRIDAY = date(2024, 3, 8)
MONDAY = date(2024, 3, 11)

# A cobrança do dia lê a Selic: as séries ficam em memória, vazias
pytestmark = pytest.mark.usefixtures("indicators")


@pytest.fixture(autouse=True)
def isolated(
    monkeypatch: pytest.MonkeyPatch, captured_events: list[BaseEventDTO]
) -> list[BaseEventDTO]:
    monkeypatch.setattr(repository.portfolio, "get_equity_events", lambda *_args: [])
    return captured_events


def _holding() -> Position:
    """100 ações a R$ 40 compradas."""
    return Position(TICKER, Decimal(100), Decimal(0), Decimal(4000), Decimal(40))


def test_a_return_asked_on_a_friday_frees_the_shares_on_monday():
    engine = LeverageEngine("0", day=FRIDAY)
    engine.broker.get_positions(PLAYER)[TICKER] = _holding()
    engine.broker.set_lending(PLAYER, TICKER, True)

    asked = engine.broker.set_lending(PLAYER, TICKER, False)

    assert asked.return_on == MONDAY
    dto = engine.position_dto(PLAYER, asked).lending
    assert dto is not None and dto.return_on == MONDAY


def test_the_month_income_is_close_to_what_21_sessions_of_lending_pay():
    """R$ 4.000 emprestados a 1% ao ano: R$ 3,33 no mês da tela, R$ 0,16 por pregão no extrato."""
    engine = LeverageEngine("0")
    engine.broker.get_positions(PLAYER)[TICKER] = _holding()
    engine.broker.set_lending(PLAYER, TICKER, True)
    shown = engine.position_dto(PLAYER, engine.broker.get_positions(PLAYER)[TICKER])

    for _ in range(21):
        engine.leverage.charge_day([PLAYER])
        _next_session(engine)

    assert shown.lending is not None
    assert shown.lending.monthly_income == Decimal("3.33")
    assert abs(engine.cash[PLAYER] - shown.lending.monthly_income) <= Decimal("0.05")


def test_a_short_position_has_no_lending_to_show_and_refuses_the_switch():
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    position = engine.broker.get_positions(PLAYER)[TICKER]

    assert engine.position_dto(PLAYER, position).lending is None
    with pytest.raises(UnprocessableEntityError):
        engine.broker.set_lending(PLAYER, TICKER, True)
