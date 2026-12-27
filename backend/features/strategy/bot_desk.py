"""A mesa de renda fixa dos bots: o que da aplicação da estratégia vai para um título que as
contas automáticas não compram (de banco da sala ou debênture) e o que o bot passa adiante."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING, Protocol
from uuid import UUID

from backend.core.dto.fixed_income_asset import (
    FixedIncomeAssetDTO,
    FixedIncomeOfferDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.enum import PlayerKind, RateIndexType
from backend.core.money import CENT
from backend.features.fixed_income.accrual import (
    effective_annual_rate,
    income_tax_rate,
    index_rate_on,
    redemption_date,
)
from backend.features.tax_policy import TaxPolicy

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine


class Shelf(Protocol):
    """Os títulos de um tipo de emissor que a mesa oferece, com as travas dele."""

    # A menor aplicação que o título aceita
    minimum: Decimal
    # O título se vende em qualquer pregão, pelo preço do dia: o prazo dele não trava o bot
    sells_any_day: bool

    def titles(self) -> Sequence[FixedIncomeAssetDTO]:
        """Os títulos à venda que o bot aceita; no empate de taxa vale o primeiro."""
        ...

    def room(self, client_id: UUID, title: FixedIncomeAssetDTO) -> Decimal:
        """Quanto o bot ainda pode aplicar no título."""
        ...

    def record(
        self, client_id: UUID, title: FixedIncomeAssetDTO, amount: Decimal
    ) -> None:
        """A compra decidida já conta para os próximos bots do pregão."""
        ...

    def exits(self, client_id: UUID) -> Mapping[str, str]:
        """Os títulos da conta que saem da carteira hoje, pelo id, com o motivo."""
        ...


class BotDesk:
    """A mesa por onde passa a renda fixa da conta pessoal de um bot."""

    def __init__(
        self,
        engine: SimulationEngine,
        participants: Callable[[], list[PlayerDTO]],
        shelves: Sequence[Shelf],
    ) -> None:
        self._engine = engine
        self._participants = participants
        self._shelves = shelves

    def serves(self, client_id: UUID) -> bool:
        return any(
            player.client_id == client_id and player.kind == PlayerKind.BOT
            for player in self._participants()
        )

    def exits(self, client_id: UUID) -> Mapping[str, str]:
        return {
            asset_uuid: why
            for shelf in self._shelves
            for asset_uuid, why in shelf.exits(client_id).items()
        }

    def split(
        self,
        client_id: UUID,
        asset: FixedIncomeAssetDTO,
        value: Decimal,
        offers: Sequence[FixedIncomeOfferDTO],
    ) -> list[tuple[FixedIncomeAssetDTO, Decimal]]:
        """A parte de `value`, que iria para `asset`, que vai para os títulos das prateleiras:
        os que pagam mais ao ano depois do IR que a melhor oferta do mercado, sem travar o
        dinheiro por mais tempo; o título que se vende em qualquer pregão não trava. Entre eles, o que paga mais líquido leva primeiro.
        """
        if asset.rate_index is not RateIndexType.CDI:
            return []
        today = self._engine.current_date
        policy = self._engine.tax_policy_on(today)
        floor = max(
            (
                _net_rate(offer, today, policy)
                for offer in offers
                if offer.rate_index is RateIndexType.CDI
                and offer.player_cap is None
                and (offer.daily_liquidity or not asset.daily_liquidity)
            ),
            default=Decimal(0),
        )
        candidates = sorted(
            (
                (net, shelf, title)
                for shelf in self._shelves
                for title in shelf.titles()
                if (
                    shelf.sells_any_day
                    or title.daily_liquidity
                    or (
                        not asset.daily_liquidity
                        and title.maturity_date <= asset.maturity_date
                    )
                )
                and (net := _net_rate(title, today, policy)) > floor
            ),
            key=lambda candidate: -candidate[0],
        )
        parts: list[tuple[FixedIncomeAssetDTO, Decimal]] = []
        for _, shelf, title in candidates:
            amount = min(value, shelf.room(client_id, title)).quantize(CENT, ROUND_DOWN)
            if amount < shelf.minimum:
                continue
            shelf.record(client_id, title, amount)
            parts.append((title, amount))
            value -= amount
        return parts


def _net_rate(asset: FixedIncomeAssetDTO, today: date, policy: TaxPolicy) -> Decimal:
    """A taxa ao ano, já com o índice do dia, depois do IR de quem leva ao vencimento."""
    annual = effective_annual_rate(asset, index_rate_on(asset.rate_index, today))
    days = (redemption_date(asset.maturity_date) - today).days
    return annual * (1 - income_tax_rate(asset.investment_type, days, policy))
