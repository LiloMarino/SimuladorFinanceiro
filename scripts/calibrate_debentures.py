"""
Calibração das debêntures (`backend/features/debentures/`): roda as notas e o calote em
futuros gerados aqui mesmo, sem banco de dados, e mede quantas empresas ficam em cada nota,
quanto tempo passa entre a primeira queda de nota e o calote e quanto rende uma carteira de
cada nota já com os calotes. Os futuros de ajuste e os de conferência têm sementes
separadas.

    python -m scripts.calibrate_debentures            # 200 + 200 futuros
    python -m scripts.calibrate_debentures --runs 30  # rodada rápida

Como os futuros são feitos: a economia alterna entre o normal e a recessão (em média uma
recessão a cada 6 anos, com 1 ano de duração), e o desemprego e o PIB de 12 meses andam
para o pico da recessão e voltam. Cada futuro tem 30 ações, cada uma com a sua oscilação
própria e a do mercado, que cai e oscila mais na recessão. A nota se refaz na virada do mês
com a régua do jogo, e a ação que dá calote é trocada por uma nova.

Como ler:

- **Notas**: a fração das empresas em cada nota, nos meses normais e nos de recessão.
- **Queda até o calote**: os meses entre a primeira queda de nota da sequência que levou ao
  calote e o calote. Mediana (p10; p90).
- **Carteira**: o que um título comprado a cada nota rende em 12 meses acima do CDI, já com
  os calotes (o acordo paga a fração sorteada do que o título valia). "Normal" são as
  janelas sem nenhum mês de recessão; "recessão", as com 6 meses ou mais.
"""

from __future__ import annotations

import argparse
import math
import statistics
import sys
import time
from collections import Counter, defaultdict
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from itertools import repeat

import numpy as np

from backend.core.dates import add_months
from backend.core.enum import CreditGrade
from backend.features.banks.rules import PEAK_GDP, PEAK_UNEMPLOYMENT
from backend.features.debentures.default import draw_default
from backend.features.debentures.grade import grade_of_score
from backend.features.debentures.rules import (
    GRADE_SPREAD,
    GRADES,
    ISSUER_GRADES,
    STOCK_WINDOW_SESSIONS,
)
from backend.features.economy.growth import NEUTRAL_UNEMPLOYMENT, TREND

YEARS = 10
MONTHS = YEARS * 12
STOCKS = 30
SESSIONS_PER_MONTH = 21
WORKERS = 6
CHECK_SEED_OFFSET = 1_000_000
START = date(2030, 1, 1)
# O CDI dos futuros: o que importa é o que cada nota rende acima dele
CDI = 0.10
HOLD_MONTHS = 12

# A economia: a chance ao mês de entrar e de sair da recessão
RECESSION_START = 1 / 72
RECESSION_END = 1 / 12
# Quanto o desemprego e o PIB andam ao mês para o alvo do regime
MACRO_PACE = 0.25
# O mercado ao ano: retorno e oscilação, no normal e na recessão
MARKET = {False: (0.08, 0.18), True: (-0.25, 0.32)}
# A oscilação própria de cada ação ao ano, sorteada nesta faixa, e quanto ela cresce na
# recessão
OWN_VOLATILITY = (0.15, 0.55)
RECESSION_OWN_FACTOR = 1.4

GROUP_LABELS = {"ajuste": "Futuros de ajuste", "conferencia": "Futuros de conferência"}


@dataclass
class Stock:
    ticker: str
    own_volatility: float
    beta: float
    closes: list[float]
    grades: list[CreditGrade | None] = field(default_factory=list)
    # O mês em que começou a sequência de quedas de nota que está em curso
    fall_start: int | None = None


@dataclass
class Holding:
    grade: CreditGrade
    ticker: str
    bought: int
    value: float = 1.0
    defaulted: bool = False


@dataclass
class FutureResult:
    grades: dict[bool, Counter[str]] = field(
        default_factory=lambda: {False: Counter(), True: Counter()}
    )
    fall_to_default: list[int] = field(default_factory=list)
    defaults: int = 0
    # Por nota, o excesso sobre o CDI em 12 meses, nas janelas normais e nas de recessão
    excess: dict[str, dict[str, list[float]]] = field(
        default_factory=lambda: defaultdict(lambda: {"normal": [], "recessao": []})
    )


