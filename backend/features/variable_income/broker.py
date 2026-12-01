from __future__ import annotations

import logging
import threading
from collections.abc import Callable, Iterable
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from backend.core import repository
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.enum import (
    AssetClass,
    CorporateEventKind,
    EquityEventType,
    OrderAction,
)
from backend.core.exceptions import InsufficentCashError, InsufficentPositionError
from backend.core.fund_account import FundAccount
from backend.core.maker_account import MakerAccount
from backend.core.money import CENT, to_decimal
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime import notify
from backend.core.runtime.user_manager import UserManager
from backend.core.utils.lazy_dict import LazyDict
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

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

logger = logging.getLogger(__name__)


# Quantidade negocia com oito casas, como a coluna dos eventos
QUANTITY_STEP = Decimal("1e-8")

# Contas sintéticas do motor: as ordens delas não reservam caixa nem posição
UNRESERVED_CLIENT_IDS = frozenset(
    {MARKET_CLIENT_ID, MARKET_MAKER_CLIENT_ID, FUND_ISSUER_CLIENT_ID}
)


def replay_positions(events: Iterable[EquityEventDTO]) -> dict[str, Position]:
    """As posições em aberto depois de repetir os eventos com as mesmas operações do jogo ao vivo."""
    positions: dict[str, Position] = {}
    for event in events:
        position = positions.setdefault(event.ticker, Position(event.ticker))
        match event.event_type:
            case (
                EquityEventType.BUY
                | EquityEventType.TRANSFER_IN
                | EquityEventType.MERGE_IN
            ):
                position.update_buy(event.price, event.quantity)
            case (
                EquityEventType.SELL
                | EquityEventType.FRACTION_SELL
                | EquityEventType.TRANSFER_OUT
                | EquityEventType.MERGE_OUT
            ):
                position.update_sell(event.quantity)
            case EquityEventType.SPLIT:
                position.update_split(event.quantity)

    return {ticker: p for ticker, p in positions.items() if p.size > 0}


