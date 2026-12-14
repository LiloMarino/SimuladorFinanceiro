from collections import defaultdict
from functools import partial
from threading import Lock
from typing import ClassVar
from weakref import WeakValueDictionary

from backend.core import repository
from backend.core.decorators.transactional_method import on_rollback
from backend.core.dto.events.base_event import BaseEventDTO, PortfolioEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.events.strategy import StrategyEventDTO
from backend.core.enum import StrategyOrderStatus
from backend.core.runtime.equity_event_log import EquityEventLog


class EventManager:
    """
    Gerenciador singleton de eventos da aplicação.

    Responsável por:
    - Acumular eventos em memória de forma thread-safe
    - Persistir eventos em lote no banco de dados
    - Garantir que eventos não sejam perdidos durante concorrência
    """

    _events: ClassVar[list[BaseEventDTO]] = []
    # Jogadores com evento financeiro desde a última leitura; o flush não as esvazia
    _touched_players: ClassVar[set[int]] = set()
    # A memória de eventos de renda variável de cada partida viva: quem a tem a segura, e
    # ela sai daqui junto com a partida
    _equity_logs: ClassVar[WeakValueDictionary[int, EquityEventLog]] = (
        WeakValueDictionary()
    )
    # A fila de cada partida que grava os eventos uma vez só, no fim (o backtest), na
    # ordem do flush: o flush entrega a ela os eventos da partida, e `write_deferred` os
    # grava. Uma unidade de trabalho desfeita tira da fila o que pôs.
    _deferred: ClassVar[dict[int, list[BaseEventDTO]]] = {}
    _lock = Lock()

    @classmethod
    def track(cls, log: EquityEventLog) -> None:
        """A memória de `log` recebe, no flush, os eventos de renda variável da partida dela."""
        cls._equity_logs[log.simulation_id] = log

    @classmethod
    def push_event(cls, event: BaseEventDTO) -> None:
        with cls._lock:
            cls._events.append(event)
            if isinstance(event, PortfolioEventDTO):
                cls._touched_players.add(event.player_id)

    @classmethod
    def pop_touched_players(cls) -> set[int]:
        """Os jogadores com evento financeiro desde a última chamada; zera a marcação."""
        with cls._lock:
            touched = set(cls._touched_players)
            cls._touched_players.clear()
            return touched

    @classmethod
    def defer(cls, simulation_id: int) -> None:
        """Os eventos de `simulation_id` esperam na fila até `write_deferred`."""
        with cls._lock:
            cls._deferred[simulation_id] = []

    @classmethod
    def write_deferred(cls, simulation_id: int) -> None:
        """Grava de uma vez a fila de `simulation_id`, na ordem em que os eventos foram para ela, e encerra a fila."""
        with cls._lock:
            queue = cls._deferred.pop(simulation_id, [])
        repository.event.insert_many(queue)

    @classmethod
    def drop_deferred(cls, simulation_id: int) -> None:
        """A partida de `simulation_id` foi descartada: a fila dela sai sem gravar."""
        with cls._lock:
            cls._deferred.pop(simulation_id, None)

    @classmethod
    def flush(cls) -> None:
        with cls._lock:
            if not cls._events:
                return
            direct = cls._enqueue_deferred() if cls._deferred else cls._events
            if direct:
                repository.event.insert_many(direct)
            cls._record_equities()
            cls._events.clear()

    @classmethod
    def _enqueue_deferred(cls) -> list[BaseEventDTO]:
        """Os eventos das partidas com fila vão para ela; devolve os das demais, que seguem para o banco."""
        direct: list[BaseEventDTO] = []
        marks: dict[int, int] = {}
        for event in cls._events:
            queue = cls._deferred.get(event.simulation_id)
            if queue is None:
                direct.append(event)
                continue
            marks.setdefault(event.simulation_id, len(queue))
            queue.append(event)
        for simulation_id, mark in marks.items():
            on_rollback(partial(cls._truncate, simulation_id, mark))
        return direct

    @classmethod
    def _truncate(cls, simulation_id: int, kept: int) -> None:
        with cls._lock:
            queue = cls._deferred.get(simulation_id)
            if queue is not None:
                del queue[kept:]

    @classmethod
    def close_queued_order(
        cls, simulation_id: int, order_id: str, status: StrategyOrderStatus
    ) -> StrategyEventDTO | None:
        """
        A linha da ordem que espera na fila ganha a situação nova (a única mudança numa
        linha gravada) e volta; sem a linha na fila, devolve None.
        """
        with cls._lock:
            queue = cls._deferred.get(simulation_id)
            if queue is None:
                return None
            for at in range(len(queue) - 1, -1, -1):
                event = queue[at]
                if isinstance(event, StrategyEventDTO) and event.order_id == order_id:
                    closed = event.model_copy(update={"status": status})
                    queue[at] = closed
                    on_rollback(partial(cls._reopen, simulation_id, at, closed, event))
                    return closed
        return None

    @classmethod
    def _reopen(
        cls,
        simulation_id: int,
        at: int,
        closed: StrategyEventDTO,
        before: StrategyEventDTO,
    ) -> None:
        with cls._lock:
            queue = cls._deferred.get(simulation_id)
            if queue is not None and at < len(queue) and queue[at] is closed:
                queue[at] = before

    @classmethod
    def _record_equities(cls) -> None:
        """Os eventos de renda variável recém-gravados entram na memória da partida deles."""
        by_simulation: defaultdict[int, list[EquityEventDTO]] = defaultdict(list)
        for event in cls._events:
            if isinstance(event, EquityEventDTO):
                by_simulation[event.simulation_id].append(event)
        for simulation_id, events in by_simulation.items():
            log = cls._equity_logs.get(simulation_id)
            if log is not None:
                log.record(events)

    @classmethod
    def discard(cls) -> None:
        """Esquece os eventos à espera do flush: o pregão que os empurrou foi desfeito."""
        with cls._lock:
            cls._events.clear()
