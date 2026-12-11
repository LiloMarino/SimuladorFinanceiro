from bisect import bisect_left, bisect_right, insort
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from operator import attrgetter

from backend.core import repository
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.enum import CorporateEventKind
from backend.core.utils import required

_EX_DATE = attrgetter("ex_date")


def _order(event: CorporateEventDTO) -> tuple[date, int, int]:
    """A ordem do banco: data ex, ativo e tipo (desdobramento antes de dividendo)."""
    kinds = list(CorporateEventKind)
    return event.ex_date, event.stock_id, kinds.index(event.kind)


class CorporateEventLog:
    """
    Os eventos corporativos que a partida vê, lidos uma vez do banco e mantidos na memória.

    O dividendo que a partida gera (o da estatal fundada) entra por `save_dividend`, junto
    com a gravação, então a memória e a série da partida no banco são a mesma.
    """

    def __init__(self, simulation_id: int | None):
        self.simulation_id = simulation_id
        self._events: list[CorporateEventDTO] | None = None

    def between(self, after: date, until: date) -> list[CorporateEventDTO]:
        """Os eventos com data ex em (`after`, `until`], de todos os ativos, por data."""
        events = self._loaded()
        start = bisect_right(events, after, key=_EX_DATE)
        end = bisect_right(events, until, key=_EX_DATE)
        return events[start:end]

    def save_dividend(self, stock_id: int, ex_date: date, value: float) -> None:
        """O dividendo por cota que a partida gerou, gravado na série dela e na memória; regrava o do mesmo dia."""
        repository.corporate_event.save_dividend(
            stock_id, ex_date, value, required(self.simulation_id)
        )
        if self._events is None:
            return
        # O valor guardado tem as oito casas da coluna, como o banco o devolveria
        stored = Decimal(str(value)).quantize(Decimal("1e-8"), ROUND_HALF_UP)
        event = CorporateEventDTO(
            stock_id=stock_id,
            ex_date=ex_date,
            kind=CorporateEventKind.DIVIDEND,
            value=float(stored),
        )
        for index in range(
            bisect_left(self._events, ex_date, key=_EX_DATE),
            bisect_right(self._events, ex_date, key=_EX_DATE),
        ):
            same = self._events[index]
            if same.stock_id == stock_id and same.kind is CorporateEventKind.DIVIDEND:
                self._events[index] = event
                return
        insort(self._events, event, key=_order)

    def _loaded(self) -> list[CorporateEventDTO]:
        if self._events is None:
            self._events = repository.corporate_event.get_all(self.simulation_id)
        return self._events
