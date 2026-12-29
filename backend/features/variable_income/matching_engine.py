import logging
import uuid
from collections.abc import Callable
from decimal import Decimal
from uuid import UUID

from backend.core.dto.order import AttachedExitDTO, ExitLegDTO
from backend.core.enum import (
    ExitLegMode,
    OrderAction,
    OrderStatus,
    TriggerDirection,
)
from backend.core.exceptions import (
    CounterpartyRefusedError,
    InsufficentCashError,
    InsufficentPositionError,
    LeverageLimitError,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    UnprocessableEntityError,
)
from backend.core.fund_reference import MAX_PREMIUM
from backend.core.money import cents, to_decimal
from backend.core.runtime.realtime import notify, subscribed_clients
from backend.core.utils import format_money, format_quantity
from backend.features.realtime.schemas import (
    AttachedExitDroppedEventDTO,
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
from backend.features.variable_income.entities.candle import Candle
from backend.features.variable_income.entities.order import (
    ATTACHED_EXIT_ORDER_TYPE_REFUSAL,
    LimitOrder,
    MarketOrder,
    Order,
    StopOrder,
)
from backend.features.variable_income.market_data import MarketData
from backend.features.variable_income.market_liquidity import MarketLiquidity
from backend.features.variable_income.order_book import OrderBook

logger = logging.getLogger(__name__)

SAME_OWNER_CANCEL_REASON = (
    "O resto da ordem foi cancelado: ele negociaria com uma ordem sua "
    "ou da gestora que você gere"
)


UNCOVERED_BUY_CANCEL_REASON = (
    "A ordem de compra foi cancelada: a venda a descoberto que pagaria a recompra "
    "diminuiu ou acabou"
)


PAIR_TARGET_FILLED_REASON = "A proteção foi cancelada: o alvo executou"

PAIR_PROTECTION_FIRED_REASON = "O alvo foi cancelado: a proteção disparou"

PAIR_RESERVE_LOST_REASON = (
    "A ordem foi cancelada: o que ela segurava não está mais disponível"
)


def trigger_direction(trigger: float, current: float) -> TriggerDirection:
    """O lado do gatilho a partir do preço atual: abaixo dele dispara na queda, acima na alta."""
    if trigger == current:
        raise UnprocessableEntityError(
            "O gatilho precisa ficar acima ou abaixo do preço atual, "
            f"{format_money(to_decimal(current))}"
        )
    return TriggerDirection.FALL if trigger < current else TriggerDirection.RISE


def touches_trigger(stop: StopOrder, candle: Candle) -> bool:
    """A vela do pregão tocou o gatilho: a mínima na queda, a máxima na alta."""
    if stop.direction is TriggerDirection.FALL:
        return candle.low <= stop.trigger_price
    return candle.high >= stop.trigger_price


def is_triggered(stop: StopOrder, candle: Candle) -> bool:
    """O stop dispara na vela: o pregão de envio não conta e depois dele vale o toque no gatilho."""
    return candle.price_date > stop.placed_on and touches_trigger(stop, candle)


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
        # A profundidade do consumo do book e as ordens de entrada que executaram nele: o alvo e a
        # proteção só nascem quando o consumo mais externo termina, com o book já assentado
        self._consume_depth = 0
        self._pending_exits: list[Order] = []
        broker.on_cover_lost = self._cancel_uncovered_buy
        broker.pending_orders_of = self.order_book.orders_of

    # =========================
    # API pública
    # =========================

    def submit(self, order: Order) -> None:
        if order.status != OrderStatus.PENDING:
            raise UnprocessableEntityError("Ordem inválida")

        if order.attached_exit is not None:
            self._prepare_attached_exit(order)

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

        if isinstance(order, StopOrder):
            self._arm_stop(order)

        if isinstance(order, LimitOrder):
            # Reserva o cash/posição em LIMIT para evitar que seja gasto em outro trade antes de ser executado
            self.broker.reserve_limit_order(order)
            self._rest_reserved_limit(order)

    def submit_pair(self, target: LimitOrder, protection: StopOrder) -> None:
        """Envia a saída em par (alvo limitado e proteção stop) como uma operação só.

        O par inteiro entra no livro ou nenhuma perna entra. A reserva é única e mora no alvo:
        as duas pernas protegem as mesmas ações (ou o mesmo caixa, na recompra), e a proteção
        entra no livro sem reservar nada.
        """
        if (
            target.status != OrderStatus.PENDING
            or protection.status != OrderStatus.PENDING
        ):
            raise UnprocessableEntityError("Ordem inválida")
        if target.group_id is None or target.group_id != protection.group_id:
            raise UnprocessableEntityError("As duas pernas precisam ser do mesmo par")
        self._place_pair(target, protection)

    def _place_pair(self, target: LimitOrder, protection: StopOrder) -> None:
        """Confere o par contra a posição e o preço de agora, reserva e põe as duas pernas no livro."""
        last = self.market_data.get_last(target.ticker)
        if last is None:
            raise ConflictError("Sem preço atual para comparar o gatilho")
        self._ensure_sides(
            target.action, target.price, protection.trigger_price, last.close
        )
        self.broker.ensure_exit_position(
            target.client_id,
            target.ticker,
            target.action,
            target.remaining,
            protection.trigger_price,
        )
        if target.action is OrderAction.BUY:
            # A recompra do alvo segura o caixa do preço mais alto do par, que é o da proteção
            target.reserve_price = max(target.price, protection.reserved_price)

        self.broker.reserve_limit_order(target)
        try:
            self._arm_stop(protection)
            self._rest_limit(target)
        except Exception:
            self.order_book.remove(protection)
            self.order_book.remove(target)
            self.broker.release_limit_order(target)
            raise

    @staticmethod
    def _ensure_sides(
        action: OrderAction, target_price: float, trigger_price: float, last: float
    ) -> None:
        """O alvo fica do lado do ganho e a proteção do lado da perda, cada um de um lado do preço atual.

        `action` é o da saída: a venda ganha acima do preço e a recompra, abaixo.
        """
        price = format_money(to_decimal(last))
        if action is OrderAction.SELL:
            ordered = trigger_price < last < target_price
            sides = f"O alvo precisa ficar acima de {price} e a proteção abaixo"
        else:
            ordered = target_price < last < trigger_price
            sides = f"O alvo precisa ficar abaixo de {price} e a proteção acima"
        if not ordered:
            raise UnprocessableEntityError(sides)

    # =========================
    # Saída anexada à ordem de entrada
    # =========================

    @staticmethod
    def _exit_action_of(entry: Order) -> OrderAction:
        """A saída desfaz a entrada: a compra sai vendendo e a venda a descoberto sai recomprando."""
        return OrderAction.SELL if entry.action is OrderAction.BUY else OrderAction.BUY

    @staticmethod
    def _exit_price_of(leg: ExitLegDTO, entry: Order, base: Decimal) -> float:
        """O preço em reais da perna: o que o jogador deu, ou a porcentagem de lucro sobre `base`.

        Na compra o lucro sobe o preço e na venda a descoberto o lucro o desce.
        """
        if leg.mode is ExitLegMode.PRICE:
            return leg.value
        direction = 1 if entry.action is OrderAction.BUY else -1
        factor = 1 + to_decimal(leg.value) / 100 * direction
        return float(cents(base * factor))

    def _exit_prices(
        self, exit_: AttachedExitDTO, entry: Order, base: Decimal
    ) -> tuple[float, float]:
        """O preço do alvo e o da proteção, em reais, sobre a base das porcentagens."""
        return (
            self._exit_price_of(exit_.target, entry, base),
            self._exit_price_of(exit_.protection, entry, base),
        )

    def _prepare_attached_exit(self, order: Order) -> None:
        """Confere a saída anexada no envio: o tipo, o lado e os preços contra o preço de referência da entrada.

        A referência é o limite da ordem limitada ou o último fechamento da a mercado; as
        pernas em porcentagem valem sobre ela na conferência e sobre o preço médio na execução.
        """
        exit_ = order.attached_exit
        if exit_ is None:
            return
        if not isinstance(order, MarketOrder | LimitOrder):
            raise UnprocessableEntityError(ATTACHED_EXIT_ORDER_TYPE_REFUSAL)
        if order.action is OrderAction.SELL and not order.leveraged:
            raise UnprocessableEntityError(
                "O alvo e a proteção na venda valem só na venda a descoberto"
            )
        if isinstance(order, LimitOrder):
            reference = to_decimal(order.price)
        else:
            last = self.market_data.get_last(order.ticker)
            if last is None:
                raise ConflictError("Sem preço atual para comparar o gatilho")
            reference = to_decimal(last.close)
        target_price, trigger_price = self._exit_prices(exit_, order, reference)
        self._ensure_sides(
            self._exit_action_of(order),
            target_price,
            trigger_price,
            float(reference),
        )
        order.exit_covered = self.broker.covered_by_position(
            order.client_id, order.ticker, order.action
        )

    def _arm_pending_exits(self) -> None:
        """Arma a saída das ordens de entrada que executaram no consumo que acabou."""
        pending, self._pending_exits = self._pending_exits, []
        for order in pending:
            try:
                self._arm_attached_exit(order)
            except (
                UnprocessableEntityError,
                ConflictError,
                InsufficentPositionError,
                InsufficentCashError,
            ) as error:
                self._drop_attached_exit(order, str(error.detail))

    def _drop_attached_exit(self, order: Order, reason: str) -> None:
        """A entrada segue sem a saída anexada e o jogador ouve por que ela não foi armada."""
        order.attached_exit = None
        if not (order.automatic or order.client_id in UNRESERVED_CLIENT_IDS):
            notify(
                event="attached_exit_dropped",
                payload=AttachedExitDroppedEventDTO(
                    order_id=order.id,
                    ticker=order.ticker,
                    action=order.action,
                    quantity=max(
                        order.exit_filled - order.exit_covered - order.exit_armed,
                        Decimal(0),
                    ),
                    reason=reason,
                ).to_json(),
                to=order.client_id,
            )
        self._notify_book_update(order)

    def _arm_attached_exit(self, order: Order) -> None:
        """O par de saída da entrada nasce com o que executou e cresce a cada execução nova.

        Só o que abre posição ganha saída: a parte que fechou a posição de antes não conta. A
        porcentagem vale sobre o preço médio de tudo o que a entrada executou até aqui.
        """
        exit_ = order.attached_exit
        if exit_ is None or order.exit_filled <= 0:
            return
        quantity = (
            max(order.exit_filled - order.exit_covered, Decimal(0)) - order.exit_armed
        )
        if quantity <= 0:
            return
        last = self.market_data.get_last(order.ticker)
        if last is None:
            raise ConflictError("Sem preço atual para comparar o gatilho")
        average = to_decimal(order.notional) / order.exit_filled
        target_price, trigger_price = self._exit_prices(exit_, order, average)

        pair = order.exit_pair
        if pair is None:
            group_id = str(uuid.uuid4())
            common = {
                "placed_on": last.price_date,
                "client_id": order.client_id,
                "ticker": order.ticker,
                "size": quantity,
                "action": self._exit_action_of(order),
                "group_id": group_id,
            }
            target = LimitOrder(price=target_price, **common)
            protection = StopOrder(trigger_price=trigger_price, **common)
            self._place_pair(target, protection)
            order.exit_pair = (target, protection)
        else:
            target, protection = pair
            # O par que saiu do livro (um lado executou ou disparou) não volta com a execução nova
            if self.order_book.find(target.id) is not target or target.group_id is None:
                return
            self._grow_pair(target, protection, quantity, target_price, trigger_price)
        order.exit_armed += quantity

    def _grow_pair(
        self,
        target: LimitOrder,
        protection: StopOrder,
        quantity: Decimal,
        target_price: float,
        trigger_price: float,
    ) -> None:
        """O par ganha `quantity` nas duas pernas e os preços novos; sem poder, volta ao que era."""
        legs = (target, protection)
        held, executed = target.remaining, target.executed
        prices = (target.price, protection.trigger_price)
        self.broker.release_limit_order(target)
        for leg in legs:
            self.order_book.remove(leg)
            leg.size += quantity
            leg.remaining += quantity
        target.price, protection.trigger_price = target_price, trigger_price
        try:
            self._place_pair(target, protection)
        except Exception:
            # O que o alvo executou na tentativa já saiu da posição: o par segura só o que sobrou
            left = max(held - (target.executed - executed), Decimal(0))
            for leg in legs:
                leg.size, leg.remaining = leg.executed + left, left
            target.price, protection.trigger_price = prices
            if left > 0:
                self._restore_pair(target, protection)
            else:
                target.status = OrderStatus.EXECUTED
                self._notify_order_updated(target)
                self._cancel_released(protection, PAIR_TARGET_FILLED_REASON)
            raise

    def _restore_pair(self, target: LimitOrder, protection: StopOrder) -> None:
        """Devolve ao livro o par que não pôde crescer; sem poder segurar o que segurava, ele é cancelado."""
        try:
            self._place_pair(target, protection)
        except (
            UnprocessableEntityError,
            ConflictError,
            InsufficentPositionError,
            InsufficentCashError,
        ):
            for leg in (target, protection):
                quantity = leg.remaining
                leg.status = OrderStatus.CANCELED
                leg.remaining = Decimal(0)
                self._notify_order_updated(leg)
                self._notify_canceled(leg, quantity, PAIR_RESERVE_LOST_REASON)

    def _rest_limit(self, order: LimitOrder) -> None:
        """A limitada com a reserva já feita consome o book e deixa a sobra nele."""
        self._consume_book(order)

        # A sobra que cruzaria uma ordem do mesmo dono sai; o livro nunca fica cruzado
        if order.remaining > 0 and self._crosses_own_order(order):
            self._cancel_remainder(order, SAME_OWNER_CANCEL_REASON)

        # A sobra entra no book
        elif order.remaining > 0:
            self.order_book.add(order)
            notify(
                event=f"order_added:{order.ticker}",
                payload=OrderEventDTO(order=order.to_dto()).to_json(),
            )

    def _rest_reserved_limit(self, order: LimitOrder) -> None:
        """A limitada avulsa, já com a reserva, casa e entra no book; a falha nessa etapa a tira."""
        try:
            self._rest_limit(order)
        except Exception:
            # O que já executou vale; a ordem ainda aberta sai e devolve o que segura
            if order.status in (OrderStatus.PENDING, OrderStatus.PARTIAL):
                self._cancel_leg(order)
            raise

    def _arm_stop(self, order: StopOrder) -> None:
        """O stop guarda o lado do gatilho pelo último fechamento, reserva o que segura e fica armado."""
        last = self.market_data.get_last(order.ticker)
        if last is None:
            raise ConflictError("Sem preço atual para comparar o gatilho")
        order.direction = trigger_direction(order.trigger_price, last.close)
        self.broker.reserve_limit_order(order)
        self.order_book.add_stop(order)
        notify(
            event=f"order_added:{order.ticker}",
            payload=OrderEventDTO(order=order.to_dto()).to_json(),
        )

    def on_tick(self, ticker: str) -> None:
        """
        Candle injeta liquidez sintética no book, dispara os stops que ela tocou e vence as ordens do dia.
        """
        candle = self.market_data.get_last(ticker)
        if not candle:
            return

        # Um papel de preço sintético tem a liquidez do formador de mercado dele, não a da vela
        refreshed = ticker not in self.broker.maker_accounts

        # No pregão em que a vela toca a proteção e o alvo, a proteção vence: o alvo do par fica
        # fora do casamento da liquidez nova e volta ao livro com o que a proteção deixou
        suspended = self._suspend_targets_of_triggered(candle) if refreshed else []
        try:
            if refreshed:
                self.market_liquidity.refresh(candle, self._process_market_orders)

            # O gatilho confere a vela e o disparo executa contra a liquidez deste pregão
            self._fire_triggered_stops(candle)
        finally:
            for target in suspended:
                self.order_book.resume(target)

        # O livro vira payload só quando alguém o assina
        event = f"order_book_snapshot:{candle.ticker}"
        if not subscribed_clients(event):
            return
        notify(
            event=event,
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

        # Cancelar uma perna cancela o par
        sister = self._sister_of(order)
        self._cancel_leg(order)
        if sister is not None:
            self._cancel_leg(sister)
        return True

    def _cancel_leg(
        self, order: LimitOrder | StopOrder, *, release: bool = True
    ) -> None:
        """Tira a ordem do livro como cancelada; `release` devolve o que ela segurava."""
        if release:
            self.broker.release_limit_order(order)
        order.status = OrderStatus.CANCELED
        order.remaining = Decimal(0)
        self._notify_order_updated(order)
        self.order_book.remove(order)
        self._closed(order)

    def _notify_order_updated(self, order: Order) -> None:
        notify(
            event=f"order_updated:{order.ticker}",
            payload=OrderEventDTO(order=order.to_dto()).to_json(),
        )

    def _sister_of(self, order: Order) -> LimitOrder | StopOrder | None:
        """A outra perna do par de saída; nula na ordem avulsa."""
        if order.group_id is None:
            return None
        for other in self.order_book.orders_of(order.client_id):
            if other.group_id == order.group_id and other is not order:
                return other if isinstance(other, LimitOrder | StopOrder) else None
        return None

    def _cancel_sister(self, order: Order, reason: str) -> None:
        """A irmã sai do livro e o jogador ouve o motivo; a reserva do par já voltou ou nunca foi dela."""
        sister = self._sister_of(order)
        if sister is not None:
            self._cancel_released(sister, reason)

    def _cancel_released(self, order: LimitOrder | StopOrder, reason: str) -> None:
        """Cancela a perna que já devolveu o que segurava e conta o motivo ao jogador."""
        quantity = order.remaining
        self._cancel_leg(order, release=False)
        self._notify_canceled(order, quantity, reason)

    def _hold_again(self, order: LimitOrder) -> None:
        """A ordem que passa a segurar a própria reserva a refaz; sem o que segurar, ela é cancelada."""
        try:
            self.broker.reserve_limit_order(order)
        except (InsufficentCashError, InsufficentPositionError):
            quantity = order.remaining
            self.order_book.remove(order)
            order.status = OrderStatus.CANCELED
            order.remaining = Decimal(0)
            self._notify_canceled(order, quantity, PAIR_RESERVE_LOST_REASON)

    def _cancel_uncovered_buy(
        self, client_id: UUID, ticker: str, order_id: str
    ) -> None:
        """Cancela a compra pendente cuja garantia deixou de existir e conta o motivo ao jogador."""
        order = self.order_book.find(order_id)
        if order is None or order.ticker != ticker:
            return
        quantity = order.remaining
        if self.cancel(order_id=order_id, client_id=client_id):
            self._notify_canceled(order, quantity, UNCOVERED_BUY_CANCEL_REASON)

    def _notify_canceled(self, order: Order, quantity: Decimal, reason: str) -> None:
        # O aviso da ordem de estratégia é o `strategy_orders`
        if order.automatic or order.client_id in UNRESERVED_CLIENT_IDS:
            return
        notify(
            event="order_canceled",
            payload=OrderCanceledEventDTO(
                order_id=order.id,
                ticker=order.ticker,
                action=order.action,
                quantity=quantity,
                reason=reason,
            ).to_json(),
            to=order.client_id,
        )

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

    # =========================
    # Stop
    # =========================

    def _fire_triggered_stops(self, candle: Candle) -> None:
        """Dispara os stops do ativo que a vela tocou; o pregão de envio não conta."""
        for stop in self.order_book.stops_of_ticker(candle.ticker):
            # O stop que saiu do livro no meio do pregão (cancelado com o par) não dispara
            if self.order_book.find(stop.id) is stop and is_triggered(stop, candle):
                self._fire_stop(stop)

    def _suspend_targets_of_triggered(self, candle: Candle) -> list[LimitOrder]:
        """Tira do casamento o alvo de cada par cuja proteção a vela disparou; devolve os alvos suspensos."""
        suspended: list[LimitOrder] = []
        for stop in self.order_book.stops_of_ticker(candle.ticker):
            if stop.group_id is None or not is_triggered(stop, candle):
                continue
            target = self._sister_of(stop)
            if isinstance(target, LimitOrder):
                self.order_book.suspend(target)
                suspended.append(target)
        return suspended

    def _fire_stop(self, stop: StopOrder) -> None:
        """O stop sai da fila de armadas e entra no book como limitada, ou executa como ordem a mercado."""
        self.order_book.remove(stop)
        if stop.price is not None:
            self._fire_stop_limit(stop, stop.price)
        else:
            self._fire_stop_market(stop)

    def _fire_stop_limit(self, stop: StopOrder, price: float) -> None:
        """O stop limitado vira limitada com o mesmo id e a mesma reserva.

        A proteção de um par vira limitada sem o alvo: a reserva do par volta, o alvo é cancelado
        e a limitada reserva por conta própria.
        """
        target = self._sister_of(stop)
        if target is not None:
            self.broker.release_limit_order(target)
            self._cancel_sister(stop, PAIR_PROTECTION_FIRED_REASON)
        limit = LimitOrder(
            id=stop.id,
            placed_on=stop.placed_on,
            client_id=stop.client_id,
            ticker=stop.ticker,
            size=stop.size,
            action=stop.action,
            price=price,
            leveraged=stop.leveraged,
            held_shares=stop.held_shares,
            reserved_cash=stop.reserved_cash,
            origin_type=stop.order_type,
        )
        if target is not None:
            self._hold_again(limit)
        if limit.status is not OrderStatus.CANCELED:
            try:
                self._rest_reserved_limit(limit)
            except (InsufficentCashError, InsufficentPositionError) as error:
                # A ordem já saiu do livro e devolveu a reserva; falta o jogador ouvir o motivo
                self._notify_canceled(
                    limit, limit.size - limit.executed, str(error.detail)
                )
        # A limitada que ficou no book entra por `order_added`; a cancelada atualiza a lista do dono
        if limit.status is OrderStatus.CANCELED:
            self._notify_book_update(limit)

    def _fire_stop_market(self, stop: StopOrder) -> None:
        """O stop a mercado devolve a reserva e executa contra o book; na compra, o gatilho x quantidade é o teto de gasto.

        A proteção de um par devolve a reserva única, que mora no alvo. O alvo encolhe o que a
        proteção executou e segue no livro com o resto, que reserva de novo.
        """
        target = self._sister_of(stop)
        self.broker.release_limit_order(stop if target is None else target)
        market = MarketOrder(
            id=stop.id,
            placed_on=stop.placed_on,
            client_id=stop.client_id,
            ticker=stop.ticker,
            size=stop.size,
            action=stop.action,
            leveraged=stop.leveraged,
            budget=to_decimal(stop.trigger_price) * stop.size
            if stop.action is OrderAction.BUY
            else None,
            origin_type=stop.order_type,
        )
        has_counter = self._has_counter(market)
        refusal: str | None = None
        try:
            self._consume_book(market)
        except (LeverageLimitError, UnprocessableEntityError) as error:
            refusal = str(error.detail)
        except (InsufficentCashError, InsufficentPositionError) as error:
            # Sem nada executado, o motivo que ajuda é o do mercado diante do gatilho
            if market.executed > 0:
                refusal = str(error.detail)

        # A recusa no meio do consumo mantém o que já executou
        executed = market.executed
        if executed == 0:
            market.status = OrderStatus.CANCELED
            market.remaining = Decimal(0)
            self._notify_canceled(
                market,
                stop.size,
                refusal or self._unfilled_stop_reason(stop, has_counter),
            )
        elif executed < stop.size:
            reason = refusal or self._partial_stop_reason(market)
            self._close_at_executed(market)
            self._notify_canceled(
                market,
                stop.size - executed,
                f"O stop executou {format_quantity(executed)} de "
                f"{format_quantity(stop.size)}. {reason}",
            )

        if target is not None:
            self._shrink_target(target, executed)

        notify(
            event=f"order_updated:{market.ticker}",
            payload=OrderEventDTO(order=market.to_dto()).to_json(),
        )

    def _shrink_target(self, target: LimitOrder | StopOrder, sold: Decimal) -> None:
        """O alvo sem a proteção encolhe o que ela executou e fica avulso com o resto; sem resto, sai."""
        if target.remaining <= sold:
            self._cancel_released(target, PAIR_PROTECTION_FIRED_REASON)
            return
        target.size -= sold
        target.remaining -= sold
        target.group_id = None
        if isinstance(target, LimitOrder):
            target.reserve_price = None
            self._hold_again(target)
        self._notify_order_updated(target)

    def _has_counter(self, order: Order) -> bool:
        """Existe oferta do outro lado para a ordem a mercado."""
        skip = self._same_owner_as(order)
        best = (
            self.order_book.best_sell(order.ticker, skip)
            if order.action == OrderAction.BUY
            else self.order_book.best_buy(order.ticker, skip)
        )
        return best is not None

    def _partial_stop_reason(self, market: MarketOrder) -> str:
        """Por que a ordem do stop parou antes do fim, com o book no estado em que ela o deixou."""
        buying = market.action is OrderAction.BUY
        if not self._has_counter(market):
            side = "venda" if buying else "compra"
            return f"Acabou a oferta de {side} no mercado"
        if buying:
            return "O dinheiro da ordem não cobria o resto"
        # A venda só para com comprador no livro quando a gestora chega ao limite dela
        return "O resto passava do limite de alavancagem da gestora"

    @staticmethod
    def _unfilled_stop_reason(stop: StopOrder, has_counter: bool) -> str:
        if not has_counter:
            side = "venda" if stop.action is OrderAction.BUY else "compra"
            return f"O stop disparou, mas não havia oferta de {side} no mercado"
        if stop.action is OrderAction.BUY:
            ceiling = format_money(to_decimal(stop.trigger_price))
            return f"O stop disparou, mas ninguém vendia até {ceiling}, o gatilho"
        return "O stop disparou, mas nenhuma compra aceitou executar"

    def _process_market_orders(self, orders: list[LimitOrder]) -> list[LimitOrder]:
        """Callback usado por MarketLiquidity.refresh: as ordens que sobraram no book, na ordem de entrada.

        A liquidez do mercado nasce com as compras abaixo e as vendas acima do preço
        típico, então só cruza ordens de outros donos que já estavam no book. A melhor
        venda e a melhor compra são lidas uma vez e acompanham as entradas; a ordem que
        alcança uma delas passa pelo consumo do book, e depois dele as duas são relidas.
        """
        if not orders:
            return []
        book = self.order_book
        ticker = orders[0].ticker
        resting: list[LimitOrder] = []
        # As que não alcançam o book esperam aqui e entram juntas, antes de qualquer consumo
        entering: list[LimitOrder] = []
        lowest_ask = highest_bid = None
        for mo in orders:
            if mo.remaining <= 0:
                continue
            if lowest_ask is None or highest_bid is None:
                best_sell = book.best_sell(ticker)
                best_buy = book.best_buy(ticker)
                lowest_ask = best_sell.price if best_sell else float("inf")
                highest_bid = best_buy.price if best_buy else float("-inf")

            is_buy = mo.action == OrderAction.BUY
            reaches = mo.price >= lowest_ask if is_buy else mo.price <= highest_bid
            if reaches:
                book.add_all(entering)
                entering = []
                self._consume_book(mo)
                lowest_ask = highest_bid = None
                if mo.remaining > 0:
                    book.add(mo)
                    resting.append(mo)
                continue

            entering.append(mo)
            resting.append(mo)
            if is_buy:
                highest_bid = max(highest_bid, mo.price)
            else:
                lowest_ask = min(lowest_ask, mo.price)
        book.add_all(entering)
        return resting

    # =========================
    # Core matching
    # =========================

    def _consume_book(self, order: Order) -> Decimal:
        """Consome o book e, ao fim do consumo mais externo, arma a saída das entradas que executaram."""
        self._consume_depth += 1
        try:
            return self._match_against_book(order)
        finally:
            self._consume_depth -= 1
            if self._consume_depth == 0 and self._pending_exits:
                self._arm_pending_exits()

    def _match_against_book(self, order: Order) -> Decimal:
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

            # A gestora confere o limite de alavancagem outra vez a cada execução
            if counter.leveraged and (refusal := self.broker.fund_refusal(counter)):
                self._cancel_refused(counter, refusal)
                continue
            if order.leveraged:
                if isinstance(order, MarketOrder):
                    qty = min(qty, self.broker.fund_room(order, counter.price))
                    if qty <= 0:
                        self._close_at_executed(order)
                        break
                elif isinstance(order, LimitOrder) and (
                    refusal := self.broker.fund_refusal(order)
                ):
                    self._cancel_remainder(order, refusal)
                    break

            # A ordem do livro que não pode mais executar sai dele, e quem chegou tenta a próxima
            try:
                self._execute_trade(order, counter, price, qty)
            except CounterpartyRefusedError as refusal:
                self._cancel_refused(counter, refusal.reason)
        return order.size - order.remaining

    def _cancel_refused(self, order: LimitOrder, reason: str) -> None:
        """Tira do book a ordem pendente que a conta não pode mais executar e conta o motivo."""
        quantity = order.remaining
        self.cancel(order_id=order.id, client_id=order.client_id)
        self._notify_canceled(order, quantity, reason)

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

    def _cancel_remainder(self, order: LimitOrder, reason: str) -> None:
        """Cancela a sobra de `order` e conta o motivo ao jogador."""
        canceled = order.remaining
        self.broker.release_limit_order(order)
        order.status = OrderStatus.CANCELED
        order.remaining = Decimal(0)

        self._notify_canceled(order, canceled, reason)
        self._cancel_sister(order, reason)

    def _execute_trade(
        self, taker: Order, maker: LimitOrder, price: float, qty: Decimal
    ):
        """
        Executa o negócio entre a taker (ordem ativa) e a maker (ordem do book) e atualiza as duas.

        O broker confere os dois lados antes da primeira mudança: com a recusa de um deles, que
        sobe como exceção, o negócio não acontece.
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
        taker.executed += qty
        maker.executed += qty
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
        for leg in (taker, maker):
            self._settle_pair_after_fill(leg, qty)
            if leg.attached_exit is not None:
                leg.exit_filled += qty
                if not any(leg is waiting for waiting in self._pending_exits):
                    self._pending_exits.append(leg)

        if maker.remaining == 0:
            self.order_book.remove(maker)
            self._closed(maker)

    def _settle_pair_after_fill(self, order: Order, quantity: Decimal) -> None:
        """O alvo que executou ajusta a proteção: executado por inteiro a cancela, e em parte a encolhe o mesmo tanto.

        A proteção só protege o que sobrou do alvo, e a reserva do par já saiu com a execução.
        """
        if not isinstance(order, LimitOrder) or order.group_id is None:
            return
        protection = self._sister_of(order)
        if protection is None:
            return
        if order.remaining == 0:
            self._cancel_released(protection, PAIR_TARGET_FILLED_REASON)
            return
        protection.size -= quantity
        protection.remaining -= quantity
        self._notify_order_updated(protection)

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
