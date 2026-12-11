from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import field_serializer

from backend.core.dto.base import BaseDTO
from backend.core.enum import AssetClass

if TYPE_CHECKING:
    from backend.core.models.models import Snapshots

SCALE = Decimal("0.000001")


class SnapshotDTO(BaseDTO):
    """A linha do dia do jogador: o motor monta tudo, e o caixa e o aporte são os do motor."""

    player_id: int
    snapshot_date: date
    total_equity: Decimal
    total_fixed: Decimal
    total_cash: Decimal
    total_contribution: Decimal
    total_debt: Decimal
    total_networth: Decimal
    total_locked: Decimal
    equity_by_class: dict[AssetClass, Decimal]
    short_value: Decimal
    collateral_cash: Decimal
    margin_loan: Decimal

    @field_serializer("equity_by_class")
    def _serialize_equity_by_class(
        self, value: dict[AssetClass, Decimal]
    ) -> dict[str, str]:
        """Sai na escala das colunas `Numeric(20, 6)` do snapshot."""
        return {
            asset_class.value: str(total.quantize(SCALE))
            for asset_class, total in value.items()
        }

    @staticmethod
    def from_model(m: Snapshots) -> SnapshotDTO:
        return SnapshotDTO(
            player_id=m.player_id,
            snapshot_date=m.snapshot_date,
            total_equity=m.total_equity,
            total_fixed=m.total_fixed,
            total_cash=m.total_cash,
            total_contribution=m.total_contribution,
            total_debt=m.total_debt,
            total_networth=m.total_networth,
            total_locked=m.total_locked,
            equity_by_class=m.equity_by_class,
            short_value=m.short_value,
            collateral_cash=m.collateral_cash,
            margin_loan=m.margin_loan,
        )
