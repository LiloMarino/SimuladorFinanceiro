from __future__ import annotations

import logging
import threading
from collections.abc import Callable, Iterable
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING, Any
from uuid import UUID

from backend.core import repository
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    CorporateEventKind,
    EquityEventType,
    LeveragedSide,
    OrderAction,
    OrderType,
)
from backend.core.exceptions import (
    CounterpartyRefusedError,
    InsufficentCashError,
    InsufficentPositionError,
    LeverageLimitError,
)
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.maker_account import MakerAccount
from backend.core.money import CENT, cents, to_decimal
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime import notify
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import format_money, next_business_day, required
from backend.core.utils.lazy_dict import LazyDict
from backend.core.venture_account import VentureAccount
from backend.features.realtime.schemas import PositionUpdateEventDTO
from backend.features.variable_income.corporate_actions import (
    DividendReceived,
    PlayerCorporateActions,
    SplitApplied,
)
from backend.features.variable_income.entities.order import (
    FUND_ISSUER_CLIENT_ID,
    MARKET_CLIENT_ID,
    MARKET_MAKER_CLIENT_ID,
    LimitOrder,
    MarketOrder,
    Order,
    StopOrder,
)
from backend.features.variable_income.entities.position import Position
from backend.features.variable_income.leverage import (
    OPENING_SHARE,
    opening_own_money,
)
from backend.features.variable_income.quantity import QUANTITY_STEP

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

logger = logging.getLogger(__name__)


# Contas sintéticas do motor: as ordens delas não reservam caixa nem posição
UNRESERVED_CLIENT_IDS = frozenset(
    {MARKET_CLIENT_ID, MARKET_MAKER_CLIENT_ID, FUND_ISSUER_CLIENT_ID}
)


def holds_nothing(order: Order) -> bool:
    """A proteção de um par de saída não reserva nem devolve: a reserva única do par mora no alvo, a perna limitada."""
    return isinstance(order, StopOrder) and order.group_id is not None


def replay_positions(events: Iterable[EquityEventDTO]) -> dict[str, Position]:
    """As posições em aberto depois de repetir os eventos com as mesmas operações do jogo ao vivo."""
    positions: dict[str, Position] = {}
    for event in events:
        position = positions.setdefault(event.ticker, Position(event.ticker))
        match event.event_type:
            case EquityEventType.BUY:
                position.apply_buy(event.price, event.quantity)
            case EquityEventType.SELL:
                position.apply_sell(event.price, event.quantity)
            case EquityEventType.TRANSFER_IN | EquityEventType.MERGE_IN:
                position.update_buy(event.price, event.quantity)
            case (
                EquityEventType.FRACTION_SELL
                | EquityEventType.TRANSFER_OUT
                | EquityEventType.MERGE_OUT
            ):
                position.update_sell(event.quantity)
            case EquityEventType.SPLIT:
                position.update_split(event.quantity)
            case EquityEventType.LENDING_ON:
                position.start_lending()
            case EquityEventType.LENDING_RETURN_REQUESTED:
                position.ask_return(next_business_day(event.event_date))
            case EquityEventType.LENDING_RETURNED:
                position.end_lending()

    return {ticker: p for ticker, p in positions.items() if p.size != 0}


def load_positions(simulation_id: int, client_id: UUID) -> dict[str, Position]:
    """Reconstrói as posições da carteira do cliente a partir dos eventos dela."""
    player_id = UserManager.get_player_id(client_id)
    return replay_positions(
        repository.portfolio.get_equity_events(simulation_id, player_id)
    )