def load_positions(simulation_id: int, client_id: UUID) -> dict[str, Position]:
    """Reconstrói as posições da carteira do cliente a partir dos eventos dela."""
    portfolio_id = UserManager.get_portfolio_id(client_id)
    return replay_positions(
        repository.portfolio.get_equity_events(simulation_id, portfolio_id)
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
            lambda client_id: load_positions(simulation_engine.simulation_id, client_id)
        )
        # A gestora de cada cota negociada, pelo ticker
        # Os papéis de preço sintético: a cota de gestora e a ação de estatal fundada
        self.maker_accounts: dict[str, MakerAccount] = {}
        # Chamado a cada venda da oferta pública com o ticker, o comprador (nulo para o
        # formador de mercado), as cotas e o preço
        self.on_fund_offer_sale: (
            Callable[[str, int | None, Decimal, Decimal], None] | None
        ) = None
        # Chamado a cada compra da gestora nas próprias cotas (a recompra) com o ticker, as
        # cotas queimadas e o preço pago por cota
        self.on_fund_buyback: Callable[[str, Decimal, Decimal], None] | None = None

    def get_positions(self, client_id: UUID) -> dict[str, Position]:
        with self._lock:
            return self._positions[client_id]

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
                    if position is None or position.size <= 0:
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
            self._simulation_engine.add_cash(client_id, close * fraction)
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
        amount = (per_share * position.size).quantize(CENT, ROUND_DOWN)
        if amount <= 0:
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
    ) -> None:
        EventManager.push_event(
            EquityEventDTO(
                simulation_id=self._simulation_engine.simulation_id,
                portfolio_id=UserManager.get_portfolio_id(client_id),
                event_type=event_type,
                ticker=ticker,
                quantity=quantity,
                price=Decimal(price),
                event_date=self._simulation_engine.current_date,
            )
        )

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
            return max(Decimal(0), position.size - position.reserved)

    def reserve_limit_order(self, order: LimitOrder | StopOrder) -> None:
        """Reserva o que a ordem aberta segura: o preço reservado x a quantidade na compra, as ações na venda."""
        if order.client_id in UNRESERVED_CLIENT_IDS:
            return

        with self._lock:
            if order.action == OrderAction.BUY:
                cost = to_decimal(order.reserved_price) * order.size
                if self._simulation_engine.get_cash(order.client_id) < cost:
                    raise InsufficentCashError()

                self._simulation_engine.add_cash(order.client_id, -cost)

            elif order.action == OrderAction.SELL:
                position = self._positions[order.client_id].get(order.ticker)
                if not position:
                    raise InsufficentPositionError()

                self._mutate_position(
                    client_id=order.client_id,
                    ticker=order.ticker,
                    mutation=lambda p: p.reserve(order.size),
                )

    def release_limit_order(self, order: LimitOrder | StopOrder) -> None:
        if order.client_id in UNRESERVED_CLIENT_IDS:
            return

        with self._lock:
            if order.action == OrderAction.BUY:
                cost = to_decimal(order.reserved_price) * order.remaining
                self._simulation_engine.add_cash(order.client_id, cost)

            elif order.action == OrderAction.SELL:
                position = self._positions[order.client_id].get(order.ticker)
                if position:
                    self._mutate_position(
                        client_id=order.client_id,
                        ticker=order.ticker,
                        mutation=lambda p: p.release(order.remaining),
                    )

    def execute_trade(
        self,
        *,
        taker_order: Order,
        maker_order: LimitOrder,
        size: Decimal,
        price: float,
    ) -> None:
        """Executa uma trade entre taker e maker.

        Se maker_client_id for MARKET_CLIENT_ID, faz bypass (sem evento/notificação).
        Valida cash/posição para ordens de clientes reais (não MARKET) antes de executar.
        """
        if size <= 0:
            raise ValueError("Quantidade deve ser maior que zero")

        with self._lock:
            if isinstance(taker_order, MarketOrder):
                self._validate_market_order(taker_order, size, price)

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
            money = self._simulation_engine.get_cash(order.client_id)
            if order.budget is not None:
                money = min(money, order.budget)
            return min(
                order.remaining,
                self._simulation_engine.affordable(
                    order.ticker, money, to_decimal(price)
                ),
            )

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

    def _fund_account(self, ticker: str) -> FundAccount:
        account = self.maker_accounts[ticker]
        if not isinstance(account, FundAccount):
            raise TypeError(f"{ticker} não é cota de gestora")
        return account

    def _execute_fund_offer(
        self, order: Order, size: Decimal, price: float, buyer: Order
    ) -> None:
        """A venda da oferta emite as cotas, põe o dinheiro no caixa da gestora e grava a venda
        com o comprador: o dono da ordem contrária, ou ninguém quando é o formador de mercado."""
        if order.action != OrderAction.SELL:
            raise ValueError("A oferta pública só vende")
        account = self._fund_account(order.ticker)
        account.issue(size)
        self._simulation_engine.credit_fund_offer(
            account.client_id, to_decimal(price) * size
        )
        if self.on_fund_offer_sale is not None:
            self.on_fund_offer_sale(
                order.ticker,
                None
                if buyer.client_id == MARKET_MAKER_CLIENT_ID
                else UserManager.get_user_id(buyer.client_id),
                size,
                to_decimal(price),
            )

    def _validate_market_order(self, order: MarketOrder, size: Decimal, price: float):
        if order.client_id not in UNRESERVED_CLIENT_IDS:
            if (
                order.action == OrderAction.SELL
                and self.get_available_position(order.client_id, order.ticker) < size
            ):
                raise InsufficentPositionError()

            if (
                order.action == OrderAction.BUY
                and self._simulation_engine.get_cash(order.client_id)
                < to_decimal(price) * size
            ):
                raise InsufficentCashError()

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

            # Executa a mutação real (buy/sell/reserve/release)
            mutation(position)

            # Remove posição se zerou
            if position.size == 0 and position.reserved == 0:
                del self._positions[client_id][ticker]

            audience, account = self._simulation_engine.audience(client_id)
            position_payload = PositionUpdateEventDTO(
                position=position.to_dto(
                    self._simulation_engine.get_current_price(position)
                ),
                account=account,
            ).to_json()

        for recipient in audience:
            notify(
                event=f"position_update:{ticker}",
                payload=position_payload,
                to=recipient,
            )

    def _execute_buy(self, order: Order, size: Decimal, price: float):
        client_id = order.client_id
        ticker = order.ticker
        money_price = to_decimal(price)
        cost = money_price * size

        if isinstance(order, MarketOrder):
            self._simulation_engine.add_cash(client_id, -cost)

        if isinstance(order, LimitOrder):
            refund = (to_decimal(order.price) - money_price) * size
            self._simulation_engine.add_cash(client_id, refund)

        account = self.maker_accounts.get(ticker)
        if isinstance(account, FundAccount) and client_id == account.client_id:
            # A gestora que compra a própria cota a queima: a cota nunca entra na carteira
            account.burn(size)
            if self.on_fund_buyback is not None:
                self.on_fund_buyback(ticker, size, money_price)
        else:
            self._open_position(client_id, ticker, size, money_price)
            self._simulation_engine.record_settlement(
                client_id, EquityEventType.BUY, ticker, size, money_price
            )

        logger.debug("Compra executada: %sx %s a R$ %s", size, ticker, price)

    def buy_from_fund(
        self, client_id: UUID, ticker: str, size: Decimal, price: Decimal
    ) -> None:
        """A compra direta da preferência: o caixa paga as cotas ao preço da emissão e elas viram posição."""
        cost = price * size
        with self._lock:
            if self._simulation_engine.get_cash(client_id) < cost:
                raise InsufficentCashError()
            self._simulation_engine.add_cash(client_id, -cost)
            self._open_position(client_id, ticker, size, price)

    def _open_position(
        self, client_id: UUID, ticker: str, size: Decimal, price: Decimal
    ) -> None:
        """A compra entra na posição e vira evento de compra na carteira."""
        self._mutate_position(
            client_id=client_id,
            ticker=ticker,
            mutation=lambda p: p.update_buy(price, size),
        )
        self._push_equity_event(client_id, EquityEventType.BUY, ticker, size, price)

    def _execute_sell(self, order: Order, size: Decimal, price: float):
        self._settle_sale(
            order.client_id,
            order.ticker,
            size,
            to_decimal(price),
            release=isinstance(order, LimitOrder),
        )
        logger.debug("Venda executada: %sx %s a R$ %s", size, order.ticker, price)

    def sell_to_fund(
        self, client_id: UUID, ticker: str, size: Decimal, price: Decimal
    ) -> None:
        """A venda direta ao formador de mercado: a posição sai ao preço dado e o caixa recebe."""
        with self._lock:
            self._settle_sale(client_id, ticker, size, price, release=False)

    def _settle_sale(
        self,
        client_id: UUID,
        ticker: str,
        size: Decimal,
        price: Decimal,
        *,
        release: bool,
    ) -> None:
        """A venda entra no caixa, sai da posição e vira ganho realizado e evento de venda.

        Com `release`, a posição vendida estava reservada por uma ordem limite e a reserva cai junto.
        """
        self._simulation_engine.add_cash(client_id, price * size)

        gain = Decimal(0)

        def _sell_mutation(p: Position):
            nonlocal gain
            if release:
                p.release(size)
            # O ganho realizado é o preço de venda menos o custo médio, antes de a posição sair
            gain = (price - p.avg_price) * size
            p.update_sell(size)

        self._mutate_position(
            client_id=client_id,
            ticker=ticker,
            mutation=_sell_mutation,
        )

        self._simulation_engine.record_realized(client_id, "sales_gain", gain)
        EventManager.push_event(
            EquityEventDTO(
                simulation_id=self._simulation_engine.simulation_id,
                portfolio_id=UserManager.get_portfolio_id(client_id),
                event_type=EquityEventType.SELL,
                ticker=ticker,
                quantity=size,
                price=price,
                event_date=self._simulation_engine.current_date,
            )
        )
        self._simulation_engine.record_settlement(
            client_id, EquityEventType.SELL, ticker, size, price
        )
