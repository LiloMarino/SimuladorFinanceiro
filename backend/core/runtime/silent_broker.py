from collections.abc import Iterable

from backend.core.runtime.realtime_broker import RealtimeBroker
from backend.types import SID, ClientID, Event, JSONValue


class SilentBroker(RealtimeBroker):
    """Ninguém escuta: o dia monta cada evento e o descarta."""

    def update_subscription(self, sid: SID, events: Iterable[Event]) -> None:
        pass

    def subscribed_clients(self, event: Event) -> set[ClientID]:
        return set()

    def remember_request(
        self, event: Event, client_id: ClientID, request: object
    ) -> None:
        pass

    def requests(self, event: Event) -> dict[ClientID, object]:
        return {}

    def notify(
        self, event: Event, payload: JSONValue, to: ClientID | None = None
    ) -> None:
        pass
