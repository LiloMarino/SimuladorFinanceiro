"""Os minicontratos futuros: vencimentos, códigos, preço e tamanho."""

from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

from backend.core.dates import add_months
from backend.core.enum import FutureContract
from backend.core.utils import is_business_day
from backend.features.derivatives.pricing import years_to
from backend.features.derivatives.series import TradesOn

# Vencimentos à frente de cada contrato
EXPIRY_COUNT = 2
# Parte do valor do contrato que fica em garantia
MARGIN_SHARE = Decimal("0.15")
# Dólares pelos quais o contrato de dólar é cotado
DOLLAR_QUOTE = Decimal(1000)

# Reais por unidade do preço: R$ 0,20 por ponto da bolsa; o contrato de dólar tem
# US$ 10 mil, dez vezes a cotação por US$ 1.000
MULTIPLIERS = {
    FutureContract.INDEX: Decimal("0.20"),
    FutureContract.DOLLAR: Decimal(10),
}
# O passo de preço: 5 pontos na bolsa e R$ 0,50 por US$ 1.000 no dólar
PRICE_STEPS = {
    FutureContract.INDEX: Decimal(5),
    FutureContract.DOLLAR: Decimal("0.50"),
}
CODE_ROOTS = {FutureContract.INDEX: "WIN", FutureContract.DOLLAR: "WDO"}
# A letra do mês no código, como na B3
MONTH_LETTERS = "FGHJKMNQUVXZ"


def _trading_day_from(day: date, trades_on: TradesOn) -> date:
    while not (is_business_day(day) and trades_on(day)):
        day += timedelta(days=1)
    return day


def _expiry_in(
    contract: FutureContract, year: int, month: int, trades_on: TradesOn
) -> date | None:
    """
    A bolsa vence nos meses pares, na quarta-feira mais próxima do dia 15; o dólar, no
    primeiro pregão de cada mês.
    """
    if contract is FutureContract.DOLLAR:
        return _trading_day_from(date(year, month, 1), trades_on)
    if month % 2:
        return None
    middle = date(year, month, 15)
    wednesday = middle + timedelta(days=(2 - middle.weekday() + 3) % 7 - 3)
    return _trading_day_from(wednesday, trades_on)


def future_expiries(
    contract: FutureContract, today: date, trades_on: TradesOn
) -> list[date]:
    found: list[date] = []
    month = today.replace(day=1)
    while len(found) < EXPIRY_COUNT:
        expiry = _expiry_in(contract, month.year, month.month, trades_on)
        if expiry is not None and expiry > today:
            found.append(expiry)
        month = add_months(month, 1)
    return found


def future_code(contract: FutureContract, expiry: date) -> str:
    letter = MONTH_LETTERS[expiry.month - 1]
    return f"{CODE_ROOTS[contract]}{letter}{expiry.year % 100:02d}"


def quoted_spot(contract: FutureContract, value: Decimal) -> Decimal:
    """O preço à vista na unidade do contrato: pontos na bolsa, reais por US$ 1.000 no dólar."""
    return value * DOLLAR_QUOTE if contract is FutureContract.DOLLAR else value


def on_step(contract: FutureContract, value: Decimal) -> Decimal:
    step = PRICE_STEPS[contract]
    return (value / step).quantize(Decimal(1), ROUND_HALF_UP) * step


def future_price(
    contract: FutureContract,
    spot: Decimal,
    today: date,
    expiry: date,
    annual_rate: Decimal,
) -> Decimal:
    """O preço à vista (`spot`, na unidade do contrato) corrigido pelo juro até o vencimento."""
    growth = (1 + float(annual_rate)) ** years_to(today, expiry)
    return on_step(contract, spot * Decimal(str(growth)))
