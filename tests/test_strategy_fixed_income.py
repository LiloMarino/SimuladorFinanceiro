"""Renda fixa: todo o caixa parado na oferta do indexador e do prazo escolhidos."""

from __future__ import annotations

import random
from datetime import date
from decimal import Decimal

import pytest

from backend.core.dates import add_months
from backend.core.dto.fixed_income_asset import FixedIncomeOfferDTO
from backend.core.enum import RateIndexType, StrategyAction, StrategyKey
from backend.features.strategy.bots import resolve_bot
from backend.features.strategy.fixed_income import FixedIncome, chosen_offer
from tests.strategy_helpers import TODAY, context, offer


def test_invests_all_the_idle_cash_in_the_cdi_offer_that_pays_most_after_tax():
    # 110% do CDI com IR de 15% rende 93,5%; 100% isento rende 100%
    taxed = offer(interest_rate="1.10", tax="0.15", name="CDB 110%")
    exempt = offer(interest_rate="1.00", tax="0", name="LCI 100%")
    ctx = context(cash="5000.789", offers=[taxed, exempt])

    FixedIncome().next(ctx, {})

    [intent] = ctx.intents
    assert intent.action is StrategyAction.INVEST
    assert intent.asset_uuid == exempt.asset_uuid
    # Centavos truncados: o caixa nunca é excedido
    assert intent.value == Decimal("5000.78")


def test_ignores_offers_that_are_not_indexed_to_the_cdi():
    ctx = context(offers=[offer(rate_index=RateIndexType.IPCA)])
    FixedIncome().next(ctx, {})
    assert ctx.intents == []


def test_does_nothing_below_the_minimum_investment():
    ctx = context(cash="0.50", offers=[offer()])
    FixedIncome().next(ctx, {})
    assert ctx.intents == []


def test_a_zero_balance_buys_nothing():
    ctx = context(cash="0", offers=[offer()])
    FixedIncome().next(ctx, {})
    assert ctx.intents == []


def test_empty_parameters_open_on_the_defaults():
    assert FixedIncome.validate({}, set()) == {}
    assert FixedIncome.validate({"indexer": "cdi", "term": "any"}, set()) == {}
    assert FixedIncome.validate({"indexer": "ouro"}, set()).keys() == {"indexer"}


def test_the_old_key_reads_as_fixed_income_with_the_defaults(market):
    assert StrategyKey("cdi_100") is StrategyKey.FIXED_INCOME
    bot = resolve_bot("cdi_100", {})
    assert bot.strategy_key == "fixed_income"
    assert bot.params == {"indexer": "cdi", "term": "any"}


def dated(maturity: date, **kwargs: object) -> FixedIncomeOfferDTO:
    return offer(**kwargs).model_copy(update={"maturity_date": maturity})  # type: ignore[arg-type]


def test_the_default_choice_is_the_old_cdi_rule_in_any_set_of_offers():
    """Com CDI e qualquer vencimento a escolha é a melhor taxa depois do IR, desempate pelo uuid."""
    rng = random.Random(7)
    for _ in range(50):
        offers = [
            offer(
                rate_index=rng.choice([RateIndexType.CDI, RateIndexType.IPCA]),
                interest_rate=str(rng.choice(["0.9", "1.0", "1.1", "1.2"])),
                tax=str(rng.choice(["0", "0.15", "0.2"])),
                player_cap=rng.choice([None, None, "1000"]),
            )
            for _ in range(8)
        ]
        ctx = context(offers=offers)
        legacy = [
            o
            for o in offers
            if o.rate_index is RateIndexType.CDI and o.player_cap is None
        ]
        expected = (
            min(
                legacy,
                key=lambda o: (
                    -(o.interest_rate * (1 - o.income_tax_rate_at_maturity)),
                    str(o.asset_uuid),
                ),
            )
            if legacy
            else None
        )
        assert chosen_offer(ctx, RateIndexType.CDI, "any") == expected


def test_each_indexer_picks_only_its_own_offers():
    cdi = offer(rate_index=RateIndexType.CDI, name="CDI")
    ipca = offer(rate_index=RateIndexType.IPCA, name="IPCA")
    prefixed = offer(rate_index=RateIndexType.PREFIXADO, name="Pré")
    selic = offer(rate_index=RateIndexType.SELIC, name="Tesouro Selic")
    for indexer, expected in (
        ("cdi", cdi),
        ("selic", selic),
        ("ipca", ipca),
        ("prefixed", prefixed),
    ):
        ctx = context(offers=[cdi, selic, ipca, prefixed])
        FixedIncome().next(ctx, {"indexer": indexer})
        [intent] = ctx.intents
        assert intent.asset_uuid == expected.asset_uuid


def test_the_selic_indexer_applies_the_cash_of_every_session_in_the_treasury():
    treasury = offer(
        rate_index=RateIndexType.SELIC, interest_rate="0.001", name="Tesouro Selic 2008"
    )
    for cash in ("5000.80", "312.45"):
        ctx = context(cash=cash, offers=[offer(interest_rate="1.10"), treasury])
        FixedIncome().next(ctx, {"indexer": "selic", "term": "any"})
        [intent] = ctx.intents
        assert intent.asset_uuid == treasury.asset_uuid
        assert intent.value == Decimal(cash)
        assert intent.reason == (
            "Aplicou o caixa parado em Tesouro Selic 2008, "
            "que paga SELIC + 0,10% ao ano"
        )


