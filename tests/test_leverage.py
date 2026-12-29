"""Venda a descoberto e compra com margem: o livro, os encargos, a chamada e o corte, nos dois lados."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest
from pydantic import ValidationError

from backend.core import repository
from backend.core.dto.events.base_event import BaseEventDTO
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.simulation import SimulationSettingsDTO
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    EquityEventType,
    IndicatorSeries,
    LeveragedSide,
    OrderAction,
    PendingType,
)
from backend.core.exceptions import InsufficentCashError, InsufficentPositionError
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.indicators import annual_index_rate
from backend.core.money import cents
from backend.core.utils import next_business_day
from backend.features.simulation.simulation_engine import SimulationEngine
from backend.features.variable_income.broker import Broker, replay_positions
from backend.features.variable_income.entities.order import (
    MARKET_CLIENT_ID,
    LimitOrder,
    MarketOrder,
    StopOrder,
)
from backend.features.variable_income.entities.position import Position
from backend.features.variable_income.leverage import (
    RESERVED_SHARES_REFUSAL,
    LeverageRates,
    replay_leverage,
)
from tests.conftest import SetIndicator
from tests.fakes import (
    FakeSimulationEngine,
    bare_simulation,
    client,
    daily_series,
    simulation_settings,
)

PLAYER = client("player")
TICKER = "ABCD3"
OPENED = date(2024, 3, 4)
BUY = OrderAction.BUY
SELL = OrderAction.SELL
Kind = CashflowEventType


class LeverageEngine(FakeSimulationEngine):
    """Motor em memória com a corretora de verdade e o preço de fechamento escolhido pelo teste."""

    def __init__(self, cash: str, day: date = OPENED):
        super().__init__(cash={PLAYER: Decimal(cash)}, current_date=day)
        self.prices: dict[str, Decimal] = {}
        # Os débitos que passaram pela cobertura automática, com o motivo
        self.covers: list[tuple[Decimal, CashflowEventType]] = []
        self.stocks = cast(
            Any, {TICKER: SimpleNamespace(id=1, asset_class=AssetClass.STOCK)}
        )
        self.broker = Broker(self, self._lock)

    def get_current_price(self, position: Position) -> Decimal:
        return self.prices.get(position.ticker, position.avg_price)

    def estimated_price(self, ticker, action, limit_price) -> Decimal | None:
        """A cotação que o teste pôs: sem book nem vela, é o preço de referência da ordem a mercado."""
        if limit_price is not None:
            return Decimal(str(limit_price))
        return self.prices.get(ticker)

    def cover_before_debit(self, client_id, needed, kind) -> None:
        """Resgata a renda fixa livre (a que não é garantia) que falta ao caixa; sem ela, o débito segue e o caixa fica negativo."""
        self.covers.append((needed, kind))
        shortfall = needed - self.get_cash(client_id)
        free = self.fixed_broker.daily - self.leverage.fi_blocked(client_id)
        redeemed = max(min(shortfall, free), Decimal(0))
        self.fixed_broker.daily -= redeemed
        self.cash[client_id] += redeemed


@pytest.fixture(autouse=True)
def isolated(
    monkeypatch: pytest.MonkeyPatch,
    captured_events: list[BaseEventDTO],
    indicators: SetIndicator,
) -> list[BaseEventDTO]:
    monkeypatch.setattr(repository.portfolio, "get_equity_events", lambda *_args: [])
    return captured_events


def _limit(action: OrderAction, price: float, size: int, **kwargs) -> LimitOrder:
    return LimitOrder(
        placed_on=OPENED,
        client_id=kwargs.pop("client_id", MARKET_CLIENT_ID),
        ticker=TICKER,
        price=price,
        size=Decimal(size),
        action=action,
        **kwargs,
    )


def _market(action: OrderAction, size: int, leveraged: bool) -> MarketOrder:
    return MarketOrder(
        placed_on=OPENED,
        client_id=PLAYER,
        ticker=TICKER,
        size=Decimal(size),
        action=action,
        leveraged=leveraged,
    )


def _trade(
    engine: LeverageEngine, taker, price: float, size: int | None = None
) -> None:
    """Cruza a ordem do jogador com a liquidez do mercado ao preço dado."""
    quantity = int(taker.size) if size is None else size
    opposite = SELL if taker.action is BUY else BUY
    engine.broker.execute_trade(
        taker_order=taker,
        maker_order=_limit(opposite, price, quantity),
        size=Decimal(quantity),
        price=price,
    )


def open_short(engine: LeverageEngine, size: int, price: float) -> None:
    _trade(engine, _market(SELL, size, True), price)


def open_margin(engine: LeverageEngine, size: int, price: float) -> None:
    _trade(engine, _market(BUY, size, True), price)


def _state(engine: LeverageEngine):
    state = engine.leverage.state(PLAYER, TICKER)
    assert state is not None
    return state


def _position(engine: LeverageEngine) -> Position:
    return engine.broker.get_positions(PLAYER)[TICKER]


def _next_session(engine: LeverageEngine) -> None:
    engine.current_date += timedelta(days=1)
    while engine.current_date.weekday() >= 5:
        engine.current_date += timedelta(days=1)


# =========================
# Abertura da venda a descoberto
# =========================


def test_short_sale_at_market_locks_the_sale_plus_half_as_collateral():
    """100 ações a R$ 40 rendem R$ 4.000 e a garantia é R$ 6.000: 150% da venda."""
    engine = LeverageEngine("10000")

    open_short(engine, 100, 40)

    position = _position(engine)
    assert (position.size, position.avg_price) == (-100, Decimal("40"))
    assert _state(engine).collateral == Decimal("6000")
    # Do caixa sai só o complemento de 50%: a venda entra e vira garantia
    assert engine.cash[PLAYER] == Decimal("8000")


def test_short_sale_without_the_confirmation_is_refused():
    """Vender o que não se tem só passa com a confirmação da operação alavancada."""
    engine = LeverageEngine("10000")

    with pytest.raises(InsufficentPositionError):
        _trade(engine, _market(SELL, 100, False), 40)

    assert engine.cash[PLAYER] == Decimal("10000")
    assert TICKER not in engine.broker.get_positions(PLAYER)


def test_short_sale_needs_cash_or_daily_fixed_income_for_the_complement():
    """Sem caixa nem renda fixa de liquidez diária para os R$ 2.000 de complemento, a venda é recusada."""
    engine = LeverageEngine("1000")

    with pytest.raises(InsufficentCashError):
        open_short(engine, 100, 40)

    assert engine.cash[PLAYER] == Decimal("1000")


def test_a_sale_that_would_lose_the_margin_with_the_loan_is_refused_whole():
    """Vender 200 com 100 compradas com margem: a dívida come o caixa que garantiria as outras 100.

    A R$ 40 a compra tomou R$ 2.000. A R$ 15, a venda das 100 rende R$ 1.500 e quita a dívida
    com R$ 500 do caixa: sobram R$ 300, e o complemento pede R$ 750.
    """
    engine = LeverageEngine("2000")
    open_margin(engine, 100, 40)
    engine.cash[PLAYER] = Decimal(800)
    before = _state(engine)

    with pytest.raises(InsufficentCashError):
        open_short(engine, 200, 15)

    assert engine.cash[PLAYER] == 800
    assert _position(engine).size == 100
    assert _state(engine) == before


def test_the_money_of_the_own_shares_guarantees_the_short_part():
    """Sem dívida, os R$ 4.000 das 100 ações próprias pagam o complemento de R$ 2.000 das outras 100."""
    engine = LeverageEngine("4000")
    _trade(engine, _market(BUY, 100, False), 40)
    assert engine.cash[PLAYER] == 0

    open_short(engine, 200, 40)

    assert engine.cash[PLAYER] == 2000
    assert _position(engine).size == -100
    assert _state(engine).collateral == 6000


def test_the_debt_paid_with_fixed_income_shrinks_what_can_be_blocked():
    """A dívida que passa do caixa sai da renda fixa: o que ela levou não garante a venda a descoberto."""
    engine = LeverageEngine("2000")
    engine.fixed_broker.daily = Decimal(1200)
    open_margin(engine, 100, 40)
    # A R$ 15 faltam R$ 500 para quitar; sobram R$ 700 de renda fixa para um complemento de R$ 750
    assert engine.cash[PLAYER] == 0

    with pytest.raises(InsufficentCashError):
        open_short(engine, 200, 15)

    assert engine.fixed_broker.daily == 1200
    assert _position(engine).size == 100

    engine.fixed_broker.daily = Decimal(1300)
    open_short(engine, 200, 15)

    assert _position(engine).size == -100
    assert _state(engine).fi_block == 750


def test_short_sale_complement_comes_from_blocked_fixed_income_when_cash_falls_short():
    """O que o caixa não cobre do complemento vira bloqueio da renda fixa diária, que continua rendendo."""
    engine = LeverageEngine("500")
    engine.fixed_broker.daily = Decimal("5000")

    open_short(engine, 100, 40)

    state = _state(engine)
    assert state.collateral == Decimal("4500")
    assert state.fi_block == Decimal("1500")
    assert engine.leverage.fi_blocked(PLAYER) == Decimal("1500")
    assert engine.leverage.blockable(PLAYER) == Decimal("3500")


def test_leveraged_sell_of_owned_shares_does_not_open_a_short():
    """A ordem alavancada que vende só o que o jogador tem fecha a posição comum."""
    engine = LeverageEngine("0")
    engine.broker.get_positions(PLAYER)[TICKER] = Position(
        TICKER, Decimal(100), Decimal(0), Decimal(3000), Decimal(30)
    )

    _trade(engine, _market(SELL, 100, True), 40)

    assert TICKER not in engine.broker.get_positions(PLAYER)
    assert engine.cash[PLAYER] == Decimal("4000")
    assert engine.leverage.state(PLAYER, TICKER) is None


def test_resting_leveraged_sale_of_own_shares_reaches_its_own_reservation():
    """A limitada alavancada de 100 ações que o jogador tem reserva as 100 e, ao executar, vende as próprias: não abre venda a descoberto."""
    engine = LeverageEngine("10000")
    engine.broker.get_positions(PLAYER)[TICKER] = Position(
        TICKER, Decimal(100), Decimal(0), Decimal(3000), Decimal(30)
    )
    order = _limit(SELL, 40, 100, client_id=PLAYER, leveraged=True)
    engine.broker.reserve_limit_order(order)
    assert _position(engine).reserved == 100

    engine.broker.execute_trade(
        taker_order=_limit(BUY, 40, 100),
        maker_order=order,
        size=Decimal(100),
        price=40,
    )

    assert TICKER not in engine.broker.get_positions(PLAYER)
    assert engine.cash[PLAYER] == Decimal("14000")
    assert engine.leverage.state(PLAYER, TICKER) is None


def _reserve_all_shares(engine: LeverageEngine) -> None:
    """100 ações do jogador, todas seguradas por uma limitada comum de venda."""
    engine.broker.get_positions(PLAYER)[TICKER] = Position(
        TICKER, Decimal(100), Decimal(0), Decimal(3000), Decimal(30)
    )
    engine.broker.reserve_limit_order(_limit(SELL, 40, 100, client_id=PLAYER))
    assert _position(engine).reserved == 100


def test_short_sale_at_market_is_refused_while_another_order_reserves_the_shares():
    """Com as 100 ações reservadas por outra ordem, a venda alavancada de 50 é recusada e nada muda."""
    engine = LeverageEngine("10000")
    _reserve_all_shares(engine)

    with pytest.raises(UnprocessableEntityError, match="Cancele a ordem"):
        open_short(engine, 50, 40)

    position = _position(engine)
    assert (position.size, position.reserved) == (100, 100)
    assert engine.cash[PLAYER] == Decimal("10000")
    assert engine.leverage.state(PLAYER, TICKER) is None


def test_resting_leveraged_sale_is_refused_while_another_order_reserves_the_shares():
    """A limitada alavancada que passa das ações livres não entra no livro enquanto outra ordem as reserva."""
    engine = LeverageEngine("10000")
    _reserve_all_shares(engine)
    order = _limit(SELL, 40, 50, client_id=PLAYER, leveraged=True)

    with pytest.raises(UnprocessableEntityError, match="Cancele a ordem"):
        engine.broker.reserve_limit_order(order)

    assert _position(engine).reserved == 100
    assert engine.cash[PLAYER] == Decimal("10000")


def test_leveraged_sale_within_the_free_shares_ignores_the_other_reservation():
    """Das 100 ações, 60 reservadas: a venda alavancada de 40 cabe nas livres e segue como venda comum."""
    engine = LeverageEngine("10000")
    engine.broker.get_positions(PLAYER)[TICKER] = Position(
        TICKER, Decimal(100), Decimal(0), Decimal(3000), Decimal(30)
    )
    engine.broker.reserve_limit_order(_limit(SELL, 40, 60, client_id=PLAYER))

    _trade(engine, _market(SELL, 40, True), 40)

    assert _position(engine).size == 60
    assert engine.leverage.state(PLAYER, TICKER) is None


def test_preview_carries_the_reason_for_the_reserved_shares_refusal():
    """A prévia da venda alavancada traz o motivo da recusa para a boleta travar com o texto."""
    engine = LeverageEngine("10000")
    _reserve_all_shares(engine)
    plan = engine.leverage.plan(
        PLAYER, TICKER, True, Decimal(50), Decimal(40), Decimal(0)
    )

    preview = SimulationEngine._leverage_preview(
        cast(Any, engine), PLAYER, TICKER, Decimal(50), plan
    )

    assert preview is not None
    assert preview.refusal == RESERVED_SHARES_REFUSAL


def test_resting_limit_short_reserves_the_complement_and_returns_it_on_cancel():
    """A venda a descoberto em espera segura os 50% de complemento até executar ou cancelar."""
    engine = LeverageEngine("10000")
    order = _limit(SELL, 40, 100, client_id=PLAYER, leveraged=True)

    engine.broker.reserve_limit_order(order)
    assert engine.cash[PLAYER] == Decimal("8000")

    engine.broker.release_limit_order(order)
    assert engine.cash[PLAYER] == Decimal("10000")


def test_resting_limit_short_executes_to_the_same_collateral():
    """Executada, a ordem em espera devolve a reserva e abre a mesma garantia de R$ 6.000."""
    engine = LeverageEngine("10000")
    order = _limit(SELL, 40, 100, client_id=PLAYER, leveraged=True)
    engine.broker.reserve_limit_order(order)

    engine.broker.execute_trade(
        taker_order=_limit(BUY, 40, 100),
        maker_order=order,
        size=Decimal(100),
        price=40,
    )

    assert _state(engine).collateral == Decimal("6000")
    assert engine.cash[PLAYER] == Decimal("8000")


def test_resting_stop_short_reserves_the_complement():
    """A stop alavancada reserva o complemento na entrada, como a limitada."""
    engine = LeverageEngine("10000")
    order = StopOrder(
        placed_on=OPENED,
        client_id=PLAYER,
        ticker=TICKER,
        size=Decimal(100),
        action=SELL,
        trigger_price=38,
        leveraged=True,
    )

    engine.broker.reserve_limit_order(order)

    # 50% de 100 ações ao gatilho de R$ 38
    assert engine.cash[PLAYER] == Decimal("8100")


def test_the_fund_account_opens_leveraged_operations_and_a_policy_never_does():
    """A conta de gestora passa pela boleta; a política de bot é recusada."""
    engine = LeverageEngine("10000")
    simulation = bare_simulation()
    simulation._engine = engine
    order = _market(SELL, 100, True)

    with pytest.raises(ConflictError):
        simulation._ensure_can_leverage(order, by_policy=True)

    engine._account_route = lambda _client: ((PLAYER,), 7)
    simulation._ensure_can_leverage(order, by_policy=False)


def test_orders_from_strategies_and_bots_never_carry_the_leveraged_flag():
    """Toda ordem nasce sem a confirmação: só a boleta do jogador a liga."""
    assert _market(SELL, 1, False).leveraged is False
    assert _limit(BUY, 10, 1).leveraged is False


# =========================
# Aluguel e ganho de quem empresta
# =========================


def test_short_rental_is_about_25_reais_on_10_thousand_for_21_sessions():
    """3% ao ano sobre R$ 10.000 vendidos, em 21 pregões, dá R$ 24,99 (R$ 1,19 por pregão)."""
    engine = LeverageEngine("10000")
    open_short(engine, 250, 40)
    cash_after_open = engine.cash[PLAYER]

    for _ in range(21):
        _next_session(engine)
        engine.leverage.charge_day([PLAYER])

    assert _state(engine).charges_paid == Decimal("24.99")
    assert engine.cash[PLAYER] == cash_after_open - Decimal("24.99")


def test_no_rental_on_the_day_the_short_is_opened():
    engine = LeverageEngine("10000")
    open_short(engine, 250, 40)

    engine.leverage.charge_day([PLAYER])

    assert _state(engine).charges_paid == 0


def test_no_rental_when_the_short_is_covered_the_same_day():
    """Vender e recomprar no mesmo pregão não paga aluguel."""
    engine = LeverageEngine("10000")
    open_short(engine, 250, 40)
    _trade(engine, _market(BUY, 250, False), 40)

    engine.leverage.charge_day([PLAYER])

    assert engine.leverage.state(PLAYER, TICKER) is None
    assert engine.cash[PLAYER] == Decimal("10000")
    assert not [e for e in engine.leverage_events if e[1] == "SHORT_RENTAL_PAID"]


def test_rental_follows_the_lobby_rate():
    engine = LeverageEngine("10000")
    engine.leverage.use_rates(lambda: LeverageRates(short_rental=Decimal("0.06")))
    open_short(engine, 250, 40)

    _next_session(engine)
    engine.leverage.charge_day([PLAYER])

    assert _state(engine).charges_paid == Decimal("2.38")


def _holding(
    size: int,
    *,
    reserved: int = 0,
    lending: bool = False,
    return_on: date | None = None,
) -> Position:
    """`size` ações a R$ 40, com o empréstimo ligado ou não."""
    return Position(
        TICKER,
        Decimal(size),
        Decimal(reserved),
        Decimal(size * 40),
        Decimal(40),
        lending=lending,
        return_on=return_on,
    )


def test_lender_receives_one_percent_a_year_on_the_lent_value():
    """Quem empresta recebe 1% ao ano: R$ 4.000 emprestados rendem R$ 0,16 por pregão; quem não empresta, nada."""
    other = client("other")
    engine = LeverageEngine("0")
    engine.cash[other] = Decimal(0)
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100, lending=True)
    engine.broker.get_positions(other)[TICKER] = _holding(100)

    engine.leverage.charge_day([PLAYER, other])

    assert engine.cash[PLAYER] == Decimal("0.16")
    assert engine.cash[other] == 0


def test_lending_income_pays_only_the_lent_shares():
    """Das 100 ações, 40 seguram uma ordem aberta: só as 60 emprestadas rendem."""
    engine = LeverageEngine("0")
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(
        100, reserved=40, lending=True
    )

    engine.leverage.charge_day([PLAYER])

    assert engine.cash[PLAYER] == Decimal("0.10")


def test_lending_income_follows_the_lobby_rate():
    engine = LeverageEngine("4000")
    engine.leverage.use_rates(lambda: LeverageRates(lending_income=Decimal("0")))
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100, lending=True)

    engine.leverage.charge_day([PLAYER])

    assert engine.cash[PLAYER] == Decimal("4000")


# =========================
# Empréstimo das ações por posição
# =========================


def _lend(engine: LeverageEngine, **kwargs) -> Position:
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100, **kwargs)
    return engine.broker.set_lending(PLAYER, TICKER, True)


def test_lending_turns_on_for_the_whole_position_and_pushes_a_state_event(
    isolated: list[BaseEventDTO],
):
    engine = LeverageEngine("0")
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100)

    position = engine.broker.set_lending(PLAYER, TICKER, True)

    assert (position.lending, position.lent, position.free) == (True, 100, 0)
    [event] = [e for e in isolated if isinstance(e, EquityEventDTO)]
    assert (event.event_type, event.quantity, event.price) == (
        EquityEventType.LENDING_ON,
        Decimal(0),
        0,
    )
    assert event.event_type.quantity_sign == 0
    assert not event.event_type.is_trade


def test_shares_bought_later_enter_the_lending():
    engine = LeverageEngine("10000")
    _lend(engine)

    _trade(engine, _market(BUY, 50, False), 40)

    assert _position(engine).size == 150
    assert _position(engine).lent == 150
    assert engine.broker.get_available_position(PLAYER, TICKER) == 0


def test_selling_lent_shares_is_refused_with_the_lent_quantity():
    engine = LeverageEngine("0")
    _lend(engine)

    with pytest.raises(InsufficentPositionError) as refused:
        _trade(engine, _market(SELL, 10, False), 40)

    assert "100 ações estão emprestadas; peça a devolução" in refused.value.detail
    assert _position(engine).size == 100


def test_limit_and_stop_orders_are_refused_on_lent_shares():
    engine = LeverageEngine("0")
    _lend(engine)
    stop = StopOrder(
        placed_on=OPENED,
        client_id=PLAYER,
        ticker=TICKER,
        size=Decimal(10),
        action=SELL,
        trigger_price=38,
    )

    for order in (_limit(SELL, 45, 10, client_id=PLAYER), stop):
        with pytest.raises(InsufficentPositionError) as refused:
            engine.broker.reserve_limit_order(order)
        assert "emprestadas" in refused.value.detail

    assert _position(engine).reserved == 0


def test_reserved_shares_stay_outside_the_lending():
    """As 40 que seguram uma ordem aberta não são emprestadas: só as 60 restantes."""
    engine = LeverageEngine("0")
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100)
    engine.broker.reserve_limit_order(_limit(SELL, 45, 40, client_id=PLAYER))

    position = engine.broker.set_lending(PLAYER, TICKER, True)

    assert (position.lent, position.reserved, position.free) == (60, 40, 0)


def test_margin_and_short_positions_do_not_lend():
    engine = LeverageEngine("10000")
    open_margin(engine, 100, 40)

    with pytest.raises(UnprocessableEntityError, match="margem"):
        engine.broker.set_lending(PLAYER, TICKER, True)

    other = LeverageEngine("10000")
    open_short(other, 100, 40)
    with pytest.raises(UnprocessableEntityError):
        other.broker.set_lending(PLAYER, TICKER, True)


def test_a_margin_buy_ends_the_lending_in_the_same_session(
    isolated: list[BaseEventDTO],
):
    """Comprar com margem numa posição emprestada devolve as ações na hora e grava o fim do empréstimo."""
    engine = LeverageEngine("10000")
    _lend(engine)
    isolated.clear()

    _trade(engine, _market(BUY, 50, True), 40)

    position = _position(engine)
    assert (position.lending, position.return_on, position.lent) == (False, None, 0)
    assert (position.size, position.free) == (150, 150)
    kinds = [e.event_type for e in isolated if isinstance(e, EquityEventDTO)]
    assert kinds == [EquityEventType.LENDING_RETURNED, EquityEventType.BUY]
    returned = next(
        e
        for e in isolated
        if isinstance(e, EquityEventDTO)
        and e.event_type is EquityEventType.LENDING_RETURNED
    )
    assert (returned.event_date, returned.quantity) == (OPENED, Decimal(0))


def test_a_margin_buy_ends_a_return_that_was_already_asked():
    engine = LeverageEngine("10000")
    _lend(engine)
    engine.broker.set_lending(PLAYER, TICKER, False)

    _trade(engine, _market(BUY, 50, True), 40)

    position = _position(engine)
    assert (position.lending, position.return_on) == (False, None)


def test_a_plain_buy_keeps_the_lending():
    engine = LeverageEngine("10000")
    _lend(engine)

    _trade(engine, _market(BUY, 50, False), 40)

    position = _position(engine)
    assert (position.lending, position.lent) == (True, 150)


def test_replay_of_a_margin_buy_over_a_lent_position_is_not_lending():
    def event(kind: EquityEventType, quantity: int, price: int):
        return EquityEventDTO(
            simulation_id=1,
            player_id=1,
            ticker=TICKER,
            event_type=kind,
            quantity=Decimal(quantity),
            price=Decimal(price),
            event_date=OPENED,
            impact_factor=Decimal(1),
        )

    replayed = replay_positions(
        [
            event(EquityEventType.BUY, 100, 40),
            event(EquityEventType.LENDING_ON, 0, 0),
            event(EquityEventType.LENDING_RETURNED, 0, 0),
            event(EquityEventType.BUY, 50, 40),
        ]
    )[TICKER]

    assert (replayed.lending, replayed.size, replayed.free) == (False, 150, 150)


def test_preview_of_a_margin_buy_over_a_lent_position_warns_about_the_lending():
    engine = LeverageEngine("10000")
    _lend(engine)
    plan = engine.leverage.plan(
        PLAYER, TICKER, False, Decimal(50), Decimal(40), Decimal(0)
    )

    preview = SimulationEngine._leverage_preview(
        cast(Any, engine), PLAYER, TICKER, Decimal(50), plan
    )

    assert preview is not None
    assert preview.note == "A compra com margem encerra o empréstimo das 100 ações."


def test_preview_of_a_margin_buy_without_lending_has_no_warning():
    engine = LeverageEngine("10000")
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100)
    plan = engine.leverage.plan(
        PLAYER, TICKER, False, Decimal(50), Decimal(40), Decimal(0)
    )

    preview = SimulationEngine._leverage_preview(
        cast(Any, engine), PLAYER, TICKER, Decimal(50), plan
    )

    assert preview is not None and preview.note is None


def test_only_a_held_leasable_position_lends():
    engine = LeverageEngine("0")
    with pytest.raises(UnprocessableEntityError):
        engine.broker.set_lending(PLAYER, TICKER, True)

    engine.stocks = cast(Any, {TICKER: SimpleNamespace(asset_class=AssetClass.CRYPTO)})
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100)
    with pytest.raises(UnprocessableEntityError):
        engine.broker.set_lending(PLAYER, TICKER, True)


def test_return_frees_the_shares_at_the_next_session_and_not_before():
    engine = LeverageEngine("10000")
    _lend(engine)

    asked = engine.broker.set_lending(PLAYER, TICKER, False)
    assert asked.return_on == next_business_day(OPENED)

    # No dia do pedido as ações seguem emprestadas, e ligar de novo espera a devolução
    engine.broker.return_due_shares([PLAYER])
    assert _position(engine).lent == 100
    with pytest.raises(UnprocessableEntityError, match="devolução"):
        engine.broker.set_lending(PLAYER, TICKER, True)
    with pytest.raises(InsufficentPositionError):
        _trade(engine, _market(SELL, 10, False), 40)

    _next_session(engine)
    engine.broker.return_due_shares([PLAYER])

    assert (_position(engine).lending, _position(engine).return_on) == (False, None)
    assert engine.broker.get_available_position(PLAYER, TICKER) == 100
    _trade(engine, _market(SELL, 10, False), 40)
    assert _position(engine).size == 90


def test_the_fee_pays_on_the_request_day_and_stops_on_the_return_day():
    engine = LeverageEngine("0")
    _lend(engine)
    engine.broker.set_lending(PLAYER, TICKER, False)

    engine.leverage.charge_day([PLAYER])
    paid_on_the_request_day = engine.cash[PLAYER]

    _next_session(engine)
    engine.broker.return_due_shares([PLAYER])
    engine.leverage.charge_day([PLAYER])

    assert paid_on_the_request_day == Decimal("0.16")
    assert engine.cash[PLAYER] == paid_on_the_request_day


def test_position_dto_carries_the_lending_state_when_the_position_can_lend():
    engine = LeverageEngine("0")
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100)

    off = engine.position_dto(PLAYER, _position(engine)).lending
    engine.broker.set_lending(PLAYER, TICKER, True)
    on = engine.position_dto(PLAYER, _position(engine)).lending
    engine.broker.set_lending(PLAYER, TICKER, False)
    asked = engine.position_dto(PLAYER, _position(engine)).lending

    assert off is not None and (off.enabled, off.lent) == (False, 0)
    assert on is not None and (on.enabled, on.lent) == (True, 100)
    assert asked is not None and asked.return_on == next_business_day(OPENED)


def test_monthly_income_counts_the_free_shares_when_off_and_the_lent_ones_when_on():
    """100 ações a R$ 40 com 1% ao ano rendem R$ 40 por ano: R$ 3,33 por mês, ligado ou desligado."""
    engine = LeverageEngine("0")
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100)

    off = engine.position_dto(PLAYER, _position(engine)).lending
    engine.broker.set_lending(PLAYER, TICKER, True)
    on = engine.position_dto(PLAYER, _position(engine)).lending

    assert off is not None and off.monthly_income == Decimal("3.33")
    assert on is not None and on.monthly_income == Decimal("3.33")


def test_monthly_income_leaves_out_the_reserved_shares():
    """Das 100 ações, 40 seguram uma ordem aberta: só as 60 restantes rendem (R$ 2,00 por mês)."""
    engine = LeverageEngine("0")
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100, reserved=40)
    off = engine.position_dto(PLAYER, _position(engine)).lending
    engine.broker.set_lending(PLAYER, TICKER, True)
    on = engine.position_dto(PLAYER, _position(engine)).lending

    assert off is not None and off.monthly_income == Decimal("2.00")
    assert on is not None and on.monthly_income == Decimal("2.00")


def test_monthly_income_follows_the_lobby_rate():
    engine = LeverageEngine("0")
    engine.leverage.use_rates(lambda: LeverageRates(lending_income=Decimal("0.03")))
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100)

    lending = engine.position_dto(PLAYER, _position(engine)).lending

    assert lending is not None and lending.monthly_income == Decimal("10.00")


def test_lending_with_every_share_reserved_is_refused():
    engine = LeverageEngine("0")
    engine.broker.get_positions(PLAYER)[TICKER] = _holding(100, reserved=100)

    with pytest.raises(UnprocessableEntityError, match="ações livres"):
        engine.broker.set_lending(PLAYER, TICKER, True)

    assert not _position(engine).lending


def test_position_dto_has_no_lending_for_a_margin_position():
    engine = LeverageEngine("10000")
    open_margin(engine, 100, 40)

    assert engine.position_dto(PLAYER, _position(engine)).lending is None


def test_max_of_a_sale_cites_the_lent_shares():
    engine = LeverageEngine("0")
    _lend(engine)
    order = _market(SELL, 1, False)

    with pytest.raises(UnprocessableEntityError, match="100 ações estão emprestadas"):
        engine.size_max_order(order)


def test_a_position_that_goes_to_zero_loses_the_lending():
    engine = LeverageEngine("0")
    _lend(engine)
    position = _position(engine)

    position.apply_sell(Decimal(40), Decimal(100))

    assert (position.lending, position.return_on) == (False, None)


def test_replay_rebuilds_the_lending_and_the_pending_return():
    def event(kind: EquityEventType, day: date, quantity: int, price: int):
        return EquityEventDTO(
            simulation_id=1,
            player_id=1,
            ticker=TICKER,
            event_type=kind,
            quantity=Decimal(quantity),
            price=Decimal(price),
            event_date=day,
            impact_factor=Decimal(1),
        )

    bought = event(EquityEventType.BUY, OPENED, 100, 40)
    lent = replay_positions([bought, event(EquityEventType.LENDING_ON, OPENED, 0, 0)])[
        TICKER
    ]
    pending = replay_positions(
        [
            bought,
            event(EquityEventType.LENDING_ON, OPENED, 0, 0),
            event(EquityEventType.LENDING_RETURN_REQUESTED, OPENED, 0, 0),
        ]
    )[TICKER]
    returned = replay_positions(
        [
            bought,
            event(EquityEventType.LENDING_ON, OPENED, 0, 0),
            event(EquityEventType.LENDING_RETURN_REQUESTED, OPENED, 0, 0),
            event(EquityEventType.LENDING_RETURNED, next_business_day(OPENED), 0, 0),
        ]
    )[TICKER]

    assert (lent.lending, lent.return_on, lent.lent) == (True, None, 100)
    assert (pending.lending, pending.return_on) == (True, next_business_day(OPENED))
    assert (returned.lending, returned.return_on, returned.size) == (
        False,
        None,
        100,
    )


# =========================
# Chamada de margem e fechamento da operação
# =========================


def test_short_call_price_is_46_15_and_the_call_fires_just_above():
    """Com R$ 6.000 de garantia em 100 ações, a parte cai a 30% quando a ação passa de R$ 46,15."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)

    at_opening = engine.leverage.status(PLAYER, TICKER, Decimal(40))
    assert at_opening is not None
    assert at_opening.share == Decimal("0.5")
    assert at_opening.call_price is not None
    assert cents(at_opening.call_price) == Decimal("46.15")
    below = engine.leverage.status(PLAYER, TICKER, Decimal("46.15"))
    above = engine.leverage.status(PLAYER, TICKER, Decimal("46.16"))
    assert below is not None and not below.called
    assert above is not None and above.called


