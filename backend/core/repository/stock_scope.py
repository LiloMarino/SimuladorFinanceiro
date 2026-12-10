"""O escopo de uma busca de ação: o catálogo real, ou o catálogo com o que uma partida criou."""

from sqlalchemy import ColumnElement, or_

from backend.core.models.models import Stock
from backend.core.repository.series_version import COMMON_VERSION, reading_version


def catalog_only() -> ColumnElement[bool]:
    """Só o catálogo real: a ação criada numa partida não aparece."""
    return Stock.simulation_id.is_(None)


def visible_in(simulation_id: int) -> ColumnElement[bool]:
    """O catálogo real e as ações criadas na partida; as de outra partida ficam de fora."""
    return or_(Stock.simulation_id.is_(None), Stock.simulation_id == simulation_id)


def visible_to(simulation_id: int | None) -> ColumnElement[bool]:
    """O escopo da partida pedida, senão o da ativa, senão só o catálogo."""
    version = reading_version(simulation_id)
    return catalog_only() if version == COMMON_VERSION else visible_in(version)
