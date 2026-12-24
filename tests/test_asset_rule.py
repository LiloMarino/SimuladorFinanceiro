"""A regra que escolhe as ações do automático: a lista de cada regra, a troca do mês e a Lista própria."""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import numpy as np
import pandas as pd
import pytest

from backend.core.dto.strategy import StrategyParamValue
from backend.core.enum import AssetClass, AssetRule, StrategyAction
from backend.features.strategy import catalog
from backend.features.strategy.asset_ranking import AssetRanking
from backend.features.strategy.asset_rule import asset_list, sell_leaving
from backend.features.strategy.buy_and_hold import BuyAndHold
from backend.features.strategy.context import Holding, QuotaLiquidity
from backend.features.strategy.momentum import TwelveMonthMomentum
from backend.features.strategy.moving_average import MovingAverageCross
from backend.features.strategy.rsi import RelativeStrength
from backend.features.variable_income.dividends import month_start
from tests.strategy_helpers import TODAY, closes, context

CUTOFF = date(2004, 5, 31)
SESSIONS = 300
# O primeiro dia do mês da lista: os pregões dele em diante ficam de fora
JUNE = date(2004, 6, 1)


def path(sessions: int, total_return: float, wiggle: float) -> np.ndarray:
    """Fechamentos que terminam perto de 100 e rendem `total_return` a cada 252 pregões, com vaivém de `wiggle` nos dias ímpares."""
    index = np.arange(sessions)
    trend = 100 * (1 + total_return) ** ((index - (sessions - 1)) / 252)
    return trend * np.where(index % 2 == 1, 1 + wiggle, 1.0)


# ticker: classe, setor, pregões, retorno em 12 meses, vaivém diário, volume
UNIVERSE: dict[str, tuple[AssetClass, str, int, float, float, int]] = {
    "AAA": (AssetClass.STOCK, "Bancos", SESSIONS, 0.10, 0.03, 900),
    "BBB": (AssetClass.STOCK, "Bancos", SESSIONS, 0.60, 0.005, 500),
    "CCC": (AssetClass.STOCK, "Energia", SESSIONS, -0.20, 0.01, 700),
    # Menos de um ano de histórico
    "DDD": (AssetClass.STOCK, "Varejo", 100, 2.00, 0.001, 300),
    "EEE": (AssetClass.STOCK, "Varejo", SESSIONS, 0.50, 0.02, 100),
    "FFF": (AssetClass.STOCK, "Energia", SESSIONS, 0.0, 0.025, 90),
    # Cópia da EEE: empata em todo critério
    "GGG": (AssetClass.STOCK, "Varejo", SESSIONS, 0.50, 0.02, 100),
    # Maior em tudo, mas cripto nunca entra
    "CRY": (AssetClass.CRYPTO, "Cripto", SESSIONS, 5.0, 0.0001, 10_000),
    # Cota de gestora: entra nas regras, e é a maior em volume, alta e calma
    "FND": (AssetClass.FUND, "Fundos", SESSIONS, 5.0, 0.0001, 10_000),
    # Fundo imobiliário, ETF e BDR também ficam de fora das regras
    "FII": (AssetClass.FII, "Fundos", SESSIONS, 3.0, 0.0001, 10_000),
    "ETF": (AssetClass.ETF, "Fundos", SESSIONS, 3.0, 0.0001, 10_000),
    "BDR": (AssetClass.BDR, "Fundos", SESSIONS, 3.0, 0.0001, 10_000),
}
# Provento por ação nos últimos 12 meses
PAID = {
    "AAA": 5.0,
    "CCC": 3.0,
    "DDD": 10.0,
    "EEE": 4.0,
    "GGG": 4.0,
    "CRY": 50.0,
    # Rendimento de 30%: o maior de todos, e mesmo assim fica fora
    "FII": 30.0,
}


