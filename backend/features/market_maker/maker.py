import math
from collections.abc import Mapping
from datetime import date
from decimal import Decimal

from backend.core.enum import OrderAction
from backend.core.maker_account import MakerAccount
from backend.features.variable_income.entities.order import (
    MARKET_MAKER_CLIENT_ID,
    LimitOrder,
)
from backend.features.variable_income.matching_engine import MatchingEngine

# Distância da última ordem ao valor justo, em fração dele
BAND = 0.20
# Quantidade de cada lado, em fração dos papéis em circulação
DEPTH = 0.02
LEVELS = 10

# Formato centro: o nível 1, o mais perto do valor justo, pesa mais; os pesos somam 1
_RAW_WEIGHTS = [1.05 - level / LEVELS for level in range(1, LEVELS + 1)]
WEIGHTS = [weight / sum(_RAW_WEIGHTS) for weight in _RAW_WEIGHTS]


class MarketMaker:
    """Formador de mercado de um papel, ação ou cota: refaz todo dia a escada de ordens em
    volta do valor justo por papel.

    A venda sai do estoque do formador e a compra não tem limite, salvo quando quem chama dá
    um orçamento. Cada nível entra pelo
    motor de casamento: o que cruza com uma ordem já no livro executa ao preço do próprio
    nível, sempre dentro da faixa, e o que sobra fica em repouso.
    """

    def __init__(
        self, engine: MatchingEngine, accounts: Mapping[str, MakerAccount]
    ) -> None:
        self._engine = engine
        self._accounts = accounts
        self._orders: dict[str, list[LimitOrder]] = {}

    def refresh(
        self,
        ticker: str,
        fair_value: float,
        outstanding: Decimal,
        today: date,
        bid_ceiling: float | None = None,
        bid_budget: Decimal | None = None,
    ) -> None:
        """Tira as ordens do formador e põe a escada nova, centrada em `fair_value`.

        Com `bid_ceiling`, só entram as compras abaixo dele: o formador nunca compra da
        oferta do emissor, que vende a esse preço. Com `bid_budget`, as compras somam no
        máximo esse valor, a começar pelo nível mais perto do valor justo.
        """
        self.withdraw(ticker)
        if fair_value <= 0:
            return
        account = self._accounts[ticker]
        side_quantity = float(outstanding) * DEPTH
        bids = self._ladder(
            ticker,
            fair_value,
            side_quantity,
            OrderAction.BUY,
            today,
            budget=None if bid_budget is None else float(bid_budget),
        )
        if bid_ceiling is not None:
            bids = [bid for bid in bids if bid.price < bid_ceiling]
        self._submit(ticker, bids)
        # A venda parte do estoque de depois das compras do dia
        stock = math.floor(account.maker_quotas)
        asks = self._ladder(
            ticker, fair_value, side_quantity, OrderAction.SELL, today, stock
        )
        self._submit(ticker, asks)

    def withdraw(self, ticker: str) -> None:
        """Tira do livro as ordens do formador no ativo."""
        for order in self._orders.pop(ticker, []):
            self._engine.cancel(order_id=order.id, client_id=order.client_id)

    def _ladder(
        self,
        ticker: str,
        fair_value: float,
        side_quantity: float,
        action: OrderAction,
        today: date,
        stock: int | None = None,
        budget: float | None = None,
    ) -> list[LimitOrder]:
        sign = -1 if action == OrderAction.BUY else 1
        orders: list[LimitOrder] = []
        for level, weight in enumerate(WEIGHTS, start=1):
            quantity = math.floor(side_quantity * weight)
            if stock is not None:
                quantity = min(quantity, stock)
                stock -= quantity
            price = round(fair_value * (1 + sign * BAND * level / LEVELS), 2)
            if budget is not None and price > 0:
                quantity = min(quantity, math.floor(budget / price))
                budget -= max(quantity, 0) * price
            if quantity <= 0:
                continue
            orders.append(
                LimitOrder(
                    client_id=MARKET_MAKER_CLIENT_ID,
                    ticker=ticker,
                    size=Decimal(quantity),
                    action=action,
                    placed_on=today,
                    price=price,
                    fills_at_own_price=True,
                )
            )
        return orders

    def _submit(self, ticker: str, orders: list[LimitOrder]) -> None:
        """Casa cada nível com o livro e guarda o que repousa, para o refresh seguinte."""
        for order in orders:
            self._engine.submit(order)
            if order.remaining > 0:
                self._orders.setdefault(ticker, []).append(order)
