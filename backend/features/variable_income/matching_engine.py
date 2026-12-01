import logging
from collections.abc import Callable
from decimal import Decimal
from uuid import UUID

from backend.core.enum import OrderAction, OrderStatus
from backend.core.exceptions import InsufficentCashError
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    UnprocessableEntityError,
)
from backend.core.fund_reference import MAX_PREMIUM
from backend.core.money import to_decimal
from backend.core.runtime.realtime import notify
from backend.core.utils import format_money
from backend.features.realtime.schemas import (
    OrderBookSnapshotEventDTO,
    OrderCanceledEventDTO,
    OrderEventDTO,
    OrderExecutedEventDTO,
    OrderPartialExecutedEventDTO,
)
from backend.features.variable_income.broker import (
    UNRESERVED_CLIENT_IDS,
    Broker,
)
from backend.features.variable_income.entities.order import (
    LimitOrder,
    MarketOrder,
    Order,
)
from backend.features.variable_income.market_data import MarketData
from backend.features.variable_income.market_liquidity import MarketLiquidity
from backend.features.variable_income.order_book import OrderBook

logger = logging.getLogger(__name__)

SAME_OWNER_CANCEL_REASON = (
    "O resto da ordem foi cancelado: ele negociaria com uma ordem sua "
    "ou da gestora que você gere"
)


