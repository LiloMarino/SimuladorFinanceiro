"""Fundar uma entidade-jogador e aportar nela: o ticker da cota, o que o gestor leva da própria
carteira antes da oferta e a quarentena de quem perdeu uma."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from decimal import ROUND_FLOOR, Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.stock import StockDTO
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.ventures.market import VentureMarket

# O PL por cota da primeira integralização
FIRST_NAV = Decimal(100)

# Os meses sem fundar para quem perdeu a gestão por assembleia ou quebra
FOUNDING_BAN_MONTHS = 6


class Founding[V: Venture]:
    """A entrada de uma entidade na partida, do ticker ao capital do gestor."""

    def __init__(self, market: VentureMarket[V]) -> None:
        self.market = market

    def claim_stock(self, ticker: str, name: str) -> StockDTO:
        """A linha da cota no catálogo para a entidade que vai nascer."""
        market = self.market
        if ticker in market.ventures:
            raise ConflictError(
                f"Já existe {market.rules.words.venture.a} com este ticker na partida"
            )
        stock = repository.venture.claim_stock(
            market.simulation_id, ticker, name, market.rules.asset_class
        )
        if stock is None:
            raise ConflictError(
                f"{ticker[:4]} já é de um ativo da partida. "
                "As quatro letras são de uma empresa só: escolha outras."
            )
        return stock

    def contribute(
        self,
        venture: V,
        manager: UUID,
        cash: Decimal,
        stocks: Mapping[str, Decimal],
    ) -> Decimal:
        """Integraliza caixa e ações do gestor na entidade e devolve as cotas emitidas a ele.

        As cotas valem o que foi levado a preço de mercado, ao preço que o tipo dá ao aporte
        (`FIRST_NAV` na primeira integralização), arredondadas para baixo; a sobra fica na
        entidade. O custo médio das
        ações vai junto e as cotas nascem com o custo contábil do que foi levado, de modo que a
        integralização não gera venda nem DARF.
        """
        if venture.listed and not self.market.rules.contributes_when_listed:
            raise ConflictError("A integralização só vale antes da oferta pública")
        if cash <= 0 and not stocks:
            raise UnprocessableEntityError("Informe o que integralizar")
        rules = self.market.rules
        engine = self.market.engine
        if engine.get_cash(manager) < cash:
            raise UnprocessableEntityError("Caixa insuficiente para integralizar")

        # Confere tudo antes de mover qualquer coisa
        value = cost = cash
        positions = engine.broker.get_positions(manager)
        for held_ticker, quantity in stocks.items():
            stock = engine.stocks.get(held_ticker)
            if stock is None or stock.asset_class is rules.asset_class:
                raise UnprocessableEntityError(
                    f"{held_ticker} não pode ser integralizado"
                )
            if quantity <= 0:
                raise UnprocessableEntityError(
                    "A quantidade precisa ser maior que zero"
                )
            engine.check_quantity(held_ticker, quantity)
            position = positions.get(held_ticker)
            if position is None or position.free < quantity:
                raise UnprocessableEntityError(f"Posição insuficiente em {held_ticker}")
            value += engine.get_current_price(position) * quantity
            cost += position.avg_price * quantity

        nav = self.market.nav(venture) if venture.account.quotas > 0 else FIRST_NAV
        if nav is None or nav <= 0:
            raise ConflictError(
                f"{rules.words.venture.the.capitalize()} não tem patrimônio para emitir "
                f"{rules.words.quotas}"
            )
        price = (
            rules.contribution_price(venture, nav, value, engine.current_date)
            if venture.account.quotas > 0
            else nav
        )
        issued = (value / price).to_integral_value(rounding=ROUND_FLOOR)
        if issued <= 0:
            raise UnprocessableEntityError(
                f"O valor não chega a uma {rules.words.quota}"
            )

        client_id = venture.account.client_id
        if cash > 0:
            engine.transfer_cash(manager, client_id, cash, rules.capital_events)
        for held_ticker, quantity in stocks.items():
            engine.broker.transfer_position(manager, client_id, held_ticker, quantity)
        venture.account.quotas += issued
        engine.broker.receive_position(manager, venture.ticker, issued, cost / issued)
        # O preço de ranking da cota já vale na carteira do gestor
        self.market.revalue(venture)
        self.market.save(venture)
        return issued

    def blocked_until(self, player_id: int, today: date) -> date | None:
        """Até quando o gestor afastado não funda outra entidade do tipo; nulo sem bloqueio."""
        rules = self.market.rules
        removed_on = repository.venture.last_removal(
            self.market.simulation_id,
            rules.kind,
            player_id,
            replaced=rules.replacement_bans_founding,
        )
        if removed_on is None:
            return None
        lifted_on = repository.player.founding_ban_lifted_on(
            self.market.simulation_id, player_id
        )
        if lifted_on is not None and removed_on <= lifted_on:
            return None
        until = add_months(removed_on, FOUNDING_BAN_MONTHS)
        return until if today < until else None