class FakeHistory:
    """O histórico do mês: cada ativo termina em 31/05 e ganha pregões de junho que nenhuma lista pode ler."""

    def __init__(self, leaked: str | None = None) -> None:
        self.series: dict[str, tuple[list[date], np.ndarray, np.ndarray]] = {}
        for ticker, (_, _, sessions, ret, wiggle, volume) in UNIVERSE.items():
            days = [
                d.date()
                for d in pd.bdate_range(end=pd.Timestamp(CUTOFF), periods=sessions)
            ]
            close, vol = path(sessions, ret, wiggle), np.full(sessions, float(volume))
            if ticker == leaked:
                # Pregões de junho que valeriam tudo, se a lista os lesse
                days = [
                    *days,
                    *(
                        d.date()
                        for d in pd.bdate_range(start=pd.Timestamp(JUNE), periods=5)
                    ),
                ]
                close = np.append(close, np.full(5, 1_000_000.0))
                vol = np.append(vol, np.full(5, 1e9))
            self.series[ticker] = (days, close, vol)

    def tape(self, ticker: str, today: date, days: int):
        dates, close, volume = self.series[ticker]
        end = bisect_right(dates, today)
        start = max(0, end - days)
        return close[start:end], volume[start:end]


def fake_engine(
    paid: dict[str, float] = PAID, listed_on: date | None = date(2003, 1, 2)
) -> Any:
    """O motor que as regras leem: o provento de 12 meses por ativo e o dia da listagem das cotas."""
    ids = {ticker: n for n, ticker in enumerate(UNIVERSE, start=1)}
    per_share = {ids[ticker]: Decimal(str(value)) for ticker, value in paid.items()}
    return SimpleNamespace(
        stocks={
            ticker: SimpleNamespace(asset_class=spec[0], id=ids[ticker])
            for ticker, spec in UNIVERSE.items()
        },
        classification={
            ticker: SimpleNamespace(sector=spec[1]) for ticker, spec in UNIVERSE.items()
        },
        dividends_per_share=lambda today: per_share,
        quota_records=SimpleNamespace(listed_on=lambda ticker: listed_on),
    )


@pytest.fixture
def ranking() -> AssetRanking:
    return AssetRanking(fake_engine(), cast(Any, FakeHistory()))


def test_most_traded_orders_by_financial_volume_and_breaks_ties_by_ticker(ranking):
    # Volume financeiro: AAA 90.000, CCC 70.000, BBB 50.000, DDD 30.000, EEE = GGG, FFF
    assert ranking.ranked(AssetRule.MOST_TRADED, JUNE) == [
        "FND",
        "AAA",
        "CCC",
        "BBB",
        "DDD",
        "EEE",
        "GGG",
        "FFF",
    ]


def test_top_return_leaves_out_what_has_less_than_a_year_of_history(ranking):
    # DDD sobe 200% mas só tem 100 pregões; EEE e GGG empatam em +50%
    assert ranking.ranked(AssetRule.TOP_RETURN, JUNE) == [
        "FND",
        "BBB",
        "EEE",
        "GGG",
        "AAA",
        "FFF",
        "CCC",
    ]


def test_low_volatility_puts_the_calmest_first_and_skips_the_short_history(ranking):
    # Oscilação diária: BBB 0,5%, CCC 1%, EEE e GGG 2%, FFF 2,5%, AAA 3%
    assert ranking.ranked(AssetRule.LOW_VOLATILITY, JUNE) == [
        "FND",
        "BBB",
        "CCC",
        "EEE",
        "GGG",
        "FFF",
        "AAA",
    ]


def test_top_dividends_orders_by_yield_and_skips_what_paid_nothing(ranking):
    # DDD 10%, AAA 5%, EEE e GGG 4%, CCC 3%; BBB e FFF não pagaram
    assert ranking.ranked(AssetRule.TOP_DIVIDENDS, JUNE) == [
        "DDD",
        "AAA",
        "EEE",
        "GGG",
        "CCC",
    ]


def test_one_per_sector_takes_the_most_traded_of_each_sector(ranking):
    # Gestoras: FND; Bancos: AAA; Energia: CCC; Varejo: DDD, na ordem do volume
    assert ranking.ranked(AssetRule.ONE_PER_SECTOR, JUNE) == [
        "FND",
        "AAA",
        "CCC",
        "DDD",
    ]


@pytest.mark.parametrize("rule", [r for r in AssetRule if r is not AssetRule.CUSTOM])
def test_only_stocks_and_fund_quotas_enter_a_list(ranking, rule):
    listed = ranking.ranked(rule, JUNE)
    assert listed
    assert not {"CRY", "FII", "ETF", "BDR"} & set(listed)
    assert list(ranking.quotas(JUNE)) == ["FND"]


