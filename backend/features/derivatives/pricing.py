"""O preço das opções: Black-Scholes, o spread do formador e a oscilação da ação."""

import math
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from itertools import pairwise

from backend.core.dates import MONTHS_PER_QUARTER
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.enum import CorporateEventKind, OptionKind
from backend.core.money import CENT, round_cents, to_decimal
from backend.core.periods import BUSINESS_DAYS_PER_YEAR
from backend.core.utils import business_days_between
from backend.core.volatility import annual_volatility

# O formador compra abaixo e vende acima do preço nesta fração, com um centavo no mínimo
FORMER_SPREAD = Decimal("0.02")
MIN_SPREAD = CENT
MIN_PRICE = CENT

# Opções de um lote
LOT = Decimal(100)

# Pregões de preço que a ação precisa ter, e de onde sai a oscilação
VOLATILITY_SESSIONS = BUSINESS_DAYS_PER_YEAR // (12 // MONTHS_PER_QUARTER)


def years_to(today: date, expiry: date) -> float:
    """O prazo em anos de pregões até o vencimento."""
    return business_days_between(today, expiry) / BUSINESS_DAYS_PER_YEAR


def _normal_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2))


def _d2(spot: float, level: float, years: float, rate: float, sigma: float) -> float:
    return (math.log(spot / level) + (rate - sigma**2 / 2) * years) / (
        sigma * math.sqrt(years)
    )


def black_scholes(
    kind: OptionKind,
    spot: float,
    strike: float,
    years: float,
    rate: float,
    sigma: float,
) -> float:
    """
    O preço teórico da opção europeia, com o juro `rate` em capitalização contínua. Sem
    prazo ou sem oscilação ela vale o que valeria exercida agora.
    """
    sign = 1 if kind is OptionKind.CALL else -1
    if years <= 0 or sigma <= 0:
        return max(sign * (spot - strike), 0.0)
    d2 = _d2(spot, strike, years, rate, sigma)
    d1 = d2 + sigma * math.sqrt(years)
    discounted = strike * math.exp(-rate * years)
    return sign * (spot * _normal_cdf(sign * d1) - discounted * _normal_cdf(sign * d2))


def option_price(
    kind: OptionKind,
    spot: Decimal,
    strike: Decimal,
    today: date,
    expiry: date,
    annual_rate: Decimal,
    sigma: Decimal,
) -> Decimal:
    """O preço da opção em centavos; `annual_rate` é o CDI do ano (0.14 = 14%)."""
    value = black_scholes(
        kind,
        float(spot),
        float(strike),
        years_to(today, expiry),
        math.log1p(float(annual_rate)),
        float(sigma),
    )
    return max(round_cents(to_decimal(value), ROUND_HALF_UP), MIN_PRICE)


def former_quotes(price: Decimal) -> tuple[Decimal, Decimal]:
    """Os preços em que o formador compra e vende a opção."""
    spread = max(round_cents(price * FORMER_SPREAD, ROUND_HALF_UP), MIN_SPREAD)
    return max(price - spread, MIN_PRICE), price + spread


def chance_above(
    spot: Decimal,
    level: Decimal,
    today: date,
    expiry: date,
    annual_rate: Decimal,
    sigma: Decimal,
) -> Decimal:
    """A chance, pela conta do modelo, de a ação terminar acima de `level` no vencimento."""
    if level <= 0:
        return Decimal(1)
    years = years_to(today, expiry)
    if years <= 0 or sigma <= 0:
        return Decimal(int(spot > level))
    d2 = _d2(
        float(spot),
        float(level),
        years,
        math.log1p(float(annual_rate)),
        float(sigma),
    )
    return Decimal(str(round(_normal_cdf(d2), 4)))


def stock_volatility(
    closes: list[tuple[date, Decimal]], events: list[CorporateEventDTO]
) -> Decimal | None:
    """
    A oscilação anualizada dos fechamentos, sem o salto de desdobramento nem de provento:
    o preço da data ex volta à unidade da véspera e soma o provento antes de comparar.
    """
    returns: list[Decimal] = []
    for (before, previous), (day, close) in pairwise(closes):
        ratio, dividend = Decimal(1), Decimal(0)
        for event in events:
            if not before < event.ex_date <= day:
                continue
            if event.kind is CorporateEventKind.SPLIT:
                ratio *= to_decimal(event.value)
            else:
                dividend += to_decimal(event.value)
        returns.append((close + dividend) * ratio / previous - 1)
    return annual_volatility(returns)
