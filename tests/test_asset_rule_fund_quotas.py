"""As cotas de gestoras nas regras de escolha: a entrada pela liquidez, a opção e quem as compra."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any, cast

import pytest

from backend.core.dto.strategy import StrategyParamValue
from backend.core.enum import AssetClass, AssetRule, StrategyAction, StrategyKey
from backend.core.fund_reference import FundReference
from backend.features.strategy import (
    bollinger,
    breakout,
    catalog,
    market_thermometer,
    momentum,
    moving_average,
    rebalance,
    rsi,
)
from backend.features.strategy.asset_ranking import AssetRanking
from backend.features.strategy.asset_rule import (
    FUND_QUOTAS_KEY,
    AssetList,
    account_list,
    asset_list,
)
from backend.features.strategy.bots import resolve_bot
from backend.features.strategy.buy_and_hold import BuyAndHold
from backend.features.strategy.context import (
    Holding,
    QuotaLiquidity,
    StrategyContext,
)
from backend.features.strategy.dividends import Dividends
from backend.features.strategy.moving_average import MovingAverageCross
from backend.features.strategy.presets import default_params
from backend.features.strategy.registry import STRATEGIES
from tests.strategy_helpers import closes, context
from tests.test_asset_rule import (
    JUN,
    JUNE,
    MAY,
    PAID,
    UNIVERSE,
    FakeHistory,
    FakeRanking,
    fake_engine,
)
from tests.test_strategy_rebalance_targets import params as rebalance_params
from tests.test_strategy_rebalance_targets import rule_target, run

REFERENCE = FundReference(10.0, 0.0, None, False)
# Uma cota que negocia bem: cabe qualquer posição dos testes
LIQUID = QuotaLiquidity(sessions=60, traded=1_000_000.0)
TICKERS = ("FND", "FN2", "AAA", "BBB", "CCC", "DDD")


def market(
    ranking: FakeRanking,
    *,
    cash: str = "10000",
    held: tuple[str, ...] = (),
    **kwargs: Any,
) -> StrategyContext:
    """O pregão em que as cotas da lista estão vivas no mercado; `held` são as posições da conta, de 100 cada."""
    ctx = context(
        cash=cash,
        history={ticker: closes([10.0] * 300) for ticker in TICKERS},
        holdings={t: Holding(t, Decimal(100), Decimal(0), Decimal(10)) for t in held},
        ranking=ranking,
        **kwargs,
    )
    return replace(
        ctx,
        quotes={
            ticker: replace(quote, fund=REFERENCE) if ticker in ranking.funds else quote
            for ticker, quote in ctx.quotes.items()
        },
    )


def listed(
    ctx: StrategyContext,
    position: str = "1000",
    *,
    rule: AssetRule = AssetRule.MOST_TRADED,
    count: int = 3,
    quotas: bool = True,
) -> list[str]:
    return account_list(
        ctx, rule, ctx.date, count, position=Decimal(position), quotas=quotas
    )


def one_quota(liquidity: QuotaLiquidity = LIQUID) -> FakeRanking:
    return FakeRanking({JUN: ["FND", "AAA", "BBB", "CCC"]}, {"FND": liquidity})


# ---------------------------------------------------------------- o que as regras medem


@pytest.mark.parametrize(
    ("listed_on", "pays_a_year"),
    [(date(2003, 5, 31), True), (date(2003, 6, 1), False)],
)
def test_a_quota_listed_for_less_than_a_year_is_out_only_of_the_dividend_rule(
    listed_on, pays_a_year
):
    engine = fake_engine({**PAID, "FND": 100.0}, listed_on)
    ranking = AssetRanking(engine, cast(Any, FakeHistory()))

    assert ("FND" in ranking.ranked(AssetRule.TOP_DIVIDENDS, JUNE)) is pays_a_year
    for rule in (
        AssetRule.MOST_TRADED,
        AssetRule.TOP_RETURN,
        AssetRule.LOW_VOLATILITY,
        AssetRule.ONE_PER_SECTOR,
    ):
        assert "FND" in ranking.ranked(rule, JUNE)


def test_the_month_measures_the_sessions_and_the_volume_of_each_quota():
    ranking = AssetRanking(fake_engine(), cast(Any, FakeHistory()))

    [(ticker, liquidity)] = ranking.quotas(JUNE).items()

    assert ticker == "FND"
    assert liquidity.sessions == 253
    assert liquidity.traded == pytest.approx(10_000 * 100, rel=0.2)


def test_one_per_sector_keeps_every_quota_for_the_account_to_choose(monkeypatch):
    monkeypatch.setitem(
        UNIVERSE, "FN2", (AssetClass.FUND, "Fundos", 300, 5.0, 0.0001, 9_000)
    )
    ranking = AssetRanking(fake_engine(), cast(Any, FakeHistory()))

    assert ranking.ranked(AssetRule.ONE_PER_SECTOR, JUNE)[:2] == ["FND", "FN2"]


# ---------------------------------------------------------------- a entrada da cota


@pytest.mark.parametrize(("sessions", "enters"), [(59, False), (60, True)])
def test_the_quota_enters_after_60_sessions_traded(sessions, enters):
    ctx = market(one_quota(QuotaLiquidity(sessions, 1_000_000.0)))

    assert ("FND" in listed(ctx)) is enters


@pytest.mark.parametrize(
    ("position", "picks"),
    [
        # 5 pregões de R$ 1.000
        ("5000", ["FND", "AAA", "BBB"]),
        # A cota barrada não ocupa vaga
        ("5000.01", ["AAA", "BBB", "CCC"]),
    ],
)
def test_the_position_must_fit_in_five_sessions_of_the_quota_volume(position, picks):
    ctx = market(one_quota(QuotaLiquidity(60, 1000.0)))

    assert listed(ctx, position) == picks


def test_the_held_quota_stays_after_losing_liquidity():
    ctx = market(one_quota(QuotaLiquidity(1, 0.0)), held=("FND",))

    assert listed(ctx) == ["FND", "AAA", "BBB"]


def test_one_per_sector_takes_a_single_quota_and_the_next_one_when_it_is_barred():
    ranking = FakeRanking(
        {JUN: ["FND", "FN2", "AAA", "BBB"]}, {"FND": LIQUID, "FN2": LIQUID}
    )
    rule = AssetRule.ONE_PER_SECTOR
    assert listed(market(ranking), rule=rule) == ["FND", "AAA", "BBB"]
    # Nas outras regras as duas entram
    assert listed(market(ranking)) == ["FND", "FN2", "AAA"]

    ranking.funds["FND"] = QuotaLiquidity(60, 1.0)

    assert listed(market(ranking), rule=rule) == ["FN2", "AAA", "BBB"]


def test_the_quota_out_of_the_account_market_is_not_listed():
    ctx = market(one_quota())
    # Conta de gestora: a cota chega sem a referência; gestora incorporada: sem cotação
    plain = replace(ctx.quotes["FND"], fund=None)
    for quotes in (
        {**ctx.quotes, "FND": plain},
        {t: q for t, q in ctx.quotes.items() if t != "FND"},
    ):
        assert listed(replace(ctx, quotes=quotes)) == ["AAA", "BBB", "CCC"]


LIST_PARAMS: dict[str, StrategyParamValue] = {
    "asset_rule": "most_traded",
    "asset_count": 3,
    "tickers": [],
}


def test_with_the_option_off_the_list_is_the_one_without_quotas():
    ranking = FakeRanking(
        {MAY: ["FND", "AAA", "BBB", "CCC"], JUN: ["FND", "AAA", "BBB", "CCC"]},
        {"FND": LIQUID},
    )

    off = asset_list(
        market(ranking, held=("FND",)),
        {**LIST_PARAMS, FUND_QUOTAS_KEY: False},
        Decimal(1000),
    )

    assert off == AssetList(["AAA", "BBB", "CCC"], [])


def test_parameters_saved_without_the_option_include_the_quotas():
    assets = asset_list(market(one_quota()), LIST_PARAMS, Decimal(1000))

    assert assets.tickers == ["FND", "AAA", "BBB"]


MOVING_AVERAGE: dict[str, StrategyParamValue] = {
    **LIST_PARAMS,
    "short_window": 50,
    "long_window": 200,
    "cash_pct": 20,
}


def test_the_held_quota_that_leaves_the_ranking_is_sold():
    ranking = FakeRanking(
        {MAY: ["FND", "AAA", "BBB"], JUN: ["AAA", "BBB", "CCC"]}, {"FND": LIQUID}
    )
    ctx = market(ranking, held=("FND",))

    MovingAverageCross().next(ctx, MOVING_AVERAGE)

    assert [(i.action, i.ticker) for i in ctx.intents] == [(StrategyAction.SELL, "FND")]


def test_the_stock_a_quota_pushes_out_in_the_middle_of_the_month_is_sold():
    ranking = one_quota(QuotaLiquidity(60, 1.0))
    # A conta passa a ter a cota, comprada por fora, e a DDD nunca esteve nas listas
    ctx = market(ranking, held=("FND", "CCC", "DDD"))

    MovingAverageCross().next(ctx, MOVING_AVERAGE)

    assert [(i.action, i.ticker) for i in ctx.intents] == [(StrategyAction.SELL, "CCC")]


# ---------------------------------------------------------------- o que cada estratégia abriria


@pytest.mark.parametrize(
    ("module", "key", "position"),
    [
        # 20% de R$ 10.000 entre caixa e ações
        (moving_average, StrategyKey.MOVING_AVERAGE_CROSS, "percent"),
        (rsi, StrategyKey.RSI, "percent"),
        (bollinger, StrategyKey.BOLLINGER, "percent"),
        (breakout, StrategyKey.VOLUME_BREAKOUT, "percent"),
        (market_thermometer, StrategyKey.MARKET_THERMOMETER, "percent"),
        # A parte igual de R$ 10.000
        (momentum, StrategyKey.MOMENTUM_12M, "share"),
    ],
)
def test_each_monthly_strategy_tells_the_position_it_would_open(
    monkeypatch, module, key, position
):
    asked: list[Decimal] = []

    def recorded(ctx, params, money: Decimal) -> AssetList:
        asked.append(money)
        return AssetList([])

    monkeypatch.setattr(module, "asset_list", recorded)
    strategy = STRATEGIES[key]
    params: dict[str, StrategyParamValue] = {**default_params(strategy), **LIST_PARAMS}
    ctx = market(FakeRanking({}), cash="4000", held=("AAA", "BBB", "CCC"))
    ctx = replace(
        ctx,
        holdings={t: replace(h, size=Decimal(200)) for t, h in ctx.holdings.items()},
    )

    strategy().next(ctx, params)

    expected = (
        Decimal(10000) * cast(int, params["cash_pct"]) / 100
        if position == "percent"
        else Decimal(10000) / cast(int, params["top"])
    )
    assert asked == [expected]


def test_the_rebalance_position_is_the_target_goal_split_by_the_list(monkeypatch):
    asked: list[Decimal] = []

    def recorded(ctx, params, money: Decimal) -> AssetList:
        asked.append(money)
        return AssetList([])

    monkeypatch.setattr(rebalance, "asset_list", recorded)

    run("10000", rebalance_params(rule_target(60)), ranking=FakeRanking({}))

    # 60% de R$ 10.000 em três ativos
    assert asked and set(asked) == {Decimal(2000)}


BUY_AND_HOLD: dict[str, StrategyParamValue] = {
    "asset_rule": "most_traded",
    "asset_count": 4,
    "asset": "ZZZ",
}


def bought(ctx: StrategyContext) -> list[str]:
    return [
        i.ticker for i in ctx.intents if i.action is StrategyAction.BUY and i.ticker
    ]


@pytest.mark.parametrize(("traded", "enters"), [(500.0, True), (499.0, False)])
def test_buy_and_hold_opens_the_equal_share(traded, enters):
    ctx = market(one_quota(QuotaLiquidity(60, traded)), started_on=JUN)

    BuyAndHold().next(ctx, BUY_AND_HOLD)

    # R$ 2.500 em cada uma das quatro
    assert ("FND" in bought(ctx)) is enters


@pytest.mark.parametrize(("traded", "enters"), [(400.0, True), (399.0, False)])
def test_dividends_opens_the_equal_share(traded, enters):
    ctx = market(one_quota(QuotaLiquidity(60, traded)), started_on=date(2004, 5, 31))

    Dividends().next(ctx, {"count": 5, "review": "annual"})

    # R$ 2.000 em cada uma das cinco
    assert ("FND" in bought(ctx)) is enters


# ---------------------------------------------------------------- listas escolhidas de vez em quando


def test_buy_and_hold_takes_a_new_quota_only_at_the_moment_of_the_choice():
    params = {**BUY_AND_HOLD, "asset_count": 2}
    # A conta já tem uma das escolhidas sem a cota: a cota que agora cabe fica de fora
    chosen = market(one_quota(), held=("AAA",), started_on=JUN)
    BuyAndHold().next(chosen, params)
    assert set(bought(chosen)) == {"AAA", "BBB"}

    fresh = market(one_quota(), started_on=JUN)
    BuyAndHold().next(fresh, params)
    assert set(bought(fresh)) == {"FND", "AAA"}


def test_buy_and_hold_keeps_the_quota_it_already_has():
    ctx = market(
        one_quota(QuotaLiquidity(60, 1.0)), held=("FND", "AAA"), started_on=JUN
    )

    BuyAndHold().next(ctx, {**BUY_AND_HOLD, "asset_count": 2})

    assert set(bought(ctx)) == {"FND", "AAA"}


DIVIDENDS: dict[str, StrategyParamValue] = {"count": 3, "review": "annual"}


def yields(year_ago: list[str], now: list[str]) -> FakeRanking:
    return FakeRanking({date(2003, 6, 1): year_ago, JUN: now}, {"FND": LIQUID})


def test_dividends_does_not_take_a_new_quota_outside_the_review():
    # A cota está no ranking do mês da escolha, e a conta não a tem
    ranking = FakeRanking(
        {date(2004, 1, 1): ["FND", "AAA", "BBB", "CCC"]}, {"FND": LIQUID}
    )
    ctx = market(ranking, held=("AAA", "BBB", "CCC"), started_on=date(2004, 1, 10))

    Dividends().next(ctx, DIVIDENDS)

    assert bought(ctx) and "FND" not in bought(ctx)
    assert not [i for i in ctx.intents if i.action is StrategyAction.SELL]


def test_dividends_takes_the_new_quota_on_the_review_day():
    ranking = yields(["AAA", "BBB", "CCC"], ["FND", "AAA", "BBB", "CCC"])
    ctx = market(ranking, held=("AAA", "BBB", "CCC"), started_on=date(2003, 6, 1))

    Dividends().next(ctx, DIVIDENDS)

    sold = [i.ticker for i in ctx.intents if i.action is StrategyAction.SELL]
    assert sold == ["CCC"]
    assert "FND" in bought(ctx)


def test_dividends_sells_the_held_quota_that_left_the_list():
    ranking = yields(["FND", "AAA", "BBB"], ["AAA", "BBB", "CCC"])
    ctx = market(ranking, held=("FND", "AAA", "BBB"), started_on=date(2003, 6, 1))

    Dividends().next(ctx, DIVIDENDS)

    sold = [i.ticker for i in ctx.intents if i.action is StrategyAction.SELL]
    assert sold == ["FND"]


# ---------------------------------------------------------------- o calendário


def second_session(first: str) -> StrategyContext:
    """O segundo pregão de junho: a cota `first` ainda não tem a vela do dia, a AAA já tem."""
    frames = {
        "FND": closes([10.0] * 5),
        "AAA": closes([10.0] * 6).set_axis(
            closes([10.0] * 5).index.append(
                closes([10.0]).index + (date(2004, 6, 2) - date(2004, 6, 1))
            )
        ),
    }
    ctx = replace(context(history=frames), date=date(2004, 6, 2))
    ctx.quotes["FND"] = replace(ctx.quotes["FND"], fund=REFERENCE)
    assert ctx.previous_session([first, "AAA"]) == date(2004, 6, 1)
    return ctx


@pytest.mark.parametrize("first", ["FND", "AAA"])
def test_the_calendar_is_the_same_with_a_quota_in_front(first):
    ctx = second_session(first)

    assert not momentum._first_session_of_month(ctx, [first, "AAA"])


# ---------------------------------------------------------------- resultado sem cotas


@pytest.mark.parametrize("rule", [r for r in AssetRule if r is not AssetRule.CUSTOM])
def test_without_fund_quotas_the_orders_do_not_depend_on_the_option(monkeypatch, rule):
    monkeypatch.delitem(UNIVERSE, "FND")
    ranking = AssetRanking(fake_engine(), cast(Any, FakeHistory()))
    history = {t: closes([100.0 + i for i in range(300)]) for t in UNIVERSE}
    base: dict[str, StrategyParamValue] = {
        "top": 3,
        "asset_rule": rule.value,
        "asset_count": 5,
        "tickers": [],
    }
    orders = []
    for option in ({}, {FUND_QUOTAS_KEY: True}, {FUND_QUOTAS_KEY: False}):
        ctx = context(
            history=history,
            ranking=ranking,
            holdings={"FFF": Holding("FFF", Decimal(5), Decimal(0), Decimal(100))},
        )
        momentum.TwelveMonthMomentum().next(ctx, {**base, **option})
        orders.append([(i.action, i.ticker, i.quantity) for i in ctx.intents])

    assert orders[0]
    assert orders[0] == orders[1] == orders[2]


# ---------------------------------------------------------------- onde a opção aparece

RULED = [
    StrategyKey.MOVING_AVERAGE_CROSS,
    StrategyKey.RSI,
    StrategyKey.BOLLINGER,
    StrategyKey.VOLUME_BREAKOUT,
    StrategyKey.MARKET_THERMOMETER,
    StrategyKey.MOMENTUM_12M,
    StrategyKey.BUY_AND_HOLD,
    StrategyKey.DIVIDENDS,
    StrategyKey.TARGET_REBALANCE,
]


def test_every_strategy_with_an_asset_rule_has_the_option_on_by_default():
    for key, strategy in STRATEGIES.items():
        specs = [spec for spec in strategy.params if spec.key == FUND_QUOTAS_KEY]
        assert len(specs) == (1 if key in RULED else 0), key
        assert all(spec.default is True and spec.funds_only for spec in specs)


@pytest.mark.parametrize("key", RULED)
def test_the_option_is_kept_only_by_a_personal_account_with_the_expansion(key):
    params: dict[str, StrategyParamValue] = {"cash_pct": 20, FUND_QUOTAS_KEY: False}

    assert catalog.for_account(params, fund=False) == params
    for kept in (
        catalog.for_account(params, fund=True),
        catalog.for_account(params, fund=False, funds_enabled=False),
    ):
        assert kept == {"cash_pct": 20}


def test_the_bot_keeps_the_option_only_in_a_room_with_the_expansion(database):
    params: dict[str, StrategyParamValue] = {
        "asset_rule": "most_traded",
        "tickers": ["AAA"],
        FUND_QUOTAS_KEY: False,
    }
    for funds_enabled in (True, False):
        bot = resolve_bot(
            StrategyKey.MOMENTUM_12M.value,
            params,
            date(2004, 6, 1),
            funds_enabled=funds_enabled,
            government_enabled=False,
        )
        assert (FUND_QUOTAS_KEY in bot.params) is funds_enabled


@pytest.mark.parametrize(
    ("funds_enabled", "for_fund", "shown"),
    [(True, False, True), (False, False, False), (True, True, False)],
)
def test_the_catalog_offers_the_option_where_a_quota_can_be_bought(
    database, funds_enabled, for_fund, shown
):
    infos = catalog.infos(
        date(2004, 6, 1),
        None,
        set(),
        funds_enabled=funds_enabled,
        government_enabled=False,
        for_fund=for_fund,
    )

    ruled = [info for info in infos if info.key in {key.value for key in RULED}]
    assert ruled
    for info in ruled:
        assert (FUND_QUOTAS_KEY in {p.key for p in info.params}) is shown
        assert all((FUND_QUOTAS_KEY in p.params) is shown for p in info.presets)
