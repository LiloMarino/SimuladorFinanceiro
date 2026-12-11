from datetime import date
from decimal import Decimal

from sqlalchemy import func, insert, select
from sqlalchemy.dialects.postgresql import insert as upsert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.snapshot import DayBalanceDTO, SnapshotDTO
from backend.core.enum import CONTRIBUTION_TYPES, AssetClass
from backend.core.models.models import (
    SNAPSHOT_EQUITY_COLUMNS,
    EventCashflow,
    Snapshots,
)
from backend.core.networth import networth
from backend.core.repository.cashflow import cash_delta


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
    def create_snapshot(
        self,
        simulation_id: int,
        player_id: int,
        snapshot_date: date,
        total_equity: Decimal,
        total_fixed: Decimal,
        total_debt: Decimal,
        equity_by_class: dict[AssetClass, Decimal],
        total_locked: Decimal,
        short_value: Decimal = Decimal(0),
        collateral_cash: Decimal = Decimal(0),
        margin_loan: Decimal = Decimal(0),
    ) -> SnapshotDTO:
        """O snapshot de uma carteira só, pelo mesmo caminho do dia de todos."""
        balance = DayBalanceDTO(
            total_equity,
            total_fixed,
            total_debt,
            equity_by_class,
            total_locked,
            short_value,
            collateral_cash,
            margin_loan,
        )
        return self.create_snapshots(
            simulation_id, snapshot_date, {player_id: balance}
        )[player_id]

    @transactional
    def create_snapshots(
        self,
        session: Session,
        simulation_id: int,
        snapshot_date: date,
        balances: dict[int, DayBalanceDTO],
    ) -> dict[int, SnapshotDTO]:
        """
        Grava o snapshot do dia de cada `player_id` numa ida ao banco para ler e outra
        para gravar. As ações e a renda fixa vêm do motor: as ações ao preço negociado
        na simulação, que difere do histórico quando o impacto de preço está ligado, e
        a renda fixa com o rendimento do dia já acumulado. A dívida é o saldo devedor
        do dia: o patrimônio é o que a carteira tem menos o que deve. O caixa e o aporte
        são a soma dos eventos de caixa até o dia.
        """
        cashflow = {
            player_id: (Decimal(cash), Decimal(contribution))
            for player_id, cash, contribution in session.execute(
                select(
                    EventCashflow.player_id,
                    cash_delta(),
                    cash_delta(CONTRIBUTION_TYPES),
                )
                .where(
                    EventCashflow.player_id.in_(balances),
                    EventCashflow.simulation_id == simulation_id,
                    EventCashflow.event_date <= snapshot_date,
                )
                .group_by(EventCashflow.player_id)
            ).all()
        }

        snapshots: dict[int, SnapshotDTO] = {}
        for player_id, balance in balances.items():
            cash, contribution = cashflow.get(player_id, (Decimal(0), Decimal(0)))
            snapshots[player_id] = SnapshotDTO(
                player_id=player_id,
                snapshot_date=snapshot_date,
                total_equity=balance.total_equity,
                total_fixed=balance.total_fixed,
                total_cash=cash,
                total_debt=balance.total_debt,
                total_contribution=contribution,
                total_locked=balance.total_locked,
                total_networth=networth(
                    cash=cash,
                    equity=balance.total_equity,
                    fixed=balance.total_fixed,
                    locked=balance.total_locked,
                    debt=balance.total_debt,
                ),
                equity_by_class=balance.equity_by_class,
                short_value=balance.short_value,
                collateral_cash=balance.collateral_cash,
                margin_loan=balance.margin_loan,
            )
        if not snapshots:
            return snapshots

        rows = [
            {"simulation_id": simulation_id, **_row(snapshot)}
            for snapshot in snapshots.values()
        ]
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
        return snapshots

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
