from threading import Lock
from typing import ClassVar

from backend.core import repository
from backend.core.dto.events.base_event import BaseEventDTO, PortfolioEventDTO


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
    _lock = Lock()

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
            cls._events.clear()

    @classmethod
    def discard(cls) -> None:
        """Esquece os eventos à espera do flush: o pregão que os empurrou foi desfeito."""
        with cls._lock:
            cls._events.clear()
