"""A lista leve dos ativos do jogador: quando o aviso dela sai, quem o recebe e o pregão sem carteira na tela."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.core import repository
from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.enum import AssetClass, CorporateEventKind, OrderAction
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.features.simulation.simulation import Simulation
from backend.features.variable_income.entities.order import LimitOrder, MarketOrder
from backend.routes.dependencies.auth import get_client_id
from backend.routes.dependencies.simulation import get_active_simulation
from backend.routes.portfolio import portfolio_router
from tests.test_fund_simulation import fund_match
from tests.test_simulation_loader import started  # noqa: F401

EVENT = "held_tickers_update"
STOCK = "BANK_A"
OTHER = "BANK_B"


class _Screens:
    """Um cliente com todas as telas abertas menos as que mostram a carteira; guarda os avisos da lista."""

    def __init__(self, client_id: UUID) -> None:
        self.client_id = client_id
        self.sent: list[tuple[Any, list[str]]] = []

    def subscribed_clients(self, event: str) -> set[UUID]:
        return set() if event == "portfolio_update" else {self.client_id}

    def remember_request(self, *_args: object) -> None:
        pass

    def requests(self, _event: str) -> dict[UUID, object]:
        return {}

    def notify(self, event: str, payload: Any, to: Any = None) -> None:
        if event == EVENT:
            self.sent.append((to, sorted(payload["tickers"])))


@pytest.fixture
def match(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[Simulation, UUID, _Screens]:
    sim, ana_id = fund_match()
    ana = next(
        p for p in repository.player.participants(sim.settings.id) if p.id == ana_id
    )
    screens = _Screens(ana.client_id)
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: screens)
    return sim, ana.client_id, screens


def _market(
    sim: Simulation, client_id: UUID, action: OrderAction, size: int, ticker=STOCK
) -> None:
    sim.create_order(
        MarketOrder(
            client_id=client_id,
            ticker=ticker,
            size=Decimal(size),
            action=action,
            placed_on=sim._current_date,
        )
    )


def _held(sim: Simulation, client_id: UUID) -> set[str]:
    return set(sim.get_held_tickers(client_id).tickers)


def test_buying_and_selling_everything_change_the_list_and_notify(match):
    sim, ana, screens = match
    before = _held(sim, ana)

    _market(sim, ana, OrderAction.BUY, 10)

    assert screens.sent == [(ana, sorted(before | {STOCK}))]
    screens.sent.clear()

    _market(sim, ana, OrderAction.SELL, 10)

    assert screens.sent == [(ana, sorted(before))]
    assert _held(sim, ana) == before


def test_buying_more_of_a_held_asset_and_selling_part_of_it_send_nothing(match):
    sim, ana, screens = match
    _market(sim, ana, OrderAction.BUY, 10)
    screens.sent.clear()

    _market(sim, ana, OrderAction.BUY, 5)
    _market(sim, ana, OrderAction.SELL, 5)

    assert screens.sent == []


def test_a_short_position_is_a_held_asset(match):
    sim, ana, screens = match
    before = _held(sim, ana)

    sim._engine.broker._mutate_position(
        client_id=ana,
        ticker=STOCK,
        mutation=lambda p: p.apply_sell(Decimal(10), Decimal(10)),
    )

    assert screens.sent == [(ana, sorted(before | {STOCK}))]


def test_a_limit_order_filled_in_the_tick_notifies_without_building_the_portfolio(
    match, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, screens = match
    before = _held(sim, ana)
    built: list[UUID] = []
    original = sim._engine.get_portfolio
    monkeypatch.setattr(
        sim._engine,
        "get_portfolio",
        lambda client_id: built.append(client_id) or original(client_id),
    )
    candle = sim._engine.matching_engine.market_data.get_last(STOCK)
    assert candle is not None
    sim.create_order(
        LimitOrder(
            client_id=ana,
            ticker=STOCK,
            size=Decimal(10),
            action=OrderAction.BUY,
            placed_on=sim._current_date,
            price=round(float(candle.close) * 0.99, 2),
        )
    )
    assert screens.sent == []

    for _ in range(60):
        sim.next_tick()
        if STOCK in _held(sim, ana):
            break

    assert STOCK in _held(sim, ana)
    assert screens.sent == [(ana, sorted(before | {STOCK}))]
    assert built == []


def test_a_split_keeps_the_list_and_sends_nothing(match):
    sim, ana, screens = match
    _market(sim, ana, OrderAction.BUY, 10)
    screens.sent.clear()
    split = CorporateEventDTO(
        stock_id=1,
        ex_date=sim._current_date + timedelta(days=1),
        kind=CorporateEventKind.SPLIT,
        value=2,
    )

    sim._engine.broker.apply_corporate_events(
        [split], {1: STOCK}, {STOCK: AssetClass.STOCK}, {STOCK: Decimal(10)}, [ana]
    )

    assert sim._engine.broker.get_positions(ana)[STOCK].size == 20
    assert screens.sent == []


def test_a_transfer_notifies_the_person_and_not_the_fund_account(match):
    sim, ana, screens = match
    assert sim._funds is not None
    [fund] = sim._funds.operated_by(
        next(p.id for p in sim._participants() if p.client_id == ana)
    )
    _market(sim, ana, OrderAction.BUY, 10)
    before = _held(sim, ana)
    screens.sent.clear()

    sim._engine.broker.transfer_position(
        ana, fund.account.client_id, STOCK, Decimal(10)
    )

    assert screens.sent == [(ana, sorted(before - {STOCK}))]


def test_several_changes_in_one_tick_become_one_notice(
    match, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, screens = match
    before = _held(sim, ana)

    def day() -> None:
        for ticker in (STOCK, OTHER):
            sim._engine.broker.receive_position(ana, ticker, Decimal(1), Decimal(10))
        assert screens.sent == []

    monkeypatch.setattr(sim, "_simulate_day", day)

    sim.next_tick()

    assert screens.sent == [(ana, sorted(before | {STOCK, OTHER}))]


def test_a_rolled_back_operation_sends_nothing(match):
    sim, ana, screens = match

    with pytest.raises(RuntimeError), unit_of_work():
        _market(sim, ana, OrderAction.BUY, 10)
        raise RuntimeError

    assert screens.sent == []


def test_the_list_route_answers_the_personal_account(match):
    sim, ana, _ = match
    _market(sim, ana, OrderAction.BUY, 10)
    app = FastAPI()
    app.include_router(portfolio_router)
    app.dependency_overrides[get_active_simulation] = lambda: sim
    app.dependency_overrides[get_client_id] = lambda: ana

    response = TestClient(app).get("/api/portfolio/held-tickers")

    assert set(response.json()["tickers"]) == _held(sim, ana)
