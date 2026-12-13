"""
Indicadores que avançam um pregão por vez.

Cada um guarda só o que o próximo pregão precisa e faz a mesma conta da função de série
de `indicators.py` (a mesma fórmula e as mesmas constantes), então o número da decisão
de hoje é o da série inteira. Os pregões que já passaram entram com `push`; o de hoje
entra pelas leituras `*_with`, que não alteram o estado.
"""

from __future__ import annotations

import math
from collections import deque
from itertools import chain, islice
from typing import NamedTuple, Protocol

from backend.features.technical_analysis.indicators import (
    strength_index,
    wilder_alpha,
)


class Bar(NamedTuple):
    """O candle de um pregão."""

    open: float
    high: float
    low: float
    close: float
    volume: float


class Streaming(Protocol):
    """O estado de um indicador, que avança com os pregões na ordem em que aconteceram."""

    def push(self, bar: Bar) -> None: ...


class Window:
    """
    Os últimos `size` valores. A média e os extremos só existem com a janela cheia
    (antes disso são NaN), como no `rolling` da série.
    """

    def __init__(self, size: int) -> None:
        self.size = size
        self._values: deque[float] = deque(maxlen=size)
        self._mean: float | None = None

    def push(self, value: float) -> None:
        self._values.append(value)
        self._mean = None

    def mean(self) -> float:
        if self._mean is None:
            self._mean = self._mean_of(self._values)
        return self._mean

    def mean_with(self, value: float) -> float:
        """A média da janela depois de `value` entrar, sem que ele entre."""
        kept = islice(self._values, 1, None) if self._full else self._values
        return self._mean_of(chain(kept, (value,)))

    def max(self) -> float:
        return max(self._values) if self._full else math.nan

    def min(self) -> float:
        return min(self._values) if self._full else math.nan

    @property
    def _full(self) -> bool:
        return len(self._values) == self.size

    def _mean_of(self, values: chain[float] | deque[float]) -> float:
        items = list(values)
        # A soma exata (fsum) dá a mesma média para a mesma janela, qualquer que seja o caminho até ela
        return math.fsum(items) / self.size if len(items) == self.size else math.nan


class WilderRsi:
    """O IFR de Wilder de `indicators.rsi`: o ganho e a perda médios seguem a média exponencial da série."""

    def __init__(self, period: int) -> None:
        self._period = period
        self._alpha = wilder_alpha(period)
        self._close: float | None = None
        self._gain = math.nan
        self._loss = math.nan
        self._observations = 0

    def push(self, bar: Bar) -> None:
        self._gain, self._loss, self._observations = self._advance(bar.close)
        self._close = bar.close

    def value(self) -> float:
        """O IFR do último pregão que entrou; NaN antes de `period` variações."""
        return self._value_of(self._gain, self._loss, self._observations)

    def value_with(self, close: float) -> float:
        """O IFR de um pregão que fecha em `close` depois do último que entrou."""
        return self._value_of(*self._advance(close))

    def _advance(self, close: float) -> tuple[float, float, int]:
        if self._close is None:
            return self._gain, self._loss, self._observations
        change = close - self._close
        return (
            self._smooth(self._gain, max(change, 0.0)),
            self._smooth(self._loss, -min(change, 0.0)),
            self._observations + 1,
        )

    def _smooth(self, average: float, value: float) -> float:
        """Um passo da média exponencial `ewm(adjust=False)`: a primeira observação vira a média."""
        if math.isnan(average):
            return value
        if average == value:
            return average
        old_weight = 1 - self._alpha
        return (old_weight * average + self._alpha * value) / (old_weight + self._alpha)

    def _value_of(self, gain: float, loss: float, observations: int) -> float:
        if observations < self._period:
            return math.nan
        return float(strength_index(gain, loss))
