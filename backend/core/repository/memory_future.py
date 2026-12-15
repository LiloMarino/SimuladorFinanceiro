"""
O futuro gerado de uma partida de rascunho, guardado na memória do processo em vez do banco.

As linhas têm o formato que o banco devolveria: indicador e provento com as oito casas
da coluna `Numeric(20, 8)`, preço e volume como as colunas `Double` e `BigInteger`.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING, NamedTuple

from backend.core.dto.series_coverage import SeriesKind
from backend.core.enum import CorporateEventKind

if TYPE_CHECKING:
    from backend.core.repository.generated_future import GeneratedRows

# As oito casas de `economic_indicator_history.value` e `stock_corporate_events.value`
_COLUMN_QUANTUM = Decimal("1e-8")


class MemoryBar(NamedTuple):
    """Uma linha de `stock_price_history` do futuro."""

    price_date: date
    open: float
    high: float
    low: float
    close: float
    volume: int


class MemoryEvent(NamedTuple):
    """Uma linha de `stock_corporate_events` do futuro."""

    ex_date: date
    kind: CorporateEventKind
    value: Decimal


def stored_value(value: Decimal) -> Decimal:
    """O valor com as casas da coluna, como o banco o devolveria."""
    return value.quantize(_COLUMN_QUANTUM, ROUND_HALF_UP)


@dataclass(frozen=True)
class MemoryFuture:
    """
    O futuro de uma semente: o que a gravação do futuro poria nas três tabelas de série,
    por ativo (ticker) e por indicador (código), cada lista em ordem de data. O `stock_ids`
    leva cada ticker ao id do ativo no catálogo.
    """

    stock_ids: Mapping[str, int]
    bars: Mapping[str, Sequence[MemoryBar]]
    indicators: Mapping[str, Sequence[tuple[date, Decimal]]]
    events: Mapping[str, Sequence[MemoryEvent]]
    tickers: Mapping[int, str]

    @staticmethod
    def of(
        series: Sequence[GeneratedRows], stock_ids: Mapping[str, int]
    ) -> MemoryFuture:
        bars: dict[str, list[MemoryBar]] = {}
        indicators: dict[str, list[tuple[date, Decimal]]] = {}
        events: dict[str, list[MemoryEvent]] = {}
        for generated in series:
            if not generated.rows:
                continue
            if generated.kind is SeriesKind.STOCK:
                bars[generated.key] = [
                    MemoryBar(
                        row["price_date"],
                        row["open"],
                        row["high"],
                        row["low"],
                        row["close"],
                        row["volume"],
                    )
                    for row in generated.rows
                ]
                events[generated.key] = [
                    MemoryEvent(
                        event["ex_date"],
                        CorporateEventKind(event["kind"]),
                        stored_value(event["value"]),
                    )
                    for event in generated.events
                ]
            else:
                indicators[generated.key] = [
                    (row["ref_date"], stored_value(row["value"]))
                    for row in generated.rows
                ]
        ids = {ticker: stock_ids[ticker] for ticker in bars}
        return MemoryFuture(
            ids,
            bars,
            indicators,
            events,
            {stock: ticker for ticker, stock in ids.items()},
        )

    def bars_between(self, ticker: str, start: date, end: date) -> Sequence[MemoryBar]:
        """As linhas do ativo com data em [`start`, `end`]."""
        bars = self.bars.get(ticker, ())
        low = bisect_left(bars, start, key=_bar_date)
        high = bisect_right(bars, end, key=_bar_date)
        return bars[low:high]

    def bars_until(self, ticker: str, day: date) -> Sequence[MemoryBar]:
        """As linhas do ativo com data até `day`."""
        bars = self.bars.get(ticker, ())
        return bars[: bisect_right(bars, day, key=_bar_date)]

    def last_up_to(self, ticker: str, day: date, count: int) -> Sequence[MemoryBar]:
        """As `count` últimas linhas do ativo com data até `day`, em ordem de data."""
        bars = self.bars.get(ticker, ())
        high = bisect_right(bars, day, key=_bar_date)
        return bars[max(high - count, 0) : high]

    def latest_before(self, ticker: str, before: date) -> MemoryBar | None:
        """A última linha do ativo com data antes de `before`."""
        bars = self.bars.get(ticker, ())
        index = bisect_left(bars, before, key=_bar_date)
        return bars[index - 1] if index else None


def _bar_date(bar: MemoryBar) -> date:
    return bar.price_date