class MatchingEngine:
    """
    Engine de matching de ordens baseada exclusivamente em OrderBook.

    Responsável por:
    - Executar matching entre ordens de compra e venda do OrderBook
    - Aplicar regras de execução: MARKET consome tudo ou falha, LIMIT consome até limite
    - Coordenar com Broker para executar trades atomicamente
    - Gerenciar injeção de liquidez sintética baseada em candles
    - Processar submissão e cancelamento de ordens
    - Emitir notificações realtime de ações no OrderBook
    """

    def __init__(self, broker: Broker):
        self.broker = broker
        self.market_data = MarketData()
        self.order_book = OrderBook()
        self.market_liquidity = MarketLiquidity(order_book=self.order_book)
        # Chamado quando uma ordem que descansava no book sai dele (executada por inteiro ou cancelada)
        self.on_order_closed: Callable[[Order], None] | None = None
        # Os donos de uma conta do motor: o jogador, ou quem opera a gestora (o principal e os
        # co-gestores) para a conta de uma gestora; nulo para quem não tem dono. Contas com um
        # dono em comum não negociam entre si no livro: o gestor não tira dinheiro dos cotistas
        # vendendo caro da pessoal para a gestora, e negócio consigo mesmo não forja o preço da cota.
        self.owner_of: Callable[[UUID], frozenset[int] | None] | None = None

    # =========================
    # API pública
    # =========================

    def submit(self, order: Order) -> None:
        if order.status != OrderStatus.PENDING:
            raise UnprocessableEntityError("Ordem inválida")

        if isinstance(order, MarketOrder):
            executed = self._consume_book(order)
            if order.remaining > 0 and executed == 0:
                if order.price_cap is not None:
                    ceiling = format_money(Decimal(str(order.price_cap)))
                    premium = str(MAX_PREMIUM).replace(".", ",")
                    raise ConflictError(
                        f"Ninguém vende {order.ticker} até {ceiling}, "
                        f"{premium} vez o patrimônio por cota"
                    )
                raise ConflictError("Sem liquidez no mercado")

        if isinstance(order, LimitOrder):
            # Reserva o cash/posição em LIMIT para evitar que seja gasto em outro trade antes de ser executado
            self.broker.reserve_limit_order(order)

            # LIMIT tenta consumir o book
            self._consume_book(order)

            # A sobra que cruzaria uma ordem do mesmo dono sai; o livro nunca fica cruzado
            if order.remaining > 0 and self._crosses_own_order(order):
                self._cancel_same_owner_remainder(order)

            # LIMIT que sobrou → entra no book
            elif order.remaining > 0:
                self.order_book.add(order)
                notify(
                    event=f"order_added:{order.ticker}",
                    payload=OrderEventDTO(order=order.to_dto()).to_json(),
                )

    def on_tick(self, ticker: str) -> None:
        """
        Candle injeta liquidez sintética no book.
        """
        candle = self.market_data.get_last(ticker)
        if not candle:
            return

        # Um papel de preço sintético tem a liquidez do formador de mercado dele, não a da vela
        if ticker not in self.broker.maker_accounts:
            self.market_liquidity.refresh(candle, self._process_market_order)

        notify(
            event=f"order_book_snapshot:{candle.ticker}",
            payload=OrderBookSnapshotEventDTO(
                orders=[o.to_dto() for o in self.order_book.get_orders(candle.ticker)]
            ).to_json(),
        )

    def cancel(self, *, order_id: str, client_id: UUID) -> bool:
        order = self.order_book.find(order_id)
        if not order:
            return False

        if order.client_id != client_id:
            raise ForbiddenError("Ordem não pertence ao cliente")

        if order.status not in (OrderStatus.PENDING, OrderStatus.PARTIAL):
            raise ForbiddenError("Ordem não pode ser cancelada")

        self.broker.release_limit_order(order)

        order.status = OrderStatus.CANCELED
        order.remaining = Decimal(0)
        notify(
            event=f"order_updated:{order.ticker}",
            payload=OrderEventDTO(order=order.to_dto()).to_json(),
        )
        self.order_book.remove(order)
        self._closed(order)
        return True

    def cancel_ticker(self, ticker: str) -> int:
        """Cancela as ordens abertas dos jogadores no ativo, devolvendo caixa e posição reservados."""
        canceled = 0
        for order in self.order_book.get_orders(ticker):
            if order.client_id in UNRESERVED_CLIENT_IDS:
                continue
            if self.cancel(order_id=order.id, client_id=order.client_id):
                canceled += 1
        return canceled

    def cancel_all(self, client_id: UUID | None = None) -> int:
        """Cancela as ordens abertas de um jogador, ou de todos quando `client_id` é None.

        As contas sintéticas (mercado, formador e oferta das gestoras) ficam de fora: elas não
        reservam caixa nem posição.
        """
        orders = (
            self.order_book.all_open()
            if client_id is None
            else self.order_book.orders_of(client_id)
        )
        canceled = 0
        for order in orders:
            if order.client_id in UNRESERVED_CLIENT_IDS:
                continue
            if self.cancel(order_id=order.id, client_id=order.client_id):
                canceled += 1
        return canceled

    def _process_market_order(self, mo: LimitOrder) -> bool:
        """Callback usado por MarketLiquidity.refresh.

        Retorna True se a ordem foi adicionada ao book (resting), False caso
        contrário. Evita criar listas auxiliares no caller.
        """
        if mo.remaining <= 0:
            return False

        self._consume_book(mo)

        if mo.remaining > 0:
            self.order_book.add(mo)
            return True

        return False

    # =========================
    # Core matching
    # =========================

    def _consume_book(self, order: Order) -> Decimal:
        """
        Consome o book respeitando:
        - preço (se LIMIT)
        - melhor preço disponível
        - price-time priority
        - contas do mesmo dono não negociam entre si: a contraparte dele é pulada e segue
          intacta no book
        """
        skip = self._same_owner_as(order)
        while order.remaining > 0:
            counter = (
                self.order_book.best_sell(order.ticker, skip)
                if order.action == OrderAction.BUY
                else self.order_book.best_buy(order.ticker, skip)
            )

            if not counter:
                break

            # LIMIT → checa compatibilidade de preço
            if isinstance(order, LimitOrder):
                if order.action == OrderAction.BUY and counter.price > order.price:
                    break
                if order.action == OrderAction.SELL and counter.price < order.price:
                    break

            qty = min(order.remaining, counter.remaining)

            # Compra a mercado com teto: o primeiro preço acima dele encerra o consumo
            if (
                isinstance(order, MarketOrder)
                and order.price_cap is not None
                and order.action == OrderAction.BUY
                and counter.price > order.price_cap
            ):
                break

            # Compra a mercado: o caixa e o valor da ordem limitam a quantidade ao preço que vale agora
            if isinstance(order, MarketOrder):
                qty = min(qty, self.broker.market_buy_limit(order, counter.price))
                if qty <= 0:
                    if order.remaining == order.size:
                        raise InsufficentCashError()
                    self._close_at_executed(order)
                    break

            price = counter.price
            if isinstance(order, LimitOrder) and order.fills_at_own_price:
                price = order.price
            self._execute_trade(order, counter, price, qty)
        return order.size - order.remaining

    def _same_owner_as(self, order: Order) -> Callable[[LimitOrder], bool] | None:
        """Quem pergunta se uma ordem do book é do mesmo dono de `order`; nulo quando `order` não tem dono.

        As contas sintéticas (Mercado, formador, oferta) não têm dono e nunca são travadas.
        """
        if self.owner_of is None or order.client_id in UNRESERVED_CLIENT_IDS:
            return None
        owner_of = self.owner_of
        owner = owner_of(order.client_id)
        if owner is None:
            return None

        def same_owner(counter: LimitOrder) -> bool:
            if counter.client_id in UNRESERVED_CLIENT_IDS:
                return False
            counter_owners = owner_of(counter.client_id)
            return counter_owners is not None and not owner.isdisjoint(counter_owners)

        return same_owner

    def _crosses_own_order(self, order: LimitOrder) -> bool:
        """A sobra de `order` cruzaria a melhor ordem do book, que é do mesmo dono.

        O consumo já levou toda contraparte de outro dono que cruzava; se a melhor do book
        ainda cruza e é do mesmo dono, é a que foi pulada.
        """
        same_owner = self._same_owner_as(order)
        if same_owner is None:
            return False
        best = (
            self.order_book.best_sell(order.ticker)
            if order.action == OrderAction.BUY
            else self.order_book.best_buy(order.ticker)
        )
        if best is None or not same_owner(best):
            return False
        if order.action == OrderAction.BUY:
            return best.price <= order.price
        return best.price >= order.price

    def _cancel_same_owner_remainder(self, order: LimitOrder) -> None:
        """Cancela a sobra de `order` e conta o motivo ao jogador."""
        canceled = order.remaining
        self.broker.release_limit_order(order)
        order.status = OrderStatus.CANCELED
        order.remaining = Decimal(0)

        # O aviso da ordem de estratégia é o `strategy_orders`
        if order.automatic or order.client_id in UNRESERVED_CLIENT_IDS:
            return
        notify(
            event="order_canceled",
            payload=OrderCanceledEventDTO(
                order_id=order.id,
                ticker=order.ticker,
                action=order.action,
                quantity=canceled,
                reason=SAME_OWNER_CANCEL_REASON,
            ).to_json(),
            to=order.client_id,
        )

    def _execute_trade(
        self, taker: Order, maker: LimitOrder, price: float, qty: Decimal
    ):
        """
        Executa trade atomicamente entre taker (ordem ativa) e maker (ordem do book).
        Se falhar, maker é removido do book e notificado com rejeição.
        """
        logger.debug(
            "Ordem casada: %s %sx %s a R$ %s (taker %s, maker %s)",
            taker.action.value,
            qty,
            taker.ticker,
            price,
            taker.id,
            maker.id,
        )

        self.broker.execute_trade(
            taker_order=taker,
            maker_order=maker,
            size=qty,
            price=price,
        )

        # Trade bem-sucedido atualiza estados e notifica
        taker.remaining -= qty
        maker.remaining -= qty
        taker.notional += float(qty) * price
        maker.notional += float(qty) * price

        if isinstance(taker, MarketOrder):
            if taker.budget is not None:
                taker.budget -= to_decimal(price) * qty
            # Nem mais uma unidade a este preço: a ordem termina com o que comprou
            if taker.remaining > 0 and self.broker.market_buy_limit(taker, price) <= 0:
                self._close_at_executed(taker)

        taker.status = (
            OrderStatus.EXECUTED if taker.remaining == 0 else OrderStatus.PARTIAL
        )
        maker.status = (
            OrderStatus.EXECUTED if maker.remaining == 0 else OrderStatus.PARTIAL
        )

        self._notify_execution(taker, price, qty)
        self._notify_execution(maker, price, qty)

        if maker.remaining == 0:
            self.order_book.remove(maker)
            self._closed(maker)

    @staticmethod
    def _close_at_executed(order: Order) -> None:
        """Compra a mercado que parou no caixa ou no valor: a ordem vale o que executou."""
        order.size -= order.remaining
        order.remaining = Decimal(0)
        order.status = OrderStatus.EXECUTED

    def _closed(self, order: Order) -> None:
        if self.on_order_closed is not None and order.automatic:
            self.on_order_closed(order)

    # =========================
    # Notificações
    # =========================

    def _notify_execution(self, order: Order, price: float, quantity: Decimal):
        # O aviso da ordem de estratégia é o `strategy_orders`, que sai ao fim do dia
        if order.automatic:
            self._notify_book_update(order)
            return

        event = "order_executed" if order.remaining == 0 else "order_partial_executed"

        if order.remaining > 0:
            payload = OrderPartialExecutedEventDTO(
                order_id=order.id,
                ticker=order.ticker,
                action=order.action,
                price=to_decimal(price),
                quantity=quantity,
                remaining=order.remaining,
            ).to_json()
        else:
            payload = OrderExecutedEventDTO(
                order_id=order.id,
                ticker=order.ticker,
                action=order.action,
                price=to_decimal(price),
                quantity=quantity,
            ).to_json()

        if order.client_id not in UNRESERVED_CLIENT_IDS:
            notify(event=event, payload=payload, to=order.client_id)

        self._notify_book_update(order)

    def _notify_book_update(self, order: Order):
        if isinstance(order, LimitOrder):
            notify(
                event=f"order_updated:{order.ticker}",
                payload=OrderEventDTO(order=order.to_dto()).to_json(),
            )
