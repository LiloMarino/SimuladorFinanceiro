import heapq
from collections import defaultdict
from collections.abc import Callable
from datetime import datetime
from typing import Any
from uuid import UUID

from backend.core.enum import OrderAction
from backend.features.variable_income.entities.order import (
    LimitOrder,
    Order,
    StopOrder,
)


class OrderBook:
    """
    Livro de ofertas otimizado para ordens LIMIT.

    Responsável por:
    - Manter heaps por ticker para obter melhor preço em O(log n)
    - Indexar ordens por ID para lookup e cancelamento em O(1)
    - Implementar lazy deletion de ordens canceladas nos heaps
    - Fornecer best buy/sell e listar ordens pendentes por ticker
    - Guardar as ordens stop armadas fora dos heaps: elas não casam até o gatilho disparar
    - Indexar as ordens abertas por dono, para listar as de um cliente sem varrer o book
    """

    def __init__(self):
        self._buy_heap: dict[str, list[tuple[float, datetime, LimitOrder]]] = (
            defaultdict(list)
        )  # max-heap (preço mais alto primeiro)
        self._sell_heap: dict[str, list[tuple[float, datetime, LimitOrder]]] = (
            defaultdict(list)
        )  # min-heap (preço mais baixo primeiro)
        self._orders_by_id: dict[str, LimitOrder] = {}
        self._stops: dict[str, StopOrder] = {}
        # Índice por dono, na mesma ordem de chegada de `_orders_by_id` e `_stops`
        self._limits_by_client: dict[UUID, dict[str, LimitOrder]] = {}
        self._stops_by_client: dict[UUID, dict[str, StopOrder]] = {}

    def add(self, order: LimitOrder):
        """Adiciona ordem ao book
        Custo: O(log n) para heap + O(1) para dict
        """
        if order.action == OrderAction.BUY:
            heapq.heappush(
                self._buy_heap[order.ticker], (-order.price, order.created_at, order)
            )
        else:
            heapq.heappush(
                self._sell_heap[order.ticker], (order.price, order.created_at, order)
            )

        self._orders_by_id[order.id] = order  # O(1)
        self._limits_by_client.setdefault(order.client_id, {})[order.id] = order

    def suspend(self, order: LimitOrder) -> None:
        """Tira a ordem dos heaps sem tirá-la do livro: nenhum casamento a alcança até `resume`.

        Ela segue achável pelo id e listada entre as ordens do dono, então o cancelamento a encontra.
        """
        heap = self._heap_of(order)
        kept = [entry for entry in heap if entry[2] is not order]
        if len(kept) != len(heap):
            heap[:] = kept
            heapq.heapify(heap)

    def resume(self, order: LimitOrder) -> None:
        """A ordem suspensa volta a casar na mesma prioridade; a que saiu do livro nesse meio tempo fica fora."""
        if self._orders_by_id.get(order.id) is not order:
            return
        heap = self._heap_of(order)
        if any(entry[2] is order for entry in heap):
            return
        key = -order.price if order.action == OrderAction.BUY else order.price
        heapq.heappush(heap, (key, order.created_at, order))

    def _heap_of(self, order: LimitOrder) -> list[tuple[float, datetime, LimitOrder]]:
        heaps = self._buy_heap if order.action == OrderAction.BUY else self._sell_heap
        return heaps[order.ticker]

    def add_all(self, orders: list[LimitOrder]) -> None:
        """Adiciona o lote na ordem dada, como `add` uma a uma; o índice do dono é aberto uma vez por dono seguido."""
        owner: UUID | None = None
        owned: dict[str, LimitOrder] = {}
        for order in orders:
            if order.action == OrderAction.BUY:
                heapq.heappush(
                    self._buy_heap[order.ticker],
                    (-order.price, order.created_at, order),
                )
            else:
                heapq.heappush(
                    self._sell_heap[order.ticker],
                    (order.price, order.created_at, order),
                )
            self._orders_by_id[order.id] = order
            if order.client_id is not owner:
                owner = order.client_id
                owned = self._limits_by_client.setdefault(owner, {})
            owned[order.id] = order

    def discard_all(self, order_ids: list[str]) -> None:
        """Tira do book as ordens limitadas que ainda estão nele; as ids que já saíram são ignoradas."""
        owner: UUID | None = None
        owned: dict[str, LimitOrder] = {}
        owners: list[UUID] = []
        for order_id in order_ids:
            limit = self._orders_by_id.pop(order_id, None)
            if limit is None:
                continue
            if limit.client_id is not owner:
                owner = limit.client_id
                owned = self._limits_by_client[owner]
                owners.append(owner)
            del owned[order_id]
        # O dono que ficou sem ordens sai do índice, como em `remove`
        for owner in owners:
            if not self._limits_by_client.get(owner, True):
                del self._limits_by_client[owner]

    def add_stop(self, order: StopOrder) -> None:
        """Arma a ordem stop; ela só entra nos heaps se virar limitada."""
        self._stops[order.id] = order
        self._stops_by_client.setdefault(order.client_id, {})[order.id] = order

    def stops_of_ticker(self, ticker: str) -> list[StopOrder]:
        """As ordens stop armadas do ativo, na ordem em que chegaram."""
        return [stop for stop in self._stops.values() if stop.ticker == ticker]

    def find(self, order_id: str) -> LimitOrder | StopOrder | None:
        """Lookup instantâneo pela id da ordem.
        Custo: O(1)
        """
        return self._orders_by_id.get(order_id) or self._stops.get(order_id)

    def remove(self, order: Order):
        """
        Remove ordem do book.
        Usamos lazy delete: apenas removemos do dict, o heap será limpo no pop.
        Custo: O(1)
        """
        limit = self._orders_by_id.pop(order.id, None)
        if limit is not None:
            self._forget(self._limits_by_client, limit)
        stop = self._stops.pop(order.id, None)
        if stop is not None:
            self._forget(self._stops_by_client, stop)

    @staticmethod
    def _forget(index: dict[UUID, dict[str, Any]], order: Order) -> None:
        """Tira a ordem do índice do dono e solta a entrada do cliente que ficou sem ordens."""
        owned = index[order.client_id]
        del owned[order.id]
        if not owned:
            del index[order.client_id]

    def best_buy(
        self, ticker: str, skip: Callable[[LimitOrder], bool] | None = None
    ) -> LimitOrder | None:
        """
        Retorna melhor BUY disponível, na prioridade preço-tempo, sem as que `skip` recusa.
        Lazy remove ordens canceladas.
        Custo: O(1) para peek, O(log n) se precisar limpar lazy deletes; a lista só é
        ordenada quando a melhor é recusada por `skip`
        """
        return self._best(self._buy_heap[ticker], skip)

    def best_sell(
        self, ticker: str, skip: Callable[[LimitOrder], bool] | None = None
    ) -> LimitOrder | None:
        """
        Retorna melhor SELL disponível, na prioridade preço-tempo, sem as que `skip` recusa.
        Lazy remove ordens canceladas.
        Custo: O(1) para peek, O(log n) se precisar limpar lazy deletes; a lista só é
        ordenada quando a melhor é recusada por `skip`
        """
        return self._best(self._sell_heap[ticker], skip)

    def _best(
        self,
        heap: list[tuple[float, datetime, LimitOrder]],
        skip: Callable[[LimitOrder], bool] | None,
    ) -> LimitOrder | None:
        while heap:
            _, _, order = heap[0]
            if order.id in self._orders_by_id:
                break
            heapq.heappop(heap)  # limpa ordem inválida
        else:
            return None

        if skip is None or not skip(order):
            return order

        # A recusada continua no book; a próxima na prioridade vem da cópia ordenada
        for _, _, candidate in sorted(heap, key=lambda entry: entry[:2]):
            if candidate.id in self._orders_by_id and not skip(candidate):
                return candidate
        return None

    def all_open(self) -> list[Order]:
        """Todas as ordens válidas do book e as stop armadas, de qualquer ticker."""
        return [*self._orders_by_id.values(), *self._stops.values()]

    def orders_of(self, client_id: UUID) -> list[Order]:
        """Ordens válidas de um cliente, de qualquer ticker, com as stop armadas."""
        return [
            *self._limits_by_client.get(client_id, {}).values(),
            *self._stops_by_client.get(client_id, {}).values(),
        ]

    def get_orders(self, ticker: str) -> list[Order]:
        """Ordens válidas do ticker na ordem de prioridade do casamento.

        Compras do maior para o menor preço, depois vendas do menor para o maior;
        no mesmo preço, quem chegou primeiro vem antes. As stop armadas do ativo vêm por último.
        """
        buys = sorted(
            (
                entry
                for entry in self._buy_heap.get(ticker, [])
                if entry[2].id in self._orders_by_id
            ),
            key=lambda entry: entry[:2],
        )
        sells = sorted(
            (
                entry
                for entry in self._sell_heap.get(ticker, [])
                if entry[2].id in self._orders_by_id
            ),
            key=lambda entry: entry[:2],
        )
        orders: list[Order] = [order for _, _, order in buys]
        orders.extend(order for _, _, order in sells)
        orders.extend(self.stops_of_ticker(ticker))
        return orders
