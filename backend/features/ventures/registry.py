"""O registro dos livros de entidades-jogador de um motor: a corretora avisa a venda da
oferta e a recompra uma vez, e o registro entrega ao livro dono do ticker."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Any

from backend.core.enum import PlayerKind

if TYPE_CHECKING:
    from backend.features.variable_income.broker import Broker
    from backend.features.ventures.market import VentureMarket


class Ventures:
    """Um livro por tipo de entidade: o que se inscreve depois toma o lugar do anterior."""

    def __init__(self, broker: Broker) -> None:
        self._markets: dict[PlayerKind, VentureMarket[Any]] = {}
        broker.on_venture_offer_sale = self._record_offer_sale
        broker.on_venture_buyback = self._record_buyback

    def subscribe(self, market: VentureMarket[Any]) -> None:
        self._markets[market.rules.kind] = market

    def _market_of(self, ticker: str) -> VentureMarket[Any]:
        return next(m for m in self._markets.values() if ticker in m.ventures)

    def save(self, ticker: str) -> None:
        """Grava a entidade dona do ticker, de qualquer livro; o papel de outra origem passa direto."""
        for market in self._markets.values():
            if (venture := market.find(ticker)) is not None:
                market.save(venture)

    def _record_offer_sale(
        self,
        ticker: str,
        buyer_player_id: int | None,
        quotas: Decimal,
        price: Decimal,
    ) -> None:
        self._market_of(ticker).record_offer_sale(
            ticker, buyer_player_id, quotas, price
        )

    def _record_buyback(self, ticker: str, size: Decimal, price: Decimal) -> None:
        market = self._market_of(ticker)
        market.buyback.record(market.ventures[ticker], size, price)
