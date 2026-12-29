"""As opções e os contratos futuros numa partida: ordens, caixa, garantia, pregão e retomada."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import Any
from uuid import UUID

import pytest

from backend.core import repository
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.dto.derivative import (
    FutureContractOrderDTO,
    OptionOrderDTO,
    OptionSeriesPageDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    CashflowEventType,
    CorporateEventKind,
    DerivativeEventType,
    FundRiskType,
    FutureContract,
    OptionKind,
    OrderAction,
)
from backend.core.exceptions import InsufficentPositionError
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.money import cents
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.derivatives import views
from backend.features.derivatives.desk import (
    LOT_REFUSAL,
    RULE_OFF_REFUSAL,
    SERIES_REFUSAL,
    DerivativesDesk,
)
from backend.features.funds.leverage_limit import FundExposure
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.variable_income.entities.order import MarketOrder
from tests.fakes import move_cash
from tests.test_fund_simulation import TICKER, empty_match
from tests.test_simulation_loader import started  # noqa: F401

BUY = OrderAction.BUY
SELL = OrderAction.SELL
CALL = OptionKind.CALL
PUT = OptionKind.PUT
STOCK = "BANK_A"
EXPIRY = date(2004, 3, 19)
INDEX_EXPIRY = date(2004, 4, 14)
ON = {"derivatives_enabled": True}


@dataclass
class Match:
    """Partida com a regra ligada, o preço da ação e do contrato na mão do teste."""

    sim: Simulation
    ana: PlayerDTO
    prices: dict[str, Decimal]
    moves: list[tuple[UUID, Decimal, CashflowEventType]]

    @property
    def desk(self) -> DerivativesDesk:
        return self.sim._engine.derivatives

    @property
    def client(self) -> UUID:
        return self.ana.client_id

    def cash(self, client_id: UUID | None = None) -> Decimal:
        return self.sim._engine.get_cash(client_id or self.client)

    def networth(self) -> Decimal:
        return self.sim._engine.networth(self.client, Decimal(0))

    def positions(self, client_id: UUID | None = None):
        return list(self.desk.book(client_id or self.client).positions.values())

    def option_order(
        self,
        action: OrderAction,
        quantity: int = 100,
        kind: OptionKind = CALL,
        strike: str = "40",
        expiry: date = EXPIRY,
    ) -> OptionOrderDTO:
        return OptionOrderDTO(
            ticker=STOCK,
            kind=kind,
            expiry=expiry,
            strike=Decimal(strike),
            action=action,
            quantity=Decimal(quantity),
        )

    def option(
        self,
        action: OrderAction,
        quantity: int = 100,
        kind: OptionKind = CALL,
        strike: str = "40",
        client_id: UUID | None = None,
    ) -> None:
        self.sim.trade_option(
            client_id or self.client,
            self.option_order(action, quantity, kind, strike),
        )

    def future_order(
        self, action: OrderAction, quantity: int = 1
    ) -> FutureContractOrderDTO:
        return FutureContractOrderDTO(
            contract=FutureContract.INDEX,
            expiry=INDEX_EXPIRY,
            action=action,
            quantity=Decimal(quantity),
        )

    def future(
        self, action: OrderAction, quantity: int = 1, client_id: UUID | None = None
    ) -> None:
        self.sim.trade_future(
            client_id or self.client, self.future_order(action, quantity)
        )

    def price_of(self, action: OrderAction, **series) -> Decimal:
        return self.desk.plan_option(
            self.client, self.option_order(action, **series)
        ).price

    def shares(self, action: OrderAction, quantity: int = 100) -> None:
        self.sim.create_order(
            MarketOrder(
                client_id=self.client,
                ticker=STOCK,
                size=Decimal(quantity),
                action=action,
                placed_on=self.sim._current_date,
            )
        )

    def moved(self, *kinds: CashflowEventType) -> Decimal:
        """O que os lançamentos de opções e contratos de `kinds` (todos, sem eles) moveram."""
        return sum(
            (delta for _, delta, kind in self.moves if not kinds or kind in kinds),
            Decimal(0),
        )

    def reload(self) -> Simulation:
        EventManager.flush()
        summary = repository.simulation.get_simulation(self.sim.settings.id)
        assert summary is not None
        SimulationManager.clear_simulation()
        SimulationLoader.load(summary)
        return SimulationManager.get_active_simulation()


def _control(sim: Simulation, ana: PlayerDTO, monkeypatch: pytest.MonkeyPatch) -> Match:
    """A ação a R$ 40 com oscilação de 30% e o índice a 20.000 pontos."""
    prices = {STOCK: Decimal(40), "index": Decimal(20000)}
    market = sim._engine.derivatives.market
    monkeypatch.setattr(market, "spot", lambda ticker, opening=False: prices[STOCK])
    monkeypatch.setattr(
        market, "_volatility_until", lambda ticker, until: Decimal("0.30")
    )
    monkeypatch.setattr(market, "future_spot", lambda contract: prices["index"])
    monkeypatch.setattr(
        market, "future_price", lambda contract, expiry: prices["index"]
    )
    moves: list[tuple[UUID, Decimal, CashflowEventType]] = []
    original = sim._engine.move_derivative_cash

    def record(client_id, delta, kind, code, ticker):
        moves.append((client_id, delta, kind))
        original(client_id, delta, kind, code, ticker)

    monkeypatch.setattr(sim._engine, "move_derivative_cash", record)
    return Match(sim, ana, prices, moves)


@pytest.fixture
def match(started, monkeypatch: pytest.MonkeyPatch) -> Match:  # noqa: F811
    sim, ana = empty_match(rules=ON)
    return _control(sim, ana, monkeypatch)


def test_with_the_rule_off_every_order_is_refused(started):  # noqa: F811
    sim, ana = empty_match()
    order = OptionOrderDTO(
        ticker=STOCK,
        kind=CALL,
        expiry=EXPIRY,
        strike=Decimal(40),
        action=BUY,
        quantity=Decimal(100),
    )
    future = FutureContractOrderDTO(
        contract=FutureContract.INDEX,
        expiry=INDEX_EXPIRY,
        action=BUY,
        quantity=Decimal(1),
    )

    with pytest.raises(UnprocessableEntityError, match=RULE_OFF_REFUSAL):
        sim.trade_option(ana.client_id, order)
    with pytest.raises(UnprocessableEntityError, match=RULE_OFF_REFUSAL):
        sim.trade_future(ana.client_id, future)
    assert sim.get_derivative_positions(ana.client_id, None).options == []


def test_the_bot_is_refused(started):  # noqa: F811
    sim, _ = empty_match(bots=("Robô",), rules=ON)
    bot = next(iter(repository.player.bot_player_ids(sim.settings.id)))

    refusal = sim._derivatives_refusal(bot, True)

    assert refusal == "Bots não operam opções nem contratos futuros."


def test_the_order_goes_in_lots_of_one_hundred(match: Match):
    with pytest.raises(UnprocessableEntityError, match=LOT_REFUSAL):
        match.option(BUY, 150)


@pytest.mark.parametrize("action", [BUY, SELL])
def test_opening_changes_the_net_worth_only_by_the_market_maker_spread(
    match: Match, action: OrderAction
):
    before = match.networth()
    plan = match.desk.plan_option(match.client, match.option_order(action))

    match.option(action)

    assert match.networth() == before - abs(plan.price - plan.mid) * 100
    assert match.desk.guarantee(match.client) == plan.guarantee_after


def test_the_portfolio_allocation_closes_with_open_positions(match: Match):
    engine = match.sim._engine
    assert engine.get_portfolio(match.client).derivatives is None

    match.shares(BUY)
    match.option(BUY, kind=PUT)
    match.option(SELL)

    portfolio = engine.get_portfolio(match.client)
    held = portfolio.derivatives
    assert held is not None
    # A put comprada e a garantia entram; a call vendida é dívida e fica de fora
    assert held.value == match.desk.owned_value(match.client) > 0
    assert portfolio.assets_value == (
        portfolio.cash + portfolio.variable_income_value + held.value
    )
    assert float(
        portfolio.cash_pct + portfolio.variable_income_networth_pct + held.networth_pct
    ) == pytest.approx(1)


@pytest.mark.parametrize(
    ("kind", "final", "intrinsic"),
    [
        (CALL, "43", "300"),
        (CALL, "37", "0"),
        (PUT, "37", "300"),
        (PUT, "43", "0"),
    ],
)
@pytest.mark.parametrize("action", [BUY, SELL])
def test_the_option_expires_in_cash_against_the_closing_price(
    match: Match,
    monkeypatch: pytest.MonkeyPatch,
    action: OrderAction,
    kind: OptionKind,
    final: str,
    intrinsic: str,
):
    premium = match.price_of(action, kind=kind) * 100
    match.option(action, kind=kind)
    monkeypatch.setattr(match.desk.market, "delisted", lambda ticker: False)
    while match.sim._current_date < date(2004, 3, 18):
        match.sim.next_tick()
    match.prices[STOCK] = Decimal(final)

    match.sim.next_tick()

    sign = 1 if action is BUY else -1
    [closed] = match.sim.get_derivative_positions(match.client, None).closed
    assert closed.reason == DerivativeEventType.OPTION_EXPIRY
    assert closed.amount == sign * Decimal(intrinsic)
    assert closed.result == sign * (Decimal(intrinsic) - premium)
    assert match.moved(
        CashflowEventType.OPTION_EXPIRY_RECEIVED,
        CashflowEventType.OPTION_EXPIRY_PAID,
    ) == sign * Decimal(intrinsic)
    assert match.positions() == []
    assert match.desk.guarantee(match.client) == 0


def test_the_covered_call_holds_the_shares_until_it_is_bought_back(match: Match):
    match.shares(BUY)
    match.option(SELL)

    [state] = match.positions()
    assert state.covered == 100
    assert match.desk.guarantee(match.client) == 0
    with pytest.raises(InsufficentPositionError, match="presas na opção de compra"):
        match.shares(SELL)

    match.option(BUY)
    match.shares(SELL)

    assert match.positions() == []
    assert STOCK not in match.sim._engine.broker.get_positions(match.client) or (
        match.sim._engine.broker.get_positions(match.client)[STOCK].size == 0
    )


def test_the_naked_call_refreshes_the_guarantee_calls_and_is_cut(match: Match):
    match.option(SELL)
    [state] = match.positions()
    opening_guarantee = state.guarantee
    assert state.covered == 0
    # O preço da opção mais 20% da ação, por opção
    assert (
        opening_guarantee
        == (match.desk.plan_option(match.client, match.option_order(SELL)).mid + 8)
        * 100
    )
    move_cash(match.sim._engine, match.client, Decimal(100) - match.cash())

    match.prices[STOCK] = Decimal(60)
    match.sim.next_tick()

    [call] = match.sim.get_derivative_positions(match.client, None).calls
    [state] = match.positions()
    assert match.cash() == 0
    assert state.guarantee == opening_guarantee + 100
    assert call.amount == state.shortfall > 0

    match.sim.next_tick()

    assert match.positions() == []
    [closed] = match.sim.get_derivative_positions(match.client, None).closed
    assert closed.reason == DerivativeEventType.OPTION_FORCED_CLOSE
    assert closed.margin_cut
    # A recompra custa mais que a garantia: o que passa sai do caixa
    assert match.cash() == opening_guarantee + 100 - closed.price * 100 < 0


def test_the_money_that_arrives_in_time_answers_the_call(match: Match):
    match.option(SELL)
    move_cash(match.sim._engine, match.client, -match.cash())
    match.prices[STOCK] = Decimal(60)
    match.sim.next_tick()
    assert match.desk.calls(match.client)

    move_cash(match.sim._engine, match.client, Decimal(10000))
    match.sim.next_tick()

    [state] = match.positions()
    assert not match.desk.calls(match.client)
    assert state.shortfall == 0 and state.guarantee > 0


def test_the_future_settles_each_session_and_at_expiry(match: Match):
    before = match.cash()
    match.future(BUY)
    # O formador cobra um passo, e a garantia é 15% de 20.000 pontos a R$ 0,20
    assert match.desk.guarantee(match.client) == 600
    assert match.cash() == before - 600

    for price in ("20100", "19900", "20000"):
        match.prices["index"] = Decimal(price)
        match.sim.next_tick()

    [position] = match.sim.get_derivative_positions(match.client, None).futures
    assert [item.value for item in position.settlements] == [
        Decimal("19.00"),
        Decimal("-40.00"),
        Decimal("20.00"),
    ]
    assert position.settlements_total == position.result == Decimal("-1.00")
    assert position.value == 0

    while match.sim._current_date < date(2004, 4, 13):
        match.sim.next_tick()
    match.prices["index"] = Decimal(20500)
    match.sim.next_tick()

    assert match.positions() == []
    # (20.500 - 20.005) x R$ 0,20
    assert match.moved() == Decimal("99.00")
    assert match.desk.guarantee(match.client) == 0


@pytest.mark.parametrize("thirds", [(100, 100, 100), (200, 100)])
def test_closing_in_parts_leaves_nothing_behind(match: Match, thirds: tuple[int, ...]):
    for _ in range(3):
        match.option(BUY)
        match.prices[STOCK] += Decimal("0.70")

    for quantity in thirds:
        match.option(SELL, quantity)

    assert match.positions() == []
    resumed = match.reload()
    assert not resumed._engine.derivatives.book(match.client).positions


def _event(kind: CorporateEventKind, value: float) -> CorporateEventDTO:
    stock = repository.stock.get_stocks()
    stock_id = next(item.id for item in stock if item.ticker == STOCK)
    return CorporateEventDTO(
        stock_id=stock_id, ex_date=date(2004, 3, 2), kind=kind, value=value
    )


def _apply(match: Match, event: CorporateEventDTO) -> None:
    match.desk.apply_corporate_events([event], {event.stock_id: STOCK}, [match.client])


def test_the_split_divides_the_strike_and_keeps_the_value(match: Match):
    match.option(SELL)
    [before] = match.positions()
    cost, guarantee, cash = before.cost, before.guarantee, match.cash()
    value = match.desk.value(match.client)

    _apply(match, _event(CorporateEventKind.SPLIT, 2))
    match.prices[STOCK] = Decimal(20)

    [after] = match.positions()
    assert after.key.strike == 20
    assert after.quantity == -200
    assert (after.cost, after.guarantee) == (cost, guarantee)
    assert match.cash() == cash
    # O preço de uma opção arredondado ao centavo, vezes a quantidade nova
    assert abs(match.desk.value(match.client) - value) <= 1
    assert not match.desk.closed(match.client)


def test_the_cash_dividend_takes_its_value_from_each_strike(match: Match):
    """Duas séries em que o preço novo de uma é o antigo da outra seguem separadas."""
    match.option(BUY, 100, strike="38")
    match.option(BUY, 200, strike="40")
    cash = match.cash()

    _apply(match, _event(CorporateEventKind.DIVIDEND, 2))

    held = {state.key.strike: state.quantity for state in match.positions()}
    assert held == {Decimal(36): 100, Decimal(38): 200}
    assert match.cash() == cash
    assert not match.desk.closed(match.client)


def test_the_resumed_match_keeps_positions_guarantee_and_call(match: Match):
    match.shares(BUY)
    match.option(SELL)
    match.option(SELL, kind=PUT, strike="38")
    match.future(BUY)
    move_cash(match.sim._engine, match.client, -match.cash())
    match.prices["index"] = Decimal(19000)
    match.sim.next_tick()
    live = match.desk.book(match.client)
    positions, calls = dict(live.positions), match.desk.calls(match.client)
    assert calls

    # O livro relido do banco é o mesmo, com a chamada e o prazo dela
    match.desk.forget(match.client)
    saved = match.desk.book(match.client)
    assert saved is not live
    assert saved.positions == positions
    assert saved.closed == live.closed
    assert match.desk.calls(match.client) == calls

    resumed = match.reload()

    broker = resumed._engine.broker
    assert broker.get_positions(match.client)[STOCK].covering == 100
    assert resumed._engine.derivatives.covering(match.client, STOCK) == 100


def _fund_match(
    monkeypatch: pytest.MonkeyPatch, risk_type: FundRiskType
) -> tuple[Match, UUID]:
    """A gestora de Ana, com R$ 100 mil, do tipo `risk_type`, com ela dona de um décimo."""
    sim, ana = empty_match(rules=ON)
    assert sim._funds is not None
    fund = sim._funds.found(
        ticker=TICKER,
        name="Aura",
        founder_player_id=ana.id,
        manager_player_id=ana.id,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
        risk_type=risk_type,
    )
    fund.account.quotas = Decimal(1000)
    move_cash(sim._engine, fund.account.client_id, Decimal(100000))
    sim._funds.open_offer(TICKER, Decimal(200))
    sim._funds.close_offer(TICKER)
    quotas = (fund.account.quotas / 5).to_integral_value()
    move_cash(sim._engine, ana.client_id, 100 * quotas)
    sim._engine.broker.buy_from_fund(ana.client_id, TICKER, quotas, Decimal(100))
    return _control(sim, ana, monkeypatch), fund.account.client_id


def _exposure(match: Match, account: UUID) -> FundExposure:
    exposure = match.sim._engine.fund_exposure(account)
    assert exposure is not None
    return exposure


def test_only_the_multimarket_fund_opens_positions(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    match, account = _fund_match(monkeypatch, FundRiskType.CONSERVATIVE)

    with pytest.raises(UnprocessableEntityError, match="Multimercado"):
        match.option(BUY, client_id=account)


def test_the_fund_counts_premium_and_guarantee_against_its_limit(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    match, account = _fund_match(monkeypatch, FundRiskType.MULTIMARKET)
    bought = match.price_of(BUY) * 100
    match.option(BUY, client_id=account)
    match.option(SELL, kind=PUT, strike="38", client_id=account)

    used = _exposure(match, account).used
    assert used == bought + match.desk.guarantee(account)

    room = _exposure(match, account)
    too_many = 100 * (int(room.headroom / match.price_of(BUY) / 100) + 1)
    with pytest.raises(UnprocessableEntityError) as refused:
        match.option(BUY, too_many, client_id=account)

    plan = match.desk.plan_option(account, match.option_order(BUY, too_many))
    assert plan.refusal == room.refusal(cents(plan.price * too_many))
    assert plan.refusal == refused.value.detail


def test_the_fund_result_with_options_feeds_its_month(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    match, account = _fund_match(monkeypatch, FundRiskType.MULTIMARKET)
    assert match.sim._funds is not None
    fund = match.sim._funds.get(TICKER)
    paid = match.price_of(BUY) * 100
    match.option(BUY, client_id=account)
    match.prices[STOCK] = Decimal(45)
    sold = match.desk.plan_option(account, match.option_order(SELL)).price * 100

    match.option(SELL, client_id=account)

    assert fund.terms.month_sales_gain == sold - paid > 0


@pytest.mark.parametrize("forced", [False, True])
def test_the_future_counts_each_settlement_once_in_the_fund_month(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
    forced: bool,
):
    match, account = _fund_match(monkeypatch, FundRiskType.MULTIMARKET)
    assert match.sim._funds is not None
    fund = match.sim._funds.get(TICKER)
    match.future(BUY, client_id=account)
    for price in ("20100", "20300"):
        match.prices["index"] = Decimal(price)
        match.desk.close_day([account])
    match.prices["index"] = Decimal(20500)

    if forced:
        match.desk.close_all(account)
    else:
        match.future(SELL, client_id=account)

    # (20.495 - 20.005) x R$ 0,20, com um passo do formador em cada ponta
    [closed] = match.desk.book(account).closed
    assert fund.terms.month_sales_gain == closed.result == Decimal("98.00")


def test_the_broken_fund_closes_the_positions_before_the_cash(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    match, account = _fund_match(monkeypatch, FundRiskType.MULTIMARKET)
    assert match.sim._funds is not None
    match.option(BUY, client_id=account)
    match.option(SELL, kind=PUT, strike="38", client_id=account)
    match.future(BUY)
    fund = match.sim._funds.get(TICKER)

    match.sim._funds.market.bankruptcy.liquidate(fund, match.sim._current_date)

    assert not match.desk.book(account).positions
    assert match.desk.guarantee(account) == 0
    # A carteira pessoal da gestora fica como estava
    assert len(match.positions()) == 1


def test_the_fund_that_stops_being_multimarket_keeps_and_only_closes(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    match, account = _fund_match(monkeypatch, FundRiskType.MULTIMARKET)
    assert match.sim._funds is not None
    match.option(BUY, client_id=account)
    fund = match.sim._funds.get(TICKER)
    fund.terms = fund.terms.model_copy(update={"risk_type": FundRiskType.CONSERVATIVE})

    with pytest.raises(UnprocessableEntityError, match="Multimercado"):
        match.option(BUY, client_id=account)
    match.option(SELL, client_id=account)

    assert not match.desk.book(account).positions


def test_the_dollar_contract_waits_for_the_exchange_rate(match: Match):
    market = match.desk.market
    # Sem o dólar na data, o contrato dele não é oferecido
    assert type(market).future_spot(market, FutureContract.DOLLAR) is None


def _preview(match: Match, action: OrderAction, **series):
    return views.option_preview(
        match.desk, match.client, match.option_order(action, **series)
    )


def test_the_payoff_reads_only_what_the_order_opens(match: Match):
    match.option(BUY, 100)

    preview = _preview(match, BUY, quantity=200)

    assert preview.payoff is not None
    assert preview.payoff.max_loss == preview.price * 200
    held = preview.held_series
    assert held is not None and held.quantity == 100
    assert held.max_loss == -preview.premium + match.positions()[0].cost
    assert held.max_loss_with_shares is None


def test_the_order_that_only_closes_has_no_expiry_to_read(match: Match):
    match.option(BUY, 200)

    preview = _preview(match, SELL, quantity=100)

    assert preview.payoff is None
    assert preview.with_shares is None
    assert preview.held_series is None


def test_the_protection_counts_only_the_shares_without_one(match: Match):
    match.shares(BUY, 300)
    match.option(BUY, 100, kind=PUT, strike="38")

    page = views.series_page(match.desk, match.client, STOCK)
    fits = _preview(match, BUY, kind=PUT, quantity=200)
    over = _preview(match, BUY, kind=PUT, quantity=300)

    assert page.unprotected_shares == 200
    assert fits.with_shares is not None and fits.with_shares.shares == 200
    assert over.with_shares is None


def test_the_protected_shares_leave_nothing_to_protect(match: Match):
    match.shares(BUY, 100)
    match.option(BUY, 200, kind=PUT)

    page = views.series_page(match.desk, match.client, STOCK)
    preview = _preview(match, BUY, kind=PUT)

    assert page.unprotected_shares == 0
    assert preview.with_shares is None
    held = preview.held_series
    assert held is not None and held.max_loss_with_shares is None


def test_the_protection_on_top_of_another_adds_up_with_the_shares(match: Match):
    match.shares(BUY, 300)
    match.option(BUY, 100, kind=PUT)

    preview = _preview(match, BUY, kind=PUT)

    assert preview.with_shares is not None
    held = preview.held_series
    assert held is not None and held.max_loss_with_shares is not None


def test_the_expiry_math_starts_from_todays_price_in_cents(match: Match):
    match.prices[STOCK] = Decimal("40.189998626708984")
    match.shares(BUY, 100)

    preview = _preview(match, BUY, kind=PUT, strike="38")

    assert preview.with_shares is not None
    outcomes = preview.with_shares.with_option.outcomes
    today = next(item for item in outcomes if item.kind == "today")
    assert today.price == Decimal("40.19")
    assert today.shares == 0


@pytest.mark.parametrize(("shares", "covered"), [(100, True), (0, False)])
def test_only_the_covered_sale_reads_with_the_shares(
    match: Match, shares: int, covered: bool
):
    if shares:
        match.shares(BUY, shares)

    preview = _preview(match, SELL)

    assert (preview.with_shares is not None) is covered
    assert preview.payoff is not None
    assert preview.payoff.max_loss is None


@pytest.mark.parametrize(("action", "kind"), [(BUY, CALL), (SELL, PUT)])
def test_the_position_carries_its_break_even(
    match: Match, action: OrderAction, kind: OptionKind
):
    match.option(action, kind=kind)

    [position] = match.sim.get_derivative_positions(match.client, None).options

    sign = 1 if kind is CALL else -1
    assert position.break_even == cents(40 + sign * position.entry_price)


def test_the_shares_are_shared_among_the_bought_puts(match: Match):
    """300 ações e duas vendas protegidas de 200: a de menor preço combinado leva primeiro."""
    match.shares(BUY, 300)
    match.option(BUY, 200, kind=PUT, strike="40")
    match.option(BUY, 200, kind=PUT, strike="38")

    positions = match.sim.get_derivative_positions(match.client, None).options

    assert [(p.strike, p.protected_shares) for p in positions] == [(38, 200), (40, 100)]


@pytest.mark.parametrize(("action", "sign"), [(BUY, -1), (SELL, 1)])
def test_the_future_is_cut_only_past_the_move_the_cash_bears(
    match: Match, action: OrderAction, sign: int
):
    move_cash(match.sim._engine, match.client, Decimal(1000) - match.cash())
    preview = views.future_preview(match.desk, match.client, match.future_order(action))
    bearable = preview.bearable_move
    assert bearable is not None and 0 < bearable < Decimal("0.5")
    match.future(action)

    # Um pouco antes do limite o caixa paga o acerto e a garantia nova
    match.prices["index"] = 20000 * (1 + sign * (bearable - Decimal("0.001")))
    match.sim.next_tick()
    assert not match.desk.calls(match.client)

    match.prices["index"] = 20000 * (1 + sign * (bearable + Decimal("0.001")))
    match.sim.next_tick()
    assert match.desk.calls(match.client)


def test_the_order_that_leaves_no_future_has_no_move_to_bear(match: Match):
    match.future(BUY)

    preview = views.future_preview(match.desk, match.client, match.future_order(SELL))

    assert preview.bearable_move is None


def _history(
    match: Match, monkeypatch: pytest.MonkeyPatch, closes: dict[date, int]
) -> None:
    """A ação fechou a R$ 40 todo dia útil, fora os fechamentos de `closes`; zero é dia sem pregão dela."""
    first = date(2003, 9, 1)
    days = (
        first + timedelta(days=n)
        for n in range((match.sim._current_date - first).days + 1)
    )
    history = [
        (day, Decimal(closes.get(day, 40)))
        for day in days
        if day.weekday() < 5 and closes.get(day) != 0
    ]
    monkeypatch.setattr(
        match.sim._engine.prices,
        "closes",
        lambda ticker, until, count: [c for c in history if c[0] <= until][-count:],
    )


def test_the_strike_listed_in_an_earlier_session_stays_on_sale(
    match: Match, monkeypatch: pytest.MonkeyPatch
):
    # Com a ação a 50 a lista tinha o preço 55, que os R$ 40 de hoje não oferecem
    _history(match, monkeypatch, {date(2004, 2, 10): 50})

    assert _preview(match, BUY, strike="55").refusal is None
    match.option(BUY, strike="55")

    assert match.positions()[0].key.strike == 55


def test_the_strike_that_was_never_listed_is_refused(
    match: Match, monkeypatch: pytest.MonkeyPatch
):
    _history(match, monkeypatch, {date(2004, 2, 10): 50})

    assert _preview(match, BUY, strike="47").refusal == SERIES_REFUSAL
    with pytest.raises(UnprocessableEntityError, match=SERIES_REFUSAL):
        match.option(BUY, strike="47")


def test_the_split_leaves_the_earlier_strikes_behind(
    match: Match, monkeypatch: pytest.MonkeyPatch
):
    _history(match, monkeypatch, {date(2004, 2, 10): 50, date(2004, 2, 24): 60})
    split = _event(CorporateEventKind.SPLIT, 2).model_copy(
        update={"ex_date": date(2004, 2, 17)}
    )
    monkeypatch.setattr(
        match.sim._engine.event_log,
        "between",
        lambda after, until: [split] if after < split.ex_date <= until else [],
    )

    assert _preview(match, BUY, strike="55").refusal == SERIES_REFUSAL
    assert _preview(match, BUY, strike="66").refusal is None


@pytest.mark.parametrize(
    ("closes", "listed"),
    [
        # O vencimento de maio entra na lista no de fevereiro, dia 20
        ({date(2004, 2, 19): 50}, False),
        ({date(2004, 2, 20): 50}, True),
        # Sem pregão da ação no dia 20, o preço em vigor nele é o do dia 19
        ({date(2004, 2, 19): 50, date(2004, 2, 20): 0}, True),
    ],
)
def test_the_strike_from_before_the_expiry_was_listed_is_refused(
    match: Match,
    monkeypatch: pytest.MonkeyPatch,
    closes: dict[date, int],
    listed: bool,
):
    _history(match, monkeypatch, closes)

    preview = _preview(match, BUY, strike="55", expiry=date(2004, 5, 21))

    assert (preview.refusal is None) is listed


def test_the_listed_strikes_read_the_price_the_match_showed(
    match: Match, monkeypatch: pytest.MonkeyPatch
):
    _history(match, monkeypatch, {date(2004, 2, 10): 50})
    # O impacto e o governo somam 10% ao fechamento daquele dia: 55, com 61 na lista
    monkeypatch.setattr(
        match.sim._price_impact,
        "factors_on",
        lambda ticker, days: {
            day: 1.1 if day == date(2004, 2, 10) else 1.0 for day in days
        },
    )

    assert _preview(match, BUY, strike="61").refusal is None


def _strikes_of(page: OptionSeriesPageDTO) -> dict[date, list[Decimal]]:
    return {
        item.expiry: [s.strike for s in item.series if s.kind is CALL]
        for item in page.expiries
    }


def test_the_table_carries_the_asked_strike_where_it_was_listed(
    match: Match, monkeypatch: pytest.MonkeyPatch
):
    # O fechamento de 50 é de antes de o vencimento de maio entrar na lista
    _history(match, monkeypatch, {date(2004, 2, 10): 50})
    today = [Decimal(value) for value in (36, 38, 40, 42, 44)]

    def table(pinned: int) -> OptionSeriesPageDTO:
        return views.series_page(match.desk, match.client, STOCK, Decimal(pinned))

    page = table(55)

    assert _strikes_of(page) == {
        EXPIRY: [*today, Decimal(55)],
        date(2004, 4, 16): [*today, Decimal(55)],
        date(2004, 5, 21): today,
    }
    pinned = next(s for s in page.expiries[0].series if s.strike == 55)
    # 55 sobre os 40 de hoje
    assert pinned.distance == Decimal("0.375")
    assert pinned.distance_label == "+38%"
    # O preço que a tabela do dia já tem, e o que nunca esteve na lista
    for price in (38, 47):
        assert all(strikes == today for strikes in _strikes_of(table(price)).values())


def test_the_notice_of_the_session_keeps_the_asked_strike(
    match: Match, monkeypatch: pytest.MonkeyPatch
):
    _history(match, monkeypatch, {date(2004, 2, 10): 50})
    sent: dict[str, Any] = {}
    requests: dict[str, dict[UUID, object]] = {}

    def remember(event: str, client_id: UUID, request: object) -> None:
        requests.setdefault(event, {})[client_id] = request

    monkeypatch.setattr(
        RealtimeBrokerManager,
        "get_broker",
        lambda: SimpleNamespace(
            subscribed_clients=lambda event: set(requests.get(event, {})),
            remember_request=remember,
            requests=lambda event: requests[event],
            notify=lambda event, payload, to: sent.update({event: payload}),
        ),
    )
    match.sim.watch_option_series(match.client, None, STOCK, Decimal(55))

    match.prices[STOCK] = Decimal(44)
    match.sim._derivative_feed.publish_day()

    notice = sent[f"option_series:{STOCK}"]
    assert Decimal(notice["strike"]) == 55
    # 55 sobre os 44 do pregão novo
    [kept] = [
        s
        for s in notice["page"]["expiries"][0]["series"]
        if Decimal(s["strike"]) == 55 and s["kind"] == CALL.value
    ]
    assert Decimal(kept["distance"]) == Decimal("0.25")
