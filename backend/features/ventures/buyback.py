"""A recompra: a ordem de compra da entidade no livro pelas próprias cotas, que ela queima."""

from __future__ import annotations

from decimal import ROUND_HALF_EVEN, Decimal
from typing import TYPE_CHECKING

from backend.core import repository
from backend.core.dto.venture import FundBuybackDTO
from backend.core.enum import FundBuybackState, OrderAction, OrderStatus
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.money import round_cents
from backend.features.variable_income.entities.order import LimitOrder
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.ventures.market import VentureMarket


class Buybacks[V: Venture]:
    """As recompras das entidades, da abertura ao encerramento."""

    def __init__(self, market: VentureMarket[V]) -> None:
        self._market = market

    def open(self, venture: V, quantity: Decimal, max_price: Decimal) -> FundBuybackDTO:
        """Abre a recompra: uma ordem de compra da entidade no livro, paga com o caixa dela.

        As cotas compradas deixam de existir. O PL por cota conta o caixa reservado da ordem,
        e por isso ele só se move com o negócio.
        """
        market = self._market
        words = market.rules.words
        engine = market.engine
        self.sync(venture)
        account = venture.account
        if venture.nav is None or not venture.listed:
            raise ConflictError(
                f"A recompra vale para {words.venture.a} com a oferta pública aberta"
            )
        if account.offer_remaining is not None or venture.issuance is not None:
            raise ConflictError("Encerre a oferta ou a emissão antes de recomprar")
        if venture.buyback is not None:
            raise ConflictError(
                f"{words.venture.the.capitalize()} já tem uma recompra em aberto"
            )
        if (block := market.rules.buyback_block(venture)) is not None:
            raise ConflictError(block)
        if quantity <= 0 or quantity != quantity.to_integral_value():
            raise UnprocessableEntityError(
                f"Informe uma quantidade inteira de {words.quotas}"
            )
        if quantity >= account.quotas:
            raise UnprocessableEntityError(
                f"A recompra não pode levar todas as {words.quotas}"
            )
        price = round_cents(max_price, ROUND_HALF_EVEN)
        if price <= 0:
            raise UnprocessableEntityError("O preço máximo precisa ser maior que zero")
        if engine.get_cash(account.client_id) < price * quantity:
            raise UnprocessableEntityError(
                f"O caixa {words.venture.of} não cobre a recompra ao preço máximo"
            )
        cost = price * quantity
        if (block := market.rules.buyback_cost_block(venture, cost)) is not None:
            raise ConflictError(block)

        today = engine.current_date
        buyback = repository.venture.create_buyback(
            venture.terms.id,
            FundBuybackDTO(
                id=0,
                announced_on=today,
                quantity=quantity,
                max_price=price,
                bought=Decimal(0),
                paid=Decimal(0),
                state=FundBuybackState.OPEN,
            ),
        )
        order = LimitOrder(
            client_id=account.client_id,
            ticker=venture.ticker,
            size=quantity,
            action=OrderAction.BUY,
            placed_on=today,
            price=float(price),
        )
        # A recompra existe antes do envio: a ordem pode casar já na submissão
        venture.buyback = buyback
        venture.buyback_order = order
        try:
            engine.matching_engine.submit(order)
        except Exception:
            self.finish(venture, FundBuybackState.CANCELED)
            raise
        market.announce(
            today,
            market.rules.headlines().buyback_opened(venture.ticker, quantity, price),
        )
        self.sync(venture)
        return buyback

    def cancel(self, venture: V) -> None:
        """Cancela o resto da recompra: o caixa reservado volta e o que já foi comprado fica queimado."""
        self.sync(venture)
        order = venture.buyback_order
        if venture.buyback is None or order is None:
            words = self._market.rules.words
            raise ConflictError(
                f"{words.venture.the.capitalize()} não tem recompra em aberto"
            )
        self._market.engine.matching_engine.cancel(
            order_id=order.id, client_id=order.client_id
        )
        self.sync(venture)

    def current(self, venture: V) -> FundBuybackDTO | None:
        """A recompra em aberto da entidade, com o estado de agora."""
        self.sync(venture)
        return venture.buyback

    def sync(self, venture: V) -> None:
        """A recompra termina quando a ordem sai do livro: executada por inteiro ou cancelada."""
        order = venture.buyback_order
        if venture.buyback is None or order is None:
            return
        if order.status in (OrderStatus.PENDING, OrderStatus.PARTIAL):
            return
        self.finish(
            venture,
            FundBuybackState.DONE
            if order.status is OrderStatus.EXECUTED
            else FundBuybackState.CANCELED,
        )

    def finish(self, venture: V, state: FundBuybackState) -> None:
        buyback = venture.buyback
        if buyback is None:
            return
        repository.venture.save_buyback(buyback.model_copy(update={"state": state}))
        venture.buyback = None
        venture.buyback_order = None

    def record(self, venture: V, size: Decimal, price: Decimal) -> None:
        """Cada compra da recompra soma as cotas queimadas e o que foi pago por elas."""
        buyback = venture.buyback
        if buyback is None:
            return
        venture.buyback = buyback.model_copy(
            update={
                "bought": buyback.bought + size,
                "paid": buyback.paid + size * price,
            }
        )
        repository.venture.save_buyback(venture.buyback)
        self._market.save(venture)