def test_ipca_and_prefixed_compare_the_effective_rate_after_tax():
    low = offer(rate_index=RateIndexType.PREFIXADO, tax="0.15").model_copy(
        update={"effective_annual_rate": Decimal("0.10")}
    )
    high = offer(rate_index=RateIndexType.PREFIXADO, tax="0.15").model_copy(
        update={"effective_annual_rate": Decimal("0.12")}
    )
    ctx = context(offers=[low, high])
    assert chosen_offer(ctx, RateIndexType.PREFIXADO, "any") == high


def test_daily_liquidity_picks_the_best_rate_among_the_redeemable_offers():
    locked = offer(interest_rate="1.20", name="Preso")
    liquid = offer(interest_rate="1.00", daily_liquidity=True, name="Líquido")
    better = offer(interest_rate="1.05", daily_liquidity=True, name="Melhor")
    ctx = context(offers=[locked, liquid, better])
    assert chosen_offer(ctx, RateIndexType.CDI, "daily") == better


def test_no_daily_liquidity_offer_leaves_the_cash_idle():
    ctx = context(offers=[offer()])
    FixedIncome().next(ctx, {"term": "daily"})
    assert ctx.intents == []


def test_the_term_picks_the_maturity_closest_to_today_plus_the_years():
    target = add_months(TODAY, 36)
    near = dated(date(target.year, 1, 2), name="Perto")
    far = dated(date(target.year + 4, 1, 2), name="Longe")
    short = dated(date(TODAY.year + 1, 1, 2), name="Curto")
    ctx = context(offers=[short, far, near])
    assert chosen_offer(ctx, RateIndexType.CDI, "3") == near
    assert chosen_offer(ctx, RateIndexType.CDI, "1") == short


def test_a_tie_on_the_term_goes_to_the_earlier_maturity_then_the_better_rate():
    target = add_months(TODAY, 24)
    before = dated(date(target.year - 1, target.month, 1), interest_rate="1.00")
    after = dated(date(target.year + 1, target.month, 1), interest_rate="1.10")
    exact_gap = (target - before.maturity_date).days == (
        after.maturity_date - target
    ).days
    ctx = context(offers=[after, before])
    if exact_gap:
        assert chosen_offer(ctx, RateIndexType.CDI, "2") == before
    same = dated(before.maturity_date, interest_rate="1.10")
    ctx = context(offers=[before, same])
    assert chosen_offer(ctx, RateIndexType.CDI, "2") == same


def test_cash_that_comes_back_is_applied_again_on_the_next_session():
    """O título que vence devolve o caixa; o bot aplica de novo no pregão seguinte."""
    best = offer()
    first = context(cash="5000", offers=[best])
    FixedIncome().next(first, {"term": "any"})
    back = context(cash="5000.80", offers=[best])
    FixedIncome().next(back, {"term": "any"})
    assert [i.value for i in back.intents] == [Decimal("5000.80")]


@pytest.mark.parametrize("term", ["1", "2", "3", "5", "10", "20"])
def test_every_term_in_the_menu_is_accepted(term: str):
    assert FixedIncome.validate({"term": term}, set()) == {}


def test_ignores_offers_with_a_per_player_cap():
    """Oferta com teto não comporta o caixa inteiro: fica com a melhor sem teto."""
    capped = offer(
        interest_rate="1.10", tax="0", name="Oferta rara", player_cap="20000"
    )
    plain = offer(interest_rate="1.00", tax="0.15", name="CDB 100%")
    ctx = context(cash="5000", offers=[capped, plain])

    FixedIncome().next(ctx, {})

    [intent] = ctx.intents
    assert intent.asset_uuid == plain.asset_uuid


@pytest.mark.parametrize(
    ("indexer", "message"),
    [
        (
            "selic",
            "A SELIC não tem título de liquidez diária: escolha um vencimento ou o CDI.",
        ),
        (
            "ipca",
            "O IPCA+ não tem título de liquidez diária: escolha um vencimento ou o CDI.",
        ),
        (
            "prefixed",
            "O prefixado não tem título de liquidez diária: escolha um vencimento ou o CDI.",
        ),
    ],
)
def test_daily_liquidity_is_refused_where_no_offer_has_it(indexer, message):
    params = {"indexer": indexer, "term": "daily"}

    assert FixedIncome.validate(params, set()) == {"term": message}


@pytest.mark.parametrize(
    "params",
    [
        {"indexer": "cdi", "term": "daily"},
        {"indexer": "selic", "term": "any"},
        {"indexer": "ipca", "term": "20"},
        {"indexer": "prefixed", "term": "any"},
        {},
    ],
)
def test_the_other_combinations_of_indexer_and_term_are_valid(params):
    assert FixedIncome.validate(params, set()) == {}
