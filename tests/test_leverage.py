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
)
from backend.core.exceptions import InsufficentCashError, InsufficentPositionError
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.indicators import annual_index_rate
from backend.core.money import cents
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
        self.stocks = cast(Any, {TICKER: SimpleNamespace(asset_class=AssetClass.STOCK)})
        self.broker = Broker(self, self._lock)

    def get_current_price(self, position: Position) -> Decimal:
        return self.prices.get(position.ticker, position.avg_price)

    def cover_before_debit(self, client_id, needed, kind) -> None:
        """Sem renda fixa para vender: o débito segue e o caixa pode ficar negativo."""


@pytest.fixture(autouse=True)
def isolated(
    monkeypatch: pytest.MonkeyPatch, captured_events: list[BaseEventDTO]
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


def test_leverage_only_in_the_personal_account_and_never_by_policy():
    """A conta de gestora e a política de bot não abrem operação alavancada."""
    engine = LeverageEngine("10000")
    simulation = bare_simulation()
    simulation._engine = engine
    order = _market(SELL, 100, True)

    with pytest.raises(ConflictError):
        simulation._ensure_can_leverage(order, by_policy=True)

    engine._account_route = lambda _client: ((PLAYER,), 7)
    with pytest.raises(ConflictError):
        simulation._ensure_can_leverage(order, by_policy=False)


def test_orders_from_strategies_and_bots_never_carry_the_leveraged_flag():
    """Toda ordem nasce sem a confirmação: só a boleta pessoal a liga."""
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


def test_donor_receives_one_percent_a_year_on_the_current_value():
    """Quem marca "Emprestar minhas ações" recebe 1% ao ano: R$ 4.000 rendem R$ 0,16 por pregão."""
    other = client("other")
    engine = LeverageEngine("0")
    engine.cash[other] = Decimal(0)
    for owner in (PLAYER, other):
        engine.broker.get_positions(owner)[TICKER] = Position(
            TICKER, Decimal(100), Decimal(0), Decimal(4000), Decimal(40)
        )
    engine.leverage.use_lending(lambda client_id: client_id == PLAYER)

    engine.leverage.charge_day([PLAYER, other])

    assert engine.cash[PLAYER] == Decimal("0.16")
    assert engine.cash[other] == 0


def test_donor_income_follows_the_lobby_rate_and_skips_margin_shares():
    engine = LeverageEngine("4000")
    engine.leverage.use_lending(lambda _client: True)
    engine.leverage.use_rates(lambda: LeverageRates(lending_income=Decimal("0")))
    engine.broker.get_positions(PLAYER)[TICKER] = Position(
        TICKER, Decimal(100), Decimal(0), Decimal(4000), Decimal(40)
    )

    engine.leverage.charge_day([PLAYER])

    assert engine.cash[PLAYER] == Decimal("4000")


# =========================
# Chamada de margem, recomposição e corte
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


def test_call_restore_pulls_free_cash_up_to_fifty_percent():
    """Com caixa livre, a chamada recompõe a parte a 50% sem cortar nada."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)
    engine.prices[TICKER] = Decimal(50)

    cut, pulled = engine.leverage.restore(PLAYER, TICKER)

    assert (cut, pulled) == (0, Decimal("1500"))
    state = _state(engine)
    assert state.collateral == Decimal("7500")
    status = engine.leverage.status_now(PLAYER, TICKER)
    assert status is not None and status.share == Decimal("0.5")


def test_call_without_cash_buys_back_only_the_quantity_that_returns_to_fifty_percent():
    """Sem caixa nem renda fixa, a corretora recompra 60 das 100 ações e a parte volta a 50%."""
    engine = LeverageEngine("2000")
    open_short(engine, 100, 40)
    assert engine.cash[PLAYER] == 0
    engine.prices[TICKER] = Decimal(50)

    cut, pulled = engine.leverage.restore(PLAYER, TICKER)
    assert (cut, pulled) == (60, 0)

    engine.broker.force_close(PLAYER, TICKER, cut, Decimal(50))

    assert _position(engine).size == -40
    status = engine.leverage.status_now(PLAYER, TICKER)
    assert status is not None and status.share == Decimal("0.5")
    assert engine.cash[PLAYER] == 0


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


def test_margin_forced_sale_cuts_the_quantity_that_returns_to_fifty_percent():
    """Com a ação a R$ 25, a corretora vende o que devolve a parte a 50%."""
    engine = LeverageEngine("2000")
    open_margin(engine, 100, 40)
    engine.prices[TICKER] = Decimal(25)

    cut, pulled = engine.leverage.restore(PLAYER, TICKER)
    assert (cut, pulled) == (60, 0)

    engine.broker.force_close(PLAYER, TICKER, cut, Decimal(25))

    status = engine.leverage.status_now(PLAYER, TICKER)
    assert status is not None
    assert _position(engine).size == 40
    assert status.share == Decimal("0.5")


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


@pytest.mark.parametrize(
    ("opener", "cash", "price", "expected_cut"),
    [
        (open_short, "2000", Decimal(50), 60),
        (open_margin, "2000", Decimal(25), 60),
    ],
)
def test_both_sides_cut_the_quantity_that_brings_the_share_back_to_fifty(
    opener, cash, price, expected_cut
):
    engine = LeverageEngine(cash)
    opener(engine, 100, 40)
    engine.prices[TICKER] = price

    cut, _ = engine.leverage.restore(PLAYER, TICKER)
    engine.broker.force_close(PLAYER, TICKER, cut, price)

    status = engine.leverage.status_now(PLAYER, TICKER)
    assert cut == expected_cut
    assert status is not None and status.share == Decimal("0.5")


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
            portfolio_id=1,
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
    assert all(kind is not Kind.STOCK_BUY for kind, *_ in moves)


def test_forced_sale_writes_its_own_cash_leg_type(monkeypatch: pytest.MonkeyPatch):
    """A venda do corte grava a perna de caixa já com o tipo de corte forçado, ligada ao ativo."""
    engine = LeverageEngine("2000")
    open_margin(engine, 100, 40)
    engine.prices[TICKER] = Decimal(25)
    moves = _record_cash(engine, monkeypatch)

    engine.broker.force_close(PLAYER, TICKER, Decimal(60), Decimal(25))

    assert (Kind.STOCK_SELL_FORCED, Decimal(1500), TICKER, Decimal(60)) in moves
    assert all(kind is not Kind.STOCK_SELL for kind, *_ in moves)
