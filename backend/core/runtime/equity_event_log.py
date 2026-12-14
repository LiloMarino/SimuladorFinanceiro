from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Callable
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from threading import Lock

from backend.core import repository
from backend.core.decorators.transactional_method import on_rollback
from backend.core.dto.events.equity import EquityEventDTO

_QUANTITY_SCALE = Decimal("1e-8")
_PRICE_SCALE = Decimal("1e-6")


def _day(event: EquityEventDTO) -> date:
    return event.event_date


def stored_event(event: EquityEventDTO) -> EquityEventDTO:
    """O evento como o banco o devolve: quantidade e preço na escala das colunas."""
    return event.model_copy(
        update={
            "quantity": event.quantity.quantize(_QUANTITY_SCALE, ROUND_HALF_UP),
            "price": event.price.quantize(_PRICE_SCALE, ROUND_HALF_UP),
        }
    )


class EquityEventLog:
    """
    Os eventos de renda variável de cada jogador da partida, em memória.

    O banco é lido uma vez por jogador, na primeira consulta (a retomada de uma partida
    salva); dali em diante a memória recebe os eventos no instante em que o
    `EventManager` os grava, e a leitura enxerga o mesmo que o banco enxergaria: o que
    já foi gravado, em ordem de data e, na mesma data, na ordem da gravação. O evento
    que ainda espera o flush não aparece. Se a unidade de trabalho que gravou for
    desfeita, a memória esquece tudo e a consulta seguinte relê do banco.
    """

    def __init__(
        self,
        simulation_id: int,
        load: Callable[[int], list[EquityEventDTO]] | None = None,
    ):
        self.simulation_id = simulation_id
        self._load = load or self._load_from_database
        self._players: dict[int, list[EquityEventDTO]] = {}
        # O flush roda em qualquer thread; a leitura, sob o lock do motor
        self._lock = Lock()

    def _load_from_database(self, player_id: int) -> list[EquityEventDTO]:
        return repository.portfolio.get_equity_events(self.simulation_id, player_id)

    def load(self, player_ids: list[int]) -> None:
        """Lê já os jogadores: quem grava só no fim (o backtest) tem na memória tudo o que a partida produz."""
        with self._lock:
            for player_id in player_ids:
                if player_id not in self._players:
                    self._players[player_id] = self._load(player_id)

    def read(self, player_id: int, since: date | None = None) -> list[EquityEventDTO]:
        """Os eventos do jogador em ordem cronológica; com `since`, os datados dele em diante."""
        with self._lock:
            if player_id not in self._players:
                self._players[player_id] = self._load(player_id)
            events = self._players[player_id]
            start = 0 if since is None else bisect_left(events, since, key=_day)
            return events[start:]

    def record(self, events: list[EquityEventDTO]) -> None:
        """Entra na memória o que acabou de ser gravado, de quem já tem os eventos lidos."""
        with self._lock:
            for event in events:
                held = self._players.get(event.player_id)
                if held is None:
                    continue
                held.insert(
                    bisect_right(held, event.event_date, key=_day), stored_event(event)
                )
        on_rollback(self.forget)

    def forget(self) -> None:
        with self._lock:
            self._players.clear()