def test_top_dividends_skips_a_real_estate_fund_with_a_high_yield(ranking):
    # O FII paga 30% e o maior rendimento entre as ações é 10%
    assert ranking.ranked(AssetRule.TOP_DIVIDENDS, JUNE)[0] == "DDD"
    assert "FII" not in ranking.ranked(AssetRule.TOP_DIVIDENDS, JUNE)


def test_the_month_list_does_not_read_the_pregões_of_the_month():
    history = FakeHistory(leaked="BBB")
    ranking = AssetRanking(fake_engine(), cast(Any, history))

    # BBB tem pregões de junho com preço e volume gigantes: nenhuma regra os vê
    assert ranking.ranked(AssetRule.MOST_TRADED, JUNE)[:2] == ["FND", "AAA"]
    assert ranking.ranked(AssetRule.TOP_RETURN, JUNE)[:2] == ["FND", "BBB"]
    assert ranking.ranked(AssetRule.TOP_RETURN, date(2004, 6, 15)) == (
        ranking.ranked(AssetRule.TOP_RETURN, JUNE)
    )
    june = history.tape("BBB", date(2004, 6, 5), 5)
    assert june[0][-1] == 1_000_000.0


class FakeRanking:
    """As listas por mês, no formato que o contexto consulta."""

    def __init__(
        self,
        months: dict[date, list[str]],
        quotas: dict[str, QuotaLiquidity] | None = None,
    ) -> None:
        self.months = months
        self.funds = quotas or {}

    def ranked(self, rule: AssetRule, day: date) -> list[str]:
        return self.months.get(month_start(day), [])

    def quotas(self, day: date) -> dict[str, QuotaLiquidity]:
        return self.funds


MAY, JUN = date(2004, 5, 1), date(2004, 6, 1)
RULE_PARAMS: dict[str, StrategyParamValue] = {
    "asset_rule": "most_traded",
    "asset_count": 3,
    "tickers": ["ZZZ"],
}
# A posição que um ativo novo abriria; só a cota a lê
POSITION = Decimal(1000)


def test_the_quantity_cuts_the_list():
    source = FakeRanking({JUN: ["AAA", "BBB", "CCC", "DDD", "EEE"]})
    ctx = context(ranking=source)

    assert asset_list(ctx, RULE_PARAMS, POSITION).tickers == ["AAA", "BBB", "CCC"]
    assert asset_list(ctx, {**RULE_PARAMS, "asset_count": 4}, POSITION).tickers == [
        "AAA",
        "BBB",
        "CCC",
        "DDD",
    ]


def test_a_rule_with_fewer_stocks_than_the_quantity_keeps_the_ones_it_found():
    ctx = context(ranking=FakeRanking({JUN: ["AAA", "BBB"]}))
    assert asset_list(ctx, RULE_PARAMS, POSITION).tickers == ["AAA", "BBB"]


def test_the_stocks_that_left_the_list_are_the_ones_of_last_month_missing_today():
    source = FakeRanking(
        {MAY: ["AAA", "BBB", "CCC", "DDD"], JUN: ["BBB", "CCC", "EEE"]}
    )

    assets = asset_list(context(ranking=source), RULE_PARAMS, POSITION)

    assert assets.tickers == ["BBB", "CCC", "EEE"]
    # DDD estava na lista de maio mas ficou além da quantidade em junho; AAA saiu
    assert assets.leaving == ["AAA"]


def test_the_own_list_is_the_tickers_field_with_no_reevaluation():
    source = FakeRanking({MAY: ["AAA"], JUN: ["BBB"]})
    params = {**RULE_PARAMS, "asset_rule": "custom", "tickers": ["CRY", "AAA"]}

    assets = asset_list(context(ranking=source), params, POSITION)

    assert (assets.tickers, assets.leaving) == (["CRY", "AAA"], [])


def test_params_saved_with_only_tickers_are_the_own_list():
    assets = asset_list(context(), {"tickers": ["AAA", "BBB"]}, POSITION)
    assert (assets.tickers, assets.leaving) == (["AAA", "BBB"], [])