def test_forced_buyback_with_a_price_jump_leaves_the_cash_negative():
    """Se o preço salta e a garantia não paga a recompra, o caixa fica negativo."""
    engine = LeverageEngine("2000")
    open_short(engine, 100, 40)

    engine.broker.force_close(PLAYER, TICKER, Decimal(100), Decimal(100))

    assert TICKER not in engine.broker.get_positions(PLAYER)
    assert engine.leverage.state(PLAYER, TICKER) is None
    assert engine.cash[PLAYER] == Decimal("-4000")


def test_voluntary_buyback_releases_the_collateral_share():
    """Recomprar metade devolve metade da garantia ao caixa antes de pagar a recompra."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)

    _trade(engine, _market(BUY, 50, False), 40)

    assert _position(engine).size == -50
    assert _state(engine).collateral == Decimal("3000")
    assert engine.cash[PLAYER] == Decimal("8000") + Decimal("3000") - Decimal("2000")


def short_with_fixed_income_complement() -> LeverageEngine:
    """Caixa zerado: a venda de 100 a R$ 40 guarda R$ 4.500 em dinheiro e R$ 1.500 de renda fixa bloqueada."""
    engine = LeverageEngine("500")
    engine.fixed_broker.daily = Decimal("1500")
    open_short(engine, 100, 40)
    state = _state(engine)
    assert (state.collateral, state.fi_block) == (Decimal("4500"), Decimal("1500"))
    assert engine.cash[PLAYER] == 0
    return engine


def test_buyback_with_zero_cash_is_paid_by_the_collateral_cash():
    """Recomprar 50 a R$ 40 (R$ 2.000) sem caixa passa: a fatia de R$ 3.000 da garantia sai em dinheiro e paga."""
    engine = short_with_fixed_income_complement()

    _trade(engine, _market(BUY, 50, False), 40)

    state = _state(engine)
    assert _position(engine).size == -50
    assert (state.collateral, state.fi_block) == (Decimal("1500"), Decimal("1500"))
    assert engine.cash[PLAYER] == Decimal("1000")
    assert engine.fixed_broker.daily == Decimal("1500")


def test_full_buyback_above_the_call_redeems_the_fixed_income_that_was_collateral():
    """Recomprar tudo a R$ 46 (R$ 4.600, garantia em 130%): o dinheiro da garantia paga R$ 4.500 e a renda fixa desbloqueada resgata os R$ 100 do resto."""
    engine = short_with_fixed_income_complement()

    _trade(engine, _market(BUY, 100, False), 46)

    assert TICKER not in engine.broker.get_positions(PLAYER)
    assert engine.leverage.state(PLAYER, TICKER) is None
    assert engine.cash[PLAYER] == 0
    assert engine.leverage.fi_blocked(PLAYER) == 0
    assert engine.fixed_broker.daily == Decimal("1400")
    assert engine.covers == [(Decimal("4600"), Kind.STOCK_COVER)]


def test_buyback_that_the_whole_collateral_and_the_free_cash_cannot_pay_is_refused():
    """Com a garantia de R$ 6.000 e R$ 50 de caixa, recomprar tudo a R$ 61 (R$ 6.100) é recusado e nada muda; a R$ 60 passa."""
    engine = short_with_fixed_income_complement()
    engine.cash[PLAYER] += Decimal("50")

    with pytest.raises(InsufficentCashError):
        _trade(engine, _market(BUY, 100, False), 61)

    assert _position(engine).size == -100
    assert _state(engine).guarantee == Decimal("6000")
    assert engine.cash[PLAYER] == Decimal("50")

    _trade(engine, _market(BUY, 100, False), 60)

    assert TICKER not in engine.broker.get_positions(PLAYER)
    assert engine.cash[PLAYER] == 0
    assert engine.fixed_broker.daily == Decimal("50")


def test_buyback_returns_the_part_of_the_slice_that_does_not_pay_to_cash_and_free_fixed_income():
    """Recomprar 80 de 100 a R$ 40 (R$ 3.200) solta R$ 4.800 da garantia, dinheiro primeiro: R$ 800 voltam ao caixa e R$ 800 da renda fixa desbloqueiam."""
    engine = LeverageEngine("0")
    engine.fixed_broker.daily = Decimal("6000")
    open_short(engine, 100, 40)
    state = _state(engine)
    assert (state.collateral, state.fi_block) == (Decimal("4000"), Decimal("2000"))

    _trade(engine, _market(BUY, 80, False), 40)

    state = _state(engine)
    assert _position(engine).size == -20
    assert (state.collateral, state.fi_block) == (Decimal("0"), Decimal("1200"))
    assert engine.cash[PLAYER] == Decimal("800")
    assert engine.leverage.blockable(PLAYER) == Decimal("4800")
    assert engine.fixed_broker.daily == Decimal("6000")


def test_market_buy_limit_reaches_the_whole_buyback_paid_by_the_collateral():
    """Com o caixa zerado, a boleta de compra a mercado deixa recomprar as 100 vendidas: o teto conta o dinheiro e a renda fixa da garantia que a recompra solta."""
    engine = short_with_fixed_income_complement()

    limit = engine.broker.market_buy_limit(_market(BUY, 100, False), 46.0)

    assert limit == 100


def test_buying_the_shorted_asset_covers_first_and_opens_a_long_with_the_excess():
    """Comprar 150 de uma venda de 100 recompra as 100 e deixa 50 compradas."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)

    _trade(engine, _market(BUY, 150, False), 40)

    position = _position(engine)
    assert (position.size, position.avg_price) == (50, Decimal("40"))
    assert engine.leverage.state(PLAYER, TICKER) is None


