"""O Máx da compra de uma conta com teto de fatia: o menor entre o que o caixa paga e o que cabe sob o teto, no envio e na prévia."""

from __future__ import annotations

from decimal import Decimal
from typing import Any, cast

import pytest

from backend.core.enum import OrderAction
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from tests.test_leverage import (
    PLAYER,
    TICKER,
    LeverageEngine,
    _market,
    isolated,  # noqa: F401
)

PRICE = Decimal(10)
# 500 mi de caixa pagam 50 mi de ações a R$ 10
CASH = "500000000"


def engine_with_ceiling(room: int | None) -> LeverageEngine:
    engine = LeverageEngine(CASH)
    engine.prices[TICKER] = PRICE
    # A prévia só precisa do Máx: o patrimônio fica fora do cenário
    cast(Any, engine).assets_value = lambda _client: Decimal(1)
    engine.use_sovereign_room(
        lambda client, _ticker: (
            None if room is None or client != PLAYER else Decimal(room)
        )
    )
    return engine


def test_the_max_is_what_fits_under_the_ceiling_when_it_is_smaller_than_the_cash():
    engine = engine_with_ceiling(200_000)
    order = _market(OrderAction.BUY, 1, False)

    engine.size_max_order(order)

    assert order.size == order.remaining == 200_000


def test_the_max_is_what_the_cash_pays_when_the_ceiling_is_wider():
    engine = engine_with_ceiling(80_000_000)
    order = _market(OrderAction.BUY, 1, False)

    engine.size_max_order(order)

    assert order.size == 50_000_000


def test_an_account_without_ceiling_keeps_the_cash_max():
    engine = engine_with_ceiling(None)
    order = _market(OrderAction.BUY, 1, False)

    engine.size_max_order(order)

    assert order.size == 50_000_000


def test_a_full_ceiling_leaves_no_max():
    engine = engine_with_ceiling(0)

    with pytest.raises(UnprocessableEntityError, match="teto de fatia"):
        engine.size_max_order(_market(OrderAction.BUY, 1, False))


def test_the_preview_max_follows_the_ceiling_and_the_cash():
    narrow = engine_with_ceiling(200_000)
    wide = engine_with_ceiling(80_000_000)

    capped = narrow.preview_order(
        PLAYER, TICKER, OrderAction.BUY, None, None, max_size=True
    )
    paid = wide.preview_order(
        PLAYER, TICKER, OrderAction.BUY, None, None, max_size=True
    )

    assert capped.max_quantity == capped.quantity == 200_000
    assert paid.max_quantity == 50_000_000
