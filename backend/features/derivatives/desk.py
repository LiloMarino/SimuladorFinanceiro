"""
O livro e o dinheiro das opções e dos contratos futuros de todas as contas da partida.

A conta de uma ordem (`plan_option`, `plan_future`) serve a prévia e a execução. No pregão
a ordem é: na abertura, o ajuste dos eventos corporativos e o corte das chamadas; no
fechamento, os vencimentos, o acerto dos contratos e a garantia refeita.
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING, NamedTuple
from uuid import UUID

from backend.core import repository
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.dto.derivative import (
    DerivativeCallDTO,
    FutureContractOrderDTO,
    OptionOrderDTO,
)
from backend.core.dto.events.derivative import DerivativeEventDTO
from backend.core.enum import (
    CashflowEventType,
    CorporateEventKind,
    DerivativeEventType,
    LeveragedSide,
    OptionKind,
    OrderAction,
)
from backend.core.exceptions import InsufficentCashError
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.money import CENT, cents, to_decimal
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime import notify
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import format_money, next_business_day, required
from backend.core.utils.lazy_dict import LazyDict
from backend.features.derivatives import contracts, series
from backend.features.derivatives.book import (
    ZERO,
    ClosedDerivative,
    DerivativeBook,
    DerivativeState,
    SeriesKey,
    tax_results,
)
from backend.features.derivatives.market import DerivativeMarket
from backend.features.derivatives.pricing import (
    LOT,
    VOLATILITY_SESSIONS,
    former_quotes,
)
from backend.features.derivatives.views import closed_dto
from backend.features.realtime.schemas import (
    DerivativeCallEventDTO,
    DerivativeClosedEventDTO,
)
from backend.features.variable_income.income_tax import ClosedResult
from backend.features.variable_income.quantity import QUANTITY_STEP

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

RULE_OFF_REFUSAL = "As opções e os contratos futuros estão desligados nesta partida."
LOT_REFUSAL = f"As opções são negociadas em lotes de {LOT}."
SERIES_REFUSAL = "Essa série não está à venda hoje."
CONTRACT_REFUSAL = "Esse contrato futuro não está à venda hoje."

# A menor fração que os eventos gravam num valor
MICRO = Decimal("0.000001")


def _share(total: Decimal, closing: Decimal, held: Decimal) -> Decimal:
    """A parte de `total` que sai com `closing`; quem fecha tudo leva o total exato."""
    if closing == abs(held):
        return total
    return (total * closing / abs(held)).quantize(MICRO)


class TradePlan(NamedTuple):
    """A conta de uma ordem: o que encerra, o que abre, o caixa e a garantia."""

    key: SeriesKey
    code: str
    refusal: str | None
    # A falta é de dinheiro, para o erro que a execução levanta
    short_of_cash: bool
    spot: Decimal
    price: Decimal
    mid: Decimal
    # +1 compra, -1 vende
    sign: int
    closing: Decimal
    opening: Decimal
    # O que os negócios movem no caixa: o prêmio da opção, ou o acerto do contrato encerrado
    cash: Decimal
    realized: Decimal | None
    # As calls que a ordem prende e as que solta
    covered: Decimal
    released: Decimal
    guarantee_change: Decimal
    guarantee_after: Decimal
    # O que a posição que fica pede de garantia além da presa
    missing: Decimal
    cash_after: Decimal
    # O que a ordem soma ao dinheiro preso da gestora
    fund_added: Decimal
    state: DerivativeState | None


class DerivativesDesk:
    """As posições em opções e contratos futuros das contas pessoais e de gestoras."""

    def __init__(self, engine: SimulationEngine, lock: threading.RLock):
        self._engine = engine
        self._lock = lock
        self.market = DerivativeMarket(engine)
        self._is_enabled: Callable[[], bool] = lambda: False
        # Por que a conta não opera (com `opening`, por que não abre posição); nulo quando pode
        self._account_rule: Callable[[UUID, bool], str | None] = lambda *_: None
        # Por jogador: a apuração do IR lê o caderno só com o número dele
        self._books: LazyDict[int, DerivativeBook] = LazyDict(self._load)

    def _load(self, player_id: int) -> DerivativeBook:
        return DerivativeBook(
            repository.event.get_derivative_events(
                self._engine.simulation_id, player_id
            )
        )

    def use_rules(
        self,
        is_enabled: Callable[[], bool],
        account_rule: Callable[[UUID, bool], str | None],
    ) -> None:
        """A regra da sala e a de cada conta vêm de quem conhece a partida e os tipos de conta."""
        self._is_enabled = is_enabled
        self._account_rule = account_rule

    @property
    def enabled(self) -> bool:
        return self._is_enabled()

    def forget(self, client_id: UUID) -> None:
        """A próxima leitura da conta vem do banco."""
        player = UserManager.get_player(client_id)
        if player is not None:
            with self._lock:
                self._books.pop(player.id, None)

    def book(self, client_id: UUID) -> DerivativeBook:
        with self._lock:
            if not self.enabled:
                return DerivativeBook()
            return self._books[UserManager.get_player_id(client_id)]

    def player_book(self, player_id: int) -> DerivativeBook:
        """O livro da carteira de um jogador; vazio sem derivativos na partida."""
        with self._lock:
            return self._books[player_id] if self.enabled else DerivativeBook()

    # =========================
    # O que a conta tem
    # =========================

    def position_value(
        self, state: DerivativeState, price: Decimal | None = None
    ) -> Decimal:
        """O que a posição vale hoje: a opção, o preço dela; o contrato, o que falta acertar."""
        if price is None:
            price = self.market.mid_price(state.key, self._last_price(state))
        if state.key.contract is None:
            return cents(price * state.quantity)
        return cents((price * state.quantity - state.mark) * state.key.multiplier)

    def _last_price(self, state: DerivativeState) -> Decimal:
        """O preço de quando não há cotação na data: o do último acerto, ou o de entrada."""
        if state.key.contract is None or not state.quantity:
            return state.entry_price
        return state.mark / state.quantity

    def value_at(
        self, state: DerivativeState, day: date, spot: Decimal | None
    ) -> Decimal:
        """O que a posição valia no pregão `day`, com a ação a `spot`; o contrato, já acertado."""
        price = self._last_price(state)
        if state.key.contract is None and spot is not None:
            price = self.market.price_at(state.key, spot, day)
        return self.position_value(state, price)

    def value(self, client_id: UUID) -> Decimal:
        """A opção comprada soma, a vendida desconta e o contrato futuro soma o que falta acertar."""
        with self._lock:
            states = self.book(client_id).positions.values()
            return sum((self.position_value(s) for s in states), ZERO)

    def owned_value(self, client_id: UUID) -> Decimal:
        """O que a conta possui: o valor das posições que somam e a garantia delas. A opção vendida é dívida e fica de fora."""
        with self._lock:
            states = self.book(client_id).positions.values()
            held = sum((max(self.position_value(s), ZERO) for s in states), ZERO)
            return held + self.guarantee(client_id)

    def guarantee(self, client_id: UUID) -> Decimal:
        with self._lock:
            states = self.book(client_id).positions.values()
            return sum((s.guarantee for s in states), ZERO)

    def exposure(self, client_id: UUID) -> Decimal:
        """O dinheiro preso da gestora: a garantia e o que ela pagou pelas opções compradas."""
        with self._lock:
            states = self.book(client_id).positions.values()
            paid = sum(
                (s.cost for s in states if s.key.contract is None and s.quantity > 0),
                ZERO,
            )
            return cents(self.guarantee(client_id) + paid)

    def covering(self, client_id: UUID, ticker: str) -> Decimal:
        """As ações presas nas opções de compra vendidas da conta."""
        with self._lock:
            states = self.book(client_id).positions.values()
            return sum((s.covered for s in states if s.key.ticker == ticker), ZERO)

    def shares(self, client_id: UUID, ticker: str) -> tuple[Decimal, Decimal]:
        """As ações à vista da conta e quantas estão livres; a posição com margem fica fora."""
        position = self._engine.broker.get_positions(client_id).get(ticker)
        if position is None or position.size <= 0:
            return ZERO, ZERO
        if self._engine.leverage.side(client_id, ticker) is LeveragedSide.MARGIN:
            return ZERO, ZERO
        return position.size, position.free

    def tax_results(self, player_id: int) -> list[ClosedResult]:
        with self._lock:
            return tax_results(self._books[player_id].events) if self.enabled else []

    def closed(self, client_id: UUID) -> list[ClosedDerivative]:
        with self._lock:
            return list(self.book(client_id).closed)

    def calls(self, client_id: UUID) -> list[DerivativeCallDTO]:
        """As chamadas de garantia em aberto, uma por posição."""
        with self._lock:
            return [
                self._call_dto(state)
                for state in self.book(client_id).positions.values()
                if state.shortfall > 0
            ]

    @staticmethod
    def _call_dto(state: DerivativeState) -> DerivativeCallDTO:
        return DerivativeCallDTO(
            code=state.code,
            contract=state.key.contract,
            ticker=state.key.ticker,
            kind=state.key.kind,
            amount=state.shortfall,
            deadline=next_business_day(required(state.called_on)),
        )

    # =========================
    # A conta da ordem
    # =========================

    def plan_option(self, client_id: UUID, order: OptionOrderDTO) -> TradePlan:
        with self._lock:
            key = SeriesKey.option(order.ticker, order.kind, order.expiry, order.strike)
            state = self.book(client_id).positions.get(key)
            held = state.quantity if state else ZERO
            sign, closing, opening = self._split(held, order.action, order.quantity)
            spot = self.market.spot(order.ticker)
            refusal = self._account_refusal(client_id, opening)
            if refusal is None:
                refusal = self._series_refusal(key, state, spot)
            if refusal is None and order.quantity % LOT and order.quantity != abs(held):
                refusal = LOT_REFUSAL

            spot = spot or ZERO
            mid = price = ZERO
            if spot > 0 and order.expiry > self.market.today:
                mid = self.market.option_price(
                    order.ticker, order.kind, order.strike, order.expiry, spot
                )
                bid, ask = former_quotes(mid)
                price = ask if sign > 0 else bid

            naked = state.naked if state else ZERO
            released = ZERO
            if closing and held < 0:
                released = closing - min(closing, naked)
            covered = ZERO
            if sign < 0 and order.kind is OptionKind.CALL and opening:
                _, free = self.shares(client_id, order.ticker)
                covered = opening if free >= opening else ZERO
            covered_after = (state.covered if state else ZERO) - released + covered
            naked_after = max(-(held + sign * order.quantity) - covered_after, ZERO)
            guarantee = state.guarantee if state else ZERO
            required_after = cents(naked_after * self.market.naked_guarantee(mid, spot))
            change = required_after - guarantee
            # Quem só reduz a posição nunca precisa pôr mais garantia
            if change > 0 and not opening:
                change = ZERO

            premium = cents(-sign * price * order.quantity)
            realized = None
            if closing and state:
                direction = 1 if held > 0 else -1
                realized = cents((price - state.entry_price) * closing * direction)
            cash = self._engine.get_cash(client_id)
            cash_after = cash + premium - change
            short_of_cash = False
            if refusal is None and cash_after < 0 and cash_after < cash:
                refusal = f"Faltam {format_money(-cash_after)} no caixa."
                short_of_cash = True

            added = cents(price * opening) if sign > 0 else max(change, ZERO)
            if refusal is None and opening:
                refusal = self._fund_refusal(client_id, added)

            code = (
                state.code
                if state
                else series.option_code(
                    order.ticker, order.kind, order.expiry, order.strike
                )
            )
            return TradePlan(
                key=key,
                code=code,
                refusal=refusal,
                short_of_cash=short_of_cash,
                spot=spot,
                price=price,
                mid=mid,
                sign=sign,
                closing=closing,
                opening=opening,
                cash=premium,
                realized=realized,
                covered=covered,
                released=released,
                guarantee_change=change,
                guarantee_after=guarantee + change,
                missing=max(required_after - guarantee - change, ZERO),
                cash_after=cash_after,
                fund_added=added if opening else ZERO,
                state=state,
            )

    def plan_future(self, client_id: UUID, order: FutureContractOrderDTO) -> TradePlan:
        with self._lock:
            key = SeriesKey.future(order.contract, order.expiry)
            state = self.book(client_id).positions.get(key)
            held = state.quantity if state else ZERO
            sign, closing, opening = self._split(held, order.action, order.quantity)
            spot = self.market.future_spot(order.contract)
            refusal = self._account_refusal(client_id, opening)
            offered = (
                spot is not None
                and order.expiry > self.market.today
                and (
                    state is not None
                    or order.expiry in self.market.future_expiries(order.contract)
                )
            )
            if refusal is None and not offered:
                refusal = CONTRACT_REFUSAL
            if refusal is None and order.quantity % 1:
                refusal = "Contrato futuro se negocia em unidades inteiras."

            mid = self.market.future_price(order.contract, order.expiry) or ZERO
            price = mid + sign * contracts.PRICE_STEPS[order.contract]
            multiplier = key.multiplier
            guarantee = state.guarantee if state else ZERO
            required_after = cents(
                contracts.MARGIN_SHARE
                * abs(held + sign * order.quantity)
                * mid
                * multiplier
            )
            change = required_after - guarantee
            if change > 0 and not opening:
                change = ZERO

            traded = ZERO
            realized = None
            if closing and state:
                direction = 1 if held > 0 else -1
                marked = state.mark / state.quantity
                traded = cents((price - marked) * closing * direction * multiplier)
                realized = cents(
                    (price - state.entry_price) * closing * direction * multiplier
                )
            cash = self._engine.get_cash(client_id)
            cash_after = cash + traded - change
            short_of_cash = False
            # Fechar sempre passa; a perda que o caixa não cobre segue a regra do acerto
            if refusal is None and opening and cash_after < 0:
                refusal = f"Faltam {format_money(-cash_after)} no caixa."
                short_of_cash = True
            added = max(change, ZERO)
            if refusal is None and opening:
                refusal = self._fund_refusal(client_id, added)

            return TradePlan(
                key=key,
                code=state.code
                if state
                else contracts.future_code(order.contract, order.expiry),
                refusal=refusal,
                short_of_cash=short_of_cash,
                spot=spot or ZERO,
                price=price,
                mid=mid,
                sign=sign,
                closing=closing,
                opening=opening,
                cash=traded,
                realized=realized,
                covered=ZERO,
                released=ZERO,
                guarantee_change=change,
                guarantee_after=guarantee + change,
                missing=max(required_after - guarantee - change, ZERO),
                cash_after=cash_after,
                fund_added=added if opening else ZERO,
                state=state,
            )

    @staticmethod
    def _split(
        held: Decimal, action: OrderAction, quantity: Decimal
    ) -> tuple[int, Decimal, Decimal]:
        """A ordem contra a posição primeiro encerra o que há do outro lado; o resto abre."""
        sign = 1 if action is OrderAction.BUY else -1
        closing = min(quantity, abs(held)) if held * sign < 0 else ZERO
        return sign, closing, quantity - closing

    def _account_refusal(self, client_id: UUID, opening: Decimal) -> str | None:
        if not self.enabled:
            return RULE_OFF_REFUSAL
        return self._account_rule(client_id, opening > 0)

    def _series_refusal(
        self, key: SeriesKey, state: DerivativeState | None, spot: Decimal | None
    ) -> str | None:
        """A série à venda é a da tabela de hoje; a que a conta já tem segue negociável."""
        ticker, strike = required(key.ticker), required(key.strike)
        if spot is None or key.expiry <= self.market.today:
            return SERIES_REFUSAL
        if state is not None:
            return None
        if refusal := self.stock_refusal(ticker):
            return refusal
        offered = key.expiry in self.market.option_expiries() and any(
            strike == listed for _, listed in series.strikes(spot)
        )
        return None if offered else SERIES_REFUSAL

    def stock_refusal(self, ticker: str) -> str | None:
        """Por que a ação não tem opções."""
        if not self.market.has_options(ticker):
            return "Só ações e fundos de índice (ETF) têm opções."
        if missing := self.market.missing_sessions(ticker):
            return (
                f"{ticker} ainda não tem opções: faltam {missing} dos "
                f"{VOLATILITY_SESSIONS} pregões de histórico."
            )
        return None

    def _fund_refusal(self, client_id: UUID, added: Decimal) -> str | None:
        exposure = self._engine.fund_exposure(client_id)
        if exposure is None:
            return None
        return exposure.block or exposure.refusal(added)

    # =========================
    # Ordens
    # =========================

    def trade_option(self, client_id: UUID, order: OptionOrderDTO) -> None:
        with self._lock:
            self._execute(client_id, self.plan_option(client_id, order))

    def trade_future(self, client_id: UUID, order: FutureContractOrderDTO) -> None:
        with self._lock:
            self._execute(client_id, self.plan_future(client_id, order))

    def _execute(self, client_id: UUID, plan: TradePlan) -> None:
        if plan.refusal is not None:
            if plan.short_of_cash:
                raise InsufficentCashError(plan.refusal)
            raise UnprocessableEntityError(plan.refusal)
        ticker = plan.key.ticker
        option = plan.key.contract is None
        state = plan.state
        held, cost, mark, guarantee, shortfall = (
            (state.quantity, state.cost, state.mark, state.guarantee, state.shortfall)
            if state
            else (ZERO, ZERO, ZERO, ZERO, ZERO)
        )
        # A chamada em aberto é refeita com a posição que fica
        left = plan.missing if shortfall else ZERO

        if plan.guarantee_change < 0:
            self._release(client_id, plan.code, -plan.guarantee_change)
        if option:
            if plan.cash:
                kind = (
                    CashflowEventType.OPTION_BUY
                    if plan.cash < 0
                    else CashflowEventType.OPTION_SELL
                )
                self._move(client_id, plan.code, plan.cash, kind, ticker)
        elif plan.cash > 0:
            self._move(client_id, plan.code, plan.cash, CashflowEventType.FUTURE_GAIN)
        elif plan.cash < 0:
            guarantee_left = guarantee + min(plan.guarantee_change, ZERO)
            released, _ = self._charge(
                client_id,
                plan.code,
                -plan.cash,
                CashflowEventType.FUTURE_LOSS,
                guarantee=guarantee_left,
            )
            plan = plan._replace(guarantee_change=plan.guarantee_change - released)
        if plan.guarantee_change > 0:
            self._lock_guarantee(client_id, plan.code, plan.guarantee_change)

        event_type = (
            DerivativeEventType.OPTION_TRADE
            if option
            else DerivativeEventType.FUTURE_TRADE
        )
        # A garantia e a chamada vão no último evento da ordem
        legs: list[dict] = []
        if plan.closing:
            signed = plan.closing * plan.sign
            legs.append(
                {
                    "quantity": signed,
                    "covered": -plan.released,
                    "cost": -_share(cost, plan.closing, held),
                    "mark": ZERO if option else -_share(mark, plan.closing, held),
                    "result": plan.realized,
                }
            )
        if plan.opening:
            signed = plan.opening * plan.sign
            legs.append(
                {
                    "quantity": signed,
                    "covered": plan.covered,
                    "cost": (plan.price * signed).quantize(MICRO),
                    "mark": ZERO if option else plan.price * signed,
                }
            )
        legs[-1]["guarantee"] = plan.guarantee_change
        legs[-1]["shortfall"] = left - shortfall
        for leg in legs:
            self._record(
                client_id, plan.key, plan.code, event_type, price=plan.price, **leg
            )
        if plan.realized is not None:
            # O contrato futuro já realizou os acertos de cada dia: resta o de hoje
            self._engine.record_realized(
                client_id, "sales_gain", plan.realized if option else plan.cash
            )
        if ticker is not None:
            self._sync_covering(client_id, ticker)

    # =========================
    # Dinheiro e eventos
    # =========================

    def _move(
        self,
        client_id: UUID,
        code: str,
        delta: Decimal,
        kind: CashflowEventType,
        ticker: str | None = None,
    ) -> None:
        self._engine.move_derivative_cash(client_id, delta, kind, code, ticker)

    def _lock_guarantee(self, client_id: UUID, code: str, amount: Decimal) -> None:
        self._move(
            client_id, code, -amount, CashflowEventType.DERIVATIVE_GUARANTEE_LOCK
        )

    def _release(self, client_id: UUID, code: str, amount: Decimal) -> None:
        if amount:
            self._move(
                client_id, code, amount, CashflowEventType.DERIVATIVE_GUARANTEE_RELEASE
            )

    def _charge(
        self,
        client_id: UUID,
        code: str,
        amount: Decimal,
        kind: CashflowEventType,
        ticker: str | None = None,
        *,
        guarantee: Decimal = ZERO,
    ) -> tuple[Decimal, Decimal]:
        """
        O débito que o jogo faz: a renda fixa cobre o caixa, depois a garantia da posição, e
        o que passar deixa o caixa negativo. Devolve a garantia usada e o que ficou sem
        cobertura.
        """
        self._engine.cover_before_debit(client_id, amount, kind)
        missing = amount - max(self._engine.get_cash(client_id), ZERO)
        released = max(min(guarantee, missing), ZERO)
        self._release(client_id, code, released)
        unpaid = max(amount - max(self._engine.get_cash(client_id), ZERO), ZERO)
        self._move(client_id, code, -amount, kind, ticker)
        return released, unpaid

    def _record(
        self,
        client_id: UUID,
        key: SeriesKey,
        code: str,
        event_type: DerivativeEventType,
        *,
        quantity: Decimal = ZERO,
        covered: Decimal = ZERO,
        cost: Decimal = ZERO,
        mark: Decimal = ZERO,
        guarantee: Decimal = ZERO,
        shortfall: Decimal = ZERO,
        price: Decimal = ZERO,
        result: Decimal | None = None,
    ) -> None:
        # O livro é carregado antes de o evento entrar na fila de gravação
        book = self.book(client_id)
        event = DerivativeEventDTO(
            simulation_id=self._engine.simulation_id,
            player_id=UserManager.get_player_id(client_id),
            event_date=self.market.today,
            event_type=event_type,
            ticker=key.ticker,
            option_kind=key.kind,
            contract=key.contract,
            expiry=key.expiry,
            strike=key.strike,
            code=code,
            quantity=quantity,
            covered=covered,
            cost=cost,
            mark=mark,
            guarantee=guarantee,
            shortfall=shortfall,
            price=price,
            result=result or ZERO,
        )
        EventManager.push_event(event)
        book.apply(event)

    def _sync_covering(self, client_id: UUID, ticker: str) -> None:
        self._engine.broker.set_covering(
            client_id, ticker, self.covering(client_id, ticker)
        )

    # =========================
    # Encerramento pelo jogo
    # =========================

    def _close_out(
        self,
        client_id: UUID,
        state: DerivativeState,
        price: Decimal,
        event_type: DerivativeEventType,
    ) -> None:
        """
        Encerra a posição inteira. Na opção vencida `price` é o da ação; no contrato e no
        fechamento forçado, o preço da unidade encerrada.
        """
        key = state.key
        quantity, covered, cost, mark, guarantee, shortfall = (
            state.quantity,
            state.covered,
            state.cost,
            state.mark,
            state.guarantee,
            state.shortfall,
        )
        expired = event_type in (
            DerivativeEventType.OPTION_EXPIRY,
            DerivativeEventType.FUTURE_EXPIRY,
        )
        self._release(client_id, state.code, guarantee)
        if key.contract is None:
            unit = price
            if expired:
                sign = 1 if required(key.kind) is OptionKind.CALL else -1
                unit = max(sign * (price - required(key.strike)), ZERO)
            cash = cents(unit * quantity)
            gain_kind = (
                CashflowEventType.OPTION_EXPIRY_RECEIVED
                if expired
                else CashflowEventType.OPTION_SELL
            )
            loss_kind = (
                CashflowEventType.OPTION_EXPIRY_PAID
                if expired
                else CashflowEventType.OPTION_BUY_FORCED
            )
            result = cents(cash - cost)
            ticker = key.ticker
        else:
            cash = cents((price * quantity - mark) * key.multiplier)
            gain_kind, loss_kind = (
                CashflowEventType.FUTURE_GAIN,
                CashflowEventType.FUTURE_LOSS,
            )
            result = cents((price * quantity - cost) * key.multiplier)
            ticker = None
        if cash > 0:
            self._move(client_id, state.code, cash, gain_kind, ticker)
        elif cash < 0:
            self._charge(client_id, state.code, -cash, loss_kind, ticker)
        self._record(
            client_id,
            key,
            state.code,
            event_type,
            quantity=-quantity,
            covered=-covered,
            cost=-cost,
            mark=-mark,
            guarantee=-guarantee,
            shortfall=-shortfall,
            price=price,
            result=result,
        )
        # O contrato futuro já realizou os acertos de cada dia: resta o de hoje
        self._engine.record_realized(
            client_id, "sales_gain", result if key.contract is None else cash
        )
        if key.ticker is not None:
            self._sync_covering(client_id, key.ticker)
        self._notify_closed(client_id, self.book(client_id).closed[-1])

    def force_close(
        self, client_id: UUID, state: DerivativeState, *, opening: bool = False
    ) -> None:
        """Fecha a posição inteira ao preço do formador: comprada vende, vendida recompra."""
        mid = self.market.mid_price(state.key, self._last_price(state), opening=opening)
        long = state.quantity > 0
        if state.key.contract is None:
            bid, ask = former_quotes(mid)
            price = bid if long else ask
            event_type = DerivativeEventType.OPTION_FORCED_CLOSE
        else:
            step = contracts.PRICE_STEPS[state.key.contract]
            price = mid - step if long else mid + step
            event_type = DerivativeEventType.FUTURE_FORCED_CLOSE
        self._close_out(client_id, state, price, event_type)

    def close_all(self, client_id: UUID) -> None:
        """Liquida tudo o que a conta tem em opções e contratos."""
        with self._lock:
            for state in list(self.book(client_id).positions.values()):
                self.force_close(client_id, state)

    def close_opposing(self, source: UUID, target: UUID) -> None:
        """Fecha na origem, ao preço do formador, a série em que o destino está do lado oposto."""
        with self._lock:
            for state in list(self.book(source).positions.values()):
                other = self.book(target).positions.get(state.key)
                if other is not None and other.quantity * state.quantity < 0:
                    self.force_close(source, state)

    def transfer(self, source: UUID, target: UUID) -> None:
        """Leva as posições de uma conta a outra pelo mesmo valor, com as ações já no destino."""
        with self._lock:
            for state in list(self.book(source).positions.values()):
                moved = {
                    name: getattr(state, name)
                    for name in (
                        "quantity",
                        "covered",
                        "cost",
                        "mark",
                        "guarantee",
                        "shortfall",
                    )
                }
                key, code = state.key, state.code
                for client_id, sign in ((source, -1), (target, 1)):
                    self._record(
                        client_id,
                        key,
                        code,
                        DerivativeEventType.TRANSFER,
                        **{name: sign * value for name, value in moved.items()},
                    )
                if key.ticker is not None:
                    self._sync_covering(source, key.ticker)
                    self._sync_covering(target, key.ticker)

    # =========================
    # Pregão
    # =========================

    def apply_corporate_events(
        self,
        events: list[CorporateEventDTO],
        tickers: dict[int, str],
        client_ids: list[UUID],
    ) -> None:
        """
        Ajusta as séries como a bolsa: o desdobramento divide o preço combinado e multiplica
        a quantidade; o provento em dinheiro tira o valor por ação do preço combinado.
        """
        if not self.enabled:
            return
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
                for client_id in client_ids:
                    self._adjust(client_id, ticker, event)

    def _adjust(self, client_id: UUID, ticker: str, event: CorporateEventDTO) -> None:
        states = [
            s for s in self.book(client_id).positions.values() if s.key.ticker == ticker
        ]
        if not states:
            return
        value = to_decimal(event.value)
        split = event.kind is CorporateEventKind.SPLIT
        moves: list[tuple[SeriesKey, str, dict[str, Decimal]]] = []
        arrivals: list[tuple[SeriesKey, str, dict[str, Decimal]]] = []
        for state in states:
            strike = required(state.key.strike)
            strike = strike / value if split else max(strike - value, CENT)
            key = state.key._replace(strike=strike.quantize(MICRO))
            old = {
                name: getattr(state, name)
                for name in ("quantity", "covered", "cost", "guarantee", "shortfall")
            }
            new = dict(old)
            if split:
                new["quantity"] = (old["quantity"] * value).quantize(QUANTITY_STEP)
                # As ações presas são inteiras, como as da carteira depois do evento
                new["covered"] = (old["covered"] * value).to_integral_value(ROUND_DOWN)
            if key != state.key or new != old:
                moves.append((state.key, state.code, old))
                arrivals.append((key, state.code, new))
        # Todas saem antes de qualquer uma chegar: o preço novo de uma pode ser o antigo de outra
        for key, code, amounts in moves:
            self._record(
                client_id,
                key,
                code,
                DerivativeEventType.OPTION_ADJUSTMENT,
                **{name: -amount for name, amount in amounts.items()},
            )
        for key, code, amounts in arrivals:
            self._record(
                client_id,
                key,
                code,
                DerivativeEventType.OPTION_ADJUSTMENT,
                **amounts,
            )
        self._sync_covering(client_id, ticker)

    def cut_calls(self, client_ids: list[UUID]) -> None:
        """
        Na abertura, a posição com chamada em aberto recebe o que falta se o caixa e a renda
        fixa cobrem; senão fecha inteira.
        """
        if not self.enabled:
            return
        with self._lock:
            for client_id in client_ids:
                called = [
                    s
                    for s in self.book(client_id).positions.values()
                    if s.shortfall > 0
                ]
                for state in called:
                    self._cut(client_id, state)

    def _cut(self, client_id: UUID, state: DerivativeState) -> None:
        price = self.market.mid_price(state.key, self._last_price(state), opening=True)
        need = self._required_guarantee(state, price, opening=True) - state.guarantee
        wanted = max(need, ZERO)
        if self._engine.get_cash(client_id) < 0:
            wanted = max(wanted, CENT)
        self._engine.cover_before_debit(
            client_id, wanted, CashflowEventType.DERIVATIVE_GUARANTEE_LOCK
        )
        cash = self._engine.get_cash(client_id)
        if cash < 0 or cash < need:
            self.force_close(client_id, state, opening=True)
            return
        if need > 0:
            self._lock_guarantee(client_id, state.code, need)
        else:
            self._release(client_id, state.code, -need)
        self._record(
            client_id,
            state.key,
            state.code,
            DerivativeEventType.GUARANTEE,
            guarantee=need,
            shortfall=-state.shortfall,
        )

    def close_day(self, client_ids: list[UUID]) -> None:
        """Depois do fechamento: vencimentos, acerto dos contratos e a garantia refeita."""
        if not self.enabled:
            return
        with self._lock:
            for client_id in client_ids:
                if not self.book(client_id).positions:
                    continue
                for state in list(self.book(client_id).positions.values()):
                    self._expire(client_id, state)
                unpaid: dict[SeriesKey, Decimal] = {}
                for state in list(self.book(client_id).positions.values()):
                    if state.key.contract is not None:
                        unpaid[state.key] = self._settle(client_id, state)
                for state in list(self.book(client_id).positions.values()):
                    self._refresh_guarantee(
                        client_id, state, unpaid.get(state.key, ZERO)
                    )

    def _expire(self, client_id: UUID, state: DerivativeState) -> None:
        key = state.key
        due = key.expiry <= self.market.today
        if key.contract is None:
            ticker = required(key.ticker)
            if not due and not self.market.delisted(ticker):
                return
            price = self.market.spot(ticker) or required(key.strike)
            event_type = DerivativeEventType.OPTION_EXPIRY
        else:
            if not due:
                return
            quoted = self.market.future_price(key.contract, key.expiry)
            price = self._last_price(state) if quoted is None else quoted
            event_type = DerivativeEventType.FUTURE_EXPIRY
        self._close_out(client_id, state, price, event_type)

    def _settle(self, client_id: UUID, state: DerivativeState) -> Decimal:
        """O acerto do dia do contrato; devolve a perda que ficou sem cobertura."""
        contract = required(state.key.contract)
        price = self.market.future_price(contract, state.key.expiry)
        if price is None:
            return ZERO
        change = price * state.quantity - state.mark
        cash = cents(change * state.key.multiplier)
        released = unpaid = ZERO
        if cash > 0:
            self._move(client_id, state.code, cash, CashflowEventType.FUTURE_GAIN)
        elif cash < 0:
            released, unpaid = self._charge(
                client_id,
                state.code,
                -cash,
                CashflowEventType.FUTURE_LOSS,
                guarantee=state.guarantee,
            )
        self._record(
            client_id,
            state.key,
            state.code,
            DerivativeEventType.FUTURE_SETTLEMENT,
            mark=change,
            guarantee=-released,
            price=price,
            result=cash,
        )
        self._engine.record_realized(client_id, "sales_gain", cash)
        return unpaid

    def _required_guarantee(
        self, state: DerivativeState, price: Decimal, *, opening: bool = False
    ) -> Decimal:
        if not state.naked:
            return ZERO
        if state.key.contract is not None:
            return cents(
                contracts.MARGIN_SHARE * state.naked * price * state.key.multiplier
            )
        spot = self.market.spot(required(state.key.ticker), opening=opening) or ZERO
        return cents(state.naked * self.market.naked_guarantee(price, spot))

    def _refresh_guarantee(
        self, client_id: UUID, state: DerivativeState, unpaid: Decimal
    ) -> None:
        price = self.market.mid_price(state.key, self._last_price(state))
        difference = self._required_guarantee(state, price) - state.guarantee
        locked = missing = ZERO
        if difference < 0:
            self._release(client_id, state.code, -difference)
            locked = difference
        elif difference > 0:
            self._engine.cover_before_debit(
                client_id, difference, CashflowEventType.DERIVATIVE_GUARANTEE_LOCK
            )
            locked = min(max(self._engine.get_cash(client_id), ZERO), difference)
            if locked:
                self._lock_guarantee(client_id, state.code, locked)
            missing = difference - locked
        # A perda do acerto que o caixa não cobriu entra na chamada da posição
        missing += min(unpaid, max(-self._engine.get_cash(client_id), ZERO))
        if not locked and missing == state.shortfall:
            return
        self._record(
            client_id,
            state.key,
            state.code,
            DerivativeEventType.CALL if missing else DerivativeEventType.GUARANTEE,
            guarantee=locked,
            shortfall=missing - state.shortfall,
        )
        if missing:
            self._notify_call(client_id, state)

    # =========================
    # Avisos
    # =========================

    def _notify_closed(self, client_id: UUID, closed: ClosedDerivative) -> None:
        audience, account = self._engine.audience(client_id)
        payload = DerivativeClosedEventDTO(
            closed=closed_dto(closed), account=account
        ).to_json()
        for recipient in audience:
            notify("derivative_closed", payload, to=recipient)

    def _notify_call(self, client_id: UUID, state: DerivativeState) -> None:
        audience, account = self._engine.audience(client_id)
        payload = DerivativeCallEventDTO(
            call=self._call_dto(state), account=account
        ).to_json()
        for recipient in audience:
            notify("derivative_call", payload, to=recipient)
