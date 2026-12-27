"""A ação do banco na bolsa: o retorno sobre o patrimônio, o prêmio que ele dá ao preço e o que
os investidores do público pedem na sobra de uma emissão."""

from collections.abc import Sequence
from decimal import ROUND_CEILING, Decimal

from backend.core.dto.bank import BankMonthDTO
from backend.core.enum import FundInvestorGroup
from backend.core.fund_reference import group_weights, reached_groups
from backend.core.money import CENT
from backend.core.periods import MONTHS_PER_YEAR
from backend.features.banks.rules import (
    ROE_MONTHS,
    SHARE_INVESTOR_RISK,
    SHARE_PREMIUM_LEVERAGE,
    SHARE_PREMIUM_LIMIT,
    SHARE_PREMIUM_MIN_MONTHS,
)


def annual_roe(months: Sequence[BankMonthDTO]) -> Decimal | None:
    """O lucro dos últimos meses fechados sobre o patrimônio médio deles, levado a um ano; nulo
    com menos meses que o mínimo para julgar."""
    recent = months[-ROE_MONTHS:]
    if len(recent) < SHARE_PREMIUM_MIN_MONTHS:
        return None
    equity = sum((month.equity for month in recent), Decimal(0)) / len(recent)
    if equity <= 0:
        return None
    profit = sum((month.profit for month in recent), Decimal(0))
    return profit / equity * MONTHS_PER_YEAR / len(recent)


def share_premium(roe: Decimal | None, selic: Decimal) -> Decimal:
    """Quanto o preço da ação passa do patrimônio por ação (0,16 é 16% acima), pelo que o ROE
    passa da SELIC do ano."""
    if roe is None:
        return Decimal(0)
    premium = SHARE_PREMIUM_LEVERAGE * (roe - selic)
    return max(-SHARE_PREMIUM_LIMIT, min(SHARE_PREMIUM_LIMIT, premium))


def share_price(nav: Decimal, premium: Decimal) -> Decimal:
    """O preço de referência da ação, ao centavo."""
    return (nav * (1 + premium)).quantize(CENT)


def contribution_step(quotas: Decimal, premium: Decimal) -> Decimal:
    """Quanto cada real aportado sobe o preço das ações que nascem do aporte."""
    return max(premium, Decimal(0)) / quotas


def contribution_price(
    nav: Decimal, quotas: Decimal, premium: Decimal, value: Decimal
) -> Decimal:
    """O preço da ação num aporte de `value`: o que ela passa a valer na bolsa depois dele.

    O dinheiro que entra vale mais na bolsa do que no caixa enquanto há prêmio, e o preço de
    referência sobe com o próprio aporte: cobrar esse preço final faz aportar e revender dar em
    zero. Sem prêmio, as ações saem ao patrimônio por ação.
    """
    price = nav * (1 + max(premium, Decimal(0)))
    return (price + contribution_step(quotas, premium) * value).quantize(
        CENT, ROUND_CEILING
    )


def leftover_demand(
    leftover: Decimal, premium: Decimal, income: float
) -> dict[FundInvestorGroup, Decimal]:
    """As ações da sobra, com fração, que cada grupo do público pede: a parte dele no dinheiro
    vezes o prêmio sobre o teto do prêmio. Sem prêmio, ninguém de fora compra."""
    if leftover <= 0 or premium <= 0:
        return {}
    interest = min(Decimal(1), premium / SHARE_PREMIUM_LIMIT)
    weights = group_weights(income)
    return {
        group: leftover * weights[group] * interest
        for group in reached_groups(SHARE_INVESTOR_RISK)
    }