class Broker:
    """
    Gerenciador de posições de renda variável e execução de trades.

    Responsável por:
    - Manter posições dos players com cache lazy carregado do banco
    - Executar trades atomicamente entre taker e maker com validação dupla
    - Gerenciar cash flow (débito/crédito) em compras e vendas
    - Registrar eventos de equity (BUY, SELL, DIVIDEND) no EventManager
    - Emitir notificações realtime de atualizações de portfólio
    - Fazer bypass para ordens de liquidez sintética (MARKET_CLIENT_ID)
    - Mover o estado da gestora nos negócios do formador (MARKET_MAKER_CLIENT_ID) e da
      oferta pública (FUND_ISSUER_CLIENT_ID), sem evento de ação nem reserva
    """

    def __init__(
        self,
        simulation_engine: SimulationEngine,
        lock: threading.RLock,
    ):
        self._simulation_engine = simulation_engine
        self._lock = lock
        self._positions: LazyDict[UUID, dict[str, Position]] = LazyDict(
            self._load_client_positions
        )
        # A conta de cada papel negociado com formador próprio, pelo ticker
        # Os papéis de preço sintético: a cota de gestora e a ação de estatal fundada
        self.maker_accounts: dict[str, MakerAccount] = {}
        # Chamado a cada venda da oferta pública com o ticker, o comprador (nulo para o
        # formador de mercado), as cotas e o preço
        self.on_venture_offer_sale: (
            Callable[[str, int | None, Decimal, Decimal], None] | None
        ) = None
        # Chamado quando a conta passa a ter um ativo ou deixa de ter
        self.on_holdings_changed: Callable[[UUID], None] | None = None
        # Chamado a cada compra de uma entidade-jogador nas próprias cotas (a recompra) com o
        # ticker, as cotas queimadas e o preço pago por cota
        self.on_venture_buyback: Callable[[str, Decimal, Decimal], None] | None = None
        # Chamado com a ordem de compra pendente cuja parte da venda a descoberto deixou de existir:
        # quem guarda o livro de ordens a cancela, e o cancelamento devolve a reserva
        self.on_cover_lost: Callable[[UUID, str, str], None] | None = None
        # As ordens limitadas e stop pendentes de um jogador: a posição refeita dos eventos
        # volta com as ações que elas seguram reservadas
        self.pending_orders_of: Callable[[UUID], Iterable[Order]] | None = None
        # As ações presas nas opções de compra vendidas da conta, por ativo
        self.covering_of: Callable[[UUID, str], Decimal] | None = None

    def _load_client_positions(self, client_id: UUID) -> dict[str, Position]:
        """A posição dos eventos mais a reserva das vendas pendentes, que não é evento."""
        positions = load_positions(self._simulation_engine.simulation_id, client_id)
        # As presas vêm antes das reservas: a ordem pendente só segura o que sobra
        if self.covering_of is not None:
            for ticker, position in positions.items():
                position.covering = self.covering_of(client_id, ticker)
        if self.pending_orders_of is None:
            return positions
        for order in self.pending_orders_of(client_id):
            if not isinstance(order, LimitOrder | StopOrder):
                continue
            if order.action != OrderAction.SELL or holds_nothing(order):
                continue
            position = positions.get(order.ticker)
            if position is None:
                continue
            # A venda alavancada segura as ações próprias que a ordem gravou; a comum, o que falta executar
            held = order.held_shares if order.leveraged else order.remaining
            position.reserve(min(held, position.free))
        return positions

    def forget(self, client_id: UUID) -> None:
        """A próxima leitura da conta vem do banco."""
        with self._lock:
            self._positions.pop(client_id, None)

    def set_covering(self, client_id: UUID, ticker: str, quantity: Decimal) -> None:
        """Guarda na posição as ações que as opções de compra vendidas prendem."""
        with self._lock:
            position = self._positions[client_id].get(ticker)
            if position is not None:
                position.covering = quantity

    def get_positions(self, client_id: UUID) -> dict[str, Position]:
        with self._lock:
            return self._positions[client_id]

    def held_positions(self, client_id: UUID) -> list[Position]:
        """Os ativos que a conta tem: as posições compradas e as vendidas a descoberto."""
        with self._lock:
            return [p for p in self._positions[client_id].values() if p.size != 0]

    def apply_corporate_events(
        self,
        events: list[CorporateEventDTO],
        tickers: dict[int, str],
        classes: dict[str, AssetClass],
        closes: dict[str, Decimal],
        client_ids: list[UUID],
    ) -> dict[UUID, PlayerCorporateActions]:
        """
        Aplica desdobramentos e dividendos à posição que cada jogador tem na abertura
        do dia. Na mesma data ex o desdobramento vem antes do dividendo: o valor por
        cota da data ex já está na unidade nova.
        """
        applied: dict[UUID, PlayerCorporateActions] = {}
        ordered = sorted(
            events,
            key=lambda e: (
                e.ex_date,
                e.stock_id,
                e.kind is not CorporateEventKind.SPLIT,
            ),
        )
        with self._lock:
            for event in ordered:
                ticker = tickers.get(event.stock_id)
                if ticker is None:
                    continue
                value = Decimal(str(event.value))
                for client_id in client_ids:
                    position = self._positions[client_id].get(ticker)
                    if position is None or position.size == 0:
                        continue
                    actions = applied.setdefault(client_id, PlayerCorporateActions())
                    match event.kind:
                        case CorporateEventKind.SPLIT:
                            actions.splits.append(
                                self._apply_split(
                                    client_id,
                                    position,
                                    value,
                                    classes[ticker],
                                    closes.get(ticker, position.avg_price),
                                )
                            )
                        case CorporateEventKind.DIVIDEND:
                            dividend = self._pay_dividend(client_id, position, value)
                            if dividend is not None:
                                actions.dividends.append(dividend)
        return applied

    def _apply_split(
        self,
        client_id: UUID,
        position: Position,
        ratio: Decimal,
        asset_class: AssetClass,
        close: Decimal,
    ) -> SplitApplied:
        ticker = position.ticker
        size_before = position.size
        avg_before = position.avg_price
        delta = (size_before * ratio).quantize(QUANTITY_STEP) - size_before

        self._mutate_position(
            client_id=client_id,
            ticker=ticker,
            mutation=lambda p: p.update_split(delta),
        )
        self._push_equity_event(client_id, EquityEventType.SPLIT, ticker, delta, 0)

        # Classe de quantidade inteira: a fração que sobrou vira venda ao close do dia
        fraction = Decimal(0)
        if not asset_class.fractional:
            fraction = position.size - position.size.to_integral_value(ROUND_DOWN)
        if fraction > 0:
            self._simulation_engine.add_cash(
                client_id,
                close * fraction,
                CashflowEventType.SPLIT_FRACTION_SALE,
                ticker=ticker,
                quantity=fraction,
            )
            self._mutate_position(
                client_id=client_id,
                ticker=ticker,
                mutation=lambda p: p.update_sell(fraction),
            )
            self._push_equity_event(
                client_id, EquityEventType.FRACTION_SELL, ticker, fraction, close
            )

        return SplitApplied(
            ticker=ticker,
            ratio=ratio,
            size_before=size_before,
            size_after=position.size,
            avg_price_before=avg_before,
            avg_price_after=position.avg_price,
            fraction_sold=fraction,
            fraction_amount=close * fraction,
        )

    def _pay_dividend(
        self, client_id: UUID, position: Position, per_share: Decimal
    ) -> DividendReceived | None:
        """O provento cai no caixa de quem possui a ação; quem vendeu a descoberto paga o mesmo valor por ação ao dono."""
        amount = (per_share * abs(position.size)).quantize(CENT, ROUND_DOWN)
        if amount <= 0:
            return None
        if position.size < 0:
            self._simulation_engine.leverage.charge(
                client_id,
                position.ticker,
                amount,
                CashflowEventType.SHORT_DIVIDEND_PAID,
            )
            return None
        self._simulation_engine.pay_dividend(client_id, position.ticker, amount)
        return DividendReceived(position.ticker, per_share, position.size, amount)

    def _push_equity_event(
        self,
        client_id: UUID,
        event_type: EquityEventType,
        ticker: str,
        quantity: Decimal,
        price: Decimal | int,
        order_type: OrderType | None = None,
    ) -> None:
        EventManager.push_event(
            EquityEventDTO(
                simulation_id=self._simulation_engine.simulation_id,
                player_id=UserManager.get_player_id(client_id),
                event_type=event_type,
                ticker=ticker,
                quantity=quantity,
                price=Decimal(price),
                event_date=self._simulation_engine.current_date,
                impact_factor=self._simulation_engine.impact_factor_on(
                    ticker, self._simulation_engine.current_date
                ),
                order_type=order_type,
            )
        )
        self._simulation_engine.record_impact_flow(event_type, ticker, quantity)

    def transfer_position(
        self, source: UUID, target: UUID, ticker: str, quantity: Decimal
    ) -> None:
        """A integralização de ações: a posição muda de carteira com o preço médio, sem venda e sem DARF."""
        self._move_position(
            source,
            target,
            ticker,
            quantity,
            EquityEventType.TRANSFER_OUT,
            EquityEventType.TRANSFER_IN,
        )

    def merge_position(
        self, source: UUID, target: UUID, ticker: str, quantity: Decimal
    ) -> None:
        """A fusão leva a posição da incorporada para a incorporadora com o preço médio, sem venda e sem DARF."""
        self._move_position(
            source,
            target,
            ticker,
            quantity,
            EquityEventType.MERGE_OUT,
            EquityEventType.MERGE_IN,
        )

    def _move_position(
        self,
        source: UUID,
        target: UUID,
        ticker: str,
        quantity: Decimal,
        out_type: EquityEventType,
        in_type: EquityEventType,
    ) -> None:
        avg_price = self.get_positions(source)[ticker].avg_price
        self._mutate_position(
            client_id=source,
            ticker=ticker,
            mutation=lambda p: p.update_sell(quantity),
        )
        self._mutate_position(
            client_id=target,
            ticker=ticker,
            mutation=lambda p: p.update_buy(avg_price, quantity),
        )
        self._push_equity_event(source, out_type, ticker, quantity, avg_price)
        self._push_equity_event(target, in_type, ticker, quantity, avg_price)

    def receive_position(
        self,
        client_id: UUID,
        ticker: str,
        quantity: Decimal,
        unit_cost: Decimal,
        event_type: EquityEventType = EquityEventType.TRANSFER_IN,
    ) -> None:
        """Posição que chega sem compra, ao custo dado: as cotas emitidas na integralização."""
        self._mutate_position(
            client_id=client_id,
            ticker=ticker,
            mutation=lambda p: p.update_buy(unit_cost, quantity),
        )
        self._push_equity_event(client_id, event_type, ticker, quantity, unit_cost)

    def cancel_position(self, client_id: UUID, ticker: str) -> Decimal:
        """A fusão cancela a posição inteira de `ticker` (cotas de uma gestora na carteira da outra); devolve as cotas canceladas."""
        position = self.get_positions(client_id).get(ticker)
        if position is None or position.size <= 0:
            return Decimal(0)
        size = position.size
        avg_price = position.avg_price
        self._mutate_position(
            client_id=client_id,
            ticker=ticker,
            mutation=lambda p: p.update_sell(size),
        )
        self._push_equity_event(
            client_id, EquityEventType.MERGE_OUT, ticker, size, avg_price
        )
        return size

    def convert_position(
        self,
        client_id: UUID,
        old_ticker: str,
        new_ticker: str,
        new_quantity: Decimal,
    ) -> None:
        """A fusão troca a posição inteira de `old_ticker` por `new_quantity` de `new_ticker`, com o mesmo custo total e sem venda nem DARF."""
        position = self.get_positions(client_id)[old_ticker]
        size = position.size
        avg_price = position.avg_price
        total_cost = position.total_cost
        self._mutate_position(
            client_id=client_id,
            ticker=old_ticker,
            mutation=lambda p: p.update_sell(size),
        )
        self._push_equity_event(
            client_id, EquityEventType.MERGE_OUT, old_ticker, size, avg_price
        )
        if new_quantity > 0:
            self.receive_position(
                client_id,
                new_ticker,
                new_quantity,
                total_cost / new_quantity,
                EquityEventType.MERGE_IN,
            )

    def get_available_position(self, client_id: UUID, ticker: str) -> Decimal:
        with self._lock:
            position = self._positions[client_id].get(ticker)
            if not position:
                return Decimal(0)
            return position.free

    def covered_by_position(
        self, client_id: UUID, ticker: str, action: OrderAction
    ) -> Decimal:
        """O tanto que uma ordem desse lado fecha da posição de agora: a venda desfaz as ações livres e a compra, a venda a descoberto."""
        if action is OrderAction.SELL:
            return self.get_available_position(client_id, ticker)
        with self._lock:
            return self._short_size(client_id, ticker)

    def reserve_limit_order(self, order: LimitOrder | StopOrder) -> None:
        """
        Reserva o que a ordem aberta segura: o preço reservado x a quantidade na compra, as ações na venda.

        A ordem alavancada reserva só as ações que o jogador tem na venda, mais o complemento de 50%
        em caixa pelo que ela toma emprestado; na compra com margem, os 50% do valor em caixa.
        """
        if order.client_id in UNRESERVED_CLIENT_IDS or holds_nothing(order):
            return

        with self._lock:
            reserved_price = to_decimal(order.reserved_price)
            if order.leveraged:
                self._reserve_leveraged(order, reserved_price)
            elif order.action == OrderAction.BUY:
                self._reserve_buy(order, reserved_price)

            elif order.action == OrderAction.SELL:
                position = self._positions[order.client_id].get(order.ticker)
                if not position:
                    raise InsufficentPositionError()

                self._mutate_position(
                    client_id=order.client_id,
                    ticker=order.ticker,
                    mutation=lambda p: p.reserve(order.remaining),
                )

    def ensure_exit_position(
        self,
        client_id: UUID,
        ticker: str,
        action: OrderAction,
        size: Decimal,
        protection_price: float,
    ) -> None:
        """A saída em par protege uma posição: a venda pede ações compradas e a recompra, venda a descoberto.

        Na operação alavancada a proteção fica do lado de cá da chamada de margem: do outro lado o
        encerramento forçado chega antes dela e ela nunca dispara.
        """
        with self._lock:
            position = self._positions[client_id].get(ticker)
            if action is OrderAction.SELL:
                if position is None or position.size <= 0:
                    raise UnprocessableEntityError(
                        f"Você não tem {ticker} para proteger com alvo e proteção"
                    )
            elif self._short_size(client_id, ticker) < size:
                raise UnprocessableEntityError(
                    f"Você não está vendido em {ticker} o bastante para recomprar com alvo e proteção"
                )
            self._ensure_protection_before_call(
                client_id, ticker, action, to_decimal(protection_price)
            )

    def _ensure_protection_before_call(
        self, client_id: UUID, ticker: str, action: OrderAction, protection: Decimal
    ) -> None:
        """A proteção da recompra fica abaixo da chamada da venda a descoberto; a da venda, acima da chamada da margem."""
        status = self._simulation_engine.leverage.status_now(client_id, ticker)
        if status is None or status.call_price is None:
            return
        call = status.call_price
        if action is OrderAction.BUY and protection >= call:
            raise UnprocessableEntityError(
                f"A chamada de margem a {format_money(call)} encerra a posição antes: a proteção fica abaixo dela."
            )
        if action is OrderAction.SELL and protection <= call:
            raise UnprocessableEntityError(
                f"A chamada de margem a {format_money(call)} encerra a posição antes: a proteção fica acima dela."
            )

    def _reserve_buy(
        self, order: LimitOrder | StopOrder, reserved_price: Decimal
    ) -> None:
        """A compra sem margem segura do caixa o que a garantia da venda a descoberto não paga.

        A garantia fica presa à venda até a execução, que paga a recompra com ela. A ordem conta só
        a garantia da parte da venda que as ordens pendentes anteriores ainda não cobrem.
        """
        engine = self._simulation_engine
        desk = engine.leverage
        client_id = order.client_id
        cost = reserved_price * order.remaining
        cash = engine.get_cash(client_id)
        counted = desk.counted_cover(client_id, order.ticker)
        funds = desk.cover_funds(
            client_id, order.ticker, cash, order.remaining, counted
        )
        if funds < cost:
            raise InsufficentCashError()

        released = funds - cash
        reserved = max(cost - released, Decimal(0))
        if reserved > 0:
            engine.add_cash(
                client_id,
                -reserved,
                CashflowEventType.ORDER_RESERVE,
                ticker=order.ticker,
                quantity=order.remaining,
            )
        order.reserved_cash = reserved
        if released > 0:
            left = max(self._short_size(client_id, order.ticker) - counted, Decimal(0))
            desk.hold_cover(
                client_id, order.ticker, order.id, min(order.remaining, left)
            )

    def _reserve_leveraged(
        self, order: LimitOrder | StopOrder, reserved_price: Decimal
    ) -> None:
        """A reserva da ordem alavancada: as ações próprias seguram a posição, o complemento segura o caixa."""
        engine = self._simulation_engine
        position = self._positions[order.client_id].get(order.ticker)
        if order.action == OrderAction.BUY:
            engine.leverage.require_no_short(order.client_id, order.ticker)
            engine.leverage.require_no_covering(order.client_id, order.ticker)
            held_cash = OPENING_SHARE * reserved_price * order.size
        else:
            engine.leverage.require_free_shares(
                order.client_id, order.ticker, order.size
            )
            available = position.free if position else Decimal(0)
            order.held_shares = min(order.size, available)
            held_cash = (
                OPENING_SHARE * reserved_price * (order.size - order.held_shares)
            )
        if engine.get_cash(order.client_id) < held_cash:
            raise InsufficentCashError()
        if order.held_shares > 0:
            self._mutate_position(
                client_id=order.client_id,
                ticker=order.ticker,
                mutation=lambda p: p.reserve(order.held_shares),
            )
        if held_cash > 0:
            engine.add_cash(
                order.client_id,
                -held_cash,
                CashflowEventType.ORDER_RESERVE,
                ticker=order.ticker,
                quantity=order.size,
            )

    @staticmethod
    def _leveraged_hold(order: LimitOrder | StopOrder) -> Decimal:
        """O caixa que a ordem alavancada segura: 50% do preço reservado sobre o que ela ainda compra, ou sobre o que ainda toma emprestado na venda."""
        shares = order.remaining
        if order.action == OrderAction.SELL:
            shares = max(Decimal(0), shares - order.held_shares)
        return OPENING_SHARE * to_decimal(order.reserved_price) * shares

    def _pending_reserving(self, client_id: UUID) -> list[LimitOrder | StopOrder]:
        """As ordens pendentes da conta que seguram caixa ou ações."""
        if self.pending_orders_of is None:
            return []
        return [
            order
            for order in self.pending_orders_of(client_id)
            if isinstance(order, LimitOrder | StopOrder) and not holds_nothing(order)
        ]

    def reserved_cash_of(self, client_id: UUID) -> Decimal:
        """O caixa que as ordens pendentes da conta seguram: ele ainda é patrimônio dela."""
        with self._lock:
            return sum(
                (
                    self._leveraged_hold(order)
                    if order.leveraged
                    else order.reserved_cash
                    for order in self._pending_reserving(client_id)
                ),
                Decimal(0),
            )

    def pending_opening_money(self, order: LimitOrder | StopOrder) -> Decimal:
        """O dinheiro próprio que a ordem pendente ainda vai prender ao abrir operação alavancada."""
        if not order.leveraged or holds_nothing(order):
            return Decimal(0)
        if order.action == OrderAction.SELL:
            already = order.held_shares
        else:
            with self._lock:
                already = self._short_size(order.client_id, order.ticker)
        opened = max(Decimal(0), order.remaining - already)
        return opening_own_money(to_decimal(order.reserved_price) * opened)

    def pending_own_money(
        self, client_id: UUID, skip_order_id: str | None = None
    ) -> Decimal:
        """A soma do que as ordens alavancadas pendentes ainda vão prender, fora a `skip_order_id`."""
        with self._lock:
            return sum(
                (
                    self.pending_opening_money(order)
                    for order in self._pending_reserving(client_id)
                    if order.id != skip_order_id
                ),
                Decimal(0),
            )

    def release_limit_order(self, order: LimitOrder | StopOrder) -> None:
        if order.client_id in UNRESERVED_CLIENT_IDS or holds_nothing(order):
            return

        with self._lock:
            engine = self._simulation_engine
            if order.leveraged:
                self._release_leveraged(order)
            elif order.action == OrderAction.BUY:
                engine.leverage.drop_cover(order.client_id, order.ticker, order.id)
                if order.reserved_cash > 0:
                    engine.add_cash(
                        order.client_id,
                        order.reserved_cash,
                        CashflowEventType.ORDER_RESERVE_REFUND,
                        ticker=order.ticker,
                        quantity=order.remaining,
                    )
                order.reserved_cash = Decimal(0)

            elif order.action == OrderAction.SELL:
                position = self._positions[order.client_id].get(order.ticker)
                if position:
                    self._mutate_position(
                        client_id=order.client_id,
                        ticker=order.ticker,
                        mutation=lambda p: p.release(order.remaining),
                    )

    def _release_leveraged(self, order: LimitOrder | StopOrder) -> None:
        """Devolve o que a ordem alavancada segurava: as ações próprias e o caixa do complemento."""
        engine = self._simulation_engine
        held_cash = self._leveraged_hold(order)
        if order.action == OrderAction.SELL:
            if (
                order.held_shares > 0
                and order.ticker in self._positions[order.client_id]
            ):
                shares = order.held_shares
                self._mutate_position(
                    client_id=order.client_id,
                    ticker=order.ticker,
                    mutation=lambda p: p.release(shares),
                )
            order.held_shares = Decimal(0)
        if held_cash > 0:
            engine.add_cash(
                order.client_id,
                held_cash,
                CashflowEventType.ORDER_RESERVE_REFUND,
                ticker=order.ticker,
                quantity=order.remaining,
            )

    def execute_trade(
        self,
        *,
        taker_order: Order,
        maker_order: LimitOrder,
        size: Decimal,
        price: float,
    ) -> None:
        """Executa uma trade entre taker e maker: os dois lados ou nenhum.

        A recusa do taker sobe como veio; a da maker sobe como `CounterpartyRefusedError`.
        Se maker_client_id for MARKET_CLIENT_ID, faz bypass (sem evento/notificação).
        """
        if size <= 0:
            raise ValueError("Quantidade deve ser maior que zero")

        with self._lock:
            # A conferência dos dois lados vem antes da primeira mudança
            self._validate_execution(taker_order, size, price)
            try:
                self._validate_execution(maker_order, size, price)
            except (InsufficentCashError, InsufficentPositionError) as error:
                raise CounterpartyRefusedError(str(error.detail)) from error

            # =========================
            # EXECUÇÃO
            # =========================
            self._execute_order(
                order=taker_order,
                size=size,
                price=price,
                counterparty=maker_order,
            )
            self._execute_order(
                order=maker_order,
                size=size,
                price=price,
                counterparty=taker_order,
            )
            # Cada negócio da cota de gestora conta uma vez, para a vela e o giro do dia
            account = self.maker_accounts.get(taker_order.ticker)
            if account is not None:
                account.record_trade(size, to_decimal(price))

    def market_buy_limit(self, order: MarketOrder, price: float) -> Decimal:
        """Quanto a compra a mercado ainda pode comprar a este preço com o caixa e o valor da ordem.

        Só a boleta manual se ajusta ao caixa. Venda, ordem da liquidez do mercado e ordem de
        estratégia (que já traz a quantidade que ela decidiu) valem o `remaining`; a conferência
        da execução recusa a que não cabe.
        """
        if (
            order.client_id in UNRESERVED_CLIENT_IDS
            or order.action != OrderAction.BUY
            or order.automatic
        ):
            return order.remaining

        with self._lock:
            engine = self._simulation_engine
            money_price = to_decimal(price)
            quantity = engine.leverage.max_buy(
                order.client_id,
                order.ticker,
                engine.get_cash(order.client_id),
                money_price,
                leveraged=order.leveraged,
            )
            if order.budget is not None:
                quantity = min(
                    quantity, engine.affordable(order.ticker, order.budget, money_price)
                )
            return min(order.remaining, quantity)

    def fund_room(self, order: MarketOrder, price: float) -> Decimal:
        """Quanto a ordem alavancada a mercado ainda executa a este preço sem passar do limite da gestora; a conta pessoal leva o que falta.

        Sem nada executado e sem espaço para uma unidade, a ordem é recusada com o motivo.
        """
        engine = self._simulation_engine
        money_price = to_decimal(price)
        with self._lock:
            cap = engine.fund_opening_cap(
                order.client_id,
                order.ticker,
                order.action == OrderAction.SELL,
                money_price,
            )
            if cap is None:
                return order.remaining
            if cap <= 0 and order.remaining == order.size:
                exposure = required(engine.fund_exposure(order.client_id))
                raise LeverageLimitError(
                    required(exposure.refusal(opening_own_money(money_price)))
                )
            return min(order.remaining, cap)

    def fund_refusal(self, order: LimitOrder) -> str | None:
        """Por que a gestora não executa agora a ordem alavancada pendente; nulo quando executa."""
        with self._lock:
            exposure = self._simulation_engine.fund_exposure(order.client_id, order.id)
            if exposure is None:
                return None
            return exposure.refusal(self.pending_opening_money(order))

    def _short_size(self, client_id: UUID, ticker: str) -> Decimal:
        position = self._positions[client_id].get(ticker)
        return max(-position.size, Decimal(0)) if position else Decimal(0)

    def _execute_order(
        self,
        order: Order,
        size: Decimal,
        price: float,
        counterparty: Order,
    ):
        if order.client_id == MARKET_CLIENT_ID:
            return
        if order.client_id == MARKET_MAKER_CLIENT_ID:
            self.maker_accounts[order.ticker].maker_trade(
                order.action, size, to_decimal(price)
            )
            return
        if order.client_id == FUND_ISSUER_CLIENT_ID:
            self._execute_fund_offer(order, size, price, counterparty)
            return
        match order.action:
            case OrderAction.BUY:
                self._execute_buy(order, size, price)
            case OrderAction.SELL:
                self._execute_sell(order, size, price)

    def _venture_account(self, ticker: str) -> VentureAccount:
        account = self.maker_accounts[ticker]
        if not isinstance(account, VentureAccount):
            raise TypeError(f"{ticker} não é papel de uma entidade-jogador")
        return account

    def _execute_fund_offer(
        self, order: Order, size: Decimal, price: float, buyer: Order
    ) -> None:
        """A venda da oferta emite as cotas, põe o dinheiro no caixa da entidade e grava a venda
        com o comprador: o dono da ordem contrária, ou ninguém quando é o formador de mercado."""
        if order.action != OrderAction.SELL:
            raise ValueError("A oferta pública só vende")
        account = self._venture_account(order.ticker)
        account.issue(size)
        self._simulation_engine.credit_fund_offer(
            account.client_id,
            to_decimal(price) * size,
            account.cash_events.offer_proceeds,
        )
        if self.on_venture_offer_sale is not None:
            self.on_venture_offer_sale(
                order.ticker,
                None
                if buyer.client_id == MARKET_MAKER_CLIENT_ID
                else UserManager.get_player_id(buyer.client_id),
                size,
                to_decimal(price),
            )

    def _validate_execution(self, order: Order, size: Decimal, price: float) -> None:
        """Levanta o que a execução de `order` recusaria, só lendo."""
        client_id = order.client_id
        if client_id in UNRESERVED_CLIENT_IDS:
            if client_id == MARKET_MAKER_CLIENT_ID and order.action == OrderAction.SELL:
                self.maker_accounts[order.ticker].require_stock(size)
            elif client_id == FUND_ISSUER_CLIENT_ID:
                self._venture_account(order.ticker).require_offer(size)
        elif isinstance(order, MarketOrder):
            self._validate_market_order(order, size, price)
        elif isinstance(order, LimitOrder):
            self._validate_limit_order(order, size, price)

    def _validate_limit_order(
        self, order: LimitOrder, size: Decimal, price: float
    ) -> None:
        """A reserva paga a limitada; a posição, as cotas e a margem se conferem com o estado de agora."""
        client_id = order.client_id
        ticker = order.ticker
        if order.action == OrderAction.SELL:
            # O que a venda alavancada passa das ações abre a descoberto, com a garantia que couber
            if order.leveraged:
                return
            position = self._positions[client_id].get(ticker)
            # A limitada tem reservado o próprio tamanho da execução
            if self._owned_reached(position, size) < size:
                raise (
                    position.shortage(Decimal(0))
                    if position is not None
                    else InsufficentPositionError()
                )
            return

        account = self.maker_accounts.get(ticker)
        if isinstance(account, VentureAccount) and client_id == account.client_id:
            account.require_quotas(size)
        elif order.leveraged:
            covered = min(size, self._short_size(client_id, ticker))
            if covered == size:
                return
            engine = self._simulation_engine
            money_price = to_decimal(price)
            refund = OPENING_SHARE * to_decimal(order.reserved_price) * size
            # O caixa que a margem encontra: o de agora, a reserva devolvida e o que a recompra solta, menos o que ela custa
            cash = (
                engine.leverage.cover_funds(
                    client_id, ticker, engine.get_cash(client_id) + refund, covered
                )
                - money_price * covered
            )
            engine.leverage.margin_split(client_id, size - covered, money_price, cash)

    def _validate_market_order(self, order: MarketOrder, size: Decimal, price: float):
        engine = self._simulation_engine
        desk = engine.leverage
        money_price = to_decimal(price)
        if order.action == OrderAction.SELL:
            available = self.get_available_position(order.client_id, order.ticker)
            if available >= size:
                return
            if not order.leveraged:
                position = self._positions[order.client_id].get(order.ticker)
                raise (
                    position.shortage(size)
                    if position is not None
                    else InsufficentPositionError()
                )
            desk.require_free_shares(order.client_id, order.ticker, size)
            plan = desk.plan(
                order.client_id, order.ticker, True, size, money_price, available
            )
            desk.validate_open(plan)
            return

        covered = min(size, self._short_size(order.client_id, order.ticker))
        opened = size - covered
        cash = engine.get_cash(order.client_id)
        after_cover = (
            desk.cover_funds(order.client_id, order.ticker, cash, covered)
            - money_price * covered
        )
        if after_cover < 0:
            raise InsufficentCashError()
        if not order.leveraged:
            if after_cover < money_price * opened:
                raise InsufficentCashError()
        elif opened > 0:
            desk.require_no_covering(order.client_id, order.ticker)
            plan = desk.plan(
                order.client_id,
                order.ticker,
                False,
                size,
                money_price,
                Decimal(0),
                free_cash=after_cover,
            )
            desk.validate_open(plan)

    def _mutate_position(
        self,
        *,
        client_id: UUID,
        ticker: str,
        mutation: Callable[[Position], None],
    ):
        with self._lock:
            if ticker not in self._positions[client_id]:
                self._positions[client_id][ticker] = Position(ticker)

            position = self._positions[client_id][ticker]
            held_before = position.size != 0

            # Executa a mutação real (buy/sell/reserve/release)
            mutation(position)
            holdings_changed = held_before != (position.size != 0)

            # Remove posição se zerou
            if position.size == 0 and position.reserved == 0:
                del self._positions[client_id][ticker]

            position_payload, audience = self._position_payload(client_id, position)

        if holdings_changed and self.on_holdings_changed is not None:
            self.on_holdings_changed(client_id)
        self._send_position(ticker, position_payload, audience)
        self._drop_lost_covers(client_id, ticker)

    def _drop_lost_covers(self, client_id: UUID, ticker: str) -> None:
        """A compra pendente que contava com a garantia de uma venda que diminuiu ou acabou é cancelada, e a reserva volta ao caixa."""
        if self.on_cover_lost is None:
            return
        with self._lock:
            for order_id in self._simulation_engine.leverage.uncovered_holds(
                client_id, ticker
            ):
                self.on_cover_lost(client_id, ticker, order_id)

    def _position_payload(
        self, client_id: UUID, position: Position
    ) -> tuple[dict[str, Any], tuple[UUID, ...]]:
        audience, account = self._simulation_engine.audience(client_id)
        payload = PositionUpdateEventDTO(
            position=self._simulation_engine.position_dto(client_id, position),
            account=account,
        ).to_json()
        return payload, audience

    @staticmethod
    def _send_position(
        ticker: str, payload: dict[str, Any], audience: tuple[UUID, ...]
    ) -> None:
        for recipient in audience:
            notify(
                event=f"position_update:{ticker}",
                payload=payload,
                to=recipient,
            )

    def publish_position(self, client_id: UUID, ticker: str) -> None:
        """Reenvia a posição de agora: a operação alavancada muda a garantia e o empréstimo sem mexer na quantidade."""
        with self._lock:
            position = self._positions[client_id].get(ticker)
            if position is None:
                return
            payload, audience = self._position_payload(client_id, position)
        self._send_position(ticker, payload, audience)

    def set_lending(self, client_id: UUID, ticker: str, lent: bool) -> Position:
        """
        Liga o empréstimo das ações da posição, ou pede a devolução.

        Ligar vale já; a devolução pedida vale no pregão seguinte, e até lá as ações seguem
        emprestadas e sem como ligar de novo.
        """
        with self._lock:
            engine = self._simulation_engine
            position = self._positions[client_id].get(ticker)
            if position is None or position.size <= 0:
                raise UnprocessableEntityError("Você não tem ações deste ativo.")
            if engine.audience(client_id)[1] is not None:
                raise UnprocessableEntityError(
                    "Só a carteira pessoal empresta as ações."
                )
            desk = engine.leverage
            if not desk.leasable(ticker):
                raise UnprocessableEntityError("Este ativo não rende empréstimo.")
            if lent:
                if position.return_on is not None:
                    raise UnprocessableEntityError(
                        "A devolução já foi pedida; as ações voltam no pregão seguinte."
                    )
                if position.lending:
                    return position
                if desk.side(client_id, ticker) is not None:
                    raise UnprocessableEntityError(
                        "A posição comprada com margem não empresta."
                    )
                if position.free <= 0:
                    raise UnprocessableEntityError(
                        "Você não tem ações livres para emprestar: todas estão reservadas em ordens abertas."
                    )
                kind = EquityEventType.LENDING_ON

                def mutation(p: Position) -> None:
                    p.start_lending()

            else:
                if not position.lending or position.return_on is not None:
                    return position
                kind = EquityEventType.LENDING_RETURN_REQUESTED
                return_on = next_business_day(engine.current_date)

                def mutation(p: Position) -> None:
                    p.ask_return(return_on)

            self._mutate_position(client_id=client_id, ticker=ticker, mutation=mutation)
            self._push_equity_event(client_id, kind, ticker, Decimal(0), 0)
            return position

    def _end_lending(self, client_id: UUID, ticker: str) -> None:
        """O empréstimo da posição termina agora: as ações ficam livres e o fim vira evento do dia."""
        position = self._positions[client_id].get(ticker)
        if position is None or not position.lending:
            return
        self._mutate_position(
            client_id=client_id, ticker=ticker, mutation=lambda p: p.end_lending()
        )
        self._push_equity_event(
            client_id, EquityEventType.LENDING_RETURNED, ticker, Decimal(0), 0
        )

    def return_due_shares(self, client_ids: Iterable[UUID]) -> None:
        """Na abertura do pregão, as ações cuja devolução venceu voltam a ser livres."""
        today = self._simulation_engine.current_date
        with self._lock:
            for client_id in client_ids:
                for ticker, position in list(self._positions[client_id].items()):
                    if position.return_on is None or position.return_on > today:
                        continue
                    self._end_lending(client_id, ticker)

    def _execute_buy(self, order: Order, size: Decimal, price: float):
        client_id = order.client_id
        ticker = order.ticker
        money_price = to_decimal(price)
        engine = self._simulation_engine

        account = self.maker_accounts.get(ticker)
        if isinstance(account, VentureAccount) and client_id == account.client_id:
            # A entidade que compra a própria cota a queima: a cota nunca entra na carteira
            if isinstance(order, LimitOrder):
                engine.add_cash(
                    client_id,
                    self._settle_reservation(order, size),
                    CashflowEventType.ORDER_RESERVE_REFUND,
                    ticker=ticker,
                    quantity=size,
                )
            engine.add_cash(
                client_id,
                -money_price * size,
                account.cash_events.buyback,
                ticker=ticker,
                quantity=size,
            )
            account.burn(size)
            if self.on_venture_buyback is not None:
                self.on_venture_buyback(ticker, size, money_price)
            return

        covered = min(size, self._short_size(client_id, ticker))
        opened = size - covered
        if isinstance(order, LimitOrder):
            # A ordem limite devolve a reserva e paga a compra pelo preço executado
            refund = (
                OPENING_SHARE * to_decimal(order.reserved_price) * size
                if order.leveraged
                else self._settle_reservation(order, size)
            )
            if refund > 0:
                engine.add_cash(
                    client_id,
                    refund,
                    CashflowEventType.ORDER_RESERVE_REFUND,
                    ticker=ticker,
                    quantity=size,
                )

        # A recompra solta a garantia antes de o dinheiro dela sair do caixa; a renda fixa solta paga o que o dinheiro não alcança
        if covered > 0:
            engine.leverage.cover_short(
                client_id, ticker, covered, money_price, forced=False
            )
            engine.cover_before_debit(
                client_id, money_price * covered, CashflowEventType.STOCK_COVER
            )
            engine.add_cash(
                client_id,
                -money_price * covered,
                CashflowEventType.STOCK_COVER,
                ticker=ticker,
                quantity=covered,
            )
        if opened > 0:
            if order.leveraged:
                # A compra com margem encerra o empréstimo das ações da posição no mesmo pregão
                self._end_lending(client_id, ticker)
                engine.leverage.open_margin(client_id, ticker, opened, money_price)
            engine.add_cash(
                client_id,
                -money_price * opened,
                CashflowEventType.STOCK_BUY,
                ticker=ticker,
                quantity=opened,
            )

        gain = self._open_position(
            client_id, ticker, size, money_price, order.executed_as
        )
        if covered > 0:
            engine.record_realized(client_id, "sales_gain", gain)
        engine.record_settlement(
            client_id, EquityEventType.BUY, ticker, size, money_price
        )

        logger.debug("Compra executada: %sx %s a R$ %s", size, ticker, price)

    def _settle_reservation(self, order: LimitOrder, size: Decimal) -> Decimal:
        """A fatia da reserva em caixa que a execução de `size` devolve; a última execução devolve o que restar.

        A ordem deixa de contar, da venda a descoberto, as ações que a execução recompra.
        """
        self._simulation_engine.leverage.take_cover(
            order.client_id, order.ticker, order.id, size
        )
        if size >= order.remaining:
            refund = order.reserved_cash
        else:
            refund = cents(order.reserved_cash * size / order.remaining)
        order.reserved_cash -= refund
        return refund

    def buy_from_fund(
        self, client_id: UUID, ticker: str, size: Decimal, price: Decimal
    ) -> None:
        """A compra direta da preferência: o caixa paga as cotas ao preço da emissão e elas viram posição."""
        cost = price * size
        with self._lock:
            if self._simulation_engine.get_cash(client_id) < cost:
                raise InsufficentCashError()
            account = self.maker_accounts.get(ticker)
            self._simulation_engine.add_cash(
                client_id,
                -cost,
                account.cash_events.subscription
                if isinstance(account, VentureAccount)
                else CashflowEventType.FUND_SUBSCRIPTION,
                ticker=ticker,
                quantity=size,
            )
            self._open_position(client_id, ticker, size, price)

    def _open_position(
        self,
        client_id: UUID,
        ticker: str,
        size: Decimal,
        price: Decimal,
        order_type: OrderType | None = None,
    ) -> Decimal:
        """A compra entra na posição (cobrindo antes a venda a descoberto) e vira evento de compra; devolve o ganho de cobrir."""
        gain = Decimal(0)

        def _buy_mutation(p: Position) -> None:
            nonlocal gain
            gain = p.apply_buy(price, size)

        self._mutate_position(
            client_id=client_id, ticker=ticker, mutation=_buy_mutation
        )
        self._push_equity_event(
            client_id, EquityEventType.BUY, ticker, size, price, order_type
        )
        return gain

    def _execute_sell(self, order: Order, size: Decimal, price: float):
        engine = self._simulation_engine
        money_price = to_decimal(price)
        released = Decimal(0)
        if isinstance(order, LimitOrder):
            # A posição entra na memória antes de a execução mexer na ordem: a reserva refeita é a do estado anterior ao negócio
            self.get_positions(order.client_id)
            if order.leveraged:
                # Devolve as ações reservadas e o complemento do que foi tomado emprestado
                released = min(size, order.held_shares)
                order.held_shares -= released
                borrowed = size - released
                if borrowed > 0:
                    engine.add_cash(
                        order.client_id,
                        OPENING_SHARE * to_decimal(order.reserved_price) * borrowed,
                        CashflowEventType.ORDER_RESERVE_REFUND,
                        ticker=order.ticker,
                        quantity=borrowed,
                    )
            else:
                released = size
        self._settle_sale(
            order.client_id,
            order.ticker,
            size,
            money_price,
            released=released,
            leveraged=order.leveraged,
            order_type=order.executed_as,
        )
        logger.debug("Venda executada: %sx %s a R$ %s", size, order.ticker, price)

    def sell_to_fund(
        self, client_id: UUID, ticker: str, size: Decimal, price: Decimal
    ) -> None:
        """A venda direta ao formador de mercado: a posição sai ao preço dado e o caixa recebe."""
        with self._lock:
            self._settle_sale(
                client_id, ticker, size, price, released=Decimal(0), leveraged=False
            )

    def write_off(self, client_id: UUID, ticker: str) -> None:
        """A posição no papel que deixou de valer sai como uma venda a zero: o custo inteiro
        vira prejuízo realizado, que a apuração do IR compensa, e o caixa não se mexe."""
        with self._lock:
            position = self._positions[client_id].get(ticker)
            if position is None or position.size <= 0:
                return
            size = position.size
            gain = Decimal(0)

            def _write_off_mutation(p: Position) -> None:
                nonlocal gain
                gain = p.apply_sell(Decimal(0), size)

            self._mutate_position(
                client_id=client_id, ticker=ticker, mutation=_write_off_mutation
            )
            self._simulation_engine.record_realized(client_id, "sales_gain", gain)
            self._push_equity_event(
                client_id, EquityEventType.SELL, ticker, size, Decimal(0)
            )

    def _settle_sale(
        self,
        client_id: UUID,
        ticker: str,
        size: Decimal,
        price: Decimal,
        *,
        released: Decimal,
        leveraged: bool,
        order_type: OrderType | None = None,
    ) -> None:
        """
        A venda sai da posição e vira ganho realizado e evento de venda.

        A parte das ações do jogador entra no caixa e paga o empréstimo da margem primeiro; o que
        passa do que ele tem abre a venda a descoberto, cujo dinheiro vira garantia. `released` é
        a quantidade que uma ordem limite tinha reservada na posição.

        As ações próprias que a venda alcança se medem antes de mexer na posição.
        """
        engine = self._simulation_engine
        position = self._positions[client_id].get(ticker)
        owned_sold = min(size, self._owned_reached(position, released))
        borrowed = size - owned_sold
        if borrowed > 0 and not leveraged:
            raise (
                position.shortage(size - released)
                if position is not None
                else InsufficentPositionError()
            )

        if owned_sold > 0:
            engine.add_cash(
                client_id,
                price * owned_sold,
                CashflowEventType.STOCK_SELL,
                ticker=ticker,
                quantity=owned_sold,
            )

        gain = Decimal(0)

        def _sell_mutation(p: Position):
            nonlocal gain
            if released > 0:
                p.release(released)
            gain = p.apply_sell(price, size)

        self._mutate_position(
            client_id=client_id,
            ticker=ticker,
            mutation=_sell_mutation,
        )

        if owned_sold > 0:
            remaining = self._positions[client_id].get(ticker)
            engine.leverage.settle_margin_sale(
                client_id,
                ticker,
                price * owned_sold,
                closing=remaining is None or remaining.size <= 0,
            )
        if borrowed > 0:
            engine.leverage.open_short(client_id, ticker, borrowed, price)

        engine.record_realized(client_id, "sales_gain", gain)
        self._push_equity_event(
            client_id, EquityEventType.SELL, ticker, size, price, order_type
        )
        engine.record_settlement(client_id, EquityEventType.SELL, ticker, size, price)

    @staticmethod
    def _owned_reached(position: Position | None, released: Decimal) -> Decimal:
        """As ações próprias que a venda alcança: as livres mais as que a própria ordem reservou, até o que a posição tem comprado."""
        if position is None:
            return Decimal(0)
        return min(position.free + released, max(position.size, Decimal(0)))

    def force_close(
        self, client_id: UUID, ticker: str, quantity: Decimal, price: Decimal
    ) -> Decimal:
        """
        O corte da chamada de margem: a corretora recompra a venda a descoberto ou vende a
        posição comprada com margem, `quantity` ao preço dado. Devolve o valor cortado.
        """
        with self._lock:
            engine = self._simulation_engine
            desk = engine.leverage
            side = desk.side(client_id, ticker)
            position = self._positions[client_id].get(ticker)
            if side is None or position is None:
                return Decimal(0)
            quantity = min(quantity, abs(position.size))
            value = cents(price * quantity)
            closing = quantity >= abs(position.size)
            if side is LeveragedSide.SHORT:
                desk.cover_short(client_id, ticker, quantity, price, forced=True)
                engine.cover_before_debit(
                    client_id, value, CashflowEventType.LEVERAGE_FORCED_BUYBACK
                )
                engine.add_cash(
                    client_id,
                    -value,
                    CashflowEventType.STOCK_BUY_FORCED,
                    ticker=ticker,
                    quantity=quantity,
                )
                gain = self._open_position(client_id, ticker, quantity, price)
                engine.record_realized(client_id, "sales_gain", gain)
                engine.record_settlement(
                    client_id, EquityEventType.BUY, ticker, quantity, price
                )
                marker = CashflowEventType.LEVERAGE_FORCED_BUYBACK
            else:
                engine.add_cash(
                    client_id,
                    value,
                    CashflowEventType.STOCK_SELL_FORCED,
                    ticker=ticker,
                    quantity=quantity,
                )
                gain = Decimal(0)

                def _sell_mutation(p: Position) -> None:
                    nonlocal gain
                    gain = p.apply_sell(price, quantity)

                self._mutate_position(
                    client_id=client_id, ticker=ticker, mutation=_sell_mutation
                )
                self._push_equity_event(
                    client_id, EquityEventType.SELL, ticker, quantity, price
                )
                desk.settle_margin_sale(client_id, ticker, value, closing=closing)
                engine.record_realized(client_id, "sales_gain", gain)
                engine.record_settlement(
                    client_id, EquityEventType.SELL, ticker, quantity, price
                )
                marker = CashflowEventType.LEVERAGE_FORCED_SALE
            engine.record_leverage(client_id, marker, value, ticker)
            return value
