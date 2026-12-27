from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from backend.core.enum import CashflowEventType, OrderAction
from backend.core.maker_account import MakerAccount


@dataclass(frozen=True)
class VentureCashEvents:
    """Os lançamentos de caixa do papel, com o nome do tipo da entidade."""

    # A entidade recebe a venda da oferta e a subscrição do formador de mercado
    offer_proceeds: CashflowEventType
    maker_subscription: CashflowEventType
    # O jogador paga a preferência de uma emissão, e a entidade paga a recompra
    subscription: CashflowEventType
    buyback: CashflowEventType


@dataclass(kw_only=True)
class VentureAccount(MakerAccount):
    """A conta do papel de uma entidade-jogador: o que o formador move e o que a oferta e a
    recompra movem."""

    # A conta da entidade no motor, que recebe o dinheiro da oferta
    client_id: UUID
    cash_events: VentureCashEvents
    # Nulo sem oferta aberta
    offer_remaining: Decimal | None = None
    # Avisado de cada negócio do formador de mercado com o papel, com o lado dele e o valor
    on_maker_trade: Callable[[OrderAction, Decimal], None] | None = None

    def maker_trade(self, action: OrderAction, size: Decimal, price: Decimal) -> None:
        super().maker_trade(action, size, price)
        if self.on_maker_trade is not None:
            self.on_maker_trade(action, size * price)

    def issue(self, size: Decimal) -> None:
        """A oferta vendeu `size` cotas: elas passam a existir e saem do saldo da oferta.

        Sem saldo a vender a oferta está encerrada: `offer_remaining` volta a ser nulo.
        """
        if self.offer_remaining is None or size > self.offer_remaining:
            raise ValueError("Não há oferta aberta para emitir essa quantidade")
        self.quotas += size
        self.offer_remaining -= size
        if self.offer_remaining <= 0:
            self.offer_remaining = None

    def subscribe(self, size: Decimal) -> None:
        """A preferência da emissão: `size` cotas passam a existir para quem as comprou direto."""
        self.quotas += size

    def burn(self, size: Decimal) -> None:
        """A recompra comprou `size` cotas: elas deixam de existir."""
        if size > self.quotas:
            raise ValueError("Não há essa quantidade de cotas para recomprar")
        self.quotas -= size
