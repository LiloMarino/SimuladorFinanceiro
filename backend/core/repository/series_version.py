"""
Cópia da série de preço, de indicador e de evento corporativo por partida.

A linha sem partida (`simulation_id` vazio) é a série comum, real e gerada. Uma
partida salva que jogou dias gerados guarda a cópia deles com o id dela antes de
o gerado ser trocado, e lê a própria cópia onde ela existe e a comum no resto.
"""

import threading

from sqlalchemy import ColumnElement, and_, exists, or_, select
from sqlalchemy.orm import Session, aliased

from backend.core.decorators.transactional_method import transactional
from backend.core.enum import DataOrigin
from backend.core.models.models import (
    EconomicIndicatorHistory,
    Simulations,
    StockCorporateEvent,
    StockPriceHistory,
)
from backend.core.runtime.simulation_manager import SimulationManager

type SeriesModel = (
    type[StockPriceHistory] | type[EconomicIndicatorHistory] | type[StockCorporateEvent]
)


def reading_version(simulation_id: int | None = None) -> int | None:
    """A partida que lê: a pedida, senão a ativa, senão nenhuma (só a série comum)."""
    if simulation_id is not None:
        return simulation_id
    return SimulationManager.find_active_simulation_id()


def _key(model: SeriesModel) -> tuple[str, ...]:
    if model is StockPriceHistory:
        return ("stock_id", "price_date")
    if model is StockCorporateEvent:
        return ("stock_id", "ex_date", "kind")
    return ("series", "ref_date")


# Resolvido uma vez por versão: o rascunho da rodada de muitos futuros traz o futuro inteiro
# na própria cópia; a comum só lhe entrega o que é real.
_own_future: dict[int, bool] = {}
_own_future_lock = threading.Lock()


class _DraftLookup:
    @transactional
    def is_draft(self, session: Session, simulation_id: int) -> bool | None:
        return session.scalar(
            select(Simulations.is_draft).where(Simulations.id == simulation_id)
        )


def has_own_future(simulation_id: int) -> bool:
    """Se a partida é rascunho de muitos futuros: lida do banco na primeira consulta de cada versão."""
    with _own_future_lock:
        known = _own_future.get(simulation_id)
    if known is not None:
        return known
    found = _DraftLookup().is_draft(simulation_id)
    if found is not None:
        with _own_future_lock:
            _own_future[simulation_id] = found
    return bool(found)


def forget_own_future(simulation_id: int) -> None:
    """Descarta a marca da versão, apagada junto da partida."""
    with _own_future_lock:
        _own_future.pop(simulation_id, None)


def seen_by(model: SeriesModel, simulation_id: int | None) -> ColumnElement[bool]:
    """Filtro das linhas que a partida vê: a cópia dela, e a comum onde não há cópia."""
    common = model.simulation_id.is_(None)
    if simulation_id is None:
        return common
    if has_own_future(simulation_id):
        return or_(
            model.simulation_id == simulation_id,
            and_(common, model.origin == DataOrigin.REAL.value),
        )
    copy = aliased(model)
    same_day = [
        getattr(copy, column) == getattr(model, column) for column in _key(model)
    ]
    return or_(
        model.simulation_id == simulation_id,
        and_(common, ~exists().where(*same_day, copy.simulation_id == simulation_id)),
    )