def new_stock(rng: np.random.Generator, ticker: str, recession: bool) -> Stock:
    """Uma ação nova com 12 meses de preço já andados no regime de hoje."""
    stock = Stock(
        ticker=ticker,
        own_volatility=float(rng.uniform(*OWN_VOLATILITY)),
        beta=float(rng.uniform(0.6, 1.4)),
        closes=[100.0],
    )
    for _ in range(STOCK_WINDOW_SESSIONS):
        market = market_day(rng, recession)
        stock.closes.append(stock.closes[-1] * step(rng, stock, market, recession))
    return stock


def market_day(rng: np.random.Generator, recession: bool) -> float:
    drift, volatility = MARKET[recession]
    daily_vol = volatility / math.sqrt(252)
    return drift / 252 - daily_vol**2 / 2 + daily_vol * float(rng.standard_normal())


def step(
    rng: np.random.Generator, stock: Stock, market: float, recession: bool
) -> float:
    own = stock.own_volatility * (RECESSION_OWN_FACTOR if recession else 1)
    daily_own = own / math.sqrt(252)
    log_return = (
        stock.beta * market
        - daily_own**2 / 2
        + daily_own * float(rng.standard_normal())
    )
    return math.exp(log_return)


def stock_grade(closes: list[float]) -> CreditGrade:
    """A régua do jogo sobre o preço, com a oscilação e a queda em float para caber no
    tempo: as mesmas contas de `stock_risk`, desvio dos retornos logarítmicos x √252."""
    window = np.array(closes[-(STOCK_WINDOW_SESSIONS + 1) :])
    returns = np.diff(np.log(window))
    volatility = float(np.std(returns, ddof=1) * math.sqrt(252))
    drawdown = max(0.0, 1 - window[-1] / window.max())
    score = Decimal(str(round((volatility + drawdown) * 100, 6)))
    return grade_of_score(score)


def run_future(seed: int, group: str) -> FutureResult:
    rng = np.random.default_rng(seed)
    result = FutureResult()
    recession = False
    unemployment = float(NEUTRAL_UNEMPLOYMENT)
    gdp = float(TREND)
    serial = STOCKS
    stocks = [new_stock(rng, f"S{index}", recession) for index in range(STOCKS)]
    holdings: list[Holding] = []
    regimes: list[bool] = []

    for month in range(MONTHS):
        if recession:
            recession = rng.random() >= RECESSION_END
        else:
            recession = rng.random() < RECESSION_START
        regimes.append(recession)
        target_unemployment = PEAK_UNEMPLOYMENT if recession else NEUTRAL_UNEMPLOYMENT
        target_gdp = PEAK_GDP if recession else TREND
        unemployment += MACRO_PACE * (float(target_unemployment) - unemployment)
        gdp += MACRO_PACE * (float(target_gdp) - gdp)

        for _ in range(SESSIONS_PER_MONTH):
            market = market_day(rng, recession)
            for stock in stocks:
                stock.closes.append(
                    stock.closes[-1] * step(rng, stock, market, recession)
                )
        for stock in stocks:
            del stock.closes[: -(STOCK_WINDOW_SESSIONS + 1)]

        month_day = add_months(START, month)
        cdi_month = (1 + CDI) ** (1 / 12)
        for holding in holdings:
            if not holding.defaulted:
                spread = float(GRADE_SPREAD[holding.grade])
                holding.value *= cdi_month * (1 + spread) ** (1 / 12)

        replaced: list[int] = []
        for index, stock in enumerate(stocks):
            grade = stock_grade(stock.closes)
            previous = stock.grades[-1] if stock.grades else None
            if previous is not None:
                worse = GRADES.index(grade) > GRADES.index(previous)
                better = GRADES.index(grade) < GRADES.index(previous)
                if worse and stock.fall_start is None:
                    stock.fall_start = month
                elif better:
                    stock.fall_start = None
            stock.grades.append(grade)
            result.grades[recession][grade.value] += 1

            draw = draw_default(
                seed=seed,
                issuer=stock.ticker,
                month=month_day,
                grade=grade,
                unemployment=Decimal(str(round(unemployment, 6))),
                gdp=Decimal(str(round(gdp, 6))),
            )
            if draw.defaulted and draw.recovery is not None:
                result.defaults += 1
                if stock.fall_start is not None:
                    result.fall_to_default.append(month - stock.fall_start)
                for holding in holdings:
                    if holding.ticker == stock.ticker and not holding.defaulted:
                        holding.value *= float(draw.recovery)
                        holding.defaulted = True
                replaced.append(index)
            elif grade in ISSUER_GRADES:
                holdings.append(Holding(grade=grade, ticker=stock.ticker, bought=month))

        for index in replaced:
            serial += 1
            stocks[index] = new_stock(rng, f"S{serial}", recession)

        still: list[Holding] = []
        for holding in holdings:
            if month - holding.bought < HOLD_MONTHS:
                still.append(holding)
                continue
            window = regimes[holding.bought + 1 : month + 1]
            excess = holding.value / (1 + CDI) - 1
            in_recession = sum(window)
            if in_recession == 0:
                result.excess[holding.grade.value]["normal"].append(excess)
            elif in_recession >= HOLD_MONTHS // 2:
                result.excess[holding.grade.value]["recessao"].append(excess)
        holdings = still

    result.excess = dict(result.excess)
    return result


