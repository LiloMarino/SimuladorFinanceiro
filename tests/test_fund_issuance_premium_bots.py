# As fixtures da partida vêm do módulo dos testes das gestoras e entram como parâmetro de cada teste
# ruff: noqa: F401, F811
"""Os bots cotistas na sobra da emissão: com ágio na foto, compram mesmo com a gestora abaixo do CDI."""

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.enum import StrategyAction
from backend.core.fund_reference import FundReference
from backend.features.strategy.fair_value_trading import OPINION_RANGE
from backend.features.strategy.fund_quotas import FundQuotas
from tests.strategy_helpers import context
from tests.test_fund_simulation import TICKER, match, started
from tests.test_strategy_fund_quotas import LIQUID, PARAMS, with_quote

# 1 ponto, 3 pontos e 10 pontos abaixo do CDI
BELOW_CDI = [-0.01, -0.03, -0.10]


def bought_at_the_fixed_price(
    performance: float, photo: float | None, bias: float = -OPINION_RANGE
) -> bool:
    """Se o bot, com a opinião `bias`, compra a sobra a R$ 100 no último pregão dela."""
    ctx = context(cash="10000", offers=[LIQUID])
    with_quote(
        ctx,
        FundReference(
            100.0,
            performance,
            fixed_price=100.0,
            fixed_price_last_session=True,
            book_price=photo,
        ),
    )
    FundQuotas().run(ctx, PARAMS, lambda _: bias)
    return any(i.action is StrategyAction.BUY and i.limit == 100.0 for i in ctx.intents)


@pytest.mark.parametrize("performance", BELOW_CDI)
def test_the_bot_buys_the_leftover_with_a_premium_even_below_the_cdi(
    performance: float,
):
    """Foto a R$ 110 (ágio de 10%) vale mais que o preço fixo de R$ 100, e o desempenho abaixo do CDI só baixa o valor da cota, que o ágio da foto supera."""
    assert bought_at_the_fixed_price(performance, photo=110.0)


@pytest.mark.parametrize("performance", BELOW_CDI)
def test_the_bot_below_the_cdi_without_a_premium_does_not_buy_with_a_pessimistic_opinion(
    performance: float,
):
    """Sem ágio, o valor da cota é o PL com o prêmio do desempenho (negativo) e a opinião de -5%: fica abaixo dos R$ 100 do preço fixo."""
    assert not bought_at_the_fixed_price(performance, photo=None)


def test_the_premium_buy_decision_is_the_photo_over_the_fixed_price():
    """A foto decide a compra: com R$ 99 (abaixo do preço fixo) o bot pessimista abaixo do CDI não compra; com R$ 100 compra."""
    assert not bought_at_the_fixed_price(-0.01, photo=99.0)
    assert bought_at_the_fixed_price(-0.01, photo=100.0)


def test_the_bot_demand_counts_the_premium_buy_when_the_fund_is_a_little_below_the_cdi(
    match,
):
    """Pelo runner, a demanda da sobra com a gestora 1 ponto abaixo do CDI é positiva com a foto a R$ 110 e zero sem ela."""
    sim, user_id = match
    ana = next(
        u
        for u in repository.simulation_player.participants(sim.settings.id)
        if u.id == user_id
    )
    sim.next_tick()
    sim.set_my_strategy(ana, "fund_quotas", {})
    runner = sim._strategies

    def demand(photo: float | None) -> Decimal:
        reference = FundReference(100.0, -0.01, 100.0, True, book_price=photo)
        return runner.leftover_demand(
            [ana], sim._current_date, TICKER, reference, -OPINION_RANGE, Decimal(1120)
        )

    assert demand(110.0) > 0
    assert demand(None) == 0