def test_sell_leaving_sells_the_free_part_at_the_day_price():
    ctx = context(
        history={"AAA": closes([10.0, 11.0])},
        holdings={"AAA": Holding("AAA", Decimal(100), Decimal(30), Decimal(10))},
    )

    sell_leaving(ctx, ["AAA", "BBB"])

    [intent] = ctx.intents
    assert (intent.action, intent.ticker, intent.quantity) == (
        StrategyAction.SELL,
        "AAA",
        70,
    )


def test_at_the_month_turn_the_leaving_stock_is_sold_and_the_entering_one_is_traded():
    history = {
        t: closes([100.0 + i * 0.1 for i in range(253)]) for t in ["AAA", "BBB", "CCC"]
    }
    source = FakeRanking({MAY: ["AAA", "BBB"], JUN: ["BBB", "CCC"]})
    params: dict[str, StrategyParamValue] = {
        "top": 2,
        "asset_rule": "most_traded",
        "asset_count": 3,
        "tickers": [],
    }
    ctx = context(
        cash="10000",
        history=history,
        ranking=source,
        holdings={"AAA": Holding("AAA", Decimal(10), Decimal(0), Decimal(100))},
    )

    TwelveMonthMomentum().next(ctx, params)

    actions = [(i.action, i.ticker) for i in ctx.intents]
    assert (StrategyAction.SELL, "AAA") in actions
    assert (StrategyAction.BUY, "CCC") in actions
    assert all(ticker != "AAA" for action, ticker in actions if action.name == "BUY")


def test_the_list_strategies_sell_what_left_the_list():
    history = {"AAA": closes([100.0] * 300), "BBB": closes([100.0] * 300)}
    source = FakeRanking({MAY: ["AAA"], JUN: ["BBB"]})
    holdings = {"AAA": Holding("AAA", Decimal(5), Decimal(0), Decimal(100))}
    average: dict[str, StrategyParamValue] = {
        "short_window": 50,
        "long_window": 200,
        "cash_pct": 20,
        "asset_rule": "most_traded",
        "asset_count": 3,
        "tickers": [],
    }
    rsi: dict[str, StrategyParamValue] = {
        "period": 14,
        "buy_below": 30,
        "sell_above": 70,
        "cash_pct": 20,
        "asset_rule": "most_traded",
        "asset_count": 3,
        "tickers": [],
    }
    for strategy, params in (
        (MovingAverageCross(), average),
        (RelativeStrength(), rsi),
    ):
        ctx = context(history=history, ranking=source, holdings=holdings)
        strategy.next(ctx, params)
        assert [(i.action, i.ticker) for i in ctx.intents] == [
            (StrategyAction.SELL, "AAA")
        ]


# ---------------------------------------------------------------- comprar e segurar

BUY_AND_HOLD: dict[str, StrategyParamValue] = {
    "asset_rule": "most_traded",
    "asset_count": 1,
    "asset": "ZZZ",
}


def test_buy_and_hold_buys_the_first_choice_of_the_rule():
    ctx = context(
        history={"AAA": closes([10.0]), "BBB": closes([20.0])},
        ranking=FakeRanking({JUN: ["BBB", "AAA"]}),
        started_on=JUN,
    )

    BuyAndHold().next(ctx, BUY_AND_HOLD)

    [intent] = ctx.intents
    assert intent.ticker == "BBB"


def test_buy_and_hold_keeps_its_first_choice_in_the_later_months():
    history = {"AAA": closes([10.0]), "BBB": closes([20.0])}
    months = {JUN: ["AAA", "BBB"], date(2004, 7, 1): ["BBB", "AAA"]}
    july = replace(
        context(history=history, ranking=FakeRanking(months), started_on=JUN),
        date=date(2004, 7, 1),
    )

    BuyAndHold().next(july, BUY_AND_HOLD)

    [intent] = july.intents
    assert intent.ticker == "AAA"


def test_buy_and_hold_waits_for_the_first_month_with_a_list():
    history = {"AAA": closes([10.0])}
    months = {date(2004, 7, 1): ["AAA"]}
    ctx = context(history=history, ranking=FakeRanking(months), started_on=JUN)
    BuyAndHold().next(ctx, BUY_AND_HOLD)
    assert ctx.intents == []

    july = replace(ctx, date=date(2004, 7, 1))
    BuyAndHold().next(july, BUY_AND_HOLD)
    assert [i.ticker for i in july.intents] == ["AAA"]