def percentiles(values: Sequence[float]) -> str:
    if not values:
        return "sem dados"
    ordered = sorted(values)
    p10 = ordered[int(0.1 * (len(ordered) - 1))]
    p90 = ordered[int(0.9 * (len(ordered) - 1))]
    return f"{statistics.median(ordered):.0f} ({p10:.0f}; {p90:.0f})"


def report(label: str, results: list[FutureResult]) -> bool:
    print(f"\n## {label}: {len(results)} futuros de {YEARS} anos, {STOCKS} ações cada")
    print("\nNotas (fração das empresas-mês)")
    print(f"{'':>6} {'normal':>8} {'recessão':>9}")
    totals = {
        regime: sum((r.grades[regime] for r in results), Counter())
        for regime in (False, True)
    }
    for grade in GRADES:
        cells = [
            totals[regime][grade.value] / max(1, sum(totals[regime].values()))
            for regime in (False, True)
        ]
        print(f"{grade.value:>6} {cells[0]:>8.1%} {cells[1]:>9.1%}")

    falls = [months for r in results for months in r.fall_to_default]
    defaults = sum(r.defaults for r in results)
    print(
        f"\nCalotes: {defaults}. Meses da primeira queda ao calote: {percentiles(falls)}"
    )

    print("\nCarteira: rendimento de 12 meses acima do CDI, média (títulos)")
    print(f"{'':>6} {'normal':>18} {'recessão':>18}")
    means: dict[str, dict[str, float]] = {}
    for grade in GRADES[:-1]:
        row = []
        means[grade.value] = {}
        for regime in ("normal", "recessao"):
            values = [
                v
                for r in results
                for v in r.excess.get(grade.value, {}).get(regime, [])
            ]
            mean = statistics.fmean(values) if values else float("nan")
            means[grade.value][regime] = mean
            row.append(f"{mean:>+8.2%} ({len(values):>7})")
        print(f"{grade.value:>6} {row[0]:>18} {row[1]:>18}")

    normal_ok = means["B"]["normal"] > means["AAA"]["normal"]
    recession_ok = means["B"]["recessao"] < means["AAA"]["recessao"]
    print(
        f"\nB rende mais que AAA no normal: {'sim' if normal_ok else 'não'}; "
        f"menos na recessão: {'sim' if recession_ok else 'não'}"
    )
    return normal_ok and recession_ok


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument(
        "--runs",
        type=int,
        default=200,
        help="futuros de ajuste e, à parte, de conferência",
    )
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # pyright: ignore[reportAttributeAccessIssue]
    started = time.monotonic()
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        groups = {
            group: list(
                pool.map(
                    run_future,
                    range(first + 1, first + args.runs + 1),
                    repeat(group),
                    chunksize=5,
                )
            )
            for first, group in ((0, "ajuste"), (CHECK_SEED_OFFSET, "conferencia"))
        }
    passed = [report(GROUP_LABELS[group], results) for group, results in groups.items()]
    print(f"\n{2 * args.runs} futuros em {time.monotonic() - started:.0f} s")
    if not all(passed):
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
