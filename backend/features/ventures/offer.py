"""A oferta de cotas da entidade: a ordem de venda do emissor e a oferta de abertura."""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from backend.core import repository
from backend.core.dto.venture import VentureOfferSaleDTO
from backend.core.enum import OrderAction
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.venture_account import VentureAccount
from backend.features.market_maker.sessions import window_end, window_session
from backend.features.variable_income.entities.order import (
    FUND_ISSUER_CLIENT_ID,
    LimitOrder,
)
from backend.features.variable_income.matching_engine import MatchingEngine
from backend.features.ventures.rules import QuotaGrant
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.ventures.market import VentureMarket

# Fração das cotas que o formador subscreve na oferta pública
STOCK_SHARE = 0.10

# Pregões da oferta pública, contando o da abertura: ao fim do último ela fecha sozinha
OFFER_SESSIONS = 5


def maker_stake(quotas: Decimal) -> Decimal:
    """As cotas que o formador subscreve na oferta de abertura: `STOCK_SHARE` do total, para baixo."""
    return Decimal(math.floor(float(quotas) * STOCK_SHARE))


def offer_size_within(quotas: Decimal, stake: Decimal) -> Decimal:
    """A maior oferta de abertura sobre `quotas` cotas em que a parte do formador não passa de `stake` cotas."""
    size = max(Decimal(0), Decimal(math.floor(float(stake + 1) / STOCK_SHARE)) - quotas)
    while size > 0 and maker_stake(quotas + size) > stake:
        size -= 1
    return size


def offer_ends_on(listed_on: date) -> date:
    """O último pregão da oferta: o quinto dia útil a partir da abertura, contando o dia dela."""
    return window_end(listed_on, OFFER_SESSIONS)


def offer_session(listed_on: date, today: date) -> int:
    """O pregão da oferta em `today`: 1 no dia da abertura, até `OFFER_SESSIONS`."""
    return window_session(listed_on, today, OFFER_SESSIONS)


@dataclass(frozen=True)
class OfferTotals:
    """O que a oferta já vendeu: as cotas e o dinheiro que entrou na gestora."""

    sold: Decimal
    raised: Decimal


def offer_totals(sales: Iterable[VentureOfferSaleDTO]) -> OfferTotals:
    """O que as vendas gravadas da oferta somam: cotas vendidas e dinheiro recebido."""
    sold = raised = Decimal(0)
    for sale in sales:
        sold += sale.quotas
        raised += sale.quotas * sale.price
    return OfferTotals(sold=sold, raised=raised)


class OfferOrders:
    """A ordem de venda do emissor, ao valor justo do dia, pelo que ainda falta vender
    (`offer_remaining`).

    A ordem casa com o que já está no livro ao valor justo, mesmo contra uma compra a
    preço maior, e o que sobra repousa."""

    def __init__(
        self, engine: MatchingEngine, accounts: dict[str, VentureAccount]
    ) -> None:
        self._engine = engine
        self._accounts = accounts
        self._orders: dict[str, LimitOrder] = {}

    def refresh(self, ticker: str, fair_value: float, today: date) -> None:
        """Refaz a ordem da oferta ao valor justo; sem saldo a vender, o livro fica sem ela."""
        self._cancel(ticker)
        remaining = self._accounts[ticker].offer_remaining
        # A entidade sem patrimônio não tem cota a vender
        if not remaining or remaining <= 0 or round(fair_value, 2) <= 0:
            return
        order = LimitOrder(
            client_id=FUND_ISSUER_CLIENT_ID,
            ticker=ticker,
            size=remaining,
            action=OrderAction.SELL,
            placed_on=today,
            price=round(fair_value, 2),
            fills_at_own_price=True,
        )
        self._engine.submit(order)
        if order.remaining > 0:
            self._orders[ticker] = order

    def close(self, ticker: str) -> None:
        """Encerra a oferta: o que não vendeu não é emitido."""
        self._cancel(ticker)
        self._accounts[ticker].offer_remaining = None

    def _cancel(self, ticker: str) -> None:
        order = self._orders.pop(ticker, None)
        if order is not None:
            self._engine.cancel(order_id=order.id, client_id=order.client_id)


