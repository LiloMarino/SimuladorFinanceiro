from backend.core.runtime.realtime import get_broker
from backend.features.realtime.ws_broker import SocketBroker


def get_socket_broker() -> SocketBroker:
    broker = get_broker()
    if not isinstance(broker, SocketBroker):
        raise TypeError("Broker não é SocketBroker")
    return broker
