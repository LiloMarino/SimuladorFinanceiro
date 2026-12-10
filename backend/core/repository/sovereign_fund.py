import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import insert, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.sovereign_fund import SovereignFlowDTO, SovereignFundDTO
from backend.core.enum import PlayerKind, SovereignFlowKind
from backend.core.models.models import Players, SovereignFundFlows
from backend.core.repository.player import add_account_player


class SovereignFundRepository:
    @transactional
    def ensure(self, session: Session, simulation_id: int) -> SovereignFundDTO:
        """O fundo da partida: abre o jogador dele (sem usuário dono) na primeira vez."""
        player = session.scalars(
            select(Players).where(
                Players.simulation_id == simulation_id,
                Players.kind == PlayerKind.SOVEREIGN_FUND.value,
            )
        ).one_or_none()
        if player is None:
            player = add_account_player(
                session, simulation_id, PlayerKind.SOVEREIGN_FUND, uuid.uuid4()
            )
        return SovereignFundDTO(player_id=player.id, client_id=player.client_id)

    @transactional
    def flows(self, session: Session, simulation_id: int) -> list[SovereignFlowDTO]:
        rows = session.scalars(
            select(SovereignFundFlows)
            .where(SovereignFundFlows.simulation_id == simulation_id)
            .order_by(SovereignFundFlows.id)
        )
        return [
            SovereignFlowDTO(
                day=row.day,
                kind=SovereignFlowKind(row.kind),
                amount=row.amount,
                measure_id=row.measure_id,
            )
            for row in rows
        ]

    @transactional
    def add_flow(
        self,
        session: Session,
        simulation_id: int,
        day: date,
        kind: SovereignFlowKind,
        amount: Decimal,
        measure_id: int | None = None,
    ) -> bool:
        """Grava o movimento; False quando o aporte dessa medida já estava gravado."""
        values = {
            "simulation_id": simulation_id,
            "day": day,
            "kind": kind.value,
            "amount": amount,
            "measure_id": measure_id,
        }
        if measure_id is None:
            session.execute(insert(SovereignFundFlows).values(**values))
            return True
        result = session.execute(
            pg_insert(SovereignFundFlows)
            .values(**values)
            .on_conflict_do_nothing(constraint="sovereign_fund_flows_measure_key")
            .returning(SovereignFundFlows.measure_id)
        )
        return result.first() is not None
