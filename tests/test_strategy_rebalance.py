"""Rebalanceamento por meta: aporte dentro dos limites, venda e resgate fora deles, vários alvos e os pisos."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import ROUND_DOWN, Decimal

import pytest

from backend.core.dto.strategy import AllocationViewDTO
from backend.core.enum import StrategyAction
from backend.core.utils import required
from backend.features.strategy import catalog
from backend.features.strategy.allocation import Item, distribute
from backend.features.strategy.context import FixedHolding, Holding
from backend.features.strategy.rebalance import TargetRebalance
from tests.strategy_helpers import closes, context, offer

PARAMS = {
    "targets": [{"ticker": "AAA", "target_pct": 60}],
    "max_deviation": 5,
    "max_imbalance": 8,
    "cash_threshold": 1000,
    "leverage": False,
    "target_debt": 20,
}
PRICE = 100
LIQUID = offer(daily_liquidity=True, name="CDB Liquidez Diária")


def shares(quantity: int) -> dict[str, Holding]:
    return {"AAA": Holding("AAA", Decimal(quantity), Decimal(0), Decimal(100))}


def fixed(
    value: str, *, daily: bool = True, redeemable: str | None = None
) -> FixedHolding:
    return FixedHolding(
        uuid.uuid4(),
        "CDB Liquidez Diária" if daily else "CDB Longo",
        Decimal(value),
        daily,
        Decimal(redeemable or value) if daily else None,
    )


def run(cash: str = "0", params: dict | None = None, **kwargs):
    ctx = context(
        cash=cash,
        history={"AAA": closes([100.0])},
        offers=kwargs.pop("offers", [LIQUID]),
        **kwargs,
    )
    TargetRebalance().next(ctx, params or PARAMS)
    return ctx


def test_the_first_cash_is_split_by_the_target():
    ctx = run(cash="10000")

    buy, invest = ctx.intents
    assert (buy.action, buy.ticker, buy.quantity) == (StrategyAction.BUY, "AAA", 60)
    assert invest.action is StrategyAction.INVEST
    assert invest.asset_uuid == LIQUID.asset_uuid
    assert invest.value == Decimal("4000.00")


def test_within_the_limit_the_cash_goes_to_the_side_below_the_target():
    # Ações em 58% (meta 60%, limite 5 p.p.): R$ 1.000 de caixa levam as duas à meta
    ctx = run(
        cash="1000",
        holdings=shares(58),
        fixed_holdings=[fixed("4200")],
    )

    buy, invest = ctx.intents
    assert (buy.action, buy.quantity) == (StrategyAction.BUY, 8)
    assert invest.value == Decimal("200.00")
    assert buy.reason == invest.reason
    assert buy.reason == (
        "Caixa de R$ 1.000,00 aplicado: R$ 800,00 em AAA e R$ 200,00 no CDB Liquidez Diária"
    )


def test_within_the_limit_nothing_is_sold_even_when_a_side_is_above_the_target():
    # Ações em 63%: dentro do limite, o caixa pequeno vai todo para a renda fixa
    ctx = run(
        cash="100",
        params={**PARAMS, "cash_threshold": 100},
        holdings=shares(63),
        fixed_holdings=[fixed("3700")],
    )

    [invest] = ctx.intents
    assert invest.action is StrategyAction.INVEST
    assert invest.value == Decimal("100.00")


def test_stocks_above_the_limit_are_sold_and_the_money_goes_to_fixed_income():
    # Ações em 70% da carteira contra a meta de 60%
    ctx = run(holdings=shares(70), fixed_holdings=[fixed("3000")])

    sell, invest = ctx.intents
    assert (sell.action, sell.quantity) == (StrategyAction.SELL, 10)
    assert (invest.action, invest.value) == (StrategyAction.INVEST, Decimal("1000.00"))
    assert "70,0%" in sell.reason
    assert "60,0%" in sell.reason


def test_stocks_below_the_limit_are_bought_with_a_redeem_of_daily_liquidity():
    # Ações em 50% da carteira contra a meta de 60%
    ctx = run(holdings=shares(50), fixed_holdings=[fixed("5000")])

    redeem, buy = ctx.intents
    assert (redeem.action, redeem.value) == (StrategyAction.REDEEM, Decimal("1000.00"))
    assert (buy.action, buy.quantity) == (StrategyAction.BUY, 10)


def test_the_redeem_stops_at_what_daily_liquidity_pays_net():
    # O título resgata só R$ 600 líquidos: a compra segue o que o caixa tem
    ctx = run(
        holdings=shares(50),
        fixed_holdings=[fixed("5000", redeemable="600")],
    )

    redeem, buy = ctx.intents
    assert redeem.value == Decimal("600.00")
    assert buy.quantity == 6


def test_what_the_strategy_does_not_manage_stays_put():
    # 80% da carteira estão em outra ação e 20% num título sem liquidez diária
    ctx = context(
        cash="0",
        history={"AAA": closes([100.0]), "OTHER": closes([100.0])},
        holdings={"OTHER": Holding("OTHER", Decimal(80), Decimal(0), Decimal(100))},
        fixed_holdings=[fixed("2000", daily=False)],
        offers=[LIQUID],
    )

    TargetRebalance().next(ctx, PARAMS)

    assert ctx.intents == []


def test_the_part_of_the_asset_held_by_open_orders_is_not_sold():
    ctx = run(
        holdings={"AAA": Holding("AAA", Decimal(70), Decimal(65), Decimal(100))},
        fixed_holdings=[fixed("3000")],
    )

    sell, _ = ctx.intents
    assert sell.quantity == 5


def test_no_orders_when_there_is_no_cash_and_the_split_is_within_the_limit():
    ctx = run(holdings=shares(62), fixed_holdings=[fixed("3800")])
    assert ctx.intents == []


def test_without_a_daily_liquidity_offer_it_only_trades_the_stock_side():
    ctx = run(cash="10000", offers=[])

    [buy] = ctx.intents
    assert buy.action is StrategyAction.BUY


def test_the_offer_with_a_per_player_cap_is_not_used():
    capped = offer(daily_liquidity=True, player_cap="5000")
    ctx = run(cash="10000", offers=[capped])

    assert [i.action for i in ctx.intents] == [StrategyAction.BUY]


def test_the_view_shows_each_side_against_the_target_and_what_it_would_do_today():
    ctx = context(
        cash="0",
        history={"AAA": closes([100.0])},
        holdings=shares(70),
        fixed_holdings=[fixed("3000")],
        offers=[LIQUID],
    )

    view = TargetRebalance().view(ctx, PARAMS)

    assert isinstance(view, AllocationViewDTO)
    stocks, fixed_income = view.items
    assert stocks.label == "AAA"
    assert (stocks.current_pct, stocks.target_pct, stocks.deviation_pp) == (
        Decimal("70.0"),
        Decimal("60.0"),
        Decimal("10.0"),
    )
    assert (fixed_income.current_pct, fixed_income.deviation_pp) == (
        Decimal("30.0"),
        Decimal("-10.0"),
    )
    assert view.limit_pp == 5
    # Desvios de +10 e -10 p.p.: a raiz de 100 + 100 é 14,1
    assert view.imbalance_pp == Decimal("14.1")
    assert view.imbalance_limit_pp == 8
    assert view.has_liquid_offer
    assert len(view.today) == 2


def _targets(*pairs: tuple[str, int]) -> list[dict[str, str | int]]:
    return [{"ticker": t, "target_pct": pct} for t, pct in pairs]


@pytest.mark.parametrize(
    ("params", "field"),
    [
        ({**PARAMS, "max_deviation": 0}, "max_deviation"),
        ({**PARAMS, "max_deviation": 25}, "max_deviation"),
        ({**PARAMS, "max_imbalance": 0}, "max_imbalance"),
        ({**PARAMS, "max_imbalance": 31}, "max_imbalance"),
        ({**PARAMS, "cash_threshold": 0}, "cash_threshold"),
        ({**PARAMS, "cash_threshold": 1_000_001}, "cash_threshold"),
        ({**PARAMS, "cash_threshold": True}, "cash_threshold"),
        ({**PARAMS, "targets": []}, "targets"),
        ({**PARAMS, "targets": _targets(("ZZZ", 60))}, "targets"),
        ({**PARAMS, "targets": _targets(("AAA", 0))}, "targets"),
        ({**PARAMS, "targets": _targets(("AAA", 101))}, "targets"),
        ({**PARAMS, "targets": ["AAA"]}, "targets"),
        ({**PARAMS, "targets": _targets(("AAA", 40), ("AAA", 20))}, "targets"),
        ({**PARAMS, "targets": _targets(("AAA", 60), ("BBB", 41))}, "targets"),
    ],
)
def test_validate_reports_the_field_that_is_out_of_range(params, field):
    assert TargetRebalance.validate(params, {"AAA", "BBB"})[field]


def test_validate_accepts_the_defaults():
    assert TargetRebalance.validate(PARAMS, {"AAA"}) == {}


def test_validate_accepts_targets_that_sum_to_one_hundred():
    full = {**PARAMS, "targets": _targets(("AAA", 60), ("BBB", 40))}
    assert TargetRebalance.validate(full, {"AAA", "BBB"}) == {}


def test_crypto_is_bought_and_sold_in_fractions():
    # Meta 60% com R$ 10.000 a R$ 30.000 a unidade: 0,2 unidade
    ctx = context(
        cash="10000",
        history={"AAA": closes([30000.0])},
        offers=[LIQUID],
        fractional=frozenset({"AAA"}),
    )
    TargetRebalance().next(ctx, PARAMS)
    buy = ctx.intents[0]
    assert (buy.action, buy.quantity) == (StrategyAction.BUY, Decimal("0.2"))

    # 0,5 unidade (R$ 15.000) contra R$ 1.000 em renda fixa: vende até a meta, em fração
    ctx = context(
        cash="0",
        history={"AAA": closes([30000.0])},
        holdings={"AAA": Holding("AAA", Decimal("0.5"), Decimal(0), Decimal(100))},
        fixed_holdings=[fixed("1000")],
        offers=[LIQUID],
        fractional=frozenset({"AAA"}),
    )
    TargetRebalance().next(ctx, PARAMS)
    sell = next(i for i in ctx.intents if i.action is StrategyAction.SELL)
    quantity = required(sell.quantity)
    assert Decimal(0) < quantity < Decimal("0.5")
    assert quantity == quantity.quantize(Decimal("1E-8"))


# ---------------------------------------------------------------- comparação com um alvo


CASH_THRESHOLD = 1000


def single_target_reference(stock: int, fixed_income: int, cash: int) -> Decimal:
    """
    O que a estratégia de um alvo só (meta de 60%, limite de 5 p.p.) fazia: fora do limite
    ações e renda fixa vão à meta da carteira inteira; dentro dele nenhum lado desce, e o
    caixa só se move quando chega ao limiar.
    Devolve quanto as ações crescem (positivo) ou encolhem (negativo).
    """
    target = Decimal("0.6")
    total = Decimal(stock + fixed_income + cash)
    held = stock + fixed_income
    rebalancing = held > 0 and abs(Decimal(stock) / held - target) > Decimal("0.05")
    if rebalancing:
        new_stock = target * total
    elif cash < CASH_THRESHOLD or stock > target * total:
        new_stock = Decimal(stock)
    elif fixed_income > (1 - target) * total:
        new_stock = total - fixed_income
    else:
        new_stock = target * total
    return new_stock - stock


@pytest.mark.parametrize("stock", [0, 3000, 5800, 6300, 7000])
@pytest.mark.parametrize("fixed_income", [0, 3000, 4200, 5000])
@pytest.mark.parametrize("cash", [0, 100, 1000, 10000])
def test_one_target_trades_what_the_single_asset_strategy_did(
    stock, fixed_income, cash
):
    held = (
        {"AAA": Holding("AAA", Decimal(stock // PRICE), Decimal(0), Decimal(100))}
        if stock
        else {}
    )
    ctx = run(
        cash=str(cash),
        holdings=held,
        fixed_holdings=[fixed(str(fixed_income))] if fixed_income else [],
    )

    move = single_target_reference(stock, fixed_income, cash)
    wanted = int(abs(move) // PRICE)
    stock_orders = [
        i for i in ctx.intents if i.action in (StrategyAction.BUY, StrategyAction.SELL)
    ]
    if wanted == 0:
        assert stock_orders == []
        return
    [order] = stock_orders
    assert order.quantity is not None
    assert order.action is (StrategyAction.BUY if move > 0 else StrategyAction.SELL)
    if move < 0:
        assert order.quantity == wanted
    else:
        # A compra segue o que o caixa e o resgate da renda fixa pagam
        assert 0 < order.quantity <= wanted


# ---------------------------------------------------------------- vários alvos

THREE = {
    "targets": _targets(("AAA", 40), ("BBB", 20), ("CCC", 10)),
    "max_deviation": 5,
    "max_imbalance": 8,
    "cash_threshold": 1000,
    "leverage": False,
    "target_debt": 20,
}
FLAT = {ticker: closes([100.0]) for ticker in ("AAA", "BBB", "CCC", "DDD")}


def stakes(**shares_by_ticker: int) -> dict[str, Holding]:
    return {
        ticker: Holding(ticker, Decimal(size), Decimal(0), Decimal(100))
        for ticker, size in shares_by_ticker.items()
    }


def run_three(
    *,
    holdings: dict[str, Holding],
    fixed_value: str,
    cash: str = "0",
    params: dict | None = None,
):
    ctx = context(
        cash=cash,
        history=FLAT,
        holdings=holdings,
        fixed_holdings=[fixed(fixed_value)],
        offers=[LIQUID],
    )
    TargetRebalance().next(ctx, params or THREE)
    return ctx


def test_three_targets_split_the_first_cash_by_the_targets():
    ctx = context(cash="10000", history=FLAT, offers=[LIQUID])
    TargetRebalance().next(ctx, THREE)

    *buys, invest = ctx.intents
    assert [(b.ticker, b.quantity) for b in buys] == [
        ("AAA", 40),
        ("BBB", 20),
        ("CCC", 10),
    ]
    # A renda fixa fica com o que sobra até 100%: 30%
    assert invest.value == Decimal("3000.00")


def test_within_the_limits_the_cash_goes_to_the_item_below_its_target():
    # AAA 40%, BBB 15%, CCC 10%, renda fixa 35%: BBB está 5 p.p. abaixo, dentro dos limites;
    # o caixa enche o mais abaixo da meta até empatar com o segundo, e AAA fica sem ordem
    ctx = run_three(
        cash="500",
        holdings=stakes(AAA=40, BBB=15, CCC=10),
        fixed_value="3500",
        params={**THREE, "cash_threshold": 500},
    )

    [buy] = ctx.intents
    assert (buy.action, buy.ticker, buy.quantity) == (StrategyAction.BUY, "BBB", 4)
    assert buy.reason == "Caixa de R$ 400,00 aplicado: R$ 400,00 em BBB"


# Carteira de R$ 10.000 com desvios de +4 (AAA), +3 (BBB), -2 (CCC) e -5 (renda fixa):
# nenhum passa de 5 p.p., e o desbalanceamento é a raiz de 16+9+4+25, perto de 7,3 p.p.
IMBALANCED = {"holdings": stakes(AAA=44, BBB=23, CCC=8), "fixed_value": "2500"}


def test_the_imbalance_below_its_limit_trades_nothing():
    assert run_three(**IMBALANCED).intents == []


def test_the_imbalance_past_its_limit_sends_the_whole_portfolio_to_the_targets():
    ctx = run_three(**IMBALANCED, params={**THREE, "max_imbalance": 7})

    # Vende antes de comprar: AAA e BBB cedem, CCC e a renda fixa recebem
    assert [i.action for i in ctx.intents] == [
        StrategyAction.SELL,
        StrategyAction.SELL,
        StrategyAction.BUY,
        StrategyAction.INVEST,
    ]
    sell_a, sell_b, buy_c, invest = ctx.intents
    assert (sell_a.ticker, sell_a.quantity) == ("AAA", 4)
    assert (sell_b.ticker, sell_b.quantity) == ("BBB", 3)
    assert (buy_c.ticker, buy_c.quantity) == ("CCC", 2)
    assert invest.value == Decimal("500.00")
    assert "desbalanceada" in sell_a.reason


def test_an_item_past_its_deviation_limit_sends_the_whole_portfolio_back():
    # AAA em 47% contra 40%: 7 p.p. acima do limite de 5
    ctx = run_three(holdings=stakes(AAA=47, BBB=20, CCC=10), fixed_value="2300")

    first = ctx.intents[0]
    assert (first.action, first.ticker) == (StrategyAction.SELL, "AAA")
    assert "47,0%" in first.reason


def test_a_stock_outside_the_list_is_neither_counted_nor_sold():
    ctx = run_three(
        holdings={**IMBALANCED["holdings"], **stakes(DDD=50)},
        fixed_value="2500",
        params={**THREE, "max_imbalance": 7},
    )

    traded = [(i.ticker, i.quantity) for i in ctx.intents if i.ticker]
    assert traded == [("AAA", 4), ("BBB", 3), ("CCC", 2)]


def test_the_view_lists_one_row_per_target_and_the_imbalance():
    ctx = context(
        cash="0",
        history=FLAT,
        holdings=IMBALANCED["holdings"],
        fixed_holdings=[fixed("2500")],
        offers=[LIQUID],
    )

    view = TargetRebalance().view(ctx, THREE)

    assert isinstance(view, AllocationViewDTO)
    assert [item.label for item in view.items] == ["AAA", "BBB", "CCC", "Renda fixa"]
    assert [item.target_pct for item in view.items] == [
        Decimal("40.0"),
        Decimal("20.0"),
        Decimal("10.0"),
        Decimal("30.0"),
    ]
    assert view.imbalance_pp == Decimal("7.3")
    assert view.imbalance_limit_pp == 8
    assert view.limit_pp == 5


# ---------------------------------------------------------------- limiar do caixa parado


def test_cash_below_the_threshold_is_left_alone_and_leaves_no_line():
    # Ações em 58%, dentro dos limites: R$ 999,99 de caixa ficam parados
    ctx = run(cash="999.99", holdings=shares(58), fixed_holdings=[fixed("4200")])

    assert ctx.intents == []


def test_cash_exactly_at_the_threshold_is_applied():
    ctx = run(cash="1000", holdings=shares(58), fixed_holdings=[fixed("4200")])

    assert [i.action for i in ctx.intents] == [
        StrategyAction.BUY,
        StrategyAction.INVEST,
    ]


def test_the_threshold_decides_how_much_cash_waits():
    held = {"holdings": shares(58), "fixed_holdings": [fixed("4200")]}

    assert run(cash="500", params={**PARAMS, "cash_threshold": 500}, **held).intents
    assert not run(cash="499", params={**PARAMS, "cash_threshold": 500}, **held).intents


def test_the_split_of_the_cash_is_the_one_distribute_computes():
    holdings = stakes(AAA=40, BBB=15, CCC=10)
    ctx = run_three(cash="3000", holdings=holdings, fixed_value="3500")

    items = [
        Item(value=Decimal(4000), target=Decimal("0.4"), floor=Decimal(4000)),
        Item(value=Decimal(1500), target=Decimal("0.2"), floor=Decimal(1500)),
        Item(value=Decimal(1000), target=Decimal("0.1"), floor=Decimal(1000)),
        Item(value=Decimal(3500), target=Decimal("0.3"), floor=Decimal(3500)),
    ]
    values = distribute(items, Decimal(3000))
    wanted = [new - item.value for item, new in zip(items, values, strict=True)]

    *buys, invest = ctx.intents
    spent = {b.ticker: required(b.quantity) * PRICE for b in buys}
    for ticker, move in zip(("AAA", "BBB", "CCC"), wanted, strict=False):
        assert spent.get(ticker, 0) == int(move // PRICE) * PRICE
    assert invest.value == wanted[-1].quantize(Decimal("0.01"), ROUND_DOWN)


def test_every_order_of_one_application_carries_the_same_reason_with_total_and_split():
    ctx = run_three(
        cash="10000",
        holdings={},
        fixed_value="0",
        params={**THREE, "max_deviation": 20},
    )

    assert len(ctx.intents) == 4
    assert {i.reason for i in ctx.intents} == {
        "Caixa de R$ 10.000,00 aplicado: R$ 4.000,00 em AAA, R$ 2.000,00 em BBB, "
        "R$ 1.000,00 em CCC e R$ 3.000,00 no CDB Liquidez Diária"
    }


def test_the_shared_reason_adds_up_only_what_the_orders_plan_to_spend():
    # Sem renda fixa à venda, o total é só o que a compra gasta
    ctx = context(
        cash="2000",
        history={"AAA": closes([100.0])},
        holdings=shares(0),
        offers=[],
    )
    TargetRebalance().next(
        ctx, {**PARAMS, "targets": [{"ticker": "AAA", "target_pct": 100}]}
    )

    [buy] = ctx.intents
    assert buy.quantity == 20
    assert buy.reason == "Caixa de R$ 2.000,00 aplicado: R$ 2.000,00 em AAA"


def test_an_item_whose_share_does_not_buy_one_unit_stays_in_cash():
    # BBB custa R$ 5.000 e a parte dele no caixa é R$ 1.000: fica sem ordem
    ctx = context(
        cash="5000",
        history={"AAA": closes([100.0]), "BBB": closes([5000.0])},
        offers=[LIQUID],
    )
    params = {
        **PARAMS,
        "targets": _targets(("AAA", 40), ("BBB", 20)),
        "max_deviation": 20,
    }
    TargetRebalance().next(ctx, params)

    assert [i.ticker for i in ctx.intents if i.action is StrategyAction.BUY] == ["AAA"]
    assert "BBB" not in ctx.intents[0].reason


def test_the_breach_rebalance_ignores_the_threshold_and_keeps_its_own_reasons():
    # Ações em 70% e R$ 100 de caixa, bem abaixo do limiar: o limite estourado leva tudo
    ctx = run(cash="100", holdings=shares(70), fixed_holdings=[fixed("3000")])

    sell, invest = ctx.intents
    assert sell.action is StrategyAction.SELL
    assert "70,0%" in sell.reason
    assert invest.reason != sell.reason
    assert "aplicou" in invest.reason


def test_the_view_shows_the_application_as_one_line():
    ctx = context(
        cash="3000",
        history=FLAT,
        holdings=stakes(AAA=40, BBB=15, CCC=10),
        fixed_holdings=[fixed("3500")],
        offers=[LIQUID],
    )

    view = TargetRebalance().view(ctx, THREE)

    assert isinstance(view, AllocationViewDTO)
    assert len(view.today) == 1
    assert view.today[0].startswith("Caixa de R$ 3.000,00 aplicado")


def test_params_saved_before_the_threshold_get_the_default():
    saved = {k: v for k, v in PARAMS.items() if k != "cash_threshold"}
    resolved = catalog.with_defaults(
        TargetRebalance, saved, date(2024, 1, 2), None, {"AAA"}
    )

    assert resolved["cash_threshold"] == 1000