# =========================
# Compra com margem
# =========================


def test_margin_buy_borrows_half_of_100_shares_at_40():
    """100 ações a R$ 40: o jogador põe R$ 2.000 e toma R$ 2.000 emprestados."""
    engine = LeverageEngine("4000")

    open_margin(engine, 100, 40)

    assert _position(engine).size == 100
    assert _state(engine).loan == Decimal("2000")
    assert engine.cash[PLAYER] == Decimal("2000")
    assert engine.leverage.side(PLAYER, TICKER) is LeveragedSide.MARGIN


def test_margin_buy_needs_half_of_the_value():
    engine = LeverageEngine("1000")

    with pytest.raises(InsufficentCashError):
        open_margin(engine, 100, 40)

    assert engine.cash[PLAYER] == Decimal("1000")


def test_margin_call_price_is_28_57():
    """Com R$ 2.000 emprestados por 100 ações, a parte cai a 30% abaixo de R$ 28,57."""
    engine = LeverageEngine("4000")
    open_margin(engine, 100, 40)

    at_opening = engine.leverage.status(PLAYER, TICKER, Decimal(40))
    assert at_opening is not None
    assert at_opening.share == Decimal("0.5")
    assert at_opening.call_price is not None
    assert cents(at_opening.call_price) == Decimal("28.57")
    assert not engine.leverage.status(PLAYER, TICKER, Decimal("28.58")).called  # type: ignore[union-attr]
    assert engine.leverage.status(PLAYER, TICKER, Decimal("28.57")).called  # type: ignore[union-attr]