def test_buy_and_hold_with_the_own_list_buys_the_chosen_asset():
    ctx = context(history={"AAA": closes([10.0])}, ranking=FakeRanking({}))
    BuyAndHold().next(ctx, {"asset_rule": "custom", "asset": "AAA"})
    assert [i.ticker for i in ctx.intents] == ["AAA"]


def test_buy_and_hold_with_one_stock_buys_what_the_whole_cash_pays():
    history = {"AAA": closes([30.0]), "BBB": closes([20.0])}
    ranking = FakeRanking({JUN: ["BBB", "AAA"]})
    holdings = {"BBB": Holding("BBB", Decimal(7), Decimal(0), Decimal(20))}
    ruled = context(
        cash="1050",
        history=history,
        holdings=holdings,
        ranking=ranking,
        started_on=JUN,
    )
    own = context(cash="1050", history=history, holdings=holdings)

    BuyAndHold().next(ruled, BUY_AND_HOLD)
    BuyAndHold().next(own, {"asset_rule": "custom", "asset": "BBB"})

    # R$ 1.050 a R$ 20: 52 cotas, com ou sem a regra
    assert [(i.ticker, i.quantity) for i in ruled.intents] == [("BBB", 52)]
    assert [(i.ticker, i.quantity) for i in own.intents] == [("BBB", 52)]


def test_buy_and_hold_splits_the_cash_in_equal_parts_between_the_chosen_stocks():
    history = {
        "AAA": closes([10.0]),
        "BBB": closes([20.0]),
        "CCC": closes([30.0]),
        "DDD": closes([5.0]),
    }
    ctx = context(
        cash="3000",
        history=history,
        ranking=FakeRanking({JUN: ["AAA", "BBB", "CCC", "DDD"]}),
        started_on=JUN,
    )

    BuyAndHold().next(ctx, {**BUY_AND_HOLD, "asset_count": 3})

    # R$ 1.000 em cada uma das três primeiras: a quarta fica de fora
    assert [(i.ticker, i.quantity) for i in ctx.intents] == [
        ("AAA", 100),
        ("BBB", 50),
        ("CCC", 33),
    ]


def test_buy_and_hold_sends_the_new_cash_to_the_stock_that_is_behind():
    history = {"AAA": closes([10.0]), "BBB": closes([20.0])}
    holdings = {"AAA": Holding("AAA", Decimal(100), Decimal(0), Decimal(10))}
    ctx = context(
        cash="500",
        history=history,
        holdings=holdings,
        ranking=FakeRanking({JUN: ["AAA", "BBB"]}),
        started_on=JUN,
    )

    BuyAndHold().next(ctx, {**BUY_AND_HOLD, "asset_count": 2})

    # R$ 1.500 no total: R$ 750 cada; a AAA já tem R$ 1.000 e a BBB recebe os R$ 500
    assert [(i.ticker, i.quantity) for i in ctx.intents] == [("BBB", 25)]


def test_buy_and_hold_keeps_the_stocks_the_rule_found_when_there_are_fewer():
    ctx = context(
        cash="1000",
        history={"AAA": closes([10.0]), "BBB": closes([10.0])},
        ranking=FakeRanking({JUN: ["AAA", "BBB"]}),
        started_on=JUN,
    )

    BuyAndHold().next(ctx, {**BUY_AND_HOLD, "asset_count": 5})

    assert [(i.ticker, i.quantity) for i in ctx.intents] == [("AAA", 50), ("BBB", 50)]


def test_buy_and_hold_quantity_goes_from_1_to_15():
    own = {"asset_rule": "custom", "asset": "AAA", "leverage": False}
    leverage: dict[str, StrategyParamValue] = {"leverage": False, "target_debt": 20}
    for quantity in (1, 15):
        params = {**BUY_AND_HOLD, **leverage, "asset_count": quantity}
        assert BuyAndHold.validate(params, KNOWN) == {}
    for quantity in (0, 16):
        params = {**BUY_AND_HOLD, **leverage, "asset_count": quantity}
        assert BuyAndHold.validate(params, KNOWN) == {
            "asset_count": "Quantidade de ações precisa ser de 1 a 15 ações."
        }
    assert BuyAndHold.validate({**own, **leverage, "asset_count": 99}, KNOWN) == {}


