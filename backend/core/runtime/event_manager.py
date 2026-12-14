from collections import defaultdict
from threading import Lock
from typing import ClassVar
from weakref import WeakValueDictionary

from backend.core import repository
from backend.core.dto.events.base_event import BaseEventDTO, PortfolioEventDTO
from backend.core.dto.events.equity import EquityEventDTO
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
    def flush(cls) -> None:
        with cls._lock:
            if not cls._events:
                return
            repository.event.insert_many(cls._events)
            cls._record_equities()
            cls._events.clear()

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