def test_margin_interest_is_selic_plus_four_points_on_base_252(
    indicators: SetIndicator,
):
    """O juro de um pregão é o empréstimo vezes (Selic do dia + 4 pontos) dividido por 252."""
    indicators(
        IndicatorSeries.SELIC, daily_series(OPENED, OPENED + timedelta(days=60), "0.05")
    )
    engine = LeverageEngine("4000")
    open_margin(engine, 100, 40)
    cash_after_open = engine.cash[PLAYER]

    _next_session(engine)
    engine.leverage.charge_day([PLAYER])

    rate = annual_index_rate(IndicatorSeries.SELIC, engine.current_date) + Decimal(
        "0.04"
    )
    expected = cents(Decimal(2000) * rate / 252)
    assert expected > 0
    assert _state(engine).charges_paid == expected
    assert engine.cash[PLAYER] == cash_after_open - expected
    assert _state(engine).loan == Decimal("2000")


def test_margin_interest_follows_the_lobby_spread(indicators: SetIndicator):
    indicators(
        IndicatorSeries.SELIC, daily_series(OPENED, OPENED + timedelta(days=60), "0.05")
    )
    engine = LeverageEngine("4000")
    engine.leverage.use_rates(lambda: LeverageRates(margin_spread=Decimal(0)))
    open_margin(engine, 100, 40)

    _next_session(engine)
    engine.leverage.charge_day([PLAYER])

    selic = annual_index_rate(IndicatorSeries.SELIC, engine.current_date)
    assert _state(engine).charges_paid == cents(Decimal(2000) * selic / 252)


