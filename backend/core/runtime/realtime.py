from backend.core.decorators.transactional_method import after_commit
from backend.core.runtime.realtime_broker import RealtimeBroker
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.types import ClientID, Event, JSONValue


def get_broker() -> RealtimeBroker:
    """
    Retorna o broker Singleton Pub/Sub ativo.
    """
    return RealtimeBrokerManager.get_broker()


def subscribed_clients(event: Event) -> set[ClientID]:
    """
    Os clientes que assinam o evento: quem monta um payload caro só o monta
    quando alguém o escuta.
    """
    return get_broker().subscribed_clients(event)


def notify(event: Event, payload: JSONValue, to: ClientID | None = None) -> None:
    """
    API pública para publicar eventos realtime (Pub/Sub).
    Pode ser chamada de qualquer parte do backend. Dentro de uma unidade de
    trabalho o aviso sai no commit, com o dado que ele anuncia já gravado.

    Exemplo:
    ```python
        from backend.core.runtime.realtime import notify
        notify("trade_update", {"id": 1, "price": 100})
    ```
    """
    after_commit(lambda: get_broker().notify(event, payload, to))
