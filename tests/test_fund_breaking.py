"""A gestora que fica sem patrimônio quebra: o que se encerra, quem paga e o que sobra para consulta."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine, select, update
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.fund import ClosedFundDTO
from backend.core.enum import (
    FundAssemblyAgenda,
    GameType,
    OrderAction,
    PendingType,
)
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.models.models import Stock, StockPriceHistory
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.utils import required
from backend.features.funds.fund_book import FundBook
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.variable_income.entities.order import LimitOrder
from tests import test_fund_simulation
from tests.fakes import move_cash, simulation_settings
from tests.test_fund_flow import found_request
from tests.test_fund_leverage import DAUGHTER, STOCK, Match, _comanage, _match
from tests.test_fund_simulation import TICKER
from tests.test_simulation_loader import started  # noqa: F401

# O pregão em que o preço de `STOCK` é multiplicado por dez
JUMP = date(2004, 3, 10)


@pytest.fixture
def rising(market: Engine) -> None:
    """O histórico com uma alta de dez vezes em `STOCK`, que a venda a descoberto não aguenta."""
    with Session(market) as session, session.begin():
        stock_id = session.scalar(select(Stock.id).where(Stock.ticker == STOCK))
        session.execute(
            update(StockPriceHistory)
            .where(
                StockPriceHistory.stock_id == stock_id,
                StockPriceHistory.price_date >= JUMP,
            )
            .values(
                open=StockPriceHistory.open * 10,
                high=StockPriceHistory.high * 10,
                low=StockPriceHistory.low * 10,
                close=StockPriceHistory.close * 10,
            )
        )


@pytest.fixture
def hostile(monkeypatch: pytest.MonkeyPatch) -> None:
    """As partidas do teste nascem no modo aquisição hostil."""
    monkeypatch.setattr(
        test_fund_simulation,
        "simulation_settings",
        lambda: simulation_settings().model_copy(
            update={"game_type": GameType.FUND_TAKEOVER}
        ),
    )


def _book(sim: Simulation) -> FundBook:
    return required(sim._funds)


def _short_heavily(match: Match) -> None:
    """A gestora vende a descoberto quase todo o limite do tipo dela."""
    account = match.account()
    size = int(match.exposure().headroom / match.price(STOCK) * Decimal("1.8"))
    match.market(account, STOCK, OrderAction.SELL, size)
    assert match.position(account, STOCK) < 0


def _tick_until_broken(sim: Simulation, ticker: str = TICKER) -> date:
    for _ in range(15):
        sim.next_tick()
        if (terms := _book(sim).closed(ticker)) is not None:
            return required(terms.broken_on)
    raise AssertionError("A gestora não quebrou")


def _drain(match: Match, ticker: str) -> None:
    """Zera o patrimônio da gestora: a carteira dela fica sem nada."""
    client_id = match.account(ticker)
    net_worth = _book(match.sim).market.net_worth(client_id)
    move_cash(match.sim._engine, client_id, -net_worth)


def test_the_rise_that_wipes_the_net_worth_closes_the_fund_without_debt_for_anyone(
    rising,
    started,  # noqa: F811
):
    match = _match()
    sim, ana, beto = match.sim, match.ana, match.beto
    engine = sim._engine
    _comanage(match)
    match.give(ana, match.tenth())
    match.give(beto, Decimal(50))
    account = match.account()
    fund_id = match.fund().terms.id
    sim.contract_loan(ana, account, Decimal(5000), 12)
    _short_heavily(match)
    resting = LimitOrder(
        client_id=beto.client_id,
        ticker=TICKER,
        price=1.0,
        size=Decimal(10),
        action=OrderAction.BUY,
        placed_on=sim._current_date,
    )
    move_cash(engine, beto.client_id, Decimal(10))
    sim.create_order(resting)
    reserved = engine.broker.reserved_cash_of(beto.client_id)
    assert reserved > 0
    today = sim._current_date
    holders = (ana.client_id, beto.client_id)
    cash = {c: engine.get_cash(c) + engine.broker.reserved_cash_of(c) for c in holders}
    scores = {c: engine.credit_book.score(c, today) for c in holders}
    cost = {c: engine.broker.get_positions(c)[TICKER].total_cost for c in holders}

    broken_on = _tick_until_broken(sim)

    assert broken_on == sim._current_date
    assert TICKER not in [fund.ticker for fund in _book(sim).funds()]
    balance = engine.balance_sheet(account)
    assert balance.total_cash == balance.total_equity == balance.total_debt == 0
    assert engine.broker.get_positions(account).get(STOCK) is None or (
        match.position(account, STOCK) == 0
    )
    assert engine.credit_book.loans(account) == []
    for client_id in holders:
        assert match.position(client_id, TICKER) == 0
        assert engine.broker.reserved_cash_of(client_id) == 0
        # O caixa de antes, com o reservado de volta: ninguém paga além do que pôs
        assert engine.get_cash(client_id) == cash[client_id]
        assert engine.credit_book.loans(client_id) == []
        assert engine.credit_book.debt(client_id, sim._current_date) == 0
        assert (
            engine.credit_book.score(client_id, sim._current_date) == scores[client_id]
        )
    overdue = {PendingType.OVERDUE_INSTALLMENT, PendingType.MARGIN_CALL}
    assert not [p for p in sim.get_pending(ana) if p.type in overdue]
    # A perda da cota entra na apuração do mês como venda a zero
    month = engine.assess_income_tax(ana.id)[-1]
    assert sum(pool.loss_after for pool in month.pools.values()) >= cost[ana.client_id]

    page = sim.get_fund(beto, fund_id)
    assert isinstance(page, ClosedFundDTO)
    assert (page.status, page.closed_on) == ("broken", broken_on)
    assert page.manager_nickname == ana.nickname
    assert page.lost_quotas == 50
    assert page.lost == cost[beto.client_id]
    assert page.series[-1].close == page.series[-1].nav == 0
    assert [(f.ticker, f.status) for f in sim.get_closed_funds()] == [
        (TICKER, "broken")
    ]
    assert required(sim.get_stock_details(TICKER)).fund_id == fund_id
    with pytest.raises(ConflictError, match="A gestora quebrou"):
        match.market(beto.client_id, TICKER, OrderAction.BUY, 1, leveraged=False)

    until = add_months(broken_on, 6)
    assert _book(sim).founding_blocked_until(ana.id) == until
    with pytest.raises(ConflictError, match="por assembleia ou quebra"):
        sim.found_fund(ana, found_request("NOVA11"))
    assert _book(sim).founding_blocked_until(beto.id) is None


def test_the_fund_that_breaks_takes_down_the_fund_that_only_held_its_quotas(
    started,  # noqa: F811
):
    match = _match()
    sim = match.sim
    match.found(DAUGHTER, "Boreal")
    holder = match.account()
    match.give(match.ana, Decimal(10))
    # Aura fica só com cotas da Boreal
    move_cash(sim._engine, holder, -sim._engine.get_cash(holder))
    move_cash(sim._engine, holder, Decimal(100) * 100)
    sim._engine.broker.buy_from_fund(holder, DAUGHTER, Decimal(100), Decimal(100))
    _drain(match, DAUGHTER)
    cash = sim._engine.get_cash(match.ana.client_id)

    sim.next_tick()

    closed = {terms.ticker: terms.broken_on for terms in _book(sim).closed_funds()}
    assert closed == {TICKER: sim._current_date, DAUGHTER: sim._current_date}
    assert match.position(holder, DAUGHTER) == 0
    assert match.position(match.ana.client_id, TICKER) == 0
    assert sim._engine.get_cash(match.ana.client_id) == cash


def test_the_broker_absorbs_the_fee_the_portfolio_does_not_cover(
    started,  # noqa: F811
):
    match = _match()
    sim = match.sim
    account = match.account()
    match.market(account, STOCK, OrderAction.BUY, 100, leveraged=False)
    held = sim._engine.balance_sheet(account).total_equity
    move_cash(sim._engine, account, -sim._engine.get_cash(account))
    fund = match.fund()
    fund.terms = fund.terms.model_copy(update={"management_fee_payable": held * 2})
    sim._engine.fund_fee_payable[account] = held * 2
    manager_cash = sim._engine.get_cash(match.ana.client_id)

    sim.next_tick()

    terms = required(_book(sim).closed(TICKER))
    assert terms.management_fee_payable == 0
    assert account not in sim._engine.fund_fee_payable
    assert match.position(account, STOCK) == 0
    balance = sim._engine.balance_sheet(account)
    assert balance.total_cash == balance.total_equity == balance.total_debt == 0
    assert sim._engine.get_cash(match.ana.client_id) == manager_cash


@pytest.mark.parametrize("teams", [False, True])
def test_in_the_hostile_mode_the_manager_of_the_broken_fund_only_watches(
    started,  # noqa: F811
    hostile,
    teams: bool,
):
    match = _match()
    sim, ana, beto = match.sim, match.ana, match.beto
    if teams:
        _book(sim)._teams = lambda: {ana.id: 1, beto.id: 1}
    _drain(match, TICKER)

    sim.next_tick()

    expected = {ana.id, beto.id} if teams else {ana.id}
    assert set(_book(sim).eliminated) == expected
    personal = sim.get_fund_accounts(ana)[0]
    assert (personal.eliminated_on, personal.eliminated_by_break) == (
        sim._current_date,
        True,
    )
    with pytest.raises(ConflictError):
        match.market(ana.client_id, STOCK, OrderAction.BUY, 1, leveraged=False)


def test_resuming_the_match_keeps_the_broken_fund_the_ban_and_the_elimination(
    started,  # noqa: F811
    hostile,
):
    # Com um terceiro jogador a partida segue depois da eliminação
    match = _match("Caio")
    sim, ana = match.sim, match.ana
    match.give(match.beto, Decimal(20))
    fund_id = match.fund().terms.id
    _drain(match, TICKER)
    sim.next_tick()
    broken_on = sim._current_date
    sim.next_tick()
    summary = required(repository.simulation.get_simulation(sim.settings.id))

    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)
    resumed = SimulationManager.get_active_simulation()

    assert [fund.ticker for fund in _book(resumed).funds()] == []
    assert _book(resumed).eliminated == {ana.id: broken_on}
    assert _book(resumed).founding_blocked_until(ana.id) == add_months(broken_on, 6)
    assert resumed.get_fund_accounts(ana)[0].eliminated_by_break
    page = resumed.get_fund(match.beto, fund_id)
    assert isinstance(page, ClosedFundDTO)
    assert (page.status, page.lost_quotas, page.lost) == ("broken", 20, 2000)


def test_the_merged_fund_has_a_page_with_the_quotas_received(
    started,  # noqa: F811
):
    match = _match()
    sim, ana, beto = match.sim, match.ana, match.beto
    match.found(DAUGHTER, "Boreal")
    match.give(ana, match.tenth())
    match.give(ana, match.tenth(DAUGHTER), DAUGHTER)
    match.give(beto, Decimal(30), DAUGHTER)
    mother, daughter = match.fund(), match.fund(DAUGHTER)
    mother_id, daughter_id = mother.terms.id, daughter.terms.id
    _book(sim).propose_merge(mother_id, daughter_id, ana)
    for ticker in (TICKER, DAUGHTER):
        _book(sim).cast_assembly_vote(ticker, FundAssemblyAgenda.MERGE, ana, True)
    _book(sim).cast_assembly_vote(DAUGHTER, FundAssemblyAgenda.MERGE, beto, True)

    for _ in range(15):
        if _book(sim).is_merged(DAUGHTER):
            break
        sim.next_tick()

    page = sim.get_fund(beto, daughter_id)
    assert isinstance(page, ClosedFundDTO)
    assert (page.status, page.merged_into_id) == ("merged", mother_id)
    assert page.merged_into_name == mother.terms.name
    assert page.received_quotas == match.position(beto.client_id, TICKER) > 0
    assert page.lost == 0
    with pytest.raises(ConflictError, match="foi incorporada"):
        match.market(beto.client_id, DAUGHTER, OrderAction.BUY, 1, leveraged=False)