def test_no_margin_interest_on_the_day_of_the_purchase(indicators: SetIndicator):
    indicators(IndicatorSeries.SELIC, daily_series(OPENED, OPENED, "0.05"))
    engine = LeverageEngine("4000")
    open_margin(engine, 100, 40)

    engine.leverage.charge_day([PLAYER])

    assert _state(engine).charges_paid == 0


def test_margin_buy_and_sell_the_same_day_pays_nothing(indicators: SetIndicator):
    indicators(IndicatorSeries.SELIC, daily_series(OPENED, OPENED, "0.05"))
    engine = LeverageEngine("4000")
    open_margin(engine, 100, 40)
    _trade(engine, _market(SELL, 100, False), 40)

    engine.leverage.charge_day([PLAYER])

    assert engine.cash[PLAYER] == Decimal("4000")
    assert not [e for e in engine.leverage_events if e[1] == "MARGIN_INTEREST"]


def test_margin_interest_goes_into_the_loan_when_nothing_is_left_to_pay_it(
    indicators: SetIndicator,
):
    """Sem caixa livre nem garantia, o juro do pregão soma-se ao empréstimo."""
    indicators(
        IndicatorSeries.SELIC, daily_series(OPENED, OPENED + timedelta(days=60), "0.05")
    )
    engine = LeverageEngine("2000")
    open_margin(engine, 100, 40)
    assert engine.cash[PLAYER] == 0

    _next_session(engine)
    engine.leverage.charge_day([PLAYER])

    interest = _state(engine).charges_paid
    assert interest > 0
    assert _state(engine).loan == Decimal("2000") + interest
    assert engine.cash[PLAYER] == 0


def test_selling_margin_shares_pays_the_loan_first():
    """Vender as 100 ações a R$ 50 paga os R$ 2.000 do empréstimo e deixa R$ 3.000 de sobra."""
    engine = LeverageEngine("4000")
    open_margin(engine, 100, 40)

    _trade(engine, _market(SELL, 100, False), 50)

    assert TICKER not in engine.broker.get_positions(PLAYER)
    assert engine.leverage.state(PLAYER, TICKER) is None
    assert engine.cash[PLAYER] == Decimal("2000") + Decimal("5000") - Decimal("2000")


def test_partial_sale_of_margin_shares_pays_the_loan_before_anything_else():
    engine = LeverageEngine("4000")
    open_margin(engine, 100, 40)

    _trade(engine, _market(SELL, 25, False), 40)

    assert _state(engine).loan == Decimal("1000")
    assert _position(engine).size == 75


# =========================
# Os dois lados no mesmo caminho
# =========================


@pytest.mark.parametrize(
    ("side", "opener", "cash", "safe_price", "called_price"),
    [
        (LeveragedSide.SHORT, open_short, "10000", Decimal("46.15"), Decimal("46.16")),
        (LeveragedSide.MARGIN, open_margin, "4000", Decimal("28.58"), Decimal("28.57")),
    ],
)
def test_both_sides_open_at_fifty_percent_and_are_called_below_thirty(
    side, opener, cash, safe_price, called_price
):
    """A conferência é a mesma medida, "sua parte na operação": 50% ao abrir, chamada abaixo de 30%."""
    engine = LeverageEngine(cash)
    opener(engine, 100, 40)

    opening = engine.leverage.status(PLAYER, TICKER, Decimal(40))
    safe = engine.leverage.status(PLAYER, TICKER, safe_price)
    called = engine.leverage.status(PLAYER, TICKER, called_price)

    assert opening is not None and opening.side is side
    assert opening.share == Decimal("0.5")
    assert safe is not None and not safe.called
    assert called is not None and called.called


# =========================
# Dividendos e desdobramento
# =========================


def test_short_seller_pays_the_dividend_per_share():
    """Quem vendeu a descoberto paga ao dono o mesmo provento por ação: 100 x R$ 0,50 = R$ 50."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    cash = engine.cash[PLAYER]

    engine.broker._pay_dividend(PLAYER, _position(engine), Decimal("0.5"))

    assert engine.cash[PLAYER] == cash - Decimal("50")
    assert engine.dividends == []
    assert (
        PLAYER,
        "SHORT_DIVIDEND_PAID",
        Decimal("-50.00"),
        TICKER,
    ) in engine.leverage_events


def test_short_dividend_without_free_cash_comes_out_of_the_collateral_cash():
    """Sem caixa livre, o provento da venda a descoberto sai do caixa da garantia e a parte do jogador cai."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    engine.cash[PLAYER] = Decimal(0)
    collateral = _state(engine).collateral
    before = engine.leverage.status_now(PLAYER, TICKER)
    assert before is not None

    engine.broker._pay_dividend(PLAYER, _position(engine), Decimal("0.5"))

    state = _state(engine)
    assert engine.cash[PLAYER] == Decimal(0)
    assert state.collateral == collateral - Decimal("50")
    assert state.charges_paid == Decimal(0)
    after = engine.leverage.status_now(PLAYER, TICKER)
    assert after is not None and after.share < before.share
    assert (
        PLAYER,
        "SHORT_DIVIDEND_PAID",
        Decimal("-50.00"),
        TICKER,
    ) in engine.leverage_events


