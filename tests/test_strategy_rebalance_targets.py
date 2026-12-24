"""Rebalanceamento por meta: alvos de Tesouro, conta em dólar, CDI e ações pela regra, e a validação deles."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import ROUND_DOWN, Decimal

import pytest

from backend.core.dto.fixed_income_asset import FixedIncomeOfferDTO
from backend.core.enum import (
    AssetRule,
    FixedIncomeType,
    RateIndexType,
    StrategyAction,
)
from backend.features.strategy.context import FixedHolding, Holding
from backend.features.strategy.rebalance import TargetRebalance
from tests.strategy_helpers import closes, context, offer

BASE = {
    "max_deviation": 5,
    "max_imbalance": 8,
    "cash_threshold": 1000,
    "leverage": False,
    "target_debt": 20,
}
LIQUID = offer(daily_liquidity=True, name="CDB Liquidez Diária")


def params(*targets: dict, **changes: object) -> dict:
    return {**BASE, "targets": list(targets), **changes}


def treasury(
    index: RateIndexType, maturity: date, name: str | None = None
) -> FixedIncomeOfferDTO:
    return offer(
        rate_index=index,
        name=name or f"Tesouro {index.value} {maturity.year}",
    ).model_copy(
        update={
            "investment_type": FixedIncomeType.TESOURO_DIRETO,
            "maturity_date": maturity,
            "daily_liquidity": False,
        }
    )


def dollar_account(iof: str = "0.0038") -> FixedIncomeOfferDTO:
    return offer(
        rate_index=RateIndexType.FED_FUNDS, name="Conta em dólar", daily_liquidity=True
    ).model_copy(
        update={
            "investment_type": FixedIncomeType.DOLLAR_ACCOUNT,
            "fx_iof_rate": Decimal(iof),
            "fx_rate": Decimal(5),
        }
    )


def treasury_holding(
    index: RateIndexType, maturity: date, value: str, net: str | None = None
) -> FixedHolding:
    return FixedHolding(
        uuid.uuid4(),
        f"Tesouro {maturity.year}",
        Decimal(value),
        False,
        None,
        investment_type=FixedIncomeType.TESOURO_DIRETO,
        rate_index=index,
        maturity_date=maturity,
        sale_net=Decimal(net or value),
    )


def liquid_holding(value: str) -> FixedHolding:
    return FixedHolding(
        uuid.uuid4(),
        "CDB Liquidez Diária",
        Decimal(value),
        True,
        Decimal(value),
        investment_type=FixedIncomeType.CDB,
        rate_index=RateIndexType.CDI,
        sale_net=Decimal(value),
    )


def stock(ticker: str, quantity: int) -> Holding:
    return Holding(ticker, Decimal(quantity), Decimal(0), Decimal(100))


class FakeRanking:
    """Lista da regra por mês: (ano, mês) -> tickers do primeiro ao último."""

    def __init__(self, lists: dict[tuple[int, int], list[str]]):
        self.lists = lists

    def ranked(self, rule: AssetRule, day: date) -> list[str]:
        return self.lists.get((day.year, day.month), [])

    def first_ranked(self, rule: AssetRule, since: date, day: date) -> list[str]:
        return []


def run(
    cash: str,
    strategy_params: dict,
    *,
    offers: list[FixedIncomeOfferDTO] | None = None,
    tickers: tuple[str, ...] = ("AAA",),
    **kwargs: object,
):
    ctx = context(
        cash=cash,
        history={ticker: closes([100.0]) for ticker in tickers},
        offers=[LIQUID] if offers is None else offers,
        **kwargs,  # type: ignore[arg-type]
    )
    TargetRebalance().next(ctx, strategy_params)
    return ctx


SHORT = date(2005, 1, 3)
LONG = date(2008, 1, 2)
FAR = date(2012, 1, 2)


def test_targets_without_a_kind_are_stocks():
    ctx = run("10000", params({"ticker": "AAA", "target_pct": 60}))

    buy, invest = ctx.intents
    assert (buy.action, buy.ticker, buy.quantity) == (StrategyAction.BUY, "AAA", 60)
    assert (invest.action, invest.value) == (StrategyAction.INVEST, Decimal("4000.00"))


def test_the_prefixed_treasury_buys_the_longest_maturity_of_the_day():
    longest = treasury(RateIndexType.PREFIXADO, FAR)
    ctx = run(
        "10000",
        params({"kind": "treasury_prefixed", "target_pct": 40}),
        offers=[
            LIQUID,
            treasury(RateIndexType.PREFIXADO, SHORT),
            longest,
            treasury(RateIndexType.PREFIXADO, LONG),
            treasury(RateIndexType.IPCA, date(2040, 1, 2)),
        ],
    )

    bought, rest = ctx.intents
    assert (bought.action, bought.asset_uuid) == (
        StrategyAction.INVEST,
        longest.asset_uuid,
    )
    assert bought.value == Decimal("4000.00")
    assert (rest.asset_uuid, rest.value) == (LIQUID.asset_uuid, Decimal("6000.00"))


def test_the_ipca_treasury_buys_only_ipca_bonds():
    ipca = treasury(RateIndexType.IPCA, LONG)
    ctx = run(
        "10000",
        params({"kind": "treasury_ipca", "target_pct": 30}),
        offers=[LIQUID, treasury(RateIndexType.PREFIXADO, FAR), ipca],
    )

    bought, rest = ctx.intents
    assert bought.asset_uuid == ipca.asset_uuid
    assert bought.value == Decimal("3000.00")
    assert rest.asset_uuid == LIQUID.asset_uuid


def test_the_selic_treasury_buys_up_to_its_goal_and_sells_what_passes_it():
    selic = treasury(RateIndexType.SELIC, LONG)
    offers = [LIQUID, treasury(RateIndexType.PREFIXADO, FAR), selic]
    goal = params({"kind": "treasury_selic", "target_pct": 40})

    bought, rest = run("10000", goal, offers=offers).intents
    assert (bought.asset_uuid, bought.value) == (selic.asset_uuid, Decimal("4000.00"))
    assert (rest.asset_uuid, rest.value) == (LIQUID.asset_uuid, Decimal("6000.00"))

    held = treasury_holding(RateIndexType.SELIC, LONG, "6000")
    ctx = run("4000", goal, offers=offers, fixed_holdings=[held])
    sold = next(i for i in ctx.intents if i.action is StrategyAction.REDEEM)
    assert (sold.asset_uuid, sold.value) == (held.asset_uuid, Decimal("2000.00"))


def test_the_dollar_account_pays_the_exchange_tax_out_of_what_it_invests():
    account = dollar_account()
    ctx = run(
        "10000",
        params({"kind": "dollar_account", "target_pct": 25}),
        offers=[LIQUID, account],
    )

    bought, rest = ctx.intents
    assert bought.asset_uuid == account.asset_uuid
    # Para a posição chegar a R$ 2.500 depois do IOF, aplica-se um pouco mais
    expected = (Decimal(2500) / (1 - Decimal("0.0038"))).quantize(
        Decimal("0.01"), ROUND_DOWN
    )
    assert bought.value == expected
    assert rest.asset_uuid == LIQUID.asset_uuid
    assert rest.value == Decimal(10000) - expected


def test_the_daily_cdi_target_adds_its_goal_to_what_is_left():
    ctx = run(
        "10000",
        params(
            {"ticker": "AAA", "target_pct": 60},
            {"kind": "daily_cdi", "target_pct": 10},
        ),
    )

    buy, invest = ctx.intents
    assert buy.quantity == 60
    assert invest.value == Decimal("4000.00")


@pytest.mark.parametrize(
    "kind", ["treasury_selic", "treasury_prefixed", "dollar_account"]
)
def test_a_missing_instrument_sends_its_goal_to_daily_liquidity(kind: str):
    ctx = run(
        "10000",
        params({"kind": kind, "target_pct": 30}),
        offers=[LIQUID],
    )

    [invest] = ctx.intents
    assert (invest.action, invest.asset_uuid) == (
        StrategyAction.INVEST,
        LIQUID.asset_uuid,
    )
    assert invest.value == Decimal("10000.00")


def test_a_target_in_stock_keeps_the_part_of_a_missing_instrument_in_the_rest():
    ctx = run(
        "10000",
        params(
            {"ticker": "AAA", "target_pct": 50},
            {"kind": "treasury_ipca", "target_pct": 20},
        ),
    )

    buy, invest = ctx.intents
    assert buy.quantity == 50
    assert invest.value == Decimal("5000.00")


def test_the_treasury_above_its_goal_sells_the_shortest_maturity_first():
    short = treasury_holding(RateIndexType.PREFIXADO, SHORT, "3000", net="2970")
    long = treasury_holding(RateIndexType.PREFIXADO, LONG, "3000", net="2970")
    ctx = run(
        "0",
        params({"kind": "treasury_prefixed", "target_pct": 20}),
        offers=[LIQUID, treasury(RateIndexType.PREFIXADO, FAR)],
        fixed_holdings=[long, liquid_holding("4000"), short],
    )

    first, second, invest = ctx.intents
    assert (first.action, first.asset_uuid, first.value) == (
        StrategyAction.REDEEM,
        short.asset_uuid,
        Decimal("3000.00"),
    )
    assert (second.action, second.asset_uuid, second.value) == (
        StrategyAction.REDEEM,
        long.asset_uuid,
        Decimal("1000.00"),
    )
    # Volta ao caixa o líquido estimado de cada venda: 2970 + 990
    assert (invest.action, invest.value) == (StrategyAction.INVEST, Decimal("3960.00"))


def test_the_treasury_counts_the_bonds_of_its_index_only():
    ipca = treasury_holding(RateIndexType.IPCA, LONG, "2000")
    prefixed = treasury_holding(RateIndexType.PREFIXADO, LONG, "2000")
    ctx = run(
        "0",
        params({"kind": "treasury_prefixed", "target_pct": 10}),
        offers=[LIQUID],
        fixed_holdings=[ipca, prefixed, liquid_holding("6000")],
    )

    redeems = [i for i in ctx.intents if i.action is StrategyAction.REDEEM]
    assert [r.asset_uuid for r in redeems] == [prefixed.asset_uuid]


def test_the_dollar_account_above_its_goal_is_redeemed():
    account = dollar_account()
    held = FixedHolding(
        uuid.uuid4(),
        "Conta em dólar",
        Decimal(4000),
        True,
        Decimal(3990),
        investment_type=FixedIncomeType.DOLLAR_ACCOUNT,
        rate_index=RateIndexType.FED_FUNDS,
        sale_net=Decimal(3990),
    )
    ctx = run(
        "0",
        params({"kind": "dollar_account", "target_pct": 20}),
        offers=[LIQUID, account],
        fixed_holdings=[held, liquid_holding("6000")],
    )

    redeem = ctx.intents[0]
    assert (redeem.action, redeem.asset_uuid) == (
        StrategyAction.REDEEM,
        held.asset_uuid,
    )
    assert redeem.value == Decimal("2000.00")


def test_a_treasury_below_the_goal_is_bought_with_a_redeem_of_daily_liquidity():
    bond = treasury(RateIndexType.PREFIXADO, FAR)
    liquid = liquid_holding("10000")
    ctx = run(
        "0",
        params({"kind": "treasury_prefixed", "target_pct": 30}),
        offers=[LIQUID, bond],
        fixed_holdings=[liquid],
    )

    redeem, invest = ctx.intents
    assert (redeem.action, redeem.asset_uuid) == (
        StrategyAction.REDEEM,
        liquid.asset_uuid,
    )
    assert redeem.value == Decimal("3000.00")
    assert (invest.action, invest.asset_uuid) == (
        StrategyAction.INVEST,
        bond.asset_uuid,
    )
    assert invest.value == Decimal("3000.00")


def rule_target(pct: int, count: int = 3, rule: str = "most_traded") -> dict:
    return {"kind": "rule_stocks", "rule": rule, "count": count, "target_pct": pct}


RULE_TICKERS = ("AAA", "BBB", "CCC", "DDD")
MONTHLY = FakeRanking(
    {
        (2004, 6): ["AAA", "BBB", "CCC", "DDD"],
        (2004, 5): ["DDD", "AAA", "BBB", "CCC"],
    }
)


def test_the_rule_stocks_split_the_goal_in_equal_parts():
    ctx = run(
        "10000",
        params(rule_target(60)),
        tickers=RULE_TICKERS,
        ranking=MONTHLY,
    )

    bought = {i.ticker: i.quantity for i in ctx.intents if i.ticker}
    # 60% da carteira em três ações são R$ 2.000 em cada
    assert bought == {"AAA": 20, "BBB": 20, "CCC": 20}
    [invest] = [i for i in ctx.intents if i.action is StrategyAction.INVEST]
    assert invest.value == Decimal("4000.00")


def test_the_stock_that_leaves_the_rule_list_is_sold():
    ctx = run(
        "10000",
        params(rule_target(60)),
        tickers=RULE_TICKERS,
        holdings={"DDD": stock("DDD", 10)},
        ranking=MONTHLY,
    )

    [sell] = [i for i in ctx.intents if i.action is StrategyAction.SELL]
    assert (sell.ticker, sell.quantity) == ("DDD", 10)


def test_the_rule_stocks_above_the_limit_sell_the_excess_and_buy_the_lagging_one():
    ctx = run(
        "0",
        params(rule_target(60)),
        tickers=RULE_TICKERS,
        holdings={"AAA": stock("AAA", 60), "BBB": stock("BBB", 20)},
        fixed_holdings=[liquid_holding("2000")],
        ranking=MONTHLY,
    )

    sell, buy, invest = ctx.intents
    assert (sell.action, sell.ticker, sell.quantity) == (StrategyAction.SELL, "AAA", 40)
    assert (buy.action, buy.ticker, buy.quantity) == (StrategyAction.BUY, "CCC", 20)
    assert (invest.action, invest.value) == (StrategyAction.INVEST, Decimal("2000.00"))


def test_the_rule_waits_in_daily_liquidity_while_the_list_is_empty():
    ctx = run(
        "10000",
        params(rule_target(60)),
        tickers=("AAA",),
        ranking=FakeRanking({}),
    )

    [invest] = ctx.intents
    assert (invest.asset_uuid, invest.value) == (LIQUID.asset_uuid, Decimal("10000.00"))


def test_a_stock_target_keeps_its_own_goal_when_the_rule_lists_it_too():
    ctx = run(
        "10000",
        params({"ticker": "AAA", "target_pct": 40}, rule_target(40)),
        tickers=RULE_TICKERS,
        ranking=MONTHLY,
    )

    bought = {i.ticker: i.quantity for i in ctx.intents if i.ticker}
    # AAA tem o alvo próprio; a regra divide os 40% entre as demais da lista
    assert bought == {"AAA": 40, "BBB": 20, "CCC": 20}


def test_the_debt_finances_only_the_variable_income():
    ctx = context(
        cash="0",
        history={"AAA": closes([100.0])},
        holdings={"AAA": stock("AAA", 70)},
        fixed_holdings=[liquid_holding("3000")],
        offers=[LIQUID, treasury(RateIndexType.PREFIXADO, FAR)],
        debt="2000",
    )
    strategy_params = params(
        {"ticker": "AAA", "target_pct": 50},
        {"kind": "treasury_prefixed", "target_pct": 20},
        leverage=True,
    )

    view = TargetRebalance().view(ctx, strategy_params)

    goals = {item.label: item.target_pct for item in view.items}  # type: ignore[union-attr]
    # Patrimônio de R$ 10.000 com R$ 2.000 de dívida: 50% de R$ 8.000 mais a dívida são
    # R$ 6.000 em ações; o Tesouro fica com 20% dos R$ 8.000 próprios
    assert goals == {
        "AAA": Decimal("60.0"),
        "Tesouro prefixado": Decimal("16.0"),
        "Renda fixa": Decimal("24.0"),
    }


def test_the_allocation_view_names_each_target_in_plain_portuguese():
    ctx = context(
        cash="10000",
        history={"AAA": closes([100.0]), "BBB": closes([100.0])},
        offers=[LIQUID, dollar_account(), treasury(RateIndexType.IPCA, LONG)],
        ranking=MONTHLY,
    )
    strategy_params = params(
        {"ticker": "AAA", "target_pct": 20},
        rule_target(20),
        {"kind": "treasury_ipca", "target_pct": 20},
        {"kind": "dollar_account", "target_pct": 20},
    )

    view = TargetRebalance().view(ctx, strategy_params)

    labels = [item.label for item in view.items]  # type: ignore[union-attr]
    assert labels == [
        "AAA",
        "Ações pela regra: mais negociadas, 3",
        "Tesouro IPCA+",
        "Conta em dólar",
        "Renda fixa",
    ]


def test_the_permanent_portfolio_target_splits_four_ways_on_the_first_day():
    bond = treasury(RateIndexType.PREFIXADO, FAR)
    account = dollar_account()
    ctx = run(
        "20000",
        params(
            rule_target(25),
            {"kind": "treasury_prefixed", "target_pct": 25},
            {"kind": "daily_cdi", "target_pct": 25},
            {"kind": "dollar_account", "target_pct": 25},
            max_deviation=20,
            max_imbalance=30,
        ),
        offers=[LIQUID, bond, account],
        tickers=RULE_TICKERS,
        ranking=MONTHLY,
    )

    bought = {i.ticker: i.quantity for i in ctx.intents if i.ticker}
    invested = {
        i.asset_uuid: i.value for i in ctx.intents if i.action is StrategyAction.INVEST
    }
    assert bought == {"AAA": 16, "BBB": 16, "CCC": 16}
    assert invested[bond.asset_uuid] == Decimal("5000.00")
    assert invested[LIQUID.asset_uuid] == Decimal("5000.00")
    # A conta em dólar recebe um pouco mais para cobrir o IOF
    assert (invested[account.asset_uuid] or Decimal(0)) > Decimal("5000.00")


KNOWN = {"AAA", "BBB"}


@pytest.mark.parametrize(
    ("targets", "message"),
    [
        (
            [rule_target(20), rule_target(20, rule="top_return")],
            "Ações pela regra aparece uma só vez",
        ),
        (
            [{"kind": "treasury_prefixed", "target_pct": 20}] * 2,
            "Tesouro prefixado aparece uma só vez",
        ),
        ([{"kind": "bitcoin", "target_pct": 20}], "lista de alvos"),
        (
            [{"kind": "dollar_account", "ticker": "AAA", "target_pct": 20}],
            "Conta em dólar não tem ação",
        ),
        (
            [{"kind": "treasury_ipca", "rule": "most_traded", "target_pct": 20}],
            "Só as ações pela regra têm regra",
        ),
        (
            [
                {"ticker": "AAA", "target_pct": 60},
                {"kind": "daily_cdi", "target_pct": 50},
            ],
            "somam 110%",
        ),
        (
            [{"kind": "rule_stocks", "target_pct": 20}],
            "regra válida",
        ),
        (
            [{"kind": "rule_stocks", "rule": "custom", "count": 5, "target_pct": 20}],
            "regra válida",
        ),
        (
            [
                {
                    "kind": "rule_stocks",
                    "rule": "most_traded",
                    "count": 0,
                    "target_pct": 20,
                }
            ],
            "tamanho da lista",
        ),
        ([{"ticker": "ZZZ", "target_pct": 20}], "Ação desconhecida"),
    ],
)
def test_validate_refuses_invalid_targets_with_a_message_in_portuguese(
    targets: list[dict], message: str
):
    errors = TargetRebalance.validate(params(*targets), KNOWN)

    assert message in errors["targets"]


def test_validate_accepts_every_kind_of_target():
    full = params(
        {"ticker": "AAA", "target_pct": 20},
        rule_target(20),
        {"kind": "treasury_selic", "target_pct": 10},
        {"kind": "treasury_prefixed", "target_pct": 10},
        {"kind": "treasury_ipca", "target_pct": 10},
        {"kind": "dollar_account", "target_pct": 10},
        {"kind": "daily_cdi", "target_pct": 10},
    )

    assert TargetRebalance.validate(full, KNOWN) == {}
