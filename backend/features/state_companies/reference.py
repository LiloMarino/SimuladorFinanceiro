"""Desvio do preço da estatal fundada em volta do valor justo: a bolsa da partida mais um ruído próprio, que volta ao valor justo com o tempo."""

from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from backend.core.volatility import log_return as daily_log_return
from backend.features.market_maker.deviation import Noise, next_deviation, seeded_noise

# Quanto do retorno diário do Ibovespa da partida (em log) a ação acompanha
MARKET_BETA = 0.8


def deviation_path(
    returns: Sequence[tuple[date, float]],
    seed: int,
    *,
    initial: float = 0.0,
    noise: Noise = seeded_noise,
) -> list[float]:
    """
    O desvio em log de cada pregão de `returns` (dia, retorno em log do Ibovespa da
    partida contra o pregão anterior), em ordem. O desvio parte de `initial` (0 na
    fundação, onde o preço é o valor justo). O resultado depende só da série, da semente e
    do ruído: o mesmo pregão dá o mesmo desvio ao vivo e depois de recarregar a partida.
    """
    path: list[float] = []
    current = initial
    for day, market_return in returns:
        current = next_deviation(
            current, MARKET_BETA * market_return + noise(seed, day)
        )
        path.append(current)
    return path


def log_return(previous: Decimal, current: Decimal) -> Decimal:
    """O retorno em log entre dois níveis; 0 quando o anterior não vale."""
    if previous <= 0 or current <= 0:
        return Decimal(0)
    return daily_log_return(current / previous - 1)
