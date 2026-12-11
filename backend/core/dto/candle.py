from __future__ import annotations

from datetime import date

from backend.core.dto.price_bar import PriceBar
from backend.core.dto.stock import StockDTO
from backend.core.dto.stock_price_history import StockPriceHistoryDTO
from backend.core.enum import AssetClass, AssetOrigin
from backend.core.models.models import Stock, StockPriceHistory


class CandleDTO(StockDTO):
    open: float
    high: float
    low: float
    close: float
    volume: int
    price_date: date
    # Variação do dia (fechamento - abertura); `change_pct` em fração: 0.0141 = +1,41%
    change: float
    change_pct: float

    @staticmethod
    def from_prices(
        stock: Stock, prices: StockPriceHistory | StockPriceHistoryDTO
    ) -> CandleDTO:
        change = prices.close - prices.open
        return CandleDTO(
            id=stock.id,
            ticker=stock.ticker,
            name=stock.name,
            asset_class=AssetClass(stock.asset_class),
            origin=AssetOrigin(stock.origin),
            open=prices.open,
            high=prices.high,
            low=prices.low,
            close=prices.close,
            volume=prices.volume,
            price_date=prices.price_date,
            change=round(change, 2),
            change_pct=change / prices.open if prices.open else 0,
        )

    @staticmethod
    def from_bar(bar: PriceBar) -> CandleDTO:
        change = bar.close - bar.open
        return CandleDTO(
            id=bar.stock.id,
            ticker=bar.stock.ticker,
            name=bar.stock.name,
            asset_class=bar.stock.asset_class,
            origin=bar.stock.origin,
            open=bar.open,
            high=bar.high,
            low=bar.low,
            close=bar.close,
            volume=bar.volume,
            price_date=bar.price_date,
            change=round(change, 2),
            change_pct=change / bar.open if bar.open else 0,
        )


class MarketQuoteDTO(CandleDTO):
    # Fechamentos dos últimos 30 pregões até hoje, do mais antigo ao mais recente
    sparkline: list[float]
    sector: str | None
    segment: str | None
    # O governo da partida ainda controla a empresa
    state_owned: bool
    # A cota de uma gestora da partida, e não uma ação
    fund: bool
