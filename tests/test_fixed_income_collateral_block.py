"""A renda fixa de liquidez diária bloqueada como garantia segue rendendo, e o resgate só alcança o que passa do bloqueio."""

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from tests.test_fixed_broker import (
    INVESTOR,
    _broker,
    _liquid,
    _tick,
    fixed_income_db,  # noqa: F401
)

BLOCKED = Decimal("6000")


def _blocked_broker():
    broker, engine = _broker(cash="10000")
    asset = _liquid()
    broker.buy(INVESTOR, asset, Decimal("10000"))
    broker.blocked_source = lambda _client: BLOCKED
    return broker, engine, asset


@pytest.mark.usefixtures("fixed_income_db")
def test_blocked_fixed_income_keeps_accruing():
    """O bloqueio é só um valor da conta: o título não sai da posição e o tick segue rendendo sobre o total."""
    broker, engine, asset = _blocked_broker()
    position = broker.get_fixed_positions(INVESTOR)[asset.asset_uuid]
    before = position.current_value

    _tick(broker, engine, 20)

    assert position.current_value > before
    assert broker.blocked(INVESTOR) == BLOCKED


@pytest.mark.usefixtures("fixed_income_db")
def test_redemption_reaches_only_what_passes_the_block():
    """Com R$ 6.000 bloqueados, o resgate alcança o total menos o bloqueio; passar disso é recusado com o motivo."""
    broker, engine, asset = _blocked_broker()
    _tick(broker, engine, 20)
    room = broker.unblocked_room(INVESTOR)
    assert room == broker.daily_total(INVESTOR) - BLOCKED

    with pytest.raises(UnprocessableEntityError, match="bloqueado como garantia"):
        broker.redeem(INVESTOR, asset, room + Decimal("1"))

    cash_before = engine.cash[INVESTOR]
    broker.redeem(INVESTOR, asset, room)

    assert engine.cash[INVESTOR] - cash_before == room
    assert broker.unblocked_room(INVESTOR) == 0
    assert broker.blocked(INVESTOR) == BLOCKED
