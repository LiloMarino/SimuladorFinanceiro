"""A quebra de uma entidade-jogador: a insolvência, a baixa das cotas, a liquidação da carteira
e a saída do mercado."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from backend.core.enum import FundBuybackState, OrderAction
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.ventures.market import VentureMarket


class Bankruptcy[V: Venture]:
    """O fim da entidade sem patrimônio. O cotista perde o que pôs na cota e nada além disso,
    e a corretora assume o que ela devia."""

    def __init__(self, market: VentureMarket[V]) -> None:
        self.market = market

    def insolvent(self, venture: V) -> bool:
        """Sem patrimônio: abaixo de zero, ou zerado com cota em circulação."""
        net_worth = self.market.net_worth(venture.account.client_id)
        return net_worth < 0 or (net_worth == 0 and venture.account.quotas > 0)

    def close_broken(self, today: date) -> None:
        """Fecha as entidades sem patrimônio. A quebra de uma zera as cotas dela na carteira das
        outras, e a que isso deixa sem patrimônio quebra junto."""
        lost: list[V] = []
        while broken := [v for v in self.market.ventures.values() if self.insolvent(v)]:
            # As cotas de todas saem a zero antes da liquidação: uma não vende a cota da outra
            for venture in broken:
                self.write_off(venture, today)
            for venture in broken:
                self.liquidate(venture, today)
            lost += broken
        # O que o tipo faz com quem perdeu vem com o mercado já acertado
        for venture in lost:
            self.market.rules.after_break(venture, today)

    def fail(self, venture: V, today: date) -> None:
        """Fecha uma entidade por decisão de quem a regula ou por não pagar o que deve, com o
        patrimônio que tiver."""
        self.write_off(venture, today)
        self.liquidate(venture, today)
        self.market.rules.after_break(venture, today)
        # A baixa das ações dela pode deixar outra sem patrimônio
        self.close_broken(today)

    def write_off(self, venture: V, today: date) -> None:
        """A cota sai do mercado a zero: as ordens dela caem com o dinheiro reservado de volta,
        a oferta, a emissão e a recompra encerram, e cada cotista a vende a zero."""
        market = self.market
        ticker = venture.ticker
        if venture.issuance is not None:
            market.issuance.close(venture, today)
        elif venture.account.offer_remaining is not None:
            market.offer.close(venture, today)
        market.maker.withdraw(ticker)
        market.engine.matching_engine.cancel_ticker(ticker)
        market.buyback.finish(venture, FundBuybackState.CANCELED)
        for client_id in market.holding_accounts(venture):
            market.engine.broker.write_off(client_id, ticker)

    def liquidate(self, venture: V, today: date) -> None:
        """A carteira da quebrada é encerrada ao preço do dia, e a corretora fica com o que
        sobra e absorve o que falta: empréstimo, margem e dívida da entidade."""
        market = self.market
        rules = market.rules
        engine = market.engine
        client_id = venture.account.client_id
        # O que é do tipo se desfaz primeiro: a estratégia ligada sai antes de as ordens caírem
        rules.before_liquidation(venture)
        engine.matching_engine.cancel_all(client_id)
        market.assemblies.cancel_every_open(venture, today)

        # As opções e os contratos fecham antes: soltam as ações presas
        engine.derivatives.close_all(client_id)
        self._close_positions(client_id)
        engine.fixed_broker.seize_all(client_id)
        engine.credit_book.write_off(client_id)
        rules.settle_debts(venture)
        venture.terms = venture.terms.model_copy(update={"broken_on": today})
        rules.close_account(venture)

        venture.account.quotas = Decimal(0)
        venture.account.maker_quotas = Decimal(0)
        market.save(venture)
        engine.venture_payables.pop(client_id, None)
        engine.venture_receivables.pop(client_id, None)
        market.leave(venture)
        market.announce(today, rules.broke_headline(venture))

    def _close_positions(self, client_id: UUID) -> None:
        """A operação alavancada encerra pelo corte forçado, e o resto é vendido ao formador."""
        engine = self.market.engine
        broker = engine.broker
        for ticker, position in list(broker.get_positions(client_id).items()):
            size = position.size
            if size == 0:
                continue
            price = engine.get_current_price(position)
            if engine.leverage.side(client_id, ticker) is not None:
                broker.force_close(client_id, ticker, abs(size), price)
                continue
            broker.sell_to_fund(client_id, ticker, size, price)
            # O papel com formador próprio (cota de entidade, estatal) passa ao estoque dele
            if (account := broker.maker_accounts.get(ticker)) is not None:
                account.maker_trade(OrderAction.BUY, size, price)
                engine.ventures.save(ticker)