def test_margin_long_receives_the_dividend_normally():
    engine = LeverageEngine("4000")
    open_margin(engine, 100, 40)
    cash = engine.cash[PLAYER]

    engine.broker._pay_dividend(PLAYER, _position(engine), Decimal("0.5"))

    assert engine.cash[PLAYER] == cash + Decimal("50")
    assert engine.dividends == [(PLAYER, TICKER, Decimal("50.00"))]


def test_split_two_for_one_halves_the_average_sale_price_of_a_short():
    """Desdobramento 100 para 200: a venda de 100 a R$ 40 vira 200 a R$ 20, o mesmo valor."""
    position = Position(TICKER)
    position.apply_sell(Decimal(40), Decimal(100))

    position.update_split(Decimal(-100))

    assert position.size == -200
    assert position.avg_price == Decimal(20)
    assert position.total_cost == Decimal(-4000)


# =========================
# Patrimônio e jogo salvo
# =========================


def test_net_worth_with_a_short_subtracts_the_position_and_adds_the_collateral():
    """Vender a descoberto não muda o patrimônio: o caixa livre cai, a garantia e a dívida em ações se compensam."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    equity = [engine.position_dto(PLAYER, _position(engine))]

    assert equity[0].current_value == Decimal("-4000")
    assert engine._equity_term(PLAYER, equity) == Decimal("2000")
    assert engine.cash[PLAYER] + engine._equity_term(PLAYER, equity) == Decimal("10000")
    assert engine._owned_value(equity) == 0


def test_net_worth_with_margin_is_value_minus_the_loan():
    engine = LeverageEngine("4000")
    open_margin(engine, 100, 40)
    equity = [engine.position_dto(PLAYER, _position(engine))]

    assert engine._equity_term(PLAYER, equity) == Decimal("2000")
    assert engine.cash[PLAYER] + engine._equity_term(PLAYER, equity) == Decimal("4000")
    assert engine._owned_value(equity) == Decimal("4000")


@pytest.mark.parametrize("opener", [open_short, open_margin])
def test_a_saved_game_rebuilds_the_position_and_the_book_equal(
    isolated: list[BaseEventDTO], opener
):
    """Posição e livro refeitos dos lançamentos gravados saem iguais aos de antes de salvar."""
    engine = LeverageEngine("10000")
    opener(engine, 100, 40)
    engine.broker.force_close(PLAYER, TICKER, Decimal(10), Decimal("40"))
    equity_events = [e for e in isolated if isinstance(e, EquityEventDTO)]
    cashflow = [
        CashflowEventDTO(
            simulation_id=1,
            player_id=1,
            event_date=OPENED,
            event_type=CashflowEventType(kind),
            amount=abs(amount),
            ticker=ticker,
        )
        for _client, kind, amount, ticker in engine.leverage_events
    ]

    rebuilt_position = replay_positions(equity_events)[TICKER]
    rebuilt_book = replay_leverage(cashflow)

    live = _position(engine)
    assert (rebuilt_position.size, rebuilt_position.avg_price) == (
        live.size,
        live.avg_price,
    )
    assert rebuilt_book[TICKER] == engine.leverage.book(PLAYER)[TICKER]
    assert EquityEventType.SELL in {e.event_type for e in equity_events} or (
        EquityEventType.BUY in {e.event_type for e in equity_events}
    )


# =========================
# Regras do lobby
# =========================


def _rules(**changes: str):
    body = simulation_settings().model_dump()
    body.update({k: Decimal(v) for k, v in changes.items()})
    return SimulationSettingsDTO(**body)


def test_lobby_rates_default_to_three_one_and_four_points():
    rules = simulation_settings()

    assert (
        rules.short_rental_rate,
        rules.lending_income_rate,
        rules.margin_spread,
    ) == (
        Decimal("0.03"),
        Decimal("0.01"),
        Decimal("0.04"),
    )


def test_lobby_accepts_the_edges_of_each_rate():
    rules = _rules(short_rental_rate="1", lending_income_rate="1", margin_spread="0.20")

    assert rules.short_rental_rate == 1
    assert rules.margin_spread == Decimal("0.20")


@pytest.mark.parametrize(
    "changes",
    [
        {"short_rental_rate": "1.01"},
        {"short_rental_rate": "-0.01"},
        {"margin_spread": "0.21"},
        {"margin_spread": "-0.01"},
        {"lending_income_rate": "0.04"},
    ],
)
def test_lobby_refuses_a_rate_out_of_its_range(changes: dict[str, str]):
    """Aluguel e ganho vão de 0 a 100%, o spread de 0 a 20 pontos, e quem empresta não ganha mais do que o vendido paga."""
    with pytest.raises(ValidationError):
        _rules(**changes)


# =========================
# Corte forçado no extrato de caixa
# =========================


def _record_cash(engine: LeverageEngine, monkeypatch: pytest.MonkeyPatch):
    """Anota cada lançamento de caixa do motor: tipo, valor com sinal, ativo e quantidade."""
    cash_moves: list[tuple[CashflowEventType, Decimal, str | None, Decimal | None]] = []
    original = engine.add_cash

    def record(client_id, cash, event_type, *, ticker=None, quantity=None):
        cash_moves.append((event_type, cash, ticker, quantity))
        original(client_id, cash, event_type, ticker=ticker, quantity=quantity)

    monkeypatch.setattr(engine, "add_cash", record)
    return cash_moves


def test_forced_buyback_writes_its_own_cash_leg_type(monkeypatch: pytest.MonkeyPatch):
    """A recompra do corte grava a perna de caixa já com o tipo de corte forçado, ligada ao ativo."""
    engine = LeverageEngine("2000")
    open_short(engine, 100, 40)
    moves = _record_cash(engine, monkeypatch)

    engine.broker.force_close(PLAYER, TICKER, Decimal(60), Decimal(50))

    assert (Kind.STOCK_BUY_FORCED, Decimal(-3000), TICKER, Decimal(60)) in moves
    assert all(kind is not Kind.STOCK_COVER for kind, *_ in moves)


def test_forced_sale_writes_its_own_cash_leg_type(monkeypatch: pytest.MonkeyPatch):
    """A venda do corte grava a perna de caixa já com o tipo de corte forçado, ligada ao ativo."""
    engine = LeverageEngine("2000")
    open_margin(engine, 100, 40)
    engine.prices[TICKER] = Decimal(25)
    moves = _record_cash(engine, monkeypatch)

    engine.broker.force_close(PLAYER, TICKER, Decimal(60), Decimal(25))

    assert (Kind.STOCK_SELL_FORCED, Decimal(1500), TICKER, Decimal(60)) in moves
    assert all(kind is not Kind.STOCK_SELL for kind, *_ in moves)


# =========================
# Máx da compra com venda a descoberto aberta
# =========================


def _max_buy_order(engine: LeverageEngine) -> MarketOrder:
    order = _market(BUY, 1, False)
    engine.size_max_order(order)
    return order


def test_max_buy_covers_the_whole_buyback_when_the_guarantee_pays_for_it():
    """Caixa zerado, mas a garantia de R$ 6.000 solta na recompra: o Máx passa das 100 vendidas e compra 150 a R$ 40."""
    engine = LeverageEngine("500")
    engine.fixed_broker.daily = Decimal("1500")
    open_short(engine, 100, 40)
    assert engine.cash[PLAYER] == 0
    engine.prices[TICKER] = Decimal(40)

    order = _max_buy_order(engine)

    assert order.size == 150
    assert order.budget == Decimal("6000")
    assert engine.broker.market_buy_limit(order, 40.0) == 150


def test_max_buy_with_a_partial_buyback_counts_the_guarantee_released_by_each_share():
    """Ao preço de R$ 150 a recompra inteira (R$ 15.000) passa do caixa mais a garantia; o Máx acha as 88 ações em que cada recompra solta a sua parte."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    engine.prices[TICKER] = Decimal(150)

    order = _max_buy_order(engine)

    assert order.size == 88
    # A compra de 88 cabe e a de 89 não cabe no caixa mais o que a recompra solta
    guarantee = _state(engine).guarantee
    cash = engine.cash[PLAYER]
    assert cash + guarantee * 88 / 100 >= 150 * 88
    assert cash + guarantee * 89 / 100 < 150 * 89
    assert engine.broker.market_buy_limit(order, 150.0) == order.size


def test_max_buy_without_a_short_is_what_the_cash_pays():
    engine = LeverageEngine("1000")
    engine.prices[TICKER] = Decimal(40)

    assert _max_buy_order(engine).size == 25


# =========================
# Tipos do extrato: abertura e recompra da venda a descoberto
# =========================


def test_short_sale_opening_writes_the_short_sale_type(
    monkeypatch: pytest.MonkeyPatch,
):
    """A venda que abre a descoberto é lançada no caixa com o tipo próprio, ligada ao ativo."""
    engine = LeverageEngine("10000")
    moves = _record_cash(engine, monkeypatch)

    open_short(engine, 100, 40)

    assert (Kind.STOCK_SHORT_SELL, Decimal(4000), TICKER, Decimal(100)) in moves
    assert all(kind is not Kind.STOCK_SELL for kind, *_ in moves)


