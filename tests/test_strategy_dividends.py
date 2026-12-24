"""Dividendos: partes iguais nas ações de maior yield, revisão semestral ou anual e reinvestimento do caixa."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from backend.core.enum import AssetRule, StrategyAction
from backend.features.strategy.context import (
    Holding,
    QuotaLiquidity,
    StrategyContext,
)
from backend.features.strategy.dividends import Dividends
from tests.strategy_helpers import closes, context

PARAMS = {"count": 3, "review": "annual", "leverage": False, "target_debt": 20}

HISTORY = {ticker: closes([10.0] * 5) for ticker in ("AAA", "BBB", "CCC", "DDD", "EEE")}


class FakeRanking:
    """Lista de dividend yield por mês: (ano, mês) -> tickers do maior para o menor."""

    def __init__(self, lists: dict[tuple[int, int], list[str]]):
        self.lists = lists

    def ranked(self, rule: AssetRule, day: date) -> list[str]:
        assert rule is AssetRule.TOP_DIVIDENDS
        return self.lists.get((day.year, day.month), [])

    def quotas(self, day: date) -> dict[str, QuotaLiquidity]:
        return {}


def run(
    started_on: date,
    lists: dict[tuple[int, int], list[str]],
    *,
    params: dict | None = None,
    cash: str = "9000",
    holdings: dict[str, Holding] | None = None,
) -> StrategyContext:
    ctx = context(
        cash=cash,
        history=HISTORY,
        holdings=holdings,
        ranking=FakeRanking(lists),
        started_on=started_on,
    )
    Dividends().next(ctx, params or PARAMS)
    return ctx


def holding(ticker: str, size: int) -> Holding:
    return Holding(ticker, Decimal(size), Decimal(0), Decimal(10))


def test_picks_the_highest_yields_in_equal_parts_on_the_first_session():
    # Ligada na véspera: hoje é o primeiro pregão
    ctx = run(
        date(2004, 5, 31),
        {(2004, 6): ["AAA", "BBB", "CCC", "DDD"]},
    )

    assert [(i.ticker, i.action, i.quantity) for i in ctx.intents] == [
        ("AAA", StrategyAction.BUY, 300),
        ("BBB", StrategyAction.BUY, 300),
        ("CCC", StrategyAction.BUY, 300),
    ]


def test_keeps_the_stocks_it_found_when_fewer_pay_dividends_than_the_count():
    ctx = run(date(2004, 5, 31), {(2004, 6): ["AAA", "BBB"]})

    # R$ 9.000 divididos nas duas ações da lista
    assert [(i.ticker, i.quantity) for i in ctx.intents] == [("AAA", 450), ("BBB", 450)]


def test_buys_nothing_when_no_stock_paid_dividends():
    ctx = run(date(2004, 5, 31), {})

    assert ctx.intents == []


def test_does_nothing_without_the_start_day_or_the_ranking():
    no_start = context(
        cash="9000", history=HISTORY, ranking=FakeRanking({}), started_on=None
    )
    no_ranking = context(cash="9000", history=HISTORY, started_on=date(2004, 5, 31))

    Dividends().next(no_start, PARAMS)
    Dividends().next(no_ranking, PARAMS)

    assert no_start.intents == []
    assert no_ranking.intents == []


def test_the_annual_review_happens_twelve_months_after_it_was_turned_on():
    lists = {
        (2003, 6): ["AAA", "BBB", "CCC"],
        (2004, 6): ["AAA", "DDD", "EEE"],
    }
    held = {t: holding(t, 300) for t in ("AAA", "BBB", "CCC")}

    ctx = run(date(2003, 6, 1), lists, cash="0", holdings=held)

    # BBB e CCC saíram da lista; DDD e EEE entram com o que a venda libera ao fim do dia
    sold = {i.ticker for i in ctx.intents if i.action is StrategyAction.SELL}
    assert sold == {"BBB", "CCC"}
    assert all(
        i.quantity == 300 for i in ctx.intents if i.action is StrategyAction.SELL
    )


def test_the_review_buys_the_entrants_with_the_cash_it_has():
    lists = {
        (2003, 6): ["AAA", "BBB", "CCC"],
        (2004, 6): ["AAA", "DDD", "EEE"],
    }
    held = {t: holding(t, 300) for t in ("AAA", "BBB", "CCC")}

    ctx = run(date(2003, 6, 1), lists, cash="3000", holdings=held)

    bought = {
        i.ticker: i.quantity for i in ctx.intents if i.action is StrategyAction.BUY
    }
    # Parte igual de R$ 4.000 (caixa de R$ 3.000 mais R$ 9.000 em ações, divididos em 3);
    # o dinheiro das vendas de BBB e CCC (R$ 6.000) entra no caixa antes das compras
    assert bought == {"DDD": 400, "EEE": 400}


def test_a_stock_that_stays_on_the_list_is_not_sold_in_the_review():
    lists = {
        (2003, 6): ["AAA", "BBB", "CCC"],
        (2004, 6): ["AAA", "BBB", "CCC"],
    }
    held = {t: holding(t, 300) for t in ("AAA", "BBB", "CCC")}

    ctx = run(date(2003, 6, 1), lists, cash="0", holdings=held)

    assert ctx.intents == []


def test_the_annual_review_waits_for_the_twelve_months():
    lists = {(2004, 6): ["AAA", "DDD", "EEE"]}
    held = {t: holding(t, 300) for t in ("AAA", "BBB", "CCC")}

    # Ligada há onze meses e meio: a lista segue a de antes e não há venda
    ctx = run(date(2003, 6, 15), lists, cash="0", holdings=held)

    assert [i for i in ctx.intents if i.action is StrategyAction.SELL] == []


def test_the_semiannual_review_happens_six_months_after_it_was_turned_on():
    lists = {
        (2003, 12): ["AAA", "BBB", "CCC"],
        (2004, 6): ["AAA", "DDD", "EEE"],
    }
    held = {t: holding(t, 300) for t in ("AAA", "BBB", "CCC")}
    semiannual = {**PARAMS, "review": "semiannual"}

    semi = run(date(2003, 12, 1), lists, params=semiannual, cash="0", holdings=held)
    annual = run(date(2003, 12, 1), lists, cash="0", holdings=held)

    assert {i.ticker for i in semi.intents if i.action is StrategyAction.SELL} == {
        "BBB",
        "CCC",
    }
    assert annual.intents == []


def test_the_review_happens_only_on_the_first_session_from_its_date():
    lists = {
        (2003, 6): ["AAA", "BBB", "CCC"],
        (2004, 5): ["AAA", "DDD", "EEE"],
        (2004, 6): ["AAA", "DDD", "EEE"],
    }
    held = {t: holding(t, 300) for t in ("AAA", "BBB", "CCC")}

    # A revisão caiu em 30 de maio (domingo, o primeiro pregão foi em 31): hoje já é o segundo
    ctx = run(date(2003, 5, 30), lists, cash="0", holdings=held)

    assert [i for i in ctx.intents if i.action is StrategyAction.SELL] == []


def test_an_empty_list_when_turned_on_is_tried_again_and_buys_on_the_first_session_of_the_month_it_appears():
    # Ligada em 15 de maio: a lista de maio é vazia e a de junho aparece; hoje é o primeiro pregão de junho
    ctx = run(date(2004, 5, 15), {(2004, 6): ["AAA", "BBB", "CCC"]})

    assert [(i.ticker, i.action, i.quantity) for i in ctx.intents] == [
        ("AAA", StrategyAction.BUY, 300),
        ("BBB", StrategyAction.BUY, 300),
        ("CCC", StrategyAction.BUY, 300),
    ]


def test_keeps_waiting_while_the_list_is_empty():
    ctx = run(date(2004, 5, 15), {(2004, 7): ["AAA", "BBB", "CCC"]})

    assert ctx.intents == []


def test_the_list_found_a_month_later_is_not_bought_again_on_the_following_days():
    # A lista apareceu em maio, e hoje (1º de junho) o caixa vazio não compra nada
    held = {t: holding(t, 300) for t in ("AAA", "BBB", "CCC")}

    ctx = run(
        date(2004, 4, 20),
        {(2004, 5): ["AAA", "BBB", "CCC"], (2004, 6): ["AAA", "BBB", "CCC"]},
        cash="0",
        holdings=held,
    )

    assert ctx.intents == []


def test_the_next_review_keeps_the_date_counted_from_when_it_was_turned_on():
    # Semestral ligada em 1º de dezembro: a lista de dezembro é vazia e a de janeiro vale
    # até a revisão de 1º de junho, que parte dela
    lists = {
        (2004, 1): ["AAA", "BBB", "CCC"],
        (2004, 6): ["AAA", "DDD", "EEE"],
    }
    held = {t: holding(t, 300) for t in ("AAA", "BBB", "CCC")}
    semiannual = {**PARAMS, "review": "semiannual"}

    ctx = run(date(2003, 12, 1), lists, params=semiannual, cash="0", holdings=held)

    assert {i.ticker for i in ctx.intents if i.action is StrategyAction.SELL} == {
        "BBB",
        "CCC",
    }


def test_the_reinvestment_uses_the_list_found_after_the_empty_months():
    held = {
        "AAA": holding("AAA", 300),
        "BBB": holding("BBB", 100),
        "CCC": holding("CCC", 300),
    }

    ctx = run(
        date(2004, 1, 10),
        {(2004, 3): ["AAA", "BBB", "CCC"]},
        cash="500",
        holdings=held,
    )

    [intent] = ctx.intents
    assert (intent.ticker, intent.action) == ("BBB", StrategyAction.BUY)


def test_between_reviews_the_cash_buys_the_stock_with_the_lowest_weight():
    held = {
        "AAA": holding("AAA", 300),
        "BBB": holding("BBB", 100),
        "CCC": holding("CCC", 300),
    }

    ctx = run(
        date(2004, 1, 10),
        {(2004, 1): ["AAA", "BBB", "CCC"]},
        cash="500",
        holdings=held,
    )

    [intent] = ctx.intents
    assert (intent.ticker, intent.action) == ("BBB", StrategyAction.BUY)
    assert intent.quantity == 50


def test_the_reinvestment_buys_one_whole_share_when_the_gap_to_the_equal_share_is_smaller():
    held = {t: holding(t, 300) for t in ("AAA", "BBB", "CCC")}

    ctx = run(
        date(2004, 1, 10), {(2004, 1): ["AAA", "BBB", "CCC"]}, cash="25", holdings=held
    )

    [intent] = ctx.intents
    assert intent.quantity == 1


def test_no_reinvestment_when_the_cash_does_not_pay_one_share():
    held = {t: holding(t, 300) for t in ("AAA", "BBB", "CCC")}

    ctx = run(
        date(2004, 1, 10), {(2004, 1): ["AAA", "BBB", "CCC"]}, cash="5", holdings=held
    )

    assert ctx.intents == []


def test_the_count_and_the_review_have_their_limits_and_defaults():
    errors = Dividends.validate({**PARAMS, "count": 2, "review": "monthly"}, set())

    assert errors["count"] == "Quantidade de ações precisa ser de 3 a 10 ações."
    assert "review" in errors
    defaults = {p.key: p.default for p in Dividends.params}
    assert defaults["count"] == 5
    assert defaults["review"] == "annual"
