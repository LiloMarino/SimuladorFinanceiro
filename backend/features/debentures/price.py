"""A taxa que cada nota paga e o preço do dia de uma debênture."""

from __future__ import annotations

from decimal import Decimal

from backend.core.enum import CreditGrade, DebentureKind, RateIndexType
from backend.core.periods import BUSINESS_DAYS_PER_YEAR
from backend.core.rates import compose
from backend.features.debentures.rules import GRADE_SPREAD, INCENTIVIZED_SPREAD_SHARE


def index_of(kind: DebentureKind) -> RateIndexType:
    """A comum paga sobre o CDI e a incentivada, sobre o IPCA."""
    return (
        RateIndexType.IPCA if kind is DebentureKind.INCENTIVIZED else RateIndexType.CDI
    )


def spread_of(
    kind: DebentureKind, grade: CreditGrade, treasury_ipca_rate: Decimal = Decimal(0)
) -> Decimal:
    """
    O adicional ao ano sobre o índice. Na comum, o da nota. Na incentivada, a taxa do Tesouro
    IPCA de prazo parecido (`treasury_ipca_rate`, o juro real ao ano) mais 60% do da nota.
    """
    if kind is DebentureKind.INCENTIVIZED:
        return treasury_ipca_rate + INCENTIVIZED_SPREAD_SHARE * GRADE_SPREAD[grade]
    return GRADE_SPREAD[grade]


def annual_rate(index_rate: Decimal, spread: Decimal) -> Decimal:
    """A taxa ao ano com o índice: o adicional se compõe com ele, (1 + índice) x (1 + adicional) - 1."""
    return compose(index_rate, spread)


def mark_factor(
    purchase_spread: Decimal, today_spread: Decimal, business_days_left: int
) -> Decimal:
    """
    Quanto o preço do dia vale da curva: ((1 + taxa da compra) ÷ (1 + taxa de hoje)) ^ (du ÷ 252),
    a mesma conta do Tesouro.

    Como o índice entra igual nos dois lados (o título já rende o CDI ou o IPCA do dia), a
    conta usa só o adicional: (1 + CDI)(1 + a) ÷ ((1 + CDI)(1 + b)) é (1 + a) ÷ (1 + b). No
    vencimento o fator é 1.
    """
    if business_days_left <= 0:
        return Decimal(1)
    return ((1 + purchase_spread) / (1 + today_spread)) ** (
        Decimal(business_days_left) / BUSINESS_DAYS_PER_YEAR
    )


def market_value(
    curve_value: Decimal,
    purchase_spread: Decimal,
    today_spread: Decimal,
    business_days_left: int,
) -> Decimal:
    """O preço do dia, sem arredondar: o valor na curva vezes o fator da marcação."""
    return curve_value * mark_factor(purchase_spread, today_spread, business_days_left)
