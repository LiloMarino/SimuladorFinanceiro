from __future__ import annotations

import itertools
from collections import defaultdict
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from backend.core.enum import OrderAction
from backend.features.variable_income.entities.candle import Candle
from backend.features.variable_income.entities.order import MARKET_CLIENT_ID, LimitOrder
from backend.features.variable_income.liquidity.beta_distribution import (
    BetaLiquidityDistribution,
)
from backend.features.variable_income.liquidity.liquidity_distribution import (
    LiquidityDistribution,
)
from backend.features.variable_income.order_book import OrderBook

# A liquidez sintética renasce todo pregão, com milhares de ordens: a id é um número de
# sequência do processo, única em qualquer book
_MARKET_ORDER_IDS = itertools.count(1)


def _market_order_id() -> str:
    return f"market-{next(_MARKET_ORDER_IDS)}"


# O heap do book desempata preço igual pelo `created_at`, então o relógio das ordens
# sintéticas é estritamente crescente: a ordem de geração é a prioridade de tempo
_ONE_MICROSECOND = timedelta(microseconds=1)
_last_stamp = datetime.min.replace(tzinfo=UTC)


def _market_stamp() -> datetime:
    global _last_stamp
    _last_stamp = max(datetime.now(UTC), _last_stamp + _ONE_MICROSECOND)
    return _last_stamp


def _market_stamps(count: int) -> datetime:
    """O primeiro carimbo de um lote de `count` ordens; cada ordem seguinte vale um microssegundo a mais."""
    global _last_stamp
    first = max(datetime.now(UTC), _last_stamp + _ONE_MICROSECOND)
    _last_stamp = first + _ONE_MICROSECOND * (count - 1)
    return first


class MarketLiquidity:
    """
    Injetor de liquidez sintética no OrderBook a partir de candles OHLCV.

    Responsável por:
    - Gerar ordens LIMIT de compra/venda baseadas em candles de mercado
    - Remover liquidez antiga ao receber novo candle
    - Distribuir volume do candle usando Beta Distribution (densidade centrípeta)
    - Calcular Typical Price para separar zona de BUY vs SELL
    - Rastrear ordens de mercado por ticker para limpeza eficiente
    """

    def __init__(
        self,
        *,
        order_book: OrderBook,
        distribution: LiquidityDistribution | None = None,
    ):
        self.order_book = order_book
        self.distribution: LiquidityDistribution = (
            distribution or BetaLiquidityDistribution()
        )

        # Rastreia ordens do mercado por ticker
        self._market_orders: dict[str, list[str]] = defaultdict(list)

    # =========================
    # Public API
    # =========================

    def refresh(
        self,
        candle: Candle,
        process_orders: Callable[[list[LimitOrder]], list[LimitOrder]],
    ) -> None:
        """
        - Remove liquidez antiga
        - Gera nova liquidez baseada no candle
        - Injeta no OrderBook: `process_orders` recebe o lote na ordem de geração e
          devolve as ordens que ficaram no book
        """
        self._remove_old_orders(candle.ticker)

        orders = self._generate_orders(candle)
        self._market_orders[candle.ticker] = [
            order.id for order in process_orders(orders)
        ]

    # =========================
    # Geração de liquidez
    # =========================

    def _generate_orders(self, candle: Candle) -> list[LimitOrder]:
        if candle.high < candle.low or candle.volume <= 0:
            return []

        if candle.high == candle.low:
            return self._generate_flat_market(candle)

        center = self._typical_price(candle)

        levels = self.distribution.generate(candle)

        orders: list[LimitOrder] = []
        stamp = _market_stamps(len(levels))
        ticker = candle.ticker
        placed_on = candle.price_date

        for level in levels:
            if level.volume <= 0:
                continue

            if level.price < center:
                action = OrderAction.BUY
            elif level.price > center:
                action = OrderAction.SELL
            else:
                # Evita cruzamento artificial exatamente no centro
                continue

            orders.append(
                LimitOrder(
                    id=_market_order_id(),
                    created_at=stamp,
                    placed_on=placed_on,
                    client_id=MARKET_CLIENT_ID,
                    ticker=ticker,
                    price=level.price,
                    size=Decimal(level.volume),
                    action=action,
                )
            )
            stamp += _ONE_MICROSECOND

        return orders

    def _generate_flat_market(self, candle: Candle) -> list[LimitOrder]:
        """
        Mercado com alto volume concentrado em um único preço.
        Criamos spread técnico mínimo para permitir matching.
        """
        price = candle.close
        tick = 0.01

        half_volume = candle.volume // 2

        if half_volume <= 0:
            return []

        return [
            LimitOrder(
                id=_market_order_id(),
                created_at=_market_stamp(),
                placed_on=candle.price_date,
                client_id=MARKET_CLIENT_ID,
                ticker=candle.ticker,
                price=price - tick,
                size=Decimal(half_volume),
                action=OrderAction.BUY,
            ),
            LimitOrder(
                id=_market_order_id(),
                created_at=_market_stamp(),
                placed_on=candle.price_date,
                client_id=MARKET_CLIENT_ID,
                ticker=candle.ticker,
                price=price + tick,
                size=Decimal(candle.volume - half_volume),
                action=OrderAction.SELL,
            ),
        ]

    # =========================
    # Helpers semânticos
    # =========================

    def _typical_price(self, candle: Candle) -> float:
        """
        Typical Price:
        (High + Low + Close) / 3

        Define o centro semântico do mercado.
        """
        return (candle.high + candle.low + candle.close) / 3

    # =========================
    # Lifecycle
    # =========================

    def _remove_old_orders(self, ticker: str) -> None:
        self.order_book.discard_all(self._market_orders.get(ticker, []))
        self._market_orders[ticker] = []