def test_buyback_writes_the_cover_type(monkeypatch: pytest.MonkeyPatch):
    """A compra que cobre a venda a descoberto entra no caixa como recompra, com a quantidade."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    moves = _record_cash(engine, monkeypatch)

    _trade(engine, _market(BUY, 100, False), 40)

    assert (Kind.STOCK_COVER, Decimal(-4000), TICKER, Decimal(100)) in moves
    assert all(kind is not Kind.STOCK_BUY for kind, *_ in moves)


# =========================
# Resultados separados da operação
# =========================


def test_short_dividend_is_kept_apart_from_the_rental_in_the_book():
    """O provento pago e o aluguel pago somam em campos diferentes do livro."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)

    engine.broker._pay_dividend(PLAYER, _position(engine), Decimal("0.5"))
    _next_session(engine)
    engine.leverage.charge_day([PLAYER])

    state = _state(engine)
    assert state.dividends_paid == Decimal("50")
    assert state.charges_paid > 0
    info = engine.leverage.position_info(PLAYER, TICKER, Decimal(40))
    assert info is not None
    assert info.dividends_paid == Decimal("50")
    assert info.charges_paid == state.charges_paid


def test_a_saved_game_replays_the_short_dividend():
    """O provento da venda a descoberto volta ao livro do jogo salvo, igual ao de antes."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    engine.broker._pay_dividend(PLAYER, _position(engine), Decimal("0.5"))
    cashflow = [
        CashflowEventDTO(
            simulation_id=1,
            player_id=1,
            event_date=OPENED,
            event_type=CashflowEventType(kind),
            amount=abs(amount),
            ticker=ticker,
        )
        for _client, kind, amount, ticker in engine.leverage_events
    ]

    rebuilt = replay_leverage(cashflow)

    assert rebuilt[TICKER].dividends_paid == Decimal("50")
    assert rebuilt[TICKER] == engine.leverage.book(PLAYER)[TICKER]


def test_price_result_is_the_gain_or_loss_of_the_position_at_the_price():
    """Vendido a R$ 40 e a R$ 50 hoje, o preço dá -R$ 1.000; comprado a R$ 40 e a R$ 50, dá +R$ 1.000."""
    short = LeverageEngine("10000")
    open_short(short, 100, 40)
    margin = LeverageEngine("4000")
    open_margin(margin, 100, 40)

    short_info = short.leverage.position_info(PLAYER, TICKER, Decimal(50))
    margin_info = margin.leverage.position_info(PLAYER, TICKER, Decimal(50))

    assert short_info is not None and short_info.price_result == Decimal("-1000")
    assert margin_info is not None and margin_info.price_result == Decimal("1000")


@pytest.mark.parametrize(
    ("side", "cash", "daily", "close_price"),
    [
        (LeveragedSide.SHORT, "500", "5000", 50),
        (LeveragedSide.SHORT, "10000", "0", 30),
        (LeveragedSide.MARGIN, "4000", "0", 50),
        (LeveragedSide.MARGIN, "4000", "1000", 30),
    ],
)
def test_close_now_matches_the_cash_and_the_fixed_income_after_really_closing(
    side: LeveragedSide, cash: str, daily: str, close_price: int
):
    """ "Se encerrar agora" mostra o que o caixa muda e quanto da renda fixa se solta: o mesmo que fechar de verdade entrega."""
    engine = LeverageEngine(cash)
    engine.fixed_broker.daily = Decimal(daily)
    if side is LeveragedSide.SHORT:
        open_short(engine, 100, 40)
    else:
        open_margin(engine, 100, 40)
    engine.prices[TICKER] = Decimal(close_price)
    info = engine.leverage.position_info(PLAYER, TICKER, Decimal(close_price))
    assert info is not None
    cash_before = engine.cash[PLAYER]
    daily_before = engine.fixed_broker.daily
    blocked_before = engine.leverage.fi_blocked(PLAYER)

    closing = _market(BUY if side is LeveragedSide.SHORT else SELL, 100, False)
    _trade(engine, closing, close_price)

    assert TICKER not in engine.broker.get_positions(PLAYER)
    # O resgate da renda fixa livre que cobriu o prejuízo da recompra não é resultado do fechamento
    redeemed = daily_before - engine.fixed_broker.daily
    assert engine.cash[PLAYER] - redeemed - cash_before == info.close_cash
    assert (
        blocked_before - engine.leverage.fi_blocked(PLAYER) == info.close_fixed_income
    )


# =========================
# Prévia com o provento dos últimos 12 meses
# =========================


def _short_preview(engine: LeverageEngine):
    plan = engine.leverage.plan(
        PLAYER, TICKER, True, Decimal(50), Decimal(40), Decimal(0)
    )
    return SimulationEngine._leverage_preview(
        cast(Any, engine), PLAYER, TICKER, Decimal(50), plan
    )


def test_preview_carries_the_dividend_per_share_of_the_last_twelve_months():
    """A prévia da venda a descoberto mostra o provento por ação que o dono receberia em 12 meses."""
    engine = LeverageEngine("10000")
    engine.per_share = {1: Decimal("0.80")}

    preview = _short_preview(engine)

    assert preview is not None
    assert preview.trailing_per_share == Decimal("0.80")


def test_preview_without_dividends_in_the_last_twelve_months_shows_zero():
    engine = LeverageEngine("10000")

    preview = _short_preview(engine)

    assert preview is not None
    assert preview.trailing_per_share == 0


# =========================
# Avisos de chamada e de corte
# =========================


def _call_events(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    """Os avisos "margin_call" que a partida manda, já como dicionário."""
    sent: list[dict] = []

    def notify(name, payload, **_kwargs):
        if name == "margin_call":
            sent.append(payload)

    monkeypatch.setattr("backend.features.simulation.simulation.notify", notify)
    return sent


def _users():
    return cast(Any, [SimpleNamespace(client_id=PLAYER)])


def _simulation_of(engine: LeverageEngine):
    simulation = bare_simulation()
    simulation._engine = engine
    simulation._current_date = engine.current_date
    # Sem gestoras: só a conta pessoal opera
    simulation._funds = None
    return simulation


def test_call_warning_carries_the_price_that_calls_the_operation(
    monkeypatch: pytest.MonkeyPatch,
):
    """Com a venda a descoberto chamada, o aviso traz o preço de chamada da operação: R$ 46,15."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    engine.prices[TICKER] = Decimal("46.16")
    sent = _call_events(monkeypatch)

    _simulation_of(engine)._announce_margin_calls(_users(), {})

    (call,) = sent[0]["calls"]
    assert call["ticker"] == TICKER
    assert Decimal(call["call_price"]).quantize(Decimal("0.01")) == Decimal("46.15")


def _cut_at_open(
    engine: LeverageEngine, open_price: str | None = None, simulation=None
):
    """A abertura do pregão seguinte: o fechamento que o teste pôs chamou a operação e o preço de abertura decide o corte."""
    simulation = simulation or _simulation_of(engine)
    called = simulation._called_operations([PLAYER])
    opens = {} if open_price is None else {TICKER: Decimal(open_price)}
    return simulation._enforce_margin_calls(called, opens)


def _leverage_locks(engine: LeverageEngine) -> list:
    """Os lançamentos que travam caixa ou renda fixa como garantia."""
    return [
        event
        for event in engine.leverage_events
        if event[1] in ("LEVERAGE_COLLATERAL_LOCK", "LEVERAGE_FI_BLOCK")
    ]


def test_short_called_closes_whole_at_the_next_open_without_locking_free_cash():
    """Vendidas 100 ações a R$ 40 e a R$ 50 no fechamento, a parte é 20%: a abertura recompra as 100 e o caixa livre não vira garantia."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    engine.prices[TICKER] = Decimal(50)
    locks_before = _leverage_locks(engine)

    cuts = _cut_at_open(engine, "50")

    (line,) = cuts[PLAYER]
    assert (line.ticker, line.side) == (TICKER, LeveragedSide.SHORT)
    assert (line.quantity, line.price) == (100, Decimal(50))
    assert line.result == Decimal("-1000")
    assert _leverage_locks(engine) == locks_before
    assert TICKER not in engine.broker.get_positions(PLAYER)
    # A garantia de R$ 6.000 devolvida paga a recompra de R$ 5.000; o caixa livre de R$ 8.000 fica intacto
    assert engine.cash[PLAYER] == Decimal("9000")


def test_margin_called_closes_whole_at_the_next_open_without_locking_free_cash():
    """Comprada com margem a R$ 40 e a R$ 25 no fechamento, a parte é 20%: a abertura vende as 100, quita o empréstimo e não trava o caixa."""
    engine = LeverageEngine("4500")
    open_margin(engine, 100, 40)
    engine.prices[TICKER] = Decimal(25)
    locks_before = _leverage_locks(engine)

    cuts = _cut_at_open(engine, "25")

    (line,) = cuts[PLAYER]
    assert (line.ticker, line.side) == (TICKER, LeveragedSide.MARGIN)
    assert (line.quantity, line.price) == (100, Decimal(25))
    assert line.result == Decimal("-1500")
    assert _leverage_locks(engine) == locks_before
    assert TICKER not in engine.broker.get_positions(PLAYER)
    # R$ 2.500 da venda pagam o empréstimo de R$ 2.000; sobram R$ 500 aos R$ 2.500 que o caixa já tinha
    assert engine.cash[PLAYER] == Decimal("3000")


def test_call_closes_whole_even_without_cash_to_cover():
    """Sem caixa nem renda fixa, a chamada fecha as 100 ações, e não só a fatia que devolveria a parte a 50%."""
    engine = LeverageEngine("2000")
    open_short(engine, 100, 40)
    engine.prices[TICKER] = Decimal(50)

    cuts = _cut_at_open(engine, "50")

    (line,) = cuts[PLAYER]
    assert line.quantity == 100
    assert TICKER not in engine.broker.get_positions(PLAYER)
    assert engine.leverage.state(PLAYER, TICKER) is None


@pytest.mark.parametrize(
    ("opener", "cash", "called_price", "back_price"),
    [
        (open_short, "10000", Decimal(50), Decimal(45)),
        (open_margin, "4500", Decimal(25), Decimal(30)),
    ],
)
def test_operation_back_above_thirty_percent_before_the_open_is_not_closed(
    opener, cash, called_price, back_price
):
    """Chamada ao fechamento, ação abre de volta acima do gatilho: a parte passa de 30% e nada fecha."""
    engine = LeverageEngine(cash)
    opener(engine, 100, 40)
    engine.prices[TICKER] = called_price
    assert [call.ticker for call in engine.leverage.calls(PLAYER)] == [TICKER]

    cuts = _cut_at_open(engine, str(back_price))

    assert cuts == {}
    assert abs(_position(engine).size) == 100
    assert engine.leverage.state(PLAYER, TICKER) is not None


def test_operation_closed_by_the_player_before_the_open_has_nothing_left_to_close():
    """O jogador recompra tudo antes da abertura: a chamada não encontra operação e nada é fechado à força."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    engine.prices[TICKER] = Decimal(50)
    _trade(engine, _market(BUY, 100, False), 50)

    cuts = _cut_at_open(engine, "50")

    assert cuts == {}
    assert TICKER not in engine.broker.get_positions(PLAYER)


