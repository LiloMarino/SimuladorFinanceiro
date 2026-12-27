"""Os títulos de banco vendidos a jogadores e gestoras, na partida real."""

from __future__ import annotations

import random
import threading
from dataclasses import replace
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    BankProduct,
    StrategyAction,
    StrategyKey,
    StrategyOrderStatus,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.money import CENT
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import required
from backend.features.banks.balance import month_result
from backend.features.banks.book import Bank
from backend.features.banks.rules import BACKING_LINE, PRODUCTS
from backend.features.fixed_income.entities.fixed_income_position import (
    FixedIncomePosition,
)
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.strategy.base_strategy import BaseStrategy
from backend.features.strategy.context import StrategyContext
from backend.features.strategy.registry import STRATEGIES
from tests.fakes import move_cash
from tests.test_bank_book import book, found, open_capture
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

DAILY = BankProduct.DAILY_CDB


@pytest.fixture
def room(started) -> tuple[Simulation, PlayerDTO, PlayerDTO, Bank]:  # noqa: F811
    """O banco de Ana com os quatro títulos à venda, e Beto com caixa para comprar."""
    sim, ana = empty_match("Beto", rules={"bank_enabled": True, "funds_enabled": True})
    beto = next(
        player
        for player in repository.player.participants(sim.settings.id)
        if player.nickname == "Beto"
    )
    move_cash(sim._engine, beto.client_id, Decimal(10**6))
    bank = found(sim, ana, Decimal(10000))
    # O volume passa do que o público leva num pregão
    book(sim).change_capture(bank, open_capture("100000"))
    sim.next_tick()
    return sim, ana, beto, bank


def asset_of(sim: Simulation, bank: Bank, product: BankProduct):
    return required(book(sim).open_issuance(bank, product)).asset


def left_of(sim: Simulation, bank: Bank, product: BankProduct) -> Decimal:
    issuance = required(book(sim).open_issuance(bank, product))
    return issuance.volume - issuance.sold


def position_of(sim: Simulation, player: PlayerDTO, asset) -> FixedIncomePosition:
    return sim.get_fixed_positions(player.client_id)[asset.asset_uuid]


def cash(sim: Simulation, client_id) -> Decimal:
    return sim._engine.get_cash(client_id)


def assert_the_equity_closes(sim: Simulation, bank: Bank, capital: int) -> None:
    months = repository.bank.months(bank.terms.id)
    kept = sum((month.profit - month.payout for month in months), Decimal(0))
    balance = book(sim).balance(bank)
    running = month_result(bank.terms.state.month) - balance.tax
    assert balance.equity == pytest.approx(capital + kept + running, abs=CENT)


def test_the_purchase_pays_the_bank_and_the_redemption_leaves_it(room):
    sim, _, beto, bank = room
    asset = asset_of(sim, bank, DAILY)
    sold = required(book(sim).open_issuance(bank, DAILY)).sold
    bank_cash, beto_cash = cash(sim, bank.account.client_id), cash(sim, beto.client_id)
    owed = bank.terms.state.securities

    sim.buy_fixed_income(beto.client_id, asset, Decimal(5000))

    assert cash(sim, beto.client_id) == beto_cash - 5000
    assert cash(sim, bank.account.client_id) == bank_cash + 5000
    assert bank.terms.state.securities == owed + 5000
    assert required(book(sim).open_issuance(bank, DAILY)).sold == sold + 5000
    offer = next(
        offer
        for offer in sim.get_fixed_offers(beto.client_id)
        if offer.asset_uuid == asset.asset_uuid
    )
    assert offer.bank_id == bank.terms.id
    assert offer.available == left_of(sim, bank, DAILY)

    for _ in range(40):
        sim.next_tick()
    assert_the_equity_closes(sim, bank, 10000)
    bank_cash, beto_cash = cash(sim, bank.account.client_id), cash(sim, beto.client_id)
    quote = sim.quote_fixed_redemption(beto.client_id, asset, Decimal(0))
    full = sim.quote_fixed_redemption(beto.client_id, asset, quote.max_amount)

    sim.redeem_fixed_income(beto.client_id, asset, quote.max_amount)

    paid = bank_cash - cash(sim, bank.account.client_id)
    assert cash(sim, beto.client_id) - beto_cash == pytest.approx(
        quote.max_amount, abs=CENT
    )
    assert paid == pytest.approx(required(full.gross_amount), abs=CENT)
    assert paid > 5000


