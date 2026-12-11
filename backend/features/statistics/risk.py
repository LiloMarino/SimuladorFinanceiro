"""
Retornos e risco sobre os snapshots diários. Cada snapshot é um dia útil, então
anualizar é multiplicar por 252 (retorno) ou por √252 (volatilidade).
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from itertools import groupby

from backend.core import repository
from backend.core.daily_stats import DailyStats
from backend.core.enum import IndicatorSeries
from backend.core.indicators import index_daily_rate
from backend.core.periods import BUSINESS_DAYS_PER_YEAR
from backend.core.rates import compound
from backend.core.repository.economic import IndicatorHistory
from backend.core.utils import subtract_business_days
from backend.core.volatility import (
    ROLLING_WINDOW,
    VOLATILITY_ANNUALIZER,
    DailyReturns,
    log_return,
)


@dataclass(frozen=True)
class MonthlyReturn:
    month: date
    value: Decimal
    cdi: Decimal


def quota_series(returns: list[Decimal]) -> list[Decimal]:
    """
    Cota que só os rendimentos movem (como a cota de um fundo), partindo de 1:
    o aporte não disfarça queda nem conta como ganho.
    """
    quotas = []
    quota = Decimal(1)
    for daily in returns:
        quota *= 1 + daily
        quotas.append(quota)
    return quotas


def drawdown_curve(rows: list[DailyStats]) -> DailyReturns:
    """Quanto a cota está abaixo do maior valor já alcançado, em cada dia com rendimento."""
    return [(row.day, row.drawdown) for row in rows if row.drawdown is not None]


def max_drawdown(stats: DailyStats) -> Decimal | None:
    """Maior queda a partir de um pico, medida na cota; None sem rendimento."""
    return stats.max_drawdown if stats.returns else None


def time_underwater(stats: DailyStats) -> int | None:
    """Maior sequência de pregões com a cota abaixo do pico anterior."""
    return stats.longest_underwater if stats.returns else None


def annual_volatility(stats: DailyStats) -> Decimal | None:
    """Desvio-padrão amostral dos retornos logarítmicos x √252, das somas guardadas; None com menos de 2 retornos."""
    n = stats.returns
    if n < 2:
        return None
    variance = max(
        (stats.log_squares - stats.log_sum * stats.log_sum / n) / (n - 1), Decimal(0)
    )
    return variance.sqrt() * VOLATILITY_ANNUALIZER


def rolling_volatility(
    rows: list[DailyStats], window: int = ROLLING_WINDOW
) -> DailyReturns:
    """Volatilidade anual dos últimos `window` pregões com rendimento, a partir do pregão `window`."""
    days = [(row.day, row.log_return) for row in rows if row.log_return is not None]
    returns = [r for _, r in days]
    if len(returns) < window:
        return []

    # Janela deslizante: a soma e a soma dos quadrados andam um pregão por vez,
    # então cada ponto custa O(1) e o desvio sai de (Σx² - (Σx)²/n) / (n - 1).
    total = sum(returns[:window], Decimal(0))
    squares = sum((r * r for r in returns[:window]), Decimal(0))
    annualizer = VOLATILITY_ANNUALIZER
    series = []
    for end in range(window, len(returns) + 1):
        if end > window:
            entering, leaving = returns[end - 1], returns[end - 1 - window]
            total += entering - leaving
            squares += entering * entering - leaving * leaving
        variance = max((squares - total * total / window) / (window - 1), Decimal(0))
        series.append((days[end - 1][0], variance.sqrt() * annualizer))
    return series


def annualize_growth(cumulative: Decimal, periods: int) -> Decimal:
    """Um acumulado de `periods` pregões composto para um ano."""
    if cumulative <= -1:
        return Decimal(-1)
    return compound(cumulative, Decimal(BUSINESS_DAYS_PER_YEAR) / periods)


def annual_return(stats: DailyStats) -> Decimal | None:
    """Retorno da cota composto para um ano: cota_final^(252/n) - 1."""
    if not stats.returns:
        return None
    return annualize_growth(stats.quota - 1, stats.returns)


# As taxas já calculadas valem para a série em memória a que pertencem: quando o
# repositório recarrega o CDI, a série é outra e as tabelas recomeçam vazias. A
# tabela logarítmica nasce junto da simples, e cada taxa entra nela na primeira leitura.
_cdi_memo: tuple[IndicatorHistory | None, dict[date, Decimal], dict[date, Decimal]] = (
    None,
    {},
    {},
)


def cdi_return(day: date, simulation_id: int | None = None) -> Decimal:
    """
    O que um título de 100% do CDI rendeu entre o snapshot anterior e `day`: a
    taxa do dia útil anterior, na série da partida `simulation_id` (sem ela, a da ativa).
    """
    global _cdi_memo
    history = repository.economic.get_history(IndicatorSeries.CDI, simulation_id)
    if _cdi_memo[0] is not history:
        _cdi_memo = (history, {}, {})
    rates = _cdi_memo[1]
    rate = rates.get(day)
    if rate is None:
        daily = index_daily_rate(
            IndicatorSeries.CDI, subtract_business_days(day, 1), simulation_id
        )
        rate = rates[day] = daily if daily is not None else Decimal(0)
    return rate


def cdi_log_return(day: date, simulation_id: int | None = None) -> Decimal:
    """O `cdi_return` de `day` em escala logarítmica, para medir o excesso sobre o CDI."""
    rate = cdi_return(day, simulation_id)
    log_rates = _cdi_memo[2]
    log_rate = log_rates.get(day)
    if log_rate is None:
        log_rate = log_rates[day] = log_return(rate)
    return log_rate


def sharpe_ratio(stats: DailyStats) -> Decimal | None:
    """
    (retorno anual - CDI anual) ÷ volatilidade anual, com os anuais como a média
    diária x 252, ambos em escala logarítmica.
    """
    volatility = annual_volatility(stats)
    if not volatility:
        return None
    return stats.excess_sum / stats.returns * BUSINESS_DAYS_PER_YEAR / volatility


def sortino_ratio(stats: DailyStats) -> Decimal | None:
    """
    Como o Sharpe, mas o risco é só a oscilação para baixo do CDI: o desvio
    calculado apenas com os dias que renderam menos que o CDI (os outros contam zero).
    """
    n = stats.returns
    if n < 2:
        return None
    downside = (stats.downside_sum / n).sqrt() * VOLATILITY_ANNUALIZER
    if not downside:
        return None
    return stats.excess_sum / n * BUSINESS_DAYS_PER_YEAR / downside


def worst_month(stats: DailyStats) -> Decimal | None:
    """O pior mês, com o mês em curso contando como na amostra; None sem rendimento."""
    if stats.month is None:
        return None
    current = stats.month_value - 1
    return current if stats.worst_month is None else min(stats.worst_month, current)


def month_count(stats: DailyStats) -> int:
    """Os meses da amostra: os fechados e o em curso."""
    return stats.months + (stats.month is not None)


def monthly_returns(days: DailyReturns) -> list[MonthlyReturn]:
    """Retornos diários e CDI compostos por mês civil, um item por mês da amostra."""
    months = []
    for month, group in groupby(days, key=lambda d: d[0].replace(day=1)):
        value = cdi = Decimal(1)
        for day, daily in group:
            value *= 1 + daily
            cdi *= 1 + cdi_return(day)
        months.append(MonthlyReturn(month=month, value=value - 1, cdi=cdi - 1))
    return months


def monthly_returns_of(rows: list[DailyStats]) -> list[MonthlyReturn]:
    """Os retornos compostos de cada mês civil, lidos da última linha de cada um."""
    last_of_month = {row.month: row for row in rows if row.month is not None}
    return [
        MonthlyReturn(month=month, value=row.month_value - 1, cdi=row.month_cdi - 1)
        for month, row in last_of_month.items()
    ]
