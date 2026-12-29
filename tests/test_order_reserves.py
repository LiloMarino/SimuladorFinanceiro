"""O caixa reservado em ordem aberta volta ao dono, do jeito que a partida acabar."""

from __future__ import annotations

from collections.abc import Callable
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.player import PlayerDTO
from backend.core.enum import OrderAction
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.utils import required
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.simulation.simulation_loop import SimulationLoopController
from backend.features.variable_income.entities.order import LimitOrder, MarketOrder
from backend.routes.auth import user_delete
from tests.test_derivatives import STOCK
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

SIZE = Decimal(100)

pytestmark = pytest.mark.usefixtures("started")


def place_order(
    sim: Simulation, player: PlayerDTO, *, leveraged: bool = False
) -> Decimal:
    """Uma compra limitada longe do preço, que fica aberta; devolve o caixa que ela reservou."""
    before = sim.get_cash(player.client_id)
    last = {s.ticker: s.close for s in sim.get_stocks()}[STOCK]
    sim.create_order(
        LimitOrder(
            client_id=player.client_id,
            ticker=STOCK,
            size=SIZE,
            action=OrderAction.BUY,
            price=round(float(last) * 0.6, 2),
            placed_on=sim.get_current_date(),
            leveraged=leveraged,
        )
    )
    held = before - sim.get_cash(player.client_id)
    assert held > 0
    return held


def resume(sim: Simulation) -> Simulation:
    """A partida volta do banco, como depois de o processo cair."""
    SimulationManager.clear_simulation()
    SimulationLoader.load(
        required(repository.simulation.get_simulation(sim.settings.id))
    )
    return SimulationManager.get_active_simulation()


def fail_after(
    sim: Simulation, monkeypatch: pytest.MonkeyPatch, step: Callable[[], object]
) -> None:
    """O próximo pregão roda inteiro, faz `step` e quebra."""
    day = sim._simulate_day

    def broken() -> None:
        day()
        step()
        raise RuntimeError("pregão quebrado")

    monkeypatch.setattr(sim, "_simulate_day", broken)
    with pytest.raises(RuntimeError, match="pregão quebrado"):
        sim.next_tick()


@pytest.mark.parametrize("leveraged", [False, True])
def test_a_match_that_was_cut_off_gives_the_reserve_back_once(leveraged: bool):
    sim, ana = empty_match()
    sim.next_tick()
    before = sim.get_cash(ana.client_id)
    place_order(sim, ana, leveraged=leveraged)

    again = resume(sim)
    assert again.get_cash(ana.client_id) == before

    # A segunda queda acha a reserva já devolvida
    assert resume(again).get_cash(ana.client_id) == before


def test_a_match_closed_normally_has_nothing_left_to_give_back():
    sim, ana = empty_match()
    sim.next_tick()
    before = sim.get_cash(ana.client_id)
    place_order(sim, ana)

    SimulationLoopController()._release(sim, None)

    assert repository.event.get_held_reserves(sim.settings.id) == []
    assert resume(sim).get_cash(ana.client_id) == before


@pytest.mark.parametrize("placed", ["before", "during"])
def test_a_broken_day_neither_creates_nor_loses_money(
    monkeypatch: pytest.MonkeyPatch, placed: str
):
    sim, ana = empty_match()
    sim.next_tick()
    before = sim.get_cash(ana.client_id)
    if placed == "before":
        place_order(sim, ana)

    fail_after(
        sim,
        monkeypatch,
        lambda: place_order(sim, ana) if placed == "during" else None,
    )
    SimulationLoopController()._release(sim, "error")

    assert resume(sim).get_cash(ana.client_id) == before


def test_a_close_that_fails_leaves_no_entry_for_the_next_match(
    monkeypatch: pytest.MonkeyPatch,
):
    sim, ana = empty_match()
    sim.next_tick()
    before = sim.get_cash(ana.client_id)
    place_order(sim, ana)
    cancel = sim.cancel_open_orders

    def half_done() -> int:
        cancel()
        raise RuntimeError("fechamento quebrado")

    monkeypatch.setattr(sim, "cancel_open_orders", half_done)
    SimulationLoopController()._release(sim, None)

    again = resume(sim)
    EventManager.flush()
    assert resume(again).get_cash(ana.client_id) == before


def test_deleting_an_account_with_an_open_order_keeps_the_end_of_the_match(
    monkeypatch: pytest.MonkeyPatch,
):
    sim, ana = empty_match("Beto")
    sim.next_tick()
    beto = next(p for p in sim._participants() if p.nickname == "Beto")
    before = sim.get_cash(ana.client_id)
    place_order(sim, ana)
    place_order(sim, beto)
    closed: list[str] = []
    monkeypatch.setattr(sim, "end_match", lambda: closed.append("end_match"))

    user_delete(beto.client_id)
    sim.next_tick()
    controller = SimulationLoopController()
    controller._release(sim, "completed")

    assert closed == ["end_match"]
    assert controller.last_reason == "completed"
    assert resume(sim).get_cash(ana.client_id) == before


def test_a_leveraged_sale_covered_by_own_shares_has_no_loan_to_give_back():
    sim, ana = empty_match()
    sim.next_tick()
    last = {s.ticker: s.close for s in sim.get_stocks()}[STOCK]
    sim.create_order(
        MarketOrder(
            client_id=ana.client_id,
            ticker=STOCK,
            size=SIZE,
            action=OrderAction.BUY,
            placed_on=sim.get_current_date(),
        )
    )
    sim.next_tick()
    assert sim._engine.broker.get_positions(ana.client_id)[STOCK].size == SIZE

    sim.create_order(
        LimitOrder(
            client_id=ana.client_id,
            ticker=STOCK,
            size=SIZE,
            action=OrderAction.SELL,
            price=round(float(last) * 0.9, 2),
            placed_on=sim.get_current_date(),
            leveraged=True,
        )
    )
    sim.next_tick()

    assert STOCK not in sim._engine.broker.get_positions(ana.client_id)