def test_the_maturity_is_paid_by_the_bank(room, monkeypatch):
    sim, _, beto, bank = room
    product = BankProduct.TERM_CDB
    monkeypatch.setitem(PRODUCTS, product, replace(PRODUCTS[product], term_months=1))
    book(sim).change_capture(bank, open_capture("100000", "1.10"))
    sim.next_tick()
    asset = asset_of(sim, bank, product)
    sim.buy_fixed_income(beto.client_id, asset, Decimal(5000))
    before = cash(sim, beto.client_id)

    for _ in range(30):
        sim.next_tick()

    assert asset.asset_uuid not in sim.get_fixed_positions(beto.client_id)
    assert cash(sim, beto.client_id) > before + 5000
    assert bank.terms.state.securities == 0
    assert_the_equity_closes(sim, bank, 10000)


def test_two_simultaneous_purchases_never_pass_the_volume(room):
    sim, _, beto, bank = room
    asset = asset_of(sim, bank, DAILY)
    left = left_of(sim, bank, DAILY)
    amount = (left * Decimal("0.6")).quantize(CENT)
    move_cash(sim._engine, beto.client_id, left)
    refused: list[Exception] = []

    def buy() -> None:
        try:
            sim.buy_fixed_income(beto.client_id, asset, amount)
        except UnprocessableEntityError as error:
            refused.append(error)

    threads = [threading.Thread(target=buy) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(refused) == 1
    assert "Restam" in str(refused[0])
    assert left_of(sim, bank, DAILY) == left - amount
    assert position_of(sim, beto, asset).total_applied == amount

    sim.buy_fixed_income(beto.client_id, asset, left - amount)

    with pytest.raises(UnprocessableEntityError, match="esgotou"):
        sim.buy_fixed_income(beto.client_id, asset, CENT)


@pytest.mark.parametrize("product", [BankProduct.LCI, BankProduct.LCA])
def test_the_backed_security_stops_at_the_credit_that_backs_it(room, product):
    sim, _, beto, bank = room
    for _ in range(3):
        sim.next_tick()
    asset = asset_of(sim, bank, product)
    backing = sum(
        (
            cell.current + sum(cell.overdue, Decimal(0))
            for cell in bank.terms.state.cells
            if cell.line is BACKING_LINE[product]
        ),
        Decimal(0),
    )
    available = book(sim).available(bank, product)
    assert available == pytest.approx(
        backing - book(sim).outstanding(bank, product), abs=CENT
    )

    with pytest.raises(UnprocessableEntityError, match="lastro"):
        sim.buy_fixed_income(beto.client_id, asset, available + CENT)

    sim.buy_fixed_income(beto.client_id, asset, available)

    assert book(sim).outstanding(bank, product) <= backing


def test_the_fund_does_not_apply_in_the_bank_of_who_manages_it(room):
    sim, ana, _, bank = room
    funds = required(sim._funds)
    move_cash(sim._engine, ana.client_id, Decimal(5000))
    fund = funds.found(
        ticker="BRUM11",
        name="Brum",
        founder_player_id=ana.id,
        manager_player_id=ana.id,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    funds.market.founding.contribute(fund, ana.client_id, Decimal(5000), {})
    asset = asset_of(sim, bank, DAILY)

    with pytest.raises(ConflictError, match="banco de quem a gere"):
        sim.buy_fixed_income(fund.account.client_id, asset, Decimal(100))

    assert cash(sim, fund.account.client_id) == 5000


def test_the_bank_security_stays_out_of_the_loan_floor(room):
    sim, _, _, bank = room
    floor = sim._engine.credit_book.best_fixed_income_rate(sim._current_date)

    book(sim).change_capture(bank, open_capture("100000", "1.10"))
    sim.next_tick()

    offered = {
        asset.asset_uuid
        for asset in sim._engine.fixed_income_market.get_available_assets()
    }
    assert not offered & {asset.asset_uuid for asset in sim.get_bank_assets()}
    assert sim._engine.credit_book.best_fixed_income_rate(
        sim._current_date
    ) == pytest.approx(required(floor), abs=Decimal("0.02"))


def test_the_automatic_strategy_does_not_buy_the_bank_security(room, monkeypatch):
    sim, _, beto, bank = room
    asset = asset_of(sim, bank, DAILY)
    seen: list[object] = []

    class BuyTheBank(BaseStrategy):
        key = StrategyKey.MOMENTUM_12M
        name = "Compra o banco"
        summary = description = "Teste"
        group = STRATEGIES[StrategyKey.MOMENTUM_12M].group

        def next(self, ctx: StrategyContext, params) -> None:
            seen.extend(offer.asset_uuid for offer in ctx.fixed_offers)
            ctx.invest(asset.asset_uuid, Decimal(1000), "Aplicou")

    monkeypatch.setitem(STRATEGIES, BuyTheBank.key, BuyTheBank)
    sim.set_my_strategy(beto, "momentum_12m", {})

    sim.next_tick()

    [order] = [
        row
        for row in sim.get_strategy_log(beto, "all", None, 10).items
        if row.action is StrategyAction.INVEST
    ]
    assert order.status is StrategyOrderStatus.REFUSED
    assert "título de banco" in required(order.detail)
    assert asset.asset_uuid not in seen
    assert asset.asset_uuid not in sim.get_fixed_positions(beto.client_id)


def test_the_seized_security_is_paid_by_the_bank(room):
    sim, _, beto, bank = room
    asset = asset_of(sim, bank, DAILY)
    sim.buy_fixed_income(beto.client_id, asset, Decimal(5000))
    bank_cash, beto_cash = cash(sim, bank.account.client_id), cash(sim, beto.client_id)

    sim._engine.fixed_broker.seize_all(beto.client_id)

    assert cash(sim, bank.account.client_id) == bank_cash - 5000
    assert cash(sim, beto.client_id) == beto_cash
    assert bank.terms.state.securities == 0


def play_on_the_bank(
    host: str, guest: str, *, resume: bool
) -> tuple[tuple[object, ...], Decimal]:
    """Um banco com emissão à venda, título em carteira e crédito atrasado, seguido por mais 30
    pregões, com ou sem a partida ser fechada e reaberta no meio do mês. Devolve o estado
    final e o atrasado do momento do corte."""
    sim, ana = empty_match(
        guest, host=host, rules={"bank_enabled": True, "funds_enabled": False}
    )
    beto = next(
        player
        for player in repository.player.participants(sim.settings.id)
        if player.nickname == guest
    )
    move_cash(sim._engine, beto.client_id, Decimal(10**6))
    bank = found(sim, ana, Decimal(10000))
    book(sim).change_capture(bank, open_capture("100000"))
    for _ in range(30):
        sim.next_tick()
    sim.buy_fixed_income(beto.client_id, asset_of(sim, bank, DAILY), Decimal(5000))
    overdue = sum(
        (sum(cell.overdue, Decimal(0)) for cell in bank.terms.state.cells), Decimal(0)
    )
    assert sim._current_date.day > 3
    sessions = 30
    if resume:
        EventManager.flush()
        summary = required(repository.simulation.get_simulation(sim.settings.id))
        SimulationManager.clear_simulation()
        SimulationLoader.load(summary)
        sim = SimulationManager.get_active_simulation()
        # A retomada já roda o pregão seguinte
        sessions -= 1
    for _ in range(sessions):
        sim.next_tick()

    bank = book(sim).market.get("AURA3")
    months = repository.bank.months(bank.terms.id)
    issuances = [book(sim).open_issuance(bank, product) for product in BankProduct]
    state = (
        sim._current_date,
        bank.terms.state,
        book(sim).public.total,
        cash(sim, bank.account.client_id),
        cash(sim, beto.client_id),
        [(i.rate, i.volume, i.sold) for i in issuances if i is not None],
        [month.model_dump() for month in months],
        [
            (position.current_value, position.total_applied)
            for position in sim.get_fixed_positions(beto.client_id).values()
        ],
    )
    return state, overdue


def test_the_resumed_match_follows_the_same_path(started, monkeypatch):  # noqa: F811
    # A mesma semente nas duas partidas dá a mesma economia
    monkeypatch.setattr(random.SystemRandom, "randrange", lambda self, stop: 7)
    straight, overdue = play_on_the_bank("Ana", "Beto", resume=False)
    finished = SimulationManager.get_active_simulation().settings.id
    SimulationManager.clear_simulation()
    repository.simulation.delete(finished)
    # A sala da segunda partida tem só quem entra nela
    monkeypatch.setattr(UserManager, "_active_players", {})
    monkeypatch.setattr(UserManager, "_colors", {})

    resumed, _ = play_on_the_bank("Caio", "Duda", resume=True)

    assert overdue > 0
    assert resumed == straight


def test_what_the_day_changes_is_stored_at_the_end_of_it(room):
    sim, _, beto, bank = room
    sim.buy_fixed_income(beto.client_id, asset_of(sim, bank, DAILY), Decimal(5000))

    # O corte cai no meio do mês e, depois, passa por uma virada, que encerra emissões
    for sessions in (1, 25):
        for _ in range(sessions):
            sim.next_tick()

        stored = repository.bank.issuances(sim.settings.id)
        assert {i.id: (i.sold, i.closed_on) for i in stored} == {
            i.id: (i.sold, i.closed_on) for i in book(sim)._issuances.values()
        }
        [terms] = repository.bank.of_simulation(sim.settings.id)
        assert (terms.plan, terms.state) == (bank.terms.plan, bank.terms.state)
    assert any(issuance.closed_on for issuance in stored)
    assert sum(issuance.sold for issuance in stored) > 5000
