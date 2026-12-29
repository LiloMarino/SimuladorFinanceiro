"""As séries de opções: vencimentos, preços combinados e o código de cada uma."""

from collections.abc import Callable
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

from backend.core.dates import add_months
from backend.core.enum import OptionKind
from backend.core.money import CENT
from backend.core.utils import is_business_day

# Se houve pregão no dia
type TradesOn = Callable[[date], bool]

# Vencimentos à frente e a distância de cada preço combinado ao preço de hoje
EXPIRY_COUNT = 3
STRIKE_DISTANCES = tuple(
    Decimal(value) for value in ("-0.10", "-0.05", "0", "0.05", "0.10")
)
# Os passos legíveis de preço, e a fração do preço da ação que um passo alcança no máximo
STRIKE_STEPS = tuple(
    Decimal(value)
    for value in ("0.01", "0.05", "0.10", "0.25", "0.50", "1", "2.50", "5", "10", "25",
                  "50", "100", "250", "500", "1000")
)  # fmt: skip
STRIKE_STEP_SHARE = Decimal("0.02")

# A letra do mês no código, como na B3: A a L para a compra, M a X para a venda
CALL_MONTHS = "ABCDEFGHIJKL"
PUT_MONTHS = "MNOPQRSTUVWX"


def trading_day_on_or_before(day: date, trades_on: TradesOn) -> date:
    while not (is_business_day(day) and trades_on(day)):
        day -= timedelta(days=1)
    return day


def third_friday(year: int, month: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(4 - first.weekday()) % 7 + 14)


def option_expiries(today: date, trades_on: TradesOn) -> list[date]:
    """Os próximos vencimentos adiante de hoje: a terceira sexta do mês, ou o pregão anterior."""
    found: list[date] = []
    month = today.replace(day=1)
    while len(found) < EXPIRY_COUNT:
        expiry = trading_day_on_or_before(
            third_friday(month.year, month.month), trades_on
        )
        if expiry > today:
            found.append(expiry)
        month = add_months(month, 1)
    return found


def listed_since(expiry: date, trades_on: TradesOn) -> date:
    """O pregão em que o vencimento entrou na lista: o do vencimento `EXPIRY_COUNT` meses antes."""
    month = add_months(expiry.replace(day=1), -EXPIRY_COUNT)
    return trading_day_on_or_before(third_friday(month.year, month.month), trades_on)


def _strike_step(spot: Decimal) -> Decimal:
    limit = spot * STRIKE_STEP_SHARE
    return max((s for s in STRIKE_STEPS if s <= limit), default=STRIKE_STEPS[0])


def strikes(spot: Decimal) -> list[tuple[Decimal, Decimal]]:
    """Os preços combinados de hoje com a distância de cada um, sem repetir preço."""
    step = _strike_step(spot)
    found: dict[Decimal, Decimal] = {}
    for distance in sorted(STRIKE_DISTANCES, key=abs):
        steps = (spot * (1 + distance) / step).quantize(Decimal(1), ROUND_HALF_UP)
        strike = (steps * step).quantize(CENT)
        if strike > 0:
            found.setdefault(strike, distance)
    return [(found[strike], strike) for strike in sorted(found)]


def distance_label(distance: Decimal) -> str:
    if distance == 0:
        return "preço de hoje"
    sign = "+" if distance > 0 else "\N{MINUS SIGN}"
    percent = abs(distance) * 100
    # A distância que arredondaria para zero ganha uma casa
    digits = f"{percent:.0f}" if percent >= Decimal("0.5") else f"{percent:.1f}"
    return f"{sign}{digits.replace('.', ',')}%"


def option_code(ticker: str, kind: OptionKind, expiry: date, strike: Decimal) -> str:
    """O código da série no molde da B3: a raiz do papel, a letra do mês e o preço combinado."""
    months = CALL_MONTHS if kind is OptionKind.CALL else PUT_MONTHS
    digits = format((strike * 10).normalize(), "f").replace(".", "")
    return f"{ticker.rstrip('0123456789')}{months[expiry.month - 1]}{digits}"
