from sqlalchemy import delete, insert, select
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.chart import ChartDrawingDTO, ChartDrawingsDTO
from backend.core.models.models import ChartDrawings, Stock
from backend.core.repository.stock_scope import visible_in


class ChartDrawingsRepository:
    @transactional
    def stock_id_of(
        self, session: Session, simulation_id: int, ticker: str
    ) -> int | None:
        """O id do ativo da partida com esse ticker (o que ela criou ou o do catálogo); vazio quando não é ativo dela."""
        return session.scalar(
            select(Stock.id)
            .where(Stock.ticker == ticker, visible_in(simulation_id))
            .order_by(Stock.simulation_id.is_(None))
            .limit(1)
        )

    @transactional
    def of_stock(
        self, session: Session, simulation_id: int, player_id: int, stock_id: int
    ) -> ChartDrawingsDTO:
        """Os desenhos do jogador no ativo nesta partida, na ordem em que foram salvos."""
        rows = session.scalars(
            select(ChartDrawings)
            .where(
                ChartDrawings.simulation_id == simulation_id,
                ChartDrawings.player_id == player_id,
                ChartDrawings.stock_id == stock_id,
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
        stock_id: int,
        drawings: ChartDrawingsDTO,
    ) -> None:
        """A lista enviada passa a ser a do jogador no ativo: o que não está nela sai."""
        session.execute(
            delete(ChartDrawings).where(
                ChartDrawings.simulation_id == simulation_id,
                ChartDrawings.player_id == player_id,
                ChartDrawings.stock_id == stock_id,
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
                    "stock_id": stock_id,
                    "kind": drawing.kind.value,
                    "points": drawing.to_json()["points"],
                    "text": drawing.text,
                }
                for drawing in drawings.drawings
            ],
        )
