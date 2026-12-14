from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.backtest import BacktestParticipantDTO
from backend.core.dto.monte_carlo import (
    NEW_SEED_FLOOR,
    MonteCarloConfigDTO,
    MonteCarloRunDTO,
    MonteCarloSummaryDTO,
)
from backend.core.enum import BacktestPriceImpact
from backend.core.models.models import MonteCarloRuns


def _to_dto(row: MonteCarloRuns) -> MonteCarloRunDTO:
    return MonteCarloRunDTO(
        id=row.id,
        name=row.name,
        created_at=row.created_at,
        years=row.years,
        price_impact=BacktestPriceImpact(row.price_impact),
        starting_cash=row.starting_cash,
        monthly_contribution=row.monthly_contribution,
        seed_start=row.seed_start,
        future_count=row.future_count,
        new_futures=row.seed_start >= NEW_SEED_FLOOR,
        participants=[
            BacktestParticipantDTO.model_validate(p) for p in row.participants
        ],
        summary=[MonteCarloSummaryDTO.model_validate(s) for s in row.summary],
    )


class MonteCarloRepository:
    @transactional
    def save(
        self,
        session: Session,
        config: MonteCarloConfigDTO,
        seed_start: int,
        summary: list[MonteCarloSummaryDTO],
        created_at: datetime,
    ) -> MonteCarloRunDTO:
        """Grava a rodada concluída: a configuração e o consolidado por participante."""
        row = MonteCarloRuns(
            name=config.name,
            created_at=created_at,
            years=config.years,
            price_impact=config.price_impact.value,
            starting_cash=config.starting_cash,
            monthly_contribution=config.monthly_contribution,
            seed_start=seed_start,
            future_count=config.future_count,
            participants=[p.model_dump(mode="json") for p in config.participants],
            summary=[s.model_dump(mode="json") for s in summary],
        )
        session.add(row)
        session.flush()
        return _to_dto(row)

    @transactional
    def list_runs(self, session: Session) -> list[MonteCarloRunDTO]:
        rows = session.scalars(
            select(MonteCarloRuns).order_by(MonteCarloRuns.created_at.desc())
        ).all()
        return [_to_dto(row) for row in rows]

    @transactional
    def get(self, session: Session, run_id: int) -> MonteCarloRunDTO | None:
        row = session.get(MonteCarloRuns, run_id)
        return None if row is None else _to_dto(row)

    @transactional
    def delete(self, session: Session, run_id: int) -> bool:
        return (
            session.scalar(
                delete(MonteCarloRuns)
                .where(MonteCarloRuns.id == run_id)
                .returning(MonteCarloRuns.id)
            )
            is not None
        )

    @transactional
    def seed_ranges(self, session: Session) -> list[tuple[int, int]]:
        """A primeira semente e a quantidade de cada rodada salva."""
        rows = session.execute(
            select(MonteCarloRuns.seed_start, MonteCarloRuns.future_count)
        ).all()
        return [(start, count) for start, count in rows]
