"""
Retorno diário sobre os snapshots do patrimônio e a volatilidade que sai dele.
Cada snapshot é um dia útil, então anualizar a volatilidade é multiplicar por √252.
"""

import statistics
from datetime import date
from decimal import Decimal
from itertools import pairwise

from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.periods import BUSINESS_DAYS_PER_YEAR

# √252: leva o desvio-padrão dos retornos diários para o ano
VOLATILITY_ANNUALIZER = Decimal(BUSINESS_DAYS_PER_YEAR).sqrt()

# Pregões da volatilidade em janela móvel: ~3 meses
ROLLING_WINDOW = 63

# Menor fator diário (1 + retorno) que o logaritmo aceita: a perda total do dia
# entra como -99,9999999% porque ln(0) não existe. O piso fica abaixo de qualquer
# queda com patrimônio positivo, então a ida a R$ 0,01 e a volta se anulam.
LOG_FLOOR = Decimal("1e-9")

type DailyReturns = list[tuple[date, Decimal]]


def daily_returns(history: list[PatrimonialHistoryDTO]) -> DailyReturns:
    """
    Rendimento de cada dia sobre o patrimônio da véspera, com o aporte do dia
    descontado: o salário que entrou é capital, não rendimento.
    """
    days = []
    for prev, curr in pairwise(history):
        if prev.total_networth <= 0:
            continue
        contribution = curr.total_contribution - prev.total_contribution
        gain = curr.total_networth - contribution - prev.total_networth
        days.append((curr.snapshot_date, gain / prev.total_networth))
    return days


def log_return(daily: Decimal) -> Decimal:
    """
    O retorno do dia em escala logarítmica, ln(1 + retorno): queda e alta do mesmo
    tamanho se anulam (-50% vale -0,693 e +100% vale +0,693).
    """
    return max(1 + daily, LOG_FLOOR).ln()


def annual_volatility(returns: list[Decimal]) -> Decimal | None:
    """Desvio-padrão amostral dos retornos diários (em escala logarítmica) x √252."""
    if len(returns) < 2:
        return None
    return statistics.stdev(log_return(r) for r in returns) * VOLATILITY_ANNUALIZER
