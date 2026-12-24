"""O desvio do preço em volta do valor justo de um papel de formador (cota de gestora ou estatal fundada): um ruído próprio que volta ao justo com o tempo."""

import random
from collections.abc import Callable
from datetime import date

# Desvio-padrão do ruído próprio do papel, em log por pregão
NOISE_VOLATILITY = 0.012

# Pregões para o desvio inteiro cair pela metade
HALF_LIFE_SESSIONS = 30

# Fração do desvio que sobra de um pregão para o seguinte: a raiz 30 de 1/2
PERSISTENCE = 0.5 ** (1 / HALF_LIFE_SESSIONS)

# O ruído do pregão: gaussiano de média 0, semeado por (semente, dia)
type Noise = Callable[[int, date], float]


def seeded_noise(seed: int, day: date) -> float:
    """O ruído do dia: o mesmo (seed, day) dá sempre o mesmo valor."""
    return random.Random(f"{seed}:{day.isoformat()}").gauss(0.0, NOISE_VOLATILITY)


def no_noise(_seed: int, _day: date) -> float:
    return 0.0


def next_deviation(previous: float, shock: float) -> float:
    """O desvio em log do pregão: a parte que persiste do anterior mais o choque do dia."""
    return PERSISTENCE * previous + shock


def ticker_seed(match_seed: int, ticker: str) -> int:
    """A semente do ruído de um papel: a mesma partida e o mesmo ticker dão sempre a mesma."""
    return random.Random(f"{match_seed}:{ticker}").getrandbits(31)
