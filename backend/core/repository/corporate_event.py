from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.enum import CorporateEventKind, DataOrigin
from backend.core.models.models import StockCorporateEvent
from backend.core.repository.memory_future import MemoryEvent
from backend.core.repository.series_version import series_view

_KIND_ORDER = {kind: position for position, kind in enumerate(CorporateEventKind)}


def _memory_dto(stock_id: int, event: MemoryEvent) -> CorporateEventDTO:
    return CorporateEventDTO(
        stock_id=stock_id,
        ex_date=event.ex_date,
        kind=event.kind,
        value=float(event.value),
    )


class CorporateEventRepository:
    @transactional
    def replace_real(
        self,
        session: Session,
        stock_id: int,
        events: Sequence[CorporateEventDTO],
        since: date,
    ) -> None:
        """
        Troca os eventos reais comuns do ativo de `since` em diante pelos que
        chegaram: a fonte devolve o histórico inteiro a cada importação.
        """
        session.execute(
            delete(StockCorporateEvent).where(
                StockCorporateEvent.stock_id == stock_id,
                StockCorporateEvent.simulation_id.is_(None),
                StockCorporateEvent.origin == DataOrigin.REAL.value,
                StockCorporateEvent.ex_date >= since,
            )
        )
        session.add_all(
            StockCorporateEvent(
                stock_id=stock_id,
                ex_date=event.ex_date,
                kind=event.kind.value,
                value=Decimal(str(event.value)),
                origin=DataOrigin.REAL.value,
            )
            for event in events
        )

    @transactional
    def save_dividend(
        self,
        session: Session,
        stock_id: int,
        ex_date: date,
        value: float,
        simulation_id: int,
    ) -> None:
        """O dividendo por cota que a partida gerou para o ativo, na série só dela; regrava o do mesmo dia."""
        values = {"value": Decimal(str(value)), "origin": DataOrigin.GENERATED.value}
        session.execute(
            pg_insert(StockCorporateEvent)
            .values(
                stock_id=stock_id,
                ex_date=ex_date,
                kind=CorporateEventKind.DIVIDEND.value,
                simulation_id=simulation_id,
                **values,
            )
            .on_conflict_do_update(
                index_elements=["stock_id", "ex_date", "kind", "simulation_id"],
                set_=values,
            )
        )

    @transactional
    def get_all(
        self, session: Session, simulation_id: int | None = None
    ) -> list[CorporateEventDTO]:
        """Todos os eventos da versão que a partida vê, de todos os ativos, por data ex, ativo e tipo."""
        seen, memory = series_view(StockCorporateEvent, simulation_id)
        rows = (
            session.execute(
                select(StockCorporateEvent)
                .where(seen)
                .order_by(
                    StockCorporateEvent.ex_date,
                    StockCorporateEvent.stock_id,
                    StockCorporateEvent.kind,
                )
            )
            .scalars()
            .all()
        )
        events = [CorporateEventDTO.from_model(row) for row in rows]
        if memory is None:
            return events
        events.extend(
            _memory_dto(memory.stock_ids[ticker], event)
            for ticker, stored in memory.events.items()
            for event in stored
        )
        events.sort(key=lambda e: (e.ex_date, e.stock_id, _KIND_ORDER[e.kind]))
        return events

    @transactional
    def get_for_stock(
        self,
        session: Session,
        stock_id: int,
        until: date,
        simulation_id: int | None = None,
    ) -> list[CorporateEventDTO]:
        """Os eventos do ativo com data ex até `until`, do mais recente ao mais antigo."""
        seen, memory = series_view(StockCorporateEvent, simulation_id)
        rows = (
            session.execute(
                select(StockCorporateEvent)
                .where(
                    StockCorporateEvent.stock_id == stock_id,
                    StockCorporateEvent.ex_date <= until,
                    seen,
                )
                .order_by(StockCorporateEvent.ex_date.desc())
            )
            .scalars()
            .all()
        )
        events = [CorporateEventDTO.from_model(row) for row in rows]
        ticker = None if memory is None else memory.tickers.get(stock_id)
        if memory is None or ticker is None:
            return events
        events.extend(
            _memory_dto(stock_id, event)
            for event in memory.events.get(ticker, ())
            if event.ex_date <= until
        )
        events.sort(key=lambda e: e.ex_date, reverse=True)
        return events

    @transactional
    def get_real(self, session: Session) -> list[CorporateEventDTO]:
        """Todos os eventos reais da série comum, por ativo e data."""
        rows = (
            session.execute(
                select(StockCorporateEvent)
                .where(
                    StockCorporateEvent.simulation_id.is_(None),
                    StockCorporateEvent.origin == DataOrigin.REAL.value,
                )
                .order_by(StockCorporateEvent.stock_id, StockCorporateEvent.ex_date)
            )
            .scalars()
            .all()
        )
        return [CorporateEventDTO.from_model(row) for row in rows]