@pytest.mark.parametrize(
    ("opener", "cash", "price"),
    [(open_short, "10000", Decimal(50)), (open_margin, "4500", Decimal(25))],
)
def test_after_the_forced_close_no_levered_state_or_new_call_remains(
    monkeypatch: pytest.MonkeyPatch, opener, cash, price
):
    """Fechada a operação, o livro alavancado e a lista de chamadas ficam vazios e o pregão seguinte não corta nada."""
    engine = LeverageEngine(cash)
    opener(engine, 100, 40)
    engine.prices[TICKER] = price
    simulation = _simulation_of(engine)

    cuts = _cut_at_open(engine, str(price), simulation)
    sent = _call_events(monkeypatch)
    simulation._announce_margin_calls(_users(), cuts)

    assert engine.leverage.book(PLAYER) == {}
    assert engine.leverage.calls(PLAYER) == []
    assert _cut_at_open(engine, str(price), simulation) == {}
    assert sent[0]["calls"] == []
    (cut,) = sent[0]["cuts"]
    assert cut["ticker"] == TICKER
    assert Decimal(cut["quantity"]) == 100


# =========================
# O corte vende ao preço da abertura
# =========================


def test_margin_cut_sells_at_the_open_below_the_close_and_the_loss_grows():
    """Chamada ao fechamento de R$ 28 e abertura a R$ 27: a venda sai a R$ 27 e dos R$ 2.000 próprios sobram R$ 700."""
    engine = LeverageEngine("4500")
    open_margin(engine, 100, 40)
    engine.prices[TICKER] = Decimal(28)
    assert [call.ticker for call in engine.leverage.calls(PLAYER)] == [TICKER]

    cuts = _cut_at_open(engine, "27")

    (line,) = cuts[PLAYER]
    assert line.price == Decimal(27)
    assert line.result == Decimal("-1300")
    # R$ 2.700 da venda pagam o empréstimo de R$ 2.000; sobram R$ 700 aos R$ 2.500 que o caixa já tinha
    assert engine.cash[PLAYER] == Decimal("3200")


def test_margin_open_above_the_trigger_after_a_call_does_not_sell():
    """A ação abre a R$ 30, acima do gatilho de R$ 28,57: a parte passa de 30% e a operação continua."""
    engine = LeverageEngine("4500")
    open_margin(engine, 100, 40)
    engine.prices[TICKER] = Decimal(28)
    assert [call.ticker for call in engine.leverage.calls(PLAYER)] == [TICKER]

    cuts = _cut_at_open(engine, "30")

    assert cuts == {}
    assert abs(_position(engine).size) == 100


def test_short_cut_buys_back_at_the_open_above_the_close_and_costs_more():
    """Chamada ao fechamento de R$ 50 e abertura a R$ 55: a recompra sai a R$ 55 e o prejuízo vai de R$ 1.000 a R$ 1.500."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    engine.prices[TICKER] = Decimal(50)
    assert [call.ticker for call in engine.leverage.calls(PLAYER)] == [TICKER]

    cuts = _cut_at_open(engine, "55")

    (line,) = cuts[PLAYER]
    assert line.price == Decimal(55)
    assert line.result == Decimal("-1500")
    assert TICKER not in engine.broker.get_positions(PLAYER)
    assert engine.cash[PLAYER] == Decimal("8500")


def test_operation_without_an_open_candle_is_cut_at_the_last_price():
    """O ativo sem candle de abertura no dia segue medido pelo último preço."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    engine.prices[TICKER] = Decimal(50)

    cuts = _cut_at_open(engine)

    (line,) = cuts[PLAYER]
    assert line.price == Decimal(50)


def test_cut_that_leaves_the_cash_negative_keeps_the_negative_cash_pending():
    """Abertura a R$ 100 numa venda a descoberto de R$ 40: a garantia não paga a recompra, o caixa fica negativo e a pendência aparece."""
    engine = LeverageEngine("2000")
    open_short(engine, 100, 40)
    engine.prices[TICKER] = Decimal(50)
    simulation = cast(Any, _simulation_of(engine))
    simulation._funds = None
    simulation._life = None
    simulation._government = None
    simulation._strategies = SimpleNamespace(pending=lambda _player: [])
    engine.credit_book = SimpleNamespace(pending=lambda *_args, **_kwargs: [])
    player = cast(
        Any, SimpleNamespace(client_id=PLAYER, id=1, user_id=None, nickname="Ana")
    )
    assert [item.type for item in simulation.get_pending(player)] == [
        PendingType.MARGIN_CALL
    ]

    _cut_at_open(engine, "100", simulation)

    assert engine.cash[PLAYER] == Decimal("-4000")
    assert [item.type for item in simulation.get_pending(player)] == [
        PendingType.NEGATIVE_CASH
    ]


def _open_positions(engine: LeverageEngine) -> None:
    """As posições abertas do jogador, a preço de agora, como a leitura da carteira as entrega."""
    engine.equity_positions = lambda client: [  # type: ignore[method-assign]
        engine.position_dto(client, position)
        for position in engine.broker.get_positions(client).values()
        if position.size != 0
    ]


def test_short_obligation_is_the_market_value_of_the_shares_sold_short():
    """100 ações vendidas a R$ 40 e cotadas hoje a R$ 45: a obrigação é R$ 4.500; a compra com margem não entra."""
    engine = LeverageEngine("10000")
    _open_positions(engine)
    open_short(engine, 100, 40)
    engine.prices[TICKER] = Decimal("45")

    assert engine.short_obligation(PLAYER) == Decimal("4500")

    other = LeverageEngine("10000")
    _open_positions(other)
    open_margin(other, 100, 40)
    assert other.short_obligation(PLAYER) == 0


# =========================
# O dinheiro próprio preso nas operações
# =========================


@pytest.mark.parametrize(
    ("cash", "fixed_income"), [("10000", "0"), ("0", "5000"), ("500", "5000")]
)
def test_the_margin_buy_locks_half_of_the_cost_from_cash_and_fixed_income(
    cash: str, fixed_income: str
):
    """100 ações a R$ 40 custam R$ 4.000: R$ 2.000 são próprios, saiam do caixa, da renda fixa ou dos dois."""
    engine = LeverageEngine(cash)
    engine.fixed_broker.daily = Decimal(fixed_income)

    open_margin(engine, 100, 40)
    assert engine.leverage.own_money(PLAYER) == Decimal("2000")

    # A venda parcial abate o empréstimo, e o dinheiro próprio preso cai com ele
    _trade(engine, _market(SELL, 25, True), 40)
    assert engine.leverage.own_money(PLAYER) < Decimal("2000")


def test_the_short_locks_half_of_the_sale_whatever_the_price_does_next():
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)

    engine.prices[TICKER] = Decimal(55)

    assert engine.leverage.own_money(PLAYER) == Decimal("2000")


@pytest.mark.parametrize(
    "kind",
    [Kind.SHORT_RENTAL_PAID, Kind.SHORT_DIVIDEND_PAID, Kind.MARGIN_INTEREST],
)
def test_every_cost_of_the_operation_leaves_the_realized_profit(kind: Kind):
    """O aluguel, o provento devido e o juro, o que entra no empréstimo também, abatem o lucro realizado."""
    engine = LeverageEngine("10000")
    open_margin(engine, 100, 40)
    realized: list[tuple[str, Decimal]] = []
    engine.on_realized = lambda _client, field, amount: realized.append((field, amount))
    engine.cash[PLAYER] = Decimal(0)

    engine.leverage.charge(
        PLAYER,
        TICKER,
        Decimal("7.50"),
        kind,
        capitalize=kind is Kind.MARGIN_INTEREST,
    )

    assert realized == [("leverage_costs", Decimal("-7.50"))]
