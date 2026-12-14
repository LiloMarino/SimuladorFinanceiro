"""
Nota geral de desempenho (D10): quatro eixos de peso igual, cada um a média das
suas métricas, e cada métrica convertida em pontos por faixas fixas, iguais em
toda partida, para que a nota compare partidas diferentes.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal, getcontext
from functools import lru_cache
from typing import get_args

from backend.core.daily_stats import Balance, DailyStats, MonthClose
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.statistics_report import (
    ScoreAxis,
    ScoreAxisDTO,
    ScoreDTO,
    ScoreMetric,
    ScoreMetricDTO,
    SeriesPointDTO,
)
from backend.core.enum import IndicatorSeries
from backend.core.indicators import last_known_value
from backend.core.periods import BUSINESS_DAYS_PER_YEAR
from backend.core.volatility import ROLLING_WINDOW, log_return
from backend.features.statistics import risk

# Abaixo de ~3 meses, anualizar engana: 10 dias com +2% viram ~64% ao ano
MIN_SCORE_DAYS = ROLLING_WINDOW


@dataclass(frozen=True)
class Band:
    """A reta que leva o valor da métrica a pontos: `zero` vale 0 e `hundred` vale 100."""

    metric: ScoreMetric
    axis: ScoreAxis
    zero: Decimal
    hundred: Decimal

    def points(self, value: Decimal) -> Decimal:
        """Pontos na reta, com chão 0 e sem teto."""
        return max(Decimal(0), 100 * (value - self.zero) / (self.hundred - self.zero))


BANDS = [
    Band("return_over_cdi", "return", Decimal("-0.10"), Decimal("0.10")),
    Band("return_over_ibov", "return", Decimal("-0.15"), Decimal("0.15")),
    Band("max_drawdown", "risk", Decimal("0.50"), Decimal(0)),
    Band("annual_volatility", "risk", Decimal("0.40"), Decimal(0)),
    Band("time_underwater", "risk", Decimal(BUSINESS_DAYS_PER_YEAR), Decimal(0)),
    Band("worst_month", "risk", Decimal("-0.20"), Decimal(0)),
    Band("months_above_cdi", "consistency", Decimal(0), Decimal(1)),
    Band("positive_months", "consistency", Decimal(0), Decimal(1)),
    Band("sharpe_ratio", "efficiency", Decimal(-1), Decimal(2)),
    Band("sortino_ratio", "efficiency", Decimal(-1), Decimal(3)),
]


def build_score(values: Mapping[ScoreMetric, Decimal | None]) -> ScoreDTO:
    """
    Decomposição completa da nota: cada métrica com o valor e os pontos, cada eixo
    com a média das métricas medidas (a que falta sai da média), e o total como a
    soma dos eixos que têm alguma métrica.
    """
    axes = []
    for axis in get_args(ScoreAxis.__value__):
        metrics = [
            ScoreMetricDTO(
                metric=band.metric,
                value=values.get(band.metric),
                points=_points(band, values.get(band.metric)),
            )
            for band in BANDS
            if band.axis == axis
        ]
        measured = [m.points for m in metrics if m.points is not None]
        axes.append(
            ScoreAxisDTO(
                axis=axis,
                points=sum(measured, Decimal(0)) / len(measured) if measured else None,
                metrics=metrics,
            )
        )
    total = sum((a.points for a in axes if a.points is not None), Decimal(0))
    return ScoreDTO(total=total, axes=axes)


@dataclass(frozen=True, slots=True)
class DayMarket:
    """O que o mercado fez no dia e o passo lê: o CDI (simples e logarítmico) e o nível do Ibovespa."""

    cdi: Decimal
    cdi_log: Decimal
    ibov: Decimal | None


def market_on(day: date, simulation_id: int | None = None) -> DayMarket:
    """O mercado do dia, nas séries da partida `simulation_id` (sem ela, a da ativa)."""
    return DayMarket(
        cdi=risk.cdi_return(day, simulation_id),
        cdi_log=risk.cdi_log_return(day, simulation_id),
        ibov=last_known_value(IndicatorSeries.IBOV, day, simulation_id=simulation_id),
    )


def first_day(today: Balance, market: DayMarket) -> DailyStats:
    """O estado do primeiro dia do jogador: nada andou ainda, e o Ibovespa do dia vira a base."""
    return DailyStats(
        day=today.day,
        periods=0,
        returns=0,
        quota=Decimal(1),
        peak=Decimal(1),
        max_drawdown=Decimal(0),
        underwater=0,
        longest_underwater=0,
        log_sum=Decimal(0),
        log_squares=Decimal(0),
        excess_sum=Decimal(0),
        downside_sum=Decimal(0),
        month=None,
        month_value=Decimal(1),
        month_cdi=Decimal(1),
        worst_month=None,
        months=0,
        months_above_cdi=0,
        positive_months=0,
        cdi_growth=Decimal(1),
        ibov_base=market.ibov,
        ibov_level=market.ibov,
        log_return=None,
        drawdown=None,
        score=None,
    )


def advance(
    previous: DailyStats, prior: Balance, today: Balance, market: DayMarket
) -> DailyStats:
    """
    O estado de `today` a partir do estado e do balanço da véspera: o único cálculo
    da caminhada da nota, que o motor roda a cada pregão e o reconstrutor repete
    sobre os snapshots. A véspera sem patrimônio só avança os dias, o CDI e o Ibovespa.
    """
    cdi_growth = previous.cdi_growth * (1 + market.cdi)
    ibov_level = market.ibov if previous.ibov_base else previous.ibov_level
    if prior.networth <= 0:
        return replace(
            previous,
            day=today.day,
            periods=previous.periods + 1,
            cdi_growth=cdi_growth,
            ibov_level=ibov_level,
            log_return=None,
            drawdown=None,
            score=None,
        )

    contribution = today.contribution - prior.contribution
    gain = today.networth - contribution - prior.networth
    daily = gain / prior.networth

    quota = previous.quota * (1 + daily)
    peak = max(previous.peak, quota)
    drawdown = (peak - quota) / peak
    underwater = previous.underwater + 1 if drawdown > 0 else 0

    # Volatilidade, Sharpe e Sortino somam o retorno em escala logarítmica
    logged = log_return(daily)
    excess = logged - market.cdi_log

    # O mês corrente fecha no resumo quando o dia abre outro
    month = today.day.replace(day=1)
    months = previous.months
    months_above_cdi = previous.months_above_cdi
    positive_months = previous.positive_months
    worst_month = previous.worst_month
    month_value, month_cdi = previous.month_value, previous.month_cdi
    if month != previous.month:
        if previous.month is not None:
            closed = month_value - 1
            worst_month = closed if worst_month is None else min(worst_month, closed)
            months += 1
            months_above_cdi += closed > month_cdi - 1
            positive_months += closed > 0
        month_value = month_cdi = Decimal(1)
    month_value *= 1 + daily
    month_cdi *= 1 + market.cdi

    return DailyStats(
        day=today.day,
        periods=previous.periods + 1,
        returns=previous.returns + 1,
        quota=quota,
        peak=peak,
        max_drawdown=max(previous.max_drawdown, drawdown),
        underwater=underwater,
        longest_underwater=max(previous.longest_underwater, underwater),
        log_sum=previous.log_sum + logged,
        log_squares=previous.log_squares + logged * logged,
        excess_sum=previous.excess_sum + excess,
        downside_sum=previous.downside_sum + min(excess, Decimal(0)) ** 2,
        month=month,
        month_value=month_value,
        month_cdi=month_cdi,
        worst_month=worst_month,
        months=months,
        months_above_cdi=months_above_cdi,
        positive_months=positive_months,
        cdi_growth=cdi_growth,
        ibov_base=previous.ibov_base,
        ibov_level=ibov_level,
        log_return=logged,
        drawdown=drawdown,
        score=None,
    )


def day_stats(
    base: tuple[DailyStats, Balance] | None, today: Balance, market: DayMarket
) -> DailyStats:
    """A linha do dia completa, com a nota: `base` é a última linha anterior ao dia e o balanço dela (nada, no primeiro dia)."""
    stats = (
        first_day(today, market)
        if base is None
        else advance(base[0], base[1], today, market)
    )
    return replace(stats, score=score_total(score_values(stats)))


def rebuild(
    history: list[PatrimonialHistoryDTO],
    simulation_id: int | None = None,
    *,
    scored: bool = True,
) -> list[DailyStats]:
    """
    As linhas diárias refeitas sobre os snapshots, pelo mesmo passo do motor; sem
    `scored`, a coluna da nota fica vazia e `score_dto` a lê do estado quando precisa.
    """
    rows: list[DailyStats] = []
    base: tuple[DailyStats, Balance] | None = None
    for snapshot in history:
        today = Balance(
            snapshot.snapshot_date,
            snapshot.total_networth,
            snapshot.total_contribution,
        )
        market = market_on(today.day, simulation_id)
        if scored:
            stats = day_stats(base, today, market)
        elif base is None:
            stats = first_day(today, market)
        else:
            stats = advance(base[0], base[1], today, market)
        rows.append(stats)
        base = (stats, today)
    return rows


# O CDI e o Ibovespa do dia são os mesmos para todo jogador: o acumulado do mercado
# anualiza uma vez por dia. A chave guarda o texto exato do acumulado, com a escala dele, e a
# precisão e o arredondamento do contexto, que decidem o resultado da potência.
@lru_cache(maxsize=8)
def _annualized_market(
    exact: str,
    periods: int,
    precision: int,
    rounding: str,
) -> Decimal:
    return risk.annualize_growth(Decimal(exact), periods)


def annualize_market(cumulative: Decimal, periods: int) -> Decimal:
    """`risk.annualize_growth` de um acumulado de mercado, calculado uma vez por valor."""
    context = getcontext()
    return _annualized_market(str(cumulative), periods, context.prec, context.rounding)


def score_values(stats: DailyStats) -> dict[ScoreMetric, Decimal | None] | None:
    """As dez métricas da nota sobre o estado do dia; None com menos de 63 retornos."""
    n = stats.returns
    if n < MIN_SCORE_DAYS:
        return None

    annual = risk.annual_return(stats)
    cdi = annualize_market(stats.cdi_growth - 1, stats.periods)
    ibov = (
        annualize_market(
            stats.ibov_level / stats.ibov_base - 1 if stats.ibov_level else Decimal(0),
            stats.periods,
        )
        if stats.ibov_base
        else None
    )
    volatility = risk.annual_volatility(stats)

    # O mês corrente entra como na amostra: composto até o último dia visto
    month_value, month_cdi = stats.month_value - 1, stats.month_cdi - 1
    months = risk.month_count(stats)
    above_cdi = stats.months_above_cdi + (month_value > month_cdi)
    positive = stats.positive_months + (month_value > 0)

    return {
        "return_over_cdi": _excess(annual, cdi),
        "return_over_ibov": _excess(annual, ibov),
        "max_drawdown": stats.max_drawdown,
        "annual_volatility": volatility,
        "time_underwater": Decimal(stats.longest_underwater),
        "worst_month": risk.worst_month(stats),
        "months_above_cdi": Decimal(above_cdi) / months,
        "positive_months": Decimal(positive) / months,
        "sharpe_ratio": risk.sharpe_ratio(stats),
        "sortino_ratio": risk.sortino_ratio(stats),
    }


def score_total(values: Mapping[ScoreMetric, Decimal | None] | None) -> Decimal | None:
    """A nota total de `build_score` sem montar o detalhe: o dia a dia do motor só precisa do número."""
    if values is None:
        return None
    total = Decimal(0)
    for axis in get_args(ScoreAxis.__value__):
        points = [
            band.points(value)
            for band in BANDS
            if band.axis == axis and (value := values.get(band.metric)) is not None
        ]
        if points:
            total += sum(points, Decimal(0)) / len(points)
    return total


def score_dto(stats: DailyStats) -> ScoreDTO | None:
    """A nota detalhada sobre o estado do dia; None com menos de 63 retornos."""
    values = score_values(stats)
    return None if values is None else build_score(values)


def player_score(history: list[PatrimonialHistoryDTO]) -> ScoreDTO | None:
    """Nota de um jogador sobre os snapshots dele; None com menos de 63 retornos."""
    # Cada retorno liga dois snapshots: com poucos, a nota nem chega a ler o mercado
    if len(history) <= MIN_SCORE_DAYS:
        return None
    return score_dto(rebuild(history, scored=False)[-1])


def score_history(closes: list[MonthClose]) -> list[SeriesPointDTO]:
    """
    A nota total da última linha de cada mês; a última linha é a nota de hoje. Os
    meses antes de 63 retornos ficam de fora.
    """
    return [
        SeriesPointDTO(date=close.day, value=close.score)
        for close in closes
        if close.score is not None
    ]


def _points(band: Band, value: Decimal | None) -> Decimal | None:
    return None if value is None else band.points(value)


def _excess(value: Decimal | None, reference: Decimal | None) -> Decimal | None:
    return None if value is None or reference is None else value - reference
