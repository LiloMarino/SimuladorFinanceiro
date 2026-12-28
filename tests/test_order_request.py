from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.core.dto.order import AttachedExitDTO
from backend.core.enum import OrderAction, OrderType
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.features.variable_income.entities.order import LimitOrder, StopOrder
from backend.routes.operation import (
    OrderPreviewRequest,
    SubmitOrderRequest,
    _build_exit_pair,
    _build_order,
)


def test_submit_accepts_quantity_or_amount_but_not_both_or_none():
    assert SubmitOrderRequest(
        quantity=Decimal(5), type=OrderType.MARKET, action=OrderAction.BUY
    )
    assert SubmitOrderRequest(
        amount=Decimal("100.50"), type=OrderType.MARKET, action=OrderAction.BUY
    )
    with pytest.raises(ValidationError):
        SubmitOrderRequest(type=OrderType.MARKET, action=OrderAction.BUY)
    with pytest.raises(ValidationError):
        SubmitOrderRequest(
            quantity=Decimal(5),
            amount=Decimal(100),
            type=OrderType.MARKET,
            action=OrderAction.BUY,
        )


@pytest.mark.parametrize("field", ["limit_price", "trigger_price", "target_price"])
@pytest.mark.parametrize("price", [-50.0, 0.0, float("nan"), float("inf")])
def test_submit_refuses_a_price_that_is_not_positive(field: str, price: float):
    with pytest.raises(ValidationError, match=field):
        SubmitOrderRequest.model_validate(
            {"quantity": 5, "type": "limit", "action": "buy", field: price}
        )


def test_preview_by_amount_is_only_a_market_buy():
    assert OrderPreviewRequest(action=OrderAction.BUY, amount=Decimal(100))
    with pytest.raises(ValidationError):
        OrderPreviewRequest(action=OrderAction.SELL, amount=Decimal(100))
    with pytest.raises(ValidationError):
        OrderPreviewRequest(action=OrderAction.BUY, amount=Decimal(100), limit_price=9)
    with pytest.raises(ValidationError):
        OrderPreviewRequest(action=OrderAction.BUY)


def test_submit_accepts_the_max_only_as_the_single_size():
    assert SubmitOrderRequest(
        max_size=True, type=OrderType.LIMIT, action=OrderAction.SELL
    )
    with pytest.raises(ValidationError, match="exatamente um tamanho"):
        SubmitOrderRequest(
            max_size=True,
            type=OrderType.MARKET,
            action=OrderAction.BUY,
            quantity=Decimal(5),
        )
    with pytest.raises(ValidationError, match="exatamente um tamanho"):
        SubmitOrderRequest(
            max_size=True,
            type=OrderType.MARKET,
            action=OrderAction.BUY,
            amount=Decimal(100),
        )
    with pytest.raises(ValidationError, match="exatamente um tamanho"):
        SubmitOrderRequest(type=OrderType.MARKET, action=OrderAction.BUY)


def test_preview_accepts_the_max_only_as_the_single_size():
    assert OrderPreviewRequest(action=OrderAction.SELL, max_size=True)
    assert OrderPreviewRequest(action=OrderAction.BUY, max_size=True, limit_price=9)
    with pytest.raises(ValidationError, match="exatamente um tamanho"):
        OrderPreviewRequest(action=OrderAction.BUY, max_size=True, quantity=Decimal(1))
    with pytest.raises(ValidationError):
        OrderPreviewRequest(action=OrderAction.BUY, max_size=True, amount=Decimal(100))


def _build(request: SubmitOrderRequest, order_type: OrderType):
    return _build_order(
        order_type,
        request,
        placed_on=date(2020, 1, 2),
        client_id=uuid.uuid4(),
        ticker="ABCD",
        size=Decimal(10),
        action=OrderAction.BUY,
    )


def test_build_order_stop_needs_the_trigger_and_stop_limit_needs_the_limit_too():
    only_trigger = SubmitOrderRequest(
        quantity=Decimal(10),
        type=OrderType.STOP,
        action=OrderAction.BUY,
        trigger_price=22,
    )
    stop = _build(only_trigger, OrderType.STOP)
    assert isinstance(stop, StopOrder)
    assert (stop.trigger_price, stop.price) == (22, None)

    with pytest.raises(UnprocessableEntityError, match="Informe o preço do gatilho"):
        _build(
            SubmitOrderRequest(
                quantity=Decimal(10), type=OrderType.STOP, action=OrderAction.BUY
            ),
            OrderType.STOP,
        )
    with pytest.raises(UnprocessableEntityError, match="Informe o preço limite"):
        _build(only_trigger, OrderType.STOP_LIMIT)
    limited = _build(
        SubmitOrderRequest(
            quantity=Decimal(10),
            type=OrderType.STOP_LIMIT,
            action=OrderAction.BUY,
            trigger_price=22,
            limit_price=22.5,
        ),
        OrderType.STOP_LIMIT,
    )
    assert isinstance(limited, StopOrder)
    assert limited.price == 22.5


