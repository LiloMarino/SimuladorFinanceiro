"""
Cópia da série de preço, de indicador e de evento corporativo por partida.

A linha sem partida (`simulation_id` vazio) é a série comum, real e gerada. Uma
partida salva que jogou dias gerados guarda a cópia deles com o id dela antes de
o gerado ser trocado, e lê a própria cópia onde ela existe e a comum no resto.

O rascunho da rodada de muitos futuros guarda o futuro gerado na memória do processo,
sem gravá-lo: lê do banco o real comum e o que a partida gravou, e do registro o futuro.
"""

import threading

from sqlalchemy import ColumnElement, and_, exists, or_
from sqlalchemy.orm import aliased

from backend.core.enum import DataOrigin
from backend.core.models.models import (
    EconomicIndicatorHistory,
    StockCorporateEvent,
    StockPriceHistory,
)
from backend.core.repository.memory_future import MemoryFuture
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


# Os futuros gerados que vivem só na memória deste processo, por versão: o futuro de um
# rascunho nasce, é lido e morre no processo que joga a partida.
_in_memory: dict[int, MemoryFuture] = {}
_in_memory_lock = threading.Lock()


def keep_in_memory(version: int, future: MemoryFuture) -> None:
    """Registra o futuro gerado da versão, lido da memória no lugar do banco."""
    with _in_memory_lock:
        _in_memory[version] = future


def forget_in_memory(version: int) -> None:
    """Descarta o futuro da versão, apagada junto da partida."""
    with _in_memory_lock:
        _in_memory.pop(version, None)


def memory_future(version: int | None) -> MemoryFuture | None:
    """O futuro gerado que a versão guarda na memória; None quando a versão lê tudo do banco."""
    if version is None:
        return None
    with _in_memory_lock:
        return _in_memory.get(version)


def series_view(
    model: SeriesModel, simulation_id: int | None
) -> tuple[ColumnElement[bool], MemoryFuture | None]:
    """
    O que a partida lê de uma tabela de série: o filtro das linhas do banco e o futuro gerado
    na memória. A versão com futuro na memória lê do banco o real comum e o que a própria
    partida gravou; sem futuro na memória, lê tudo do banco, pelo `seen_by`.
    """
    version = reading_version(simulation_id)
    memory = memory_future(version)
    if memory is None:
        return seen_by(model, version), None
    return or_(
        model.simulation_id == version,
        and_(model.simulation_id.is_(None), model.origin == DataOrigin.REAL.value),
    ), memory


def seen_by(model: SeriesModel, simulation_id: int | None) -> ColumnElement[bool]:
    """Filtro das linhas que a partida vê: a cópia dela, e a comum onde não há cópia."""
    common = model.simulation_id.is_(None)
    if simulation_id is None:
        return common
    if memory_future(simulation_id) is not None:
        raise ValueError(
            f"{model.__name__} da versão {simulation_id}: o futuro gerado dela mora na "
            "memória, e a leitura dele passa por `series_view`."
        )
    copy = aliased(model)
    same_day = [
        getattr(copy, column) == getattr(model, column) for column in _key(model)
    ]
    return or_(
        model.simulation_id == simulation_id,
        and_(common, ~exists().where(*same_day, copy.simulation_id == simulation_id)),
    )
