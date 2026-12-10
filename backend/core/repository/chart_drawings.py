from sqlalchemy import delete, insert, select
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.chart import ChartDrawingDTO, ChartDrawingsDTO
from backend.core.models.models import ChartDrawings


class ChartDrawingsRepository:
    @transactional
    def of_ticker(
        self, session: Session, simulation_id: int, player_id: int, ticker: str
    ) -> ChartDrawingsDTO:
        """Os desenhos do jogador no ativo nesta partida, na ordem em que foram salvos."""
        rows = session.scalars(
            select(ChartDrawings)
            .where(
                ChartDrawings.simulation_id == simulation_id,
                ChartDrawings.player_id == player_id,
                ChartDrawings.ticker == ticker,
            )
            .order_by(ChartDrawings.id)
        ).all()
        return ChartDrawingsDTO(
            drawings=[
                ChartDrawingDTO.model_validate(
                    {"kind": row.kind, "points": row.points, "text": row.text}
                )
                for row in rows
            ]
        )

    @transactional
    def replace(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        ticker: str,
        drawings: ChartDrawingsDTO,
    ) -> None:
        """A lista enviada passa a ser a do jogador no ativo: o que não está nela sai."""
        session.execute(
            delete(ChartDrawings).where(
                ChartDrawings.simulation_id == simulation_id,
                ChartDrawings.player_id == player_id,
                ChartDrawings.ticker == ticker,
            )
        )
        if not drawings.drawings:
            return
        session.execute(
            insert(ChartDrawings),
            [
                {
                    "simulation_id": simulation_id,
                    "player_id": player_id,
                    "ticker": ticker,
                    "kind": drawing.kind,
                    "points": drawing.to_json()["points"],
                    "text": drawing.text,
                }
                for drawing in drawings.drawings
            ],
        )