def test_submit_request_has_no_validity_and_every_type_builds_without_it():
    assert "validity" not in SubmitOrderRequest.model_fields
    market = _build(
        SubmitOrderRequest(
            quantity=Decimal(10), type=OrderType.MARKET, action=OrderAction.BUY
        ),
        OrderType.MARKET,
    )
    limit = _build(
        SubmitOrderRequest(
            quantity=Decimal(10),
            type=OrderType.LIMIT,
            action=OrderAction.BUY,
            limit_price=22.5,
        ),
        OrderType.LIMIT,
    )
    assert (market.order_type, limit.order_type) == (
        OrderType.MARKET,
        OrderType.LIMIT,
    )


def _build_pair(request: SubmitOrderRequest, order_type: OrderType):
    return _build_exit_pair(
        order_type,
        request,
        placed_on=date(2020, 1, 2),
        client_id=uuid.uuid4(),
        ticker="ABCD",
        size=Decimal(10),
        action=OrderAction.SELL,
    )


def test_oco_request_builds_the_target_and_the_protection_in_the_same_group():
    request = SubmitOrderRequest(
        quantity=Decimal(10),
        type=OrderType.STOP,
        action=OrderAction.SELL,
        trigger_price=18,
        target_price=25,
    )

    target, protection = _build_pair(request, OrderType.STOP)

    assert isinstance(target, LimitOrder)
    assert isinstance(protection, StopOrder)
    assert (target.price, protection.trigger_price) == (25, 18)
    assert target.group_id is not None
    assert target.group_id == protection.group_id


@pytest.mark.parametrize(
    ("fields", "order_type", "message"),
    [
        ({"quantity": Decimal(10)}, OrderType.STOP, "Informe o alvo"),
        (
            {"quantity": Decimal(10), "target_price": 25},
            OrderType.LIMIT,
            "stop ou stop limitada",
        ),
        ({"max_size": True, "target_price": 25}, OrderType.STOP, "quantidade"),
        (
            {"quantity": Decimal(10), "target_price": 25, "leveraged": True},
            OrderType.STOP,
            "posição que o jogador tem",
        ),
    ],
    ids=["sem alvo", "tipo limitada", "tamanho máximo", "alavancada"],
)
def test_oco_request_refuses_what_is_not_an_exit_of_a_position(
    fields: dict, order_type: OrderType, message: str
):
    request = SubmitOrderRequest(
        type=order_type, action=OrderAction.SELL, trigger_price=18, **fields
    )

    with pytest.raises(UnprocessableEntityError, match=message):
        _build_pair(request, order_type)


def _attached(mode: str, target: float, protection: float) -> AttachedExitDTO:
    return AttachedExitDTO.model_validate(
        {
            "target": {"mode": mode, "value": target},
            "protection": {"mode": mode, "value": protection},
        }
    )


def test_attached_exit_legs_must_sit_on_their_side_of_the_entry():
    ok = SubmitOrderRequest(
        quantity=Decimal(10),
        type=OrderType.MARKET,
        action=OrderAction.BUY,
        attached_exit=_attached("percent", 2, -2),
    )
    assert ok.attached_exit is not None
    for mode, target, protection in (
        ("percent", -2, -2),
        ("percent", 2, 2),
        ("price", 0, 18),
        ("price", 25, -1),
    ):
        with pytest.raises(ValidationError):
            SubmitOrderRequest(
                quantity=Decimal(10),
                type=OrderType.MARKET,
                action=OrderAction.BUY,
                attached_exit=_attached(mode, target, protection),
            )


def test_build_order_carries_the_attached_exit_only_in_market_and_limit():
    request = SubmitOrderRequest(
        quantity=Decimal(10),
        type=OrderType.LIMIT,
        action=OrderAction.BUY,
        limit_price=20,
        trigger_price=22,
        attached_exit=_attached("price", 25, 18),
    )
    assert _build(request, OrderType.LIMIT).attached_exit == request.attached_exit
    assert _build(request, OrderType.MARKET).attached_exit == request.attached_exit
    with pytest.raises(
        UnprocessableEntityError, match="só acompanham ordem a mercado ou limitada"
    ):
        _build(request, OrderType.STOP)
