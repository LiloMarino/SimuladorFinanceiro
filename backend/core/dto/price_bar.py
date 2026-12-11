from datetime import date
from typing import NamedTuple

from backend.core.dto.stock import StockDTO


class PriceBar(NamedTuple):
    """Uma linha da série de preço de um ativo, com o ativo ao lado; leve para viver na memória da partida."""

    stock: StockDTO
    price_date: date
    open: float
    high: float
    low: float
    close: float
    volume: int
