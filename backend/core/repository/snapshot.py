from dataclasses import fields
from datetime import date
from decimal import Decimal

from sqlalchemy import and_, func, insert, select
from sqlalchemy.dialects.postgresql import insert as upsert
from sqlalchemy.orm import Session

from backend.core.daily_stats import Balance, DailyStats
from backend.core.decorators.transactional_method import transactional
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.models.models import (
    SNAPSHOT_EQUITY_COLUMNS,
    PlayerDailyStats,
    Snapshots,
)

# Linhas por comando: o Postgres aceita até 65535 parâmetros por consulta
_STATS_CHUNK = 2000
_STATS_KEYS = ("simulation_id", "player_id", "day")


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


def _stats_rows(
    simulation_id: int, snapshots: list[SnapshotDTO], stats: list[DailyStats]
) -> list[dict[str, object]]:
    """As linhas da tabela diária, cada uma na chave do snapshot que ela acompanha."""
    return [
        {
            "simulation_id": simulation_id,
            "player_id": snapshot.player_id,
            **{field.name: getattr(row, field.name) for field in fields(DailyStats)},
        }
        for snapshot, row in zip(snapshots, stats, strict=True)
    ]


class SnapshotRepository:
    @transactional
    def upsert_many(
        self,
        session: Session,
        simulation_id: int,
        snapshots: list[SnapshotDTO],
        stats: list[DailyStats],
    ) -> None:
        """
        Grava as linhas do dia, que o motor monta (ações e renda fixa ao preço do dia,
        dívida como saldo devedor, caixa e aporte do motor), numa ida ao banco, e junto
        delas o estado diário de cada jogador (`stats`, uma linha por snapshot). Quem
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
        stats_rows = _stats_rows(simulation_id, snapshots, stats)
        stats_stmt = upsert(PlayerDailyStats).values(stats_rows)
        session.execute(
            stats_stmt.on_conflict_do_update(
                index_elements=list(_STATS_KEYS),
                set_={
                    column: stats_stmt.excluded[column]
                    for column in stats_rows[0]
                    if column not in _STATS_KEYS
                },
            )
        )

    @transactional
    def create_many(
        self,
        session: Session,
        simulation_id: int,
        snapshots: list[SnapshotDTO],
        stats: list[DailyStats],
    ) -> None:
        """Grava os snapshots já calculados e o estado diário deles numa transação só (o backtest grava em lote)."""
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
        stats_rows = _stats_rows(simulation_id, snapshots, stats)
        for start in range(0, len(stats_rows), _STATS_CHUNK):
            session.execute(
                insert(PlayerDailyStats).values(
                    stats_rows[start : start + _STATS_CHUNK]
                )
            )

    @transactional
    def last_days(
        self, session: Session, simulation_id: int
    ) -> dict[int, list[tuple[DailyStats, Balance]]]:
        """
        Os dois últimos dias de cada jogador, do mais antigo ao mais novo, com o estado
        diário e o patrimônio e o aporte do snapshot: o que o motor precisa para seguir
        a partida de onde ela parou.
        """
        rank = (
            func.row_number()
            .over(
                partition_by=PlayerDailyStats.player_id,
                order_by=PlayerDailyStats.day.desc(),
            )
            .label("rank")
        )
        ranked = (
            select(
                PlayerDailyStats,
                Snapshots.total_networth.label("networth"),
                Snapshots.total_contribution.label("contribution"),
                rank,
            )
            .join(
                Snapshots,
                and_(
                    Snapshots.simulation_id == PlayerDailyStats.simulation_id,
                    Snapshots.player_id == PlayerDailyStats.player_id,
                    Snapshots.snapshot_date == PlayerDailyStats.day,
                ),
            )
            .where(PlayerDailyStats.simulation_id == simulation_id)
            .subquery()
        )
        rows = session.execute(
            select(ranked)
            .where(ranked.c.rank <= 2)
            .order_by(ranked.c.player_id, ranked.c.day)
        ).all()
        days: dict[int, list[tuple[DailyStats, Balance]]] = {}
        for row in rows:
            days.setdefault(row.player_id, []).append(
                (
                    DailyStats.from_row(row),
                    Balance(row.day, row.networth, row.contribution),
                )
            )
        return days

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
