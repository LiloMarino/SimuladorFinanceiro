"""Retorno acumulado da cota e as referências do mesmo período (CDI e IBOV)."""

from datetime import date
from decimal import Decimal

from backend.core.daily_stats import DailyPoint
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.enum import IndicatorSeries
from backend.core.indicators import last_known_value
from backend.core.volatility import DailyReturns
from backend.features.statistics.risk import (
    annualize_growth,
    cdi_return,
    quota_series,
)


def cumulative_returns(
    history: list[PatrimonialHistoryDTO], days: DailyReturns
) -> DailyReturns:
    """Cota - 1 em cada dia, partindo de 0 no primeiro snapshot."""
    if not history:
        return []
    quotas = quota_series([r for _, r in days])
    return [(history[0].snapshot_date, Decimal(0))] + [
        (day, quota - 1) for (day, _), quota in zip(days, quotas, strict=True)
    ]


def cumulative_curve(rows: list[DailyPoint]) -> DailyReturns:
    """Cota - 1 em cada dia com rendimento, lida das linhas diárias, partindo de 0 no primeiro dia."""
    if not rows:
        return []
    return [(rows[0].day, Decimal(0))] + [
        (row.day, row.quota - 1) for row in rows if row.drawdown is not None
    ]


def cdi_cumulative(dates: list[date], simulation_id: int | None = None) -> DailyReturns:
    """Quanto um título de 100% do CDI acumulou desde a primeira data, em cada data, na série da partida."""
    if not dates:
        return []
    growth = Decimal(1)
    series = [(dates[0], Decimal(0))]
    for day in dates[1:]:
        growth *= 1 + cdi_return(day, simulation_id)
        series.append((day, growth - 1))
    return series


def ibov_cumulative(
    dates: list[date], simulation_id: int | None = None
) -> DailyReturns:
    """Variação do Ibovespa desde a primeira data, na série da partida; vazia sem dado do índice."""
    base = (
        last_known_value(IndicatorSeries.IBOV, dates[0], simulation_id=simulation_id)
        if dates
        else None
    )
    if not base:
        return []
    series = []
    for day in dates:
        level = last_known_value(IndicatorSeries.IBOV, day, simulation_id=simulation_id)
        series.append((day, level / base - 1 if level else Decimal(0)))
    return series


def annualize(cumulative: DailyReturns) -> Decimal | None:
    """Acumulado de uma série de referência composto para um ano."""
    if len(cumulative) < 2:
        return None
    return annualize_growth(cumulative[-1][1], len(cumulative) - 1)