class OpeningOffer[V: Venture]:
    """A oferta de abertura: a cota entra na bolsa com cotas novas à venda ao PL do dia."""

    def __init__(self, market: VentureMarket[V]) -> None:
        self._market = market

    def open(self, venture: V, size: Decimal) -> None:
        """Abre a oferta pública de `size` cotas novas ao PL de hoje e anuncia no jornal."""
        self.list_quotas(venture, size)
        market = self._market
        today = market.engine.current_date
        manager = next(
            (
                player.nickname
                for player in market.participants()
                if player.id == venture.terms.manager_player_id
            ),
            None,
        )
        market.announce(
            today,
            market.rules.headlines().offer_opened(
                venture.terms.name,
                venture.ticker,
                manager,
                size,
                venture.terms.offer_price or Decimal(0),
                offer_ends_on(today),
                OFFER_SESSIONS,
            ),
        )

    def list_quotas(self, venture: V, size: Decimal, *, limited: bool = True) -> None:
        """Põe a cota na bolsa com a oferta pública de `size` cotas novas ao PL de hoje.

        O formador subscreve `STOCK_SHARE x (cotas + size)` ao PL de antes da subscrição e paga
        as cotas dele ao PL em dinheiro sintético, que entra no caixa da entidade: o PL por cota
        segue o mesmo e é ele que vale dali em diante, na oferta e nas ordens. Com `limited`, ele
        subscreve o que a regra do tipo concede.
        """
        market = self._market
        nav = market.nav(venture)
        if nav is None or venture.listed:
            raise ValueError("A oferta abre uma vez, numa entidade com cotas")
        today = market.engine.current_date
        account = venture.account
        account.offer_remaining = size
        wanted = maker_stake(account.quotas + size)
        grant = (
            market.rules.opening_grant(venture, wanted, nav)
            if limited
            else QuotaGrant(wanted)
        )
        if grant.quotas > 0:
            account.subscribe_maker(grant.quotas, nav)
            market.engine.credit_fund_subscription(
                account.client_id,
                grant.quotas * nav,
                account.cash_events.maker_subscription,
            )
            if limited:
                market.rules.grant_paid(grant)
        venture.nav = nav
        price = Decimal(str(round(float(nav), 2)))
        offer_id = repository.venture.open_offer(
            venture.terms.id,
            listed_on=today,
            quotas=size,
            price=price,
            ends_on=offer_ends_on(today),
        )
        venture.terms = venture.terms.model_copy(
            update={
                "offer_id": offer_id,
                "listed_on": today,
                "offer_quotas": size,
                "offer_price": price,
            }
        )
        market.rules.on_listed(venture, nav, today)
        market.refresh_orders(venture, today)
        market.save(venture)

    def end(self, venture: V) -> None:
        """Encerra a oferta a pedido do comando: o que não vendeu não é emitido."""
        if venture.issuance is not None:
            raise ConflictError("A emissão encerra sozinha ao fim dos pregões dela")
        self.close(venture, self._market.engine.current_date)

    def close_if_over(self, venture: V, today: date) -> None:
        """A oferta vale até o fim do último pregão dela."""
        listed_on = venture.terms.listed_on
        if (
            listed_on is not None
            and venture.issuance is None
            and venture.account.offer_remaining is not None
            and today >= offer_ends_on(listed_on)
        ):
            self.close(venture, today)

    def close(self, venture: V, day: date) -> None:
        """Fecha a oferta e grava o dia em que fechou."""
        self._market.offer_orders.close(venture.ticker)
        self.mark_closed(venture, day)
        self._market.save(venture)

    def mark_closed(self, venture: V, day: date) -> None:
        """Grava o dia em que a oferta de abertura fechou."""
        venture.terms = venture.terms.model_copy(update={"offer_closed_on": day})
        if venture.terms.offer_id is not None:
            repository.venture.close_offer(venture.terms.offer_id, day)
