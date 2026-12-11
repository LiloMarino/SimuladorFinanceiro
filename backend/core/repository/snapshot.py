from datetime import date
from decimal import Decimal

from sqlalchemy import func, insert, select
from sqlalchemy.dialects.postgresql import insert as upsert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.models.models import (
    SNAPSHOT_EQUITY_COLUMNS,
    Snapshots,
)


def _row(snapshot: SnapshotDTO) -> dict[str, object]:
    """As colunas gravadas: as partes do patrimônio; o banco soma `total_equity` e `total_networth`."""
    return {
        "player_id": snapshot.player_id,
        "snapshot_date": snapshot.snapshot_date,
        "total_fixed": snapshot.total_fixed,
        "total_cash": snapshot.total_cash,
        "total_contribution": snapshot.total_contribution,
        "total_debt": snapshot.total_debt,
        "total_locked": snapshot.total_locked,
        "short_value": snapshot.short_value,
        "collateral_cash": snapshot.collateral_cash,
        "margin_loan": snapshot.margin_loan,
        **{
            column: snapshot.equity_by_class.get(asset_class, Decimal(0))
            for asset_class, column in SNAPSHOT_EQUITY_COLUMNS.items()
        },
    }


class SnapshotRepository:
    @transactional
    def upsert_many(
        self, session: Session, simulation_id: int, snapshots: list[SnapshotDTO]
    ) -> None:
        """
        Grava as linhas do dia, que o motor monta (ações e renda fixa ao preço do dia,
        dívida como saldo devedor, caixa e aporte do motor), numa ida ao banco. Quem
        entra no meio do dia e o fechamento do dia gravam a mesma chave, a última vale.
        """
        if not snapshots:
            return
        rows = [{"simulation_id": simulation_id, **_row(s)} for s in snapshots]
        stmt = upsert(Snapshots).values(rows)
        session.execute(
            stmt.on_conflict_do_update(
                index_elements=["simulation_id", "player_id", "snapshot_date"],
                set_={
                    column: stmt.excluded[column]
                    for column in rows[0]
                    if column not in ("simulation_id", "player_id", "snapshot_date")
                },
            )
        )

    @transactional
    def create_many(
        self, session: Session, simulation_id: int, snapshots: list[SnapshotDTO]
    ) -> None:
        """Grava os snapshots já calculados numa transação só (o backtest grava em lote)."""
        if not snapshots:
            return
        session.execute(
            insert(Snapshots).values(
                [
                    {
                        "simulation_id": simulation_id,
                        **_row(snapshot),
                    }
                    for snapshot in snapshots
                ]
            )
        )

    @transactional
    def contributions(
        self, session: Session, simulation_id: int
    ) -> list[tuple[date, Decimal]]:
        """O aporte acumulado até cada pregão gravado; é igual para todos os jogadores da partida."""
        rows = session.execute(
            select(Snapshots.snapshot_date, func.max(Snapshots.total_contribution))
            .where(Snapshots.simulation_id == simulation_id)
            .group_by(Snapshots.snapshot_date)
            .order_by(Snapshots.snapshot_date)
        ).all()
        return [(day, total) for day, total in rows]

    @transactional
    def get_last_snapshot_date(
        self, session: Session, simulation_id: int
    ) -> date | None:
        """Retorna a última data de snapshot registrada para a simulação"""
        last_date = session.execute(
            select(func.max(Snapshots.snapshot_date)).where(
                Snapshots.simulation_id == simulation_id
            )
        ).scalar_one_or_none()
        return last_date
