from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import Any, cast

import numpy as np
import pandas as pd

from backend.core import repository
from backend.core.dto.candle import CandleDTO
from backend.features.technical_analysis.streaming import Bar, Streaming
from backend.features.variable_income.price_impact import PriceImpact

PRICE_COLUMNS = ["open", "high", "low", "close"]


@dataclass(frozen=True)
class _Series:
    """O histórico de um ativo em arrays, para fatiar uma janela sem passar pelo pandas."""

    index: pd.DatetimeIndex
    days: np.ndarray
    prices: np.ndarray
    volume: np.ndarray

    @classmethod
    def of(cls, frame: pd.DataFrame) -> _Series:
        index = pd.DatetimeIndex(frame.index)
        return cls(
            index=index,
            days=index.date,
            prices=frame[PRICE_COLUMNS].to_numpy(),
            volume=frame["volume"].to_numpy(),
        )

    def with_candle(self, candle: CandleDTO) -> _Series:
        """A série com a vela no dia dela, no lugar da que houver."""
        start = bisect_left(self.days, candle.price_date)
        end = bisect_right(self.days, candle.price_date)
        added = pd.DatetimeIndex([candle.price_date])
        index = pd.DatetimeIndex(
            self.index[:start].append(added).append(self.index[end:])
        )
        row = [[candle.open, candle.high, candle.low, candle.close]]
        # A série que nasceu sem pregão vem sem tipo do banco
        prices = self.prices.astype(float)
        volume = self.volume.astype(np.int64)
        return _Series(
            index=index,
            days=index.date,
            prices=np.concatenate([prices[:start], row, prices[end:]]),
            volume=np.concatenate([volume[:start], [candle.volume], volume[end:]]),
        )


@dataclass
class _Tracked:
    """Um indicador que avança, com quantos pregões já entraram nele e como o ativo era precificado."""

    state: Streaming
    pushed: int
    priced_by_book: bool


class PriceHistory:
    """
    Histórico de preços que a estratégia lê, igual ao que o jogador vê nos gráficos.

    Cada ativo é carregado do banco uma vez por partida, e a vela que a partida grava
    depois (estatal fundada, cota de gestora) entra por `add`; a janela devolvida termina
    no dia pedido (o banco guarda o futuro gerado) e leva o impacto das ordens dos
    jogadores nos preços, como as cotações do dia.

    Os indicadores acompanhados (`track`) avançam um pregão por vez e são compartilhados
    por todo jogador que pede o mesmo indicador do mesmo ativo. Um pregão que passou
    mantém o preço da janela: só o ativo precificado pelo livro de ofertas (estatal
    fundada, cota de gestora) reescreve o passado, e a troca de regime recomeça o
    indicador da série inteira, como a volta a um dia anterior.
    """

    def __init__(
        self, simulation_id: int, end_date: date, price_impact: PriceImpact
    ) -> None:
        self._simulation_id = simulation_id
        self._end_date = end_date
        self._price_impact = price_impact
        self._series: dict[str, _Series] = {}
        self._ends: dict[str, tuple[date, int]] = {}
        self._tracked: dict[tuple[str, Callable[..., Streaming], tuple], _Tracked] = {}

    def add(self, candle: CandleDTO) -> None:
        """A vela gravada na partida entra na série já carregada; a série por carregar a lê do banco."""
        series = self._series.get(candle.ticker)
        if series is None:
            return
        self._series[candle.ticker] = series.with_candle(candle)
        self._ends.pop(candle.ticker, None)

    def window(self, ticker: str, today: date, days: int) -> pd.DataFrame:
        """Os últimos `days` pregões do ativo até `today`, do mais antigo ao mais novo."""
        series = self._load(ticker)
        end = self._end_of(ticker, series, today)
        start = max(0, end - days)
        prices, volume = self._scaled(ticker, series, start, end)
        columns = {name: prices[:, i] for i, name in enumerate(PRICE_COLUMNS)}
        columns["volume"] = volume
        return pd.DataFrame(columns, index=series.index[start:end])

    def tape(
        self, ticker: str, today: date, days: int
    ) -> tuple[np.ndarray, np.ndarray]:
        """O fechamento e o volume dos últimos `days` pregões até `today`, em arrays, como `window` os entrega."""
        series = self._load(ticker)
        end = self._end_of(ticker, series, today)
        prices, volume = self._scaled(ticker, series, max(0, end - days), end)
        return prices[:, PRICE_COLUMNS.index("close")], volume

    def track[S: Streaming](
        self, ticker: str, kind: Callable[..., S], *params: Any, today: date
    ) -> tuple[S, Bar] | None:
        """
        O indicador `kind(*params)` do ativo, com os pregões anteriores a `today` já dentro, e
        o candle de `today`; nulo antes do primeiro pregão. O primeiro pedido percorre a série inteira.
        """
        series = self._load(ticker)
        end = self._end_of(ticker, series, today)
        if end == 0:
            return None
        by_book = self._price_impact.priced_by_book(ticker)
        key = (ticker, kind, params)
        tracked = self._tracked.get(key)
        if (
            tracked is None
            or tracked.priced_by_book != by_book
            or tracked.pushed > end - 1
        ):
            tracked = self._tracked[key] = _Tracked(kind(*params), 0, by_book)
        prices, volume = self._scaled(ticker, series, tracked.pushed, end)
        bars = [
            Bar(open_, high, low, close, vol)
            for (open_, high, low, close), vol in zip(
                prices.tolist(), volume.tolist(), strict=True
            )
        ]
        for bar in bars[:-1]:
            tracked.state.push(bar)
        tracked.pushed = end - 1
        return cast(S, tracked.state), bars[-1]

    def _end_of(self, ticker: str, series: _Series, today: date) -> int:
        """Quantos pregões da série ocorrem até `today`; o dia corrente é pedido por todo jogador e sai da busca uma vez."""
        cached = self._ends.get(ticker)
        if cached is not None and cached[0] == today:
            return cached[1]
        end = int(series.index.searchsorted(np.datetime64(today, "ns"), side="right"))
        self._ends[ticker] = (today, end)
        return end

    def _scaled(
        self, ticker: str, series: _Series, start: int, end: int
    ) -> tuple[np.ndarray, np.ndarray]:
        """Os preços de `start` a `end` com o fator de cada dia, e o volume."""
        factors = self._price_impact.factors_on(ticker, series.days[start:end].tolist())
        prices = (
            series.prices[start:end]
            * np.fromiter(factors.values(), dtype=float, count=end - start)[:, None]
        ).round(2)
        return prices, series.volume[start:end]

    def _load(self, ticker: str) -> _Series:
        if ticker not in self._series:
            frames = repository.stock.get_price_frame(
                [ticker], self._end_date, self._simulation_id
            )
            self._series.update({t: _Series.of(f) for t, f in frames.items()})
        return self._series[ticker]
