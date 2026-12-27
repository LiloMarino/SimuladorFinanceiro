"""
A nota de risco de quem emite debênture.

A empresa da bolsa não tem balanço no jogo, então a nota lê o preço da ação, na linha do
modelo de Merton: quanto mais a ação oscila e mais longe está do pico, mais perto a empresa
está de valer menos que a dívida. A empresa de jogador tem balanço, e a nota sai dele: quantas
vezes o lucro operacional paga os juros.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal
from itertools import pairwise

from backend.core.enum import CreditGrade
from backend.core.money import to_decimal
from backend.core.periods import BUSINESS_DAYS_PER_YEAR
from backend.core.volatility import LOG_FLOOR
from backend.features.debentures.rules import (
    COVERAGE_FLOORS,
    COVERAGE_MIN_MONTHS,
    LEVERAGE_CEILINGS,
    STOCK_MIN_SESSIONS,
    STOCK_SCORE_CEILINGS,
    STOCK_WINDOW_SESSIONS,
    YOUNG_WORST_GRADE,
)


@dataclass(frozen=True)
class StockRisk:
    """O que a nota da ação leu: a oscilação ao ano, a queda desde o pico e a nota."""

    volatility: Decimal
    # 0,15 é 15% abaixo do pico de 12 meses
    drawdown: Decimal
    grade: CreditGrade

    @property
    def score(self) -> Decimal:
        return stock_score(self.volatility, self.drawdown)


def stock_score(volatility: Decimal, drawdown: Decimal) -> Decimal:
    """O risco em pontos: a oscilação e a queda em pontos percentuais, somadas."""
    return (volatility + drawdown) * 100


def grade_of_score(score: Decimal) -> CreditGrade:
    """A nota de um risco em pontos: a primeira cujo teto ele não passa."""
    for ceiling, grade in STOCK_SCORE_CEILINGS:
        if score <= ceiling:
            return grade
    return CreditGrade.CCC


def stock_risk(closes: Sequence[Decimal]) -> StockRisk | None:
    """
    A nota de uma ação pelos fechamentos de cada pregão, do mais antigo ao de hoje. Lê os
    últimos 12 meses; com menos de 6 meses de preço, a ação não tem nota (None).
    """
    if len(closes) < STOCK_MIN_SESSIONS:
        return None
    window = list(closes[-(STOCK_WINDOW_SESSIONS + 1) :])
    # A oscilação roda em float: a virada do mês a calcula para todas as ações com o lock da
    # partida
    floor = float(LOG_FLOOR)
    log_returns = [
        math.log(max(float(today) / float(before), floor))
        for before, today in pairwise(window)
        if before > 0
    ]
    peak = max(window)
    if len(log_returns) < 2 or peak <= 0:
        return None
    volatility = to_decimal(
        statistics.stdev(log_returns) * math.sqrt(BUSINESS_DAYS_PER_YEAR)
    )
    drawdown = max(Decimal(0), 1 - window[-1] / peak)
    return StockRisk(
        volatility=volatility,
        drawdown=drawdown,
        grade=grade_of_score(stock_score(volatility, drawdown)),
    )


def grade_of_coverage(coverage: Decimal) -> CreditGrade:
    """A nota pela cobertura dos juros: a primeira cujo piso ela alcança."""
    for floor, grade in COVERAGE_FLOORS:
        if coverage >= floor:
            return grade
    return CreditGrade.CCC


def grade_of_leverage(leverage: Decimal) -> CreditGrade:
    """A nota de quem tem menos de 12 meses, pela dívida sobre o patrimônio."""
    for ceiling, grade in LEVERAGE_CEILINGS:
        if leverage <= ceiling:
            return grade
    return YOUNG_WORST_GRADE


def company_grade(
    *,
    months_alive: int,
    operating_profit_12m: Decimal,
    interest_12m: Decimal,
    debt: Decimal,
    equity: Decimal,
    new_debt: Decimal = Decimal(0),
    new_debt_rate: Decimal = Decimal(0),
) -> CreditGrade:
    """
    A nota da empresa de um jogador.

    Com 12 meses de vida ou mais: quantas vezes o lucro operacional de 12 meses paga os juros
    de 12 meses. Sem juros pagos, conta os juros de um ano da dívida que ela está para emitir
    (`new_debt` à taxa ao ano `new_debt_rate`); sem juros nenhum, AAA.

    Com menos: a dívida, já com a que está para emitir, sobre o patrimônio. Patrimônio zerado
    ou negativo com dívida é a pior nota dessa régua.
    """
    if months_alive < COVERAGE_MIN_MONTHS:
        total_debt = debt + new_debt
        if total_debt <= 0:
            return grade_of_leverage(Decimal(0))
        if equity <= 0:
            return YOUNG_WORST_GRADE
        return grade_of_leverage(total_debt / equity)

    interest = interest_12m if interest_12m > 0 else new_debt * new_debt_rate
    if interest <= 0:
        return CreditGrade.AAA
    return grade_of_coverage(operating_profit_12m / interest)
