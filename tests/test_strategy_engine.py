"""A estratégia de cada jogador operando dentro da partida: modo, trava, erro, recusa e retomada."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.events.strategy import StrategyEventDTO
from backend.core.dto.strategy import StrategyParamValue
from backend.core.enum import (
    FixedIncomeType,
    OrderAction,
    PendingType,
    RateIndexType,
    StrategyAction,
    StrategyGroup,
    StrategyKey,
    StrategyLogKind,
    StrategyOrderStatus,
    StrategyParamKind,
    StrategyView,
)
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.strategy.base_strategy import BaseStrategy
from backend.features.strategy.context import StrategyContext
from backend.features.strategy.registry import STRATEGIES
from backend.features.variable_income.entities.order import LimitOrder, MarketOrder
from tests.fakes import move_cash
from tests.test_simulation_loader import (  # noqa: F401
    in_match,
    new_user,
    saved_match,
    started,
)


class Boom(BaseStrategy):
    key = StrategyKey.STATE_COMPANIES
    name = "Quebra sempre"
    summary = "Teste"
    description = "Teste"
    group = StrategyGroup.TACTIC

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        raise RuntimeError("falha de propósito")


class BuyEverything(BaseStrategy):
    """Pede mais ações do que o caixa paga: o mercado recusa a ordem."""

    key = StrategyKey.RSI
    name = "Compra tudo"
    summary = "Teste"
    description = "Teste"
    group = StrategyGroup.TACTIC

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        ctx.buy("BANK_A", 1_000_000, "Quis comprar um milhão de ações")


class BuyOne(BaseStrategy):
    key = StrategyKey.VOLUME_BREAKOUT
    name = "Compra uma"
    summary = "Teste"
    description = "Teste"
    group = StrategyGroup.TACTIC

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        ctx.buy("BANK_A", 1, "Comprou uma ação")


class InvestThenRedeem(BaseStrategy):
    """Aplica no CDB de liquidez diária e, no dia seguinte, resgata metade do que dá."""

    key = StrategyKey.MOMENTUM_12M
    name = "Aplica e resgata"
    summary = "Teste"
    description = "Teste"
    group = StrategyGroup.TACTIC

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        held = [h for h in ctx.fixed_holdings if h.redeemable is not None]
        if held:
            assert held[0].redeemable is not None
            ctx.redeem(held[0].asset_uuid, held[0].redeemable / 2, "Resgatou metade")
            return
        [cdb] = [
            o
            for o in ctx.fixed_offers
            if o.daily_liquidity
            and o.player_cap is None
            and o.rate_index is RateIndexType.CDI
        ]
        ctx.invest(cdb.asset_uuid, Decimal(1000), "Aplicou 1.000")


class InvestTreasuryThenRedeem(BaseStrategy):
    """Aplica no Tesouro e, no dia seguinte, vende metade do valor de mercado."""

    key = StrategyKey.MOMENTUM_12M
    name = "Aplica no Tesouro e vende"
    summary = "Teste"
    description = "Teste"
    group = StrategyGroup.TACTIC

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        held = [h for h in ctx.fixed_holdings if not h.daily_liquidity]
        if held:
            ctx.redeem(held[0].asset_uuid, held[0].current_value / 2, "Vendeu metade")
            return
        bond = next(
            o
            for o in ctx.fixed_offers
            if o.investment_type is FixedIncomeType.TESOURO_DIRETO
            and o.player_cap is None
        )
        ctx.invest(bond.asset_uuid, Decimal(1000), "Aplicou 1.000")


@pytest.fixture
def match(started, monkeypatch: pytest.MonkeyPatch):  # noqa: F811
    """Partida retomada com Ana e Bia, Ana com ações; devolve a simulação e o jogador de cada uma."""
    for strategy in (Boom, BuyEverything, BuyOne):
        monkeypatch.setitem(STRATEGIES, strategy.key, strategy)
    ana, bia = new_user("Ana"), new_user("Bia")
    UserManager.player_auth(ana.client_id)
    UserManager.player_auth(bia.client_id)
    simulation_id = saved_match([ana, bia], buyer=ana)
    summary = repository.simulation.get_simulation(simulation_id)
    assert summary is not None
    SimulationLoader.load(summary)
    return SimulationManager.get_active_simulation(), in_match(ana), in_match(bia)


def log_of(sim: Simulation, user, kind: str = "all"):
    return sim.get_strategy_log(user, kind, None, 100).items  # type: ignore[arg-type]


def test_a_player_starts_in_manual_mode(match):
    sim, ana, _ = match
    mine = sim.get_my_strategy(ana)
    assert mine.active is None
    assert mine.error is None
    assert mine.panel is None


def test_the_strategy_runs_only_for_the_player_who_turned_it_on(match):
    sim, ana, bia = match
    sim.set_my_strategy(ana, "volume_breakout", {})
    before_ana = sim.get_portfolio(ana.client_id).variable_income[0].size

    sim.next_tick()

    assert sim.get_portfolio(ana.client_id).variable_income[0].size == before_ana + 1
    assert sim.get_portfolio(bia.client_id).variable_income == []
    [order] = [r for r in log_of(sim, ana) if r.kind is StrategyLogKind.ORDER]
    assert (order.action, order.ticker, order.quantity) == (
        StrategyAction.BUY,
        "BANK_A",
        1,
    )
    assert order.status is StrategyOrderStatus.EXECUTED
    assert order.price is not None
    assert log_of(sim, bia) == []


def test_turning_on_leaves_a_mode_row_with_the_chosen_strategy(match):
    sim, ana, _ = match
    sim.set_my_strategy(ana, "volume_breakout", {})

    mine = sim.get_my_strategy(ana)

    assert mine.active is not None
    assert mine.active.key is StrategyKey.VOLUME_BREAKOUT
    [row] = log_of(sim, ana, "modes")
    assert row.kind is StrategyLogKind.ENABLED
    assert row.strategy_name == "Compra uma"


def test_the_manual_ticket_is_locked_while_the_automatic_is_on(match):
    sim, ana, _ = match
    sim.set_my_strategy(ana, "volume_breakout", {})

    with pytest.raises(ConflictError, match="automático"):
        sim.create_order(
            MarketOrder(
                placed_on=date(2020, 1, 2),
                client_id=ana.client_id,
                ticker="BANK_A",
                size=Decimal(1),
                action=OrderAction.BUY,
            )
        )
    with pytest.raises(ConflictError):
        sim.cancel_order(order_id="qualquer", client_id=ana.client_id)


def test_going_back_to_manual_unlocks_the_ticket_and_cancels_open_orders(match):
    sim, ana, _ = match
    limit = LimitOrder(
        placed_on=date(2020, 1, 2),
        client_id=ana.client_id,
        ticker="BANK_A",
        size=Decimal(1),
        action=OrderAction.BUY,
        price=0.01,
    )
    sim.create_order(limit)
    assert sim.get_my_strategy(ana).open_orders == 1

    sim.set_my_strategy(ana, "volume_breakout", {})
    assert sim.get_my_strategy(ana).open_orders == 0

    sim.set_my_strategy(ana, None, {})
    assert sim.get_my_strategy(ana).active is None
    sim.create_order(
        MarketOrder(
            placed_on=date(2020, 1, 2),
            client_id=ana.client_id,
            ticker="BANK_A",
            size=Decimal(1),
            action=OrderAction.BUY,
        )
    )
    kinds = [r.kind for r in log_of(sim, ana, "modes")]
    assert kinds == [StrategyLogKind.DISABLED, StrategyLogKind.ENABLED]


def test_an_error_in_the_strategy_returns_the_player_to_manual_with_the_cause(match):
    sim, ana, bia = match
    sim.set_my_strategy(ana, "state_companies", {})
    sim.set_my_strategy(bia, "volume_breakout", {})

    sim.next_tick()

    mine = sim.get_my_strategy(ana)
    assert mine.active is None
    assert mine.error is not None
    assert mine.error.strategy_key is StrategyKey.STATE_COMPANIES
    assert "falha de propósito" in (mine.error.traceback or "")
    assert not mine.error.seen
    # O erro de um jogador não para a estratégia do outro
    assert sim.get_my_strategy(bia).active is not None
    sim.create_order(
        MarketOrder(
            placed_on=date(2020, 1, 2),
            client_id=ana.client_id,
            ticker="BANK_A",
            size=Decimal(1),
            action=OrderAction.BUY,
        )
    )


def test_an_engine_error_surfaces_and_keeps_the_strategy_on(
    match, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, _ = match
    sim.set_my_strategy(ana, "volume_breakout", {})

    def broken(*_args, **_kwargs):
        raise RuntimeError("falha do motor")

    monkeypatch.setattr(sim._strategies, "_execute", broken)

    with pytest.raises(RuntimeError, match="falha do motor"):
        sim.next_tick()

    mine = sim.get_my_strategy(ana)
    assert mine.active is not None
    assert mine.error is None


def test_the_strategy_error_is_a_pending_until_the_player_turns_one_on_again(match):
    sim, ana, bia = match
    sim.set_my_strategy(ana, "state_companies", {})
    assert sim.get_pending(ana) == []

    sim.next_tick()

    [pending] = sim.get_pending(ana)
    assert pending.type is PendingType.STRATEGY_ERROR
    assert "Voltou ao manual" in pending.detail
    assert sim.get_pending(bia) == []

    sim.set_my_strategy(ana, "volume_breakout", {})
    assert sim.get_pending(ana) == []


def test_marking_the_error_as_seen_keeps_it_out_of_the_log(match):
    sim, ana, _ = match
    sim.set_my_strategy(ana, "state_companies", {})
    sim.next_tick()

    sim.mark_strategy_error_seen(ana)

    assert sim.get_my_strategy(ana).error.seen
    assert StrategyLogKind.ERROR_SEEN not in [r.kind for r in log_of(sim, ana)]


def test_a_refused_order_is_logged_and_the_strategy_keeps_running(match):
    sim, ana, _ = match
    sim.set_my_strategy(ana, "rsi", {})

    sim.next_tick()
    sim.next_tick()

    assert sim.get_my_strategy(ana).active is not None
    orders = [r for r in log_of(sim, ana) if r.kind is StrategyLogKind.ORDER]
    assert [o.status for o in orders] == [StrategyOrderStatus.REFUSED] * 2
    assert all(o.detail for o in orders)
    panel = sim.get_my_strategy(ana).panel
    assert panel is not None
    assert (panel.orders_total, panel.refused, panel.executed) == (2, 2, 0)


def test_an_incomplete_order_is_refused_and_the_match_goes_on(match, monkeypatch):
    sim, ana, _ = match
    monkeypatch.setattr(
        BuyEverything, "next", lambda _self, ctx, _params: ctx.buy("BANK_A", 0, "Zero")
    )
    sim.set_my_strategy(ana, "rsi", {})

    sim.next_tick()

    [order] = [r for r in log_of(sim, ana) if r.kind is StrategyLogKind.ORDER]
    assert order.status is StrategyOrderStatus.REFUSED
    assert order.detail == "Compra e venda precisam de ativo e quantidade"
    assert sim.get_my_strategy(ana).active is not None


def test_a_buy_the_cash_cannot_pay_at_the_book_price_waits_instead_of_repeating(match):
    sim, ana, _ = match
    engine = sim._engine
    runner = sim._strategies
    market_of_the_day = runner._market

    def market_closing_below_the_ask(today: date):
        market = market_of_the_day(today)
        quote = market.quotes["BANK_A"]
        best = engine.matching_engine.order_book.best_sell("BANK_A")
        assert best is not None
        # O caixa paga uma cota ao fechamento, mas não ao melhor preço de venda do book
        market.quotes["BANK_A"] = replace(quote, close=best.price * 0.98)
        short_of_one_share = Decimal(str(round(best.price * 0.99, 2)))
        move_cash(
            engine,
            ana.client_id,
            max(short_of_one_share - engine.get_cash(ana.client_id), Decimal(0)),
        )
        return market

    runner._market = market_closing_below_the_ask
    sim.set_my_strategy(ana, "buy_and_hold", {"asset": "BANK_A"})

    for _ in range(5):
        sim.next_tick()

    orders = [r for r in log_of(sim, ana) if r.kind is StrategyLogKind.ORDER]
    # A estratégia dimensiona pelo preço do book: sem cota paga, ela espera em vez de pedir e ser recusada
    assert StrategyOrderStatus.EXECUTED in [o.status for o in orders]
    assert StrategyOrderStatus.REFUSED not in [o.status for o in orders]
    assert sim.get_my_strategy(ana).panel.refused == 0


def test_changing_the_parameters_keeps_the_start_date(match):
    sim, ana, _ = match
    params: dict[str, StrategyParamValue] = {
        "short_window": 50,
        "long_window": 200,
        "cash_pct": 20,
        "tickers": ["BANK_A"],
    }
    sim.set_my_strategy(ana, "moving_average_cross", params)
    since = sim.get_my_strategy(ana).active.since
    sim.next_tick()

    sim.set_my_strategy(ana, "moving_average_cross", {**params, "cash_pct": 30})

    active = sim.get_my_strategy(ana).active
    assert active is not None
    assert active.since == since
    assert active.params["cash_pct"] == 30
    kinds = [r.kind for r in log_of(sim, ana, "modes")]
    assert kinds == [StrategyLogKind.PARAMS, StrategyLogKind.ENABLED]


def test_an_unknown_strategy_or_invalid_parameters_are_refused(match):
    sim, ana, _ = match
    with pytest.raises(Exception, match="desconhecida"):
        sim.set_my_strategy(ana, "nao_existe", {})
    with pytest.raises(Exception, match="Média curta"):
        sim.set_my_strategy(
            ana,
            "moving_average_cross",
            {"short_window": 1, "long_window": 200, "cash_pct": 20},
        )
    assert sim.get_my_strategy(ana).active is None


def test_the_signal_reports_errors_per_field_without_saving_anything(match):
    sim, ana, _ = match
    signal = sim.get_strategy_signal(
        "moving_average_cross",
        {
            "short_window": 60,
            "long_window": 50,
            "cash_pct": 20,
            "tickers": ["BANK_A"],
        },
        "BANK_A",
    )
    assert "long_window" in signal.errors
    assert signal.lines == []
    assert sim.get_my_strategy(ana).active is None


def test_the_strategy_comes_back_when_the_match_is_resumed(match):
    sim, ana, _ = match
    sim.set_my_strategy(ana, "volume_breakout", {})
    sim.next_tick()
    last_day: date = sim.get_current_date()
    simulation_id = sim.settings.id
    # Parar a partida grava o que está na fila
    EventManager.flush()

    # A retomada parte do último dia com registro de snapshot
    repository.strategy.rewind(simulation_id, last_day)
    resumed = Simulation(sim.settings, resume_from=last_day, random_seed=1)

    mine = resumed.get_my_strategy(ana)
    assert mine.active is not None
    assert mine.active.key is StrategyKey.VOLUME_BREAKOUT
    assert mine.resumed


def test_a_strategy_saved_before_a_parameter_resumes_with_its_default(match):
    sim, ana, _ = match
    sim.set_my_strategy(ana, "target_rebalance", {})
    active = sim.get_my_strategy(ana).active
    assert active is not None
    # O registro de antes do limiar do caixa não tinha esta chave
    older = {k: v for k, v in active.params.items() if k != "cash_threshold"}
    EventManager.push_event(
        StrategyEventDTO(
            simulation_id=sim.settings.id,
            player_id=ana.id,
            fund_id=None,
            event_date=sim.get_current_date(),
            kind=StrategyLogKind.PARAMS,
            strategy_key=StrategyKey.TARGET_REBALANCE,
            params=older,
        )
    )
    sim.next_tick()
    last_day: date = sim.get_current_date()
    simulation_id = sim.settings.id
    EventManager.flush()
    repository.strategy.rewind(simulation_id, last_day)

    resumed = Simulation(sim.settings, resume_from=last_day, random_seed=1)

    resumed_active = resumed.get_my_strategy(ana).active
    assert resumed_active is not None
    assert resumed_active.params["cash_threshold"] == 1000
    # A estratégia roda no dia seguinte com o padrão, sem cair para o manual
    resumed.next_tick()
    assert resumed.get_my_strategy(ana).active is not None


def test_a_strategy_redeems_daily_liquidity_and_the_log_records_the_net(
    match, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, _ = match
    monkeypatch.setitem(STRATEGIES, InvestThenRedeem.key, InvestThenRedeem)
    sim.set_my_strategy(ana, "momentum_12m", {})

    sim.next_tick()
    cash_after_invest = sim.get_cash(ana.client_id)
    sim.next_tick()

    orders = [r for r in log_of(sim, ana) if r.kind is StrategyLogKind.ORDER]
    assert {o.action for o in orders} == {StrategyAction.INVEST, StrategyAction.REDEEM}
    [redeem] = [o for o in orders if o.action is StrategyAction.REDEEM]
    assert redeem.status is StrategyOrderStatus.EXECUTED
    assert redeem.price is not None
    assert sim.get_cash(ana.client_id) - cash_after_invest == redeem.price
    [position] = sim.get_portfolio(ana.client_id).fixed_income
    assert position.redeemable_today is not None
    # O nome do título nas aplicações e resgates vem do cadastro do título, não da linha do registro
    assert {o.asset_name for o in orders} == {position.asset.name}
    assert position.asset.name


def test_a_strategy_sells_the_treasury_at_market_and_the_log_records_the_net(
    match, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, _ = match
    monkeypatch.setitem(
        STRATEGIES, InvestTreasuryThenRedeem.key, InvestTreasuryThenRedeem
    )
    sim.set_my_strategy(ana, "momentum_12m", {})

    sim.next_tick()
    cash_after_invest = sim.get_cash(ana.client_id)
    sim.next_tick()

    orders = [r for r in log_of(sim, ana) if r.kind is StrategyLogKind.ORDER]
    [sale] = [o for o in orders if o.action is StrategyAction.REDEEM]
    assert sale.status is StrategyOrderStatus.EXECUTED
    assert sale.price is not None
    # O registro guarda o líquido que chegou ao caixa
    assert sim.get_cash(ana.client_id) - cash_after_invest == sale.price


def test_the_registry_lists_the_references_first_and_then_the_tactics():
    assert [
        key
        for key in STRATEGIES
        if key
        in {
            StrategyKey.BUY_AND_HOLD,
            StrategyKey.FIXED_INCOME,
            StrategyKey.TARGET_REBALANCE,
            StrategyKey.MOVING_AVERAGE_CROSS,
            StrategyKey.RSI,
            StrategyKey.VOLUME_BREAKOUT,
            StrategyKey.MOMENTUM_12M,
        }
    ] == [
        StrategyKey.BUY_AND_HOLD,
        StrategyKey.FIXED_INCOME,
        StrategyKey.TARGET_REBALANCE,
        StrategyKey.MOVING_AVERAGE_CROSS,
        StrategyKey.RSI,
        StrategyKey.VOLUME_BREAKOUT,
        StrategyKey.MOMENTUM_12M,
    ]


def test_each_strategy_info_carries_its_view_and_its_term_hint(match):
    sim, _, _ = match
    infos = {info.key: info for info in sim.get_strategies()}

    assert infos["fixed_income"].view is StrategyView.NONE
    assert infos["fixed_income"].term_hint
    assert infos["moving_average_cross"].view is StrategyView.SIGNAL
    assert infos["momentum_12m"].view is StrategyView.RANKING
    assert infos["target_rebalance"].view is StrategyView.ALLOCATION


def test_the_default_asset_falls_back_to_the_most_traded_stock_without_bova11(match):
    sim, _, _ = match
    info = next(i for i in sim.get_strategies() if i.key == "buy_and_hold")
    asset = next(p for p in info.params if p.key == "asset")

    # A partida de teste não tem o BOVA11: o padrão é uma ação que ela tem, e a dica avisa
    assert asset.kind is StrategyParamKind.TICKER
    assert isinstance(asset.default, str)
    assert asset.default != "BOVA11"
    assert "BOVA11" in asset.hint
    assert f"o padrão é {asset.default}" in asset.hint


def test_turning_on_a_strategy_without_an_asset_uses_the_default_asset(match):
    sim, ana, _ = match
    info = next(i for i in sim.get_strategies() if i.key == "buy_and_hold")

    sim.set_my_strategy(ana, "buy_and_hold", {})

    active = sim.get_my_strategy(ana).active
    assert active is not None
    assert active.params == {param.key: param.default for param in info.params}


def test_the_allocation_view_reads_the_players_portfolio_without_running_anything(
    match,
):
    sim, ana, _ = match
    before = sim.get_cash(ana.client_id)

    view = sim.get_strategy_view(
        ana,
        "target_rebalance",
        {"targets": [{"ticker": "BANK_A", "target_pct": 60}]},
    )

    assert view.errors == {}
    assert view.ranking is None
    assert view.allocation is not None
    stocks, fixed_income = view.allocation.items
    # Ana tem ações da compra da partida salva
    assert stocks.value > 0
    assert fixed_income.value == 0
    assert view.allocation.today
    assert sim.get_cash(ana.client_id) == before
    assert sim.get_my_strategy(ana).active is None


def test_the_ranking_view_lists_the_default_stocks_for_the_player(match):
    sim, ana, _ = match

    view = sim.get_strategy_view(ana, "momentum_12m", {})

    assert view.ranking is not None
    assert view.allocation is None
    assert view.ranking.rows
    assert view.ranking.needed_days == 253


def test_the_view_reports_the_parameter_errors_per_field(match):
    sim, ana, _ = match

    view = sim.get_strategy_view(ana, "momentum_12m", {"top": 0})

    assert "top" in view.errors
    assert view.ranking is None


def test_a_strategy_without_a_view_block_returns_an_empty_view(match):
    sim, ana, _ = match

    view = sim.get_strategy_view(ana, "fixed_income", {})

    assert (view.errors, view.ranking, view.allocation) == ({}, None, None)


def test_a_room_without_funds_refuses_the_fund_strategy(match):
    sim, ana, _ = match

    with pytest.raises(Exception, match="Gestoras"):
        sim.set_my_strategy(ana, "fund_quotas", {})

    assert sim.get_my_strategy(ana).active is None
