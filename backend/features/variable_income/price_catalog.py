from bisect import bisect_left, bisect_right, insort
from datetime import date, timedelta
from decimal import Decimal
from operator import attrgetter

from backend.core import repository
from backend.core.dto.candle import CandleDTO
from backend.core.dto.price_bar import PriceBar
from backend.core.dto.stock import StockDTO
from backend.core.enum import VENTURE_ASSET_CLASSES
from backend.core.money import to_decimal

# Pregões usados na média de volume que serve de régua para o tamanho da ordem
AVERAGE_VOLUME_WINDOW = 20
# Até onde a consulta de pregão adiante de um dia enxerga
LOOK_AHEAD = timedelta(days=15)

_BAR_DATE = attrgetter("price_date")


class PriceCatalog:
    """
    A série de preço que a partida vê, na memória: o dia sai da última linha até ele de
    cada ativo importado, sem consulta por pregão.

    A carga vai por ano-calendário. A primeira cobre o ano anterior ao do dia pedido e
    traz a última linha anterior de cada ativo; as seguintes estendem a cobertura até o
    fim do ano do dia pedido. O preço que a partida grava (a vela da estatal fundada) entra
    junto com a gravação, por `add`, e a memória nunca diverge do banco.
    """

    def __init__(self, simulation_id: int | None):
        self.simulation_id = simulation_id
        self._bars: dict[int, list[PriceBar]] = {}
        self._ids: dict[str, int] = {}
        self._covered_from: date | None = None
        self._covered_to: date | None = None

    def candles_on(self, day: date) -> list[CandleDTO]:
        """A última cotação de cada ativo importado até `day`, por id do ativo."""
        self.cover(day)
        candles: list[CandleDTO] = []
        for stock_id in sorted(self._bars):
            bars = self._bars[stock_id]
            end = bisect_right(bars, day, key=_BAR_DATE)
            if end:
                candles.append(CandleDTO.from_bar(bars[end - 1]))
        return candles

    def add(self, candle: CandleDTO) -> None:
        """A vela gravada na série da partida; o papel de entidade de jogador não faz parte do catálogo de ações."""
        if candle.asset_class in VENTURE_ASSET_CLASSES or self._covered_to is None:
            return
        if candle.price_date > self._covered_to:
            return
        stock = StockDTO(
            id=candle.id,
            ticker=candle.ticker,
            name=candle.name,
            asset_class=candle.asset_class,
            origin=candle.origin,
        )
        bar = PriceBar(
            stock,
            candle.price_date,
            candle.open,
            candle.high,
            candle.low,
            candle.close,
            candle.volume,
        )
        bars = self._bars.setdefault(stock.id, [])
        self._ids[stock.ticker] = stock.id
        index = bisect_left(bars, bar.price_date, key=_BAR_DATE)
        if index < len(bars) and bars[index].price_date == bar.price_date:
            bars[index] = bar
        else:
            insort(bars, bar, key=_BAR_DATE)

    def average_volume(self, ticker: str, day: date) -> float | None:
        """
        Média do volume dos últimos pregões até `day` (inclusive), igual à do banco; vazia
        quando a memória não cobre os pregões da janela.
        """
        stock_id = self._ids.get(ticker)
        if stock_id is None:
            return None
        bars = self._bars[stock_id]
        end = bisect_right(bars, day, key=_BAR_DATE)
        if end < AVERAGE_VOLUME_WINDOW:
            return None
        recent = bars[end - AVERAGE_VOLUME_WINDOW : end]
        return sum(bar.volume for bar in recent) / AVERAGE_VOLUME_WINDOW

    def closes(
        self, ticker: str, until: date, count: int
    ) -> list[tuple[date, Decimal]]:
        """Os últimos `count` fechamentos do ativo até `until`, inclusive."""
        self.cover(until)
        bars = self._bars.get(self._ids.get(ticker, 0), [])
        end = bisect_right(bars, until, key=_BAR_DATE)
        return [
            (bar.price_date, to_decimal(bar.close))
            for bar in bars[max(end - count, 0) : end]
        ]

    def traded_after(self, ticker: str, day: date) -> bool:
        """Se o ativo ainda tem pregão depois de `day` nos dados da partida."""
        self.cover(day + LOOK_AHEAD)
        bars = self._bars.get(self._ids.get(ticker, 0), [])
        return bool(bars) and bars[-1].price_date > day

    def trades_on(self, day: date) -> bool:
        """Se a bolsa abre em `day`; além dos dados da partida, todo dia conta."""
        self.cover(day + LOOK_AHEAD)
        later = False
        for bars in self._bars.values():
            index = bisect_left(bars, day, key=_BAR_DATE)
            if index < len(bars):
                if bars[index].price_date == day:
                    return True
                later = True
        return not later

    def cover(self, day: date) -> None:
        """Garante que a memória cobre `day`, lendo do banco só o ano que falta."""
        covered_to = self._covered_to
        if self._covered_from is None or covered_to is None or day < self._covered_from:
            start = date(day.year - 1, 1, 1)
            self._bars = {}
            self._ids = {}
            for bar in repository.stock.get_price_carry(self.simulation_id, start):
                self._bars[bar.stock.id] = [bar]
                self._ids[bar.stock.ticker] = bar.stock.id
            self._covered_from = start
            covered_to = start - timedelta(days=1)
        if day <= covered_to:
            self._covered_to = covered_to
            return
        end = date(day.year, 12, 31)
        for bar in repository.stock.get_price_bars(
            self.simulation_id, covered_to + timedelta(days=1), end
        ):
            self._bars.setdefault(bar.stock.id, []).append(bar)
            self._ids[bar.stock.ticker] = bar.stock.id
        self._covered_to = end
