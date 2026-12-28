from __future__ import annotations

from decimal import ROUND_FLOOR, Decimal
from typing import TYPE_CHECKING

from backend.core.dto.fund import (
    FundBuybackPreviewDTO,
    FundDirectedIssuancePreviewDTO,
    FundIssuancePreviewDTO,
    FundIssuanceSubscriptionPreviewDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.exceptions.http_exceptions import ConflictError
from backend.features.funds.fund_book import Fund, FundBook
from backend.features.funds.fund_estimate import IssuanceEstimator
from backend.features.ventures import views as venture_views
from backend.features.ventures.issuance import issuance_price

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine


class FundPreviewBuilder:
    """As contas dos diálogos de emissão e de recompra, feitas no backend com o estado vivo da
    gestora: o front só mostra os números."""

    def __init__(
        self,
        book: FundBook,
        engine: SimulationEngine,
        manager: PlayerDTO,
        estimator: IssuanceEstimator,
    ) -> None:
        self._book = book
        self._engine = engine
        self._manager = manager
        self._estimator = estimator

    def issuance(self, fund: Fund, quotas: Decimal) -> FundIssuancePreviewDTO:
        """Uma emissão de `quotas` cotas ao PL por cota de hoje: o caixa que entra e o controle do gestor."""
        nav = self._book.nav_of(fund)
        if nav is None:
            raise ConflictError("A gestora ainda não tem PL por cota")
        preview = venture_views.issuance_preview(
            self._engine, fund, self._manager, nav, quotas
        )
        return FundIssuancePreviewDTO(
            **preview.model_dump(),
            estimate=self._estimator.estimate(
                fund, quotas, issuance_price(nav), fund.book_price
            ),
        )

    def directed(self, fund: Fund, quotas: Decimal) -> FundDirectedIssuancePreviewDTO:
        """Uma emissão dirigida de `quotas` cotas comprada por quem consulta: preço, custo, destino do dinheiro e participações."""
        nav, ranking, price = self._book.directed_terms(fund)
        total = fund.account.quotas
        total_after = total + quotas
        cost = price * quotas
        cash = self._engine.get_cash(self._manager.client_id)
        fund_cash = self._engine.get_cash(fund.account.client_id)
        payable = fund.terms.fee_payable
        # A taxa sai só do caixa positivo: o dinheiro novo cobre antes o que está negativo
        to_payable = min(payable, max(fund_cash + cost, Decimal(0))) - min(
            payable, max(fund_cash, Decimal(0))
        )
        room = self._book.directed_room(fund)
        # Sem teto (`room` infinito) o limite é só o caixa
        affordable = (
            (cash / price).to_integral_value(rounding=ROUND_FLOOR)
            if price > 0
            else Decimal(0)
        )
        mine = self._book.quotas_of(fund, self._manager)
        operators = self._book.operators_quotas(fund)
        # Se quem consulta é operador, as cotas novas entram na soma dele; senão só nas dele
        operators_after = operators + (
            quotas if self._manager.id in self._book.operators(fund) else Decimal(0)
        )
        return FundDirectedIssuancePreviewDTO(
            quotas=quotas,
            nav=nav,
            ranking_price=ranking,
            price=price,
            cost=cost,
            buyer_cash=cash,
            cash_enough=cash >= cost,
            to_payable=to_payable,
            to_cash=cost - to_payable,
            room=room if room.is_finite() else None,
            manager_cap=self._book.manager_cap,
            max_quotas=max(Decimal(0), min(room, affordable)),
            total_after=total_after,
            nav_after=(nav * total + cost) / total_after,
            my_quotas_after=mine + quotas,
            my_share_now=venture_views.share_of(mine, total),
            my_share_after=venture_views.share_of(mine + quotas, total_after),
            operators_share_now=venture_views.share_of(operators, total),
            operators_share_after=venture_views.share_of(operators_after, total_after),
        )

    def subscription(
        self, fund: Fund, viewer: PlayerDTO, quotas: Decimal
    ) -> FundIssuanceSubscriptionPreviewDTO:
        """Comprar `quotas` da preferência: o custo, o caixa e a parte do jogador depois da compra."""
        if fund.issuance is None:
            raise ConflictError("A gestora não tem emissão aberta")
        return venture_views.subscription_preview(self._engine, fund, viewer, quotas)

    def buyback(
        self, fund: Fund, quantity: Decimal, max_price: Decimal
    ) -> FundBuybackPreviewDTO:
        """Uma recompra de `quantity` cotas a até `max_price`: o custo do ágio, o caixa e o PL por cota que fica."""
        nav = self._book.nav_of(fund)
        if nav is None:
            raise ConflictError("A gestora ainda não tem PL por cota")
        return venture_views.buyback_preview(
            self._engine, fund, self._manager, nav, quantity, max_price
        )