def test_buy_and_hold_saved_without_the_quantity_opens_with_one_stock():
    saved: dict[str, StrategyParamValue] = {"asset_rule": "most_traded", "asset": "AAA"}

    resolved_params = catalog.with_defaults(BuyAndHold, saved, TODAY, None, KNOWN)

    assert resolved_params["asset_count"] == 1
    assert BuyAndHold.validate(resolved_params, KNOWN) == {}


# ---------------------------------------------------------------- compatibilidade

KNOWN = {"AAA", "BBB", "CCC", "DDD"}


def test_params_saved_with_a_ticker_list_open_as_the_own_list():
    saved: dict[str, StrategyParamValue] = {
        "short_window": 50,
        "long_window": 200,
        "cash_pct": 20,
        "tickers": ["AAA", "BBB"],
    }

    resolved = catalog.with_defaults(MovingAverageCross, saved, TODAY, None, KNOWN)

    assert resolved["asset_rule"] == "custom"
    assert resolved["tickers"] == ["AAA", "BBB"]
    assert MovingAverageCross.validate(resolved, KNOWN) == {}


def test_params_saved_with_a_single_ticker_open_as_the_own_list():
    resolved = catalog.with_defaults(BuyAndHold, {"asset": "BBB"}, TODAY, None, KNOWN)

    assert resolved["asset_rule"] == "custom"
    assert resolved["asset"] == "BBB"


def test_the_saved_params_give_the_same_orders_as_before():
    saved: dict[str, StrategyParamValue] = {
        "top": 2,
        "tickers": ["AAA", "BBB", "CCC"],
        "leverage": False,
        "target_debt": 20,
    }
    history = {
        "AAA": closes([100.0 + i for i in range(253)]),
        "BBB": closes([100.0 + 2 * i for i in range(253)]),
        "CCC": closes([300.0 - i for i in range(253)]),
    }
    holdings = {"CCC": Holding("CCC", Decimal(10), Decimal(0), Decimal(100))}

    resolved = catalog.with_defaults(TwelveMonthMomentum, saved, TODAY, None, KNOWN)
    before = context(history=history, holdings=holdings)
    after = context(history=history, holdings=holdings, ranking=FakeRanking({}))
    TwelveMonthMomentum().next(before, saved)
    TwelveMonthMomentum().next(after, resolved)

    assert before.intents
    assert [(i.action, i.ticker, i.quantity) for i in after.intents] == [
        (i.action, i.ticker, i.quantity) for i in before.intents
    ]


# ---------------------------------------------------------------- validação


def resolved(**changes: StrategyParamValue) -> dict[str, StrategyParamValue]:
    base: dict[str, StrategyParamValue] = {
        "short_window": 50,
        "long_window": 200,
        "cash_pct": 20,
        "asset_rule": "most_traded",
        "asset_count": 10,
        "tickers": ["AAA"],
        "leverage": False,
        "target_debt": 20,
    }
    return {**base, **changes}


def test_the_quantity_must_be_between_3_and_15():
    assert MovingAverageCross.validate(resolved(), KNOWN) == {}
    for quantity in (2, 16):
        errors = MovingAverageCross.validate(resolved(asset_count=quantity), KNOWN)
        assert errors == {
            "asset_count": "Tamanho da lista precisa ser de 3 a 15 ações."
        }


def test_an_unknown_rule_is_rejected():
    errors = MovingAverageCross.validate(resolved(asset_rule="melhores"), KNOWN)
    assert errors == {
        "asset_rule": "Escolha uma opção válida em como escolher as ações."
    }


def test_the_own_list_ignores_the_quantity_and_the_rules_ignore_the_list():
    assert (
        MovingAverageCross.validate(
            resolved(asset_rule="custom", asset_count=99), KNOWN
        )
        == {}
    )
    assert MovingAverageCross.validate(resolved(tickers=["ZZZ"]), KNOWN) == {}
    assert MovingAverageCross.validate(
        resolved(asset_rule="custom", tickers=["ZZZ"]), KNOWN
    )["tickers"]
