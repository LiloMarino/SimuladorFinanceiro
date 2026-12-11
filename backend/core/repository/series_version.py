"""
Cópia da série de preço, de indicador e de evento corporativo por partida.

A linha sem partida (`simulation_id` vazio) é a série comum, real e gerada. Uma
partida salva que jogou dias gerados guarda a cópia deles com o id dela antes de
o gerado ser trocado, e lê a própria cópia onde ela existe e a comum no resto.
"""

from sqlalchemy import ColumnElement, and_, exists, or_
from sqlalchemy.orm import aliased

from backend.core.models.models import (
    EconomicIndicatorHistory,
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


def seen_by(model: SeriesModel, simulation_id: int | None) -> ColumnElement[bool]:
    """Filtro das linhas que a partida vê: a cópia dela, e a comum onde não há cópia."""
    common = model.simulation_id.is_(None)
    if simulation_id is None:
        return common
    copy = aliased(model)
    same_day = [
        getattr(copy, column) == getattr(model, column) for column in _key(model)
    ]
    return or_(
        model.simulation_id == simulation_id,
        and_(common, ~exists().where(*same_day, copy.simulation_id == simulation_id)),
    )
