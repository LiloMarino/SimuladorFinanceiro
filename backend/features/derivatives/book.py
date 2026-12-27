"""O livro das opções e dos contratos futuros de uma conta, refeito dos eventos dela."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from itertools import groupby
from operator import attrgetter
from typing import NamedTuple

from backend.core.dto.events.derivative import DerivativeEventDTO
from backend.core.enum import DerivativeEventType, FutureContract, OptionKind
from backend.features.derivatives.contracts import MULTIPLIERS
from backend.features.variable_income.income_tax import ClosedResult

ZERO = Decimal(0)

# Os negócios, que casam entre si no mesmo dia; o vencimento encerra pelo valor final
_TRADE_TYPES = frozenset(
    {
        DerivativeEventType.OPTION_TRADE,
        DerivativeEventType.FUTURE_TRADE,
        DerivativeEventType.OPTION_FORCED_CLOSE,
        DerivativeEventType.FUTURE_FORCED_CLOSE,
    }
)
_EXPIRY_TYPES = frozenset(
    {DerivativeEventType.OPTION_EXPIRY, DerivativeEventType.FUTURE_EXPIRY}
)
_FORCED_TYPES = frozenset(
    {
        DerivativeEventType.OPTION_FORCED_CLOSE,
        DerivativeEventType.FUTURE_FORCED_CLOSE,
    }
)
# Os eventos que levam a posição de uma série ou de uma conta a outra pelo mesmo valor
_MOVE_TYPES = frozenset(
    {DerivativeEventType.OPTION_ADJUSTMENT, DerivativeEventType.TRANSFER}
)


class SeriesKey(NamedTuple):
    """A identidade de uma série de opções (ação) ou de um vencimento de futuro (contrato)."""

    ticker: str | None
    kind: OptionKind | None
    contract: FutureContract | None
    expiry: date
    strike: Decimal | None

    @classmethod
    def option(
        cls, ticker: str, kind: OptionKind, expiry: date, strike: Decimal
    ) -> "SeriesKey":
        return cls(ticker, kind, None, expiry, strike)

    @classmethod
    def future(cls, contract: FutureContract, expiry: date) -> "SeriesKey":
        return cls(None, None, contract, expiry, None)

    @classmethod
    def of(cls, event: DerivativeEventDTO) -> "SeriesKey":
        return cls(
            event.ticker,
            event.option_kind,
            event.contract,
            event.expiry,
            event.strike,
        )

    @property
    def multiplier(self) -> Decimal:
        return Decimal(1) if self.contract is None else MULTIPLIERS[self.contract]


@dataclass
class DerivativeState:
    """A posição aberta numa série; as quantias somam as variações dos eventos dela."""

    key: SeriesKey
    code: str
    opened_on: date
    # O índice do evento que abriu a posição
    opened_at: int
    quantity: Decimal = ZERO
    covered: Decimal = ZERO
    cost: Decimal = ZERO
    mark: Decimal = ZERO
    guarantee: Decimal = ZERO
    shortfall: Decimal = ZERO
    # O pregão em que a chamada em aberto abriu
    called_on: date | None = None

    @property
    def naked(self) -> Decimal:
        """O que pede garantia: a opção vendida sem ações presas, ou o contrato futuro."""
        if self.key.contract is not None:
            return abs(self.quantity)
        return max(-self.quantity - self.covered, ZERO)

    @property
    def entry_price(self) -> Decimal:
        return self.cost / self.quantity if self.quantity else ZERO

    @property
    def closed(self) -> bool:
        return not (
            self.quantity
            or self.covered
            or self.cost
            or self.mark
            or self.guarantee
            or self.shortfall
        )


class ClosedDerivative(NamedTuple):
    """Um encerramento, inteiro ou em parte, com a conta dele."""

    key: SeriesKey
    code: str
    closed_on: date
    reason: DerivativeEventType
    # A posição encerrada era comprada
    bought: bool
    quantity: Decimal
    entry_price: Decimal
    # O preço de saída; no vencimento, o preço à vista
    price: Decimal
    result: Decimal
    # O jogo fechou porque o caixa não cobria a garantia pedida na chamada
    margin_cut: bool = False
    # As ações presas à call vendida que o encerramento soltou
    covered: Decimal = ZERO


class DerivativeBook:
    """As posições, os encerramentos e os eventos de uma conta."""

    def __init__(self, events: Iterable[DerivativeEventDTO] = ()):
        self.events: list[DerivativeEventDTO] = []
        self.positions: dict[SeriesKey, DerivativeState] = {}
        self.closed: list[ClosedDerivative] = []
        for event in events:
            self.apply(event)

    def apply(self, event: DerivativeEventDTO) -> None:
        key = SeriesKey.of(event)
        state = self.positions.get(key)
        if state is None:
            state = DerivativeState(key, event.code, event.event_date, len(self.events))
            self.positions[key] = state
        elif not state.quantity and event.quantity:
            state.opened_on, state.opened_at = event.event_date, len(self.events)
        previous = state.quantity
        self.events.append(event)

        state.quantity += event.quantity
        state.covered += event.covered
        state.cost += event.cost
        state.mark += event.mark
        state.guarantee += event.guarantee
        state.shortfall += event.shortfall
        if not state.shortfall:
            state.called_on = None
        elif state.called_on is None:
            state.called_on = event.event_date

        if event.event_type not in _MOVE_TYPES and previous * event.quantity < 0:
            quantity = abs(event.quantity)
            self.closed.append(
                ClosedDerivative(
                    key=key,
                    code=event.code,
                    closed_on=event.event_date,
                    reason=event.event_type,
                    bought=previous > 0,
                    quantity=quantity,
                    entry_price=abs(event.cost) / quantity,
                    price=event.price,
                    result=event.result,
                    # O fechamento que zera uma chamada em aberto é o corte dela
                    margin_cut=event.event_type in _FORCED_TYPES
                    and event.shortfall < 0,
                    covered=abs(event.covered),
                )
            )
        if state.closed:
            del self.positions[key]

    def settlements(self, state: DerivativeState) -> list[tuple[date, Decimal]]:
        """O acerto em reais de cada pregão do contrato futuro, desde a abertura da posição."""
        days: dict[date, Decimal] = {}
        for event in self.events[state.opened_at :]:
            if SeriesKey.of(event) != state.key or event.event_type in _MOVE_TYPES:
                continue
            if event.event_type in (
                DerivativeEventType.GUARANTEE,
                DerivativeEventType.CALL,
            ):
                continue
            cash = event.mark - event.quantity * event.price
            # O negócio que só abre não acerta nada
            if (
                not cash
                and event.event_type is not DerivativeEventType.FUTURE_SETTLEMENT
            ):
                continue
            days[event.event_date] = (
                days.get(event.event_date, ZERO) + cash * state.key.multiplier
            )
        return sorted(days.items())


def _intrinsic(event: DerivativeEventDTO) -> Decimal:
    """O valor da unidade no vencimento: o do contrato futuro é o preço à vista."""
    if event.option_kind is None or event.strike is None:
        return event.price
    sign = 1 if event.option_kind is OptionKind.CALL else -1
    return max(sign * (event.price - event.strike), ZERO)


def _apply_leg(
    held: dict[SeriesKey, tuple[Decimal, Decimal]],
    key: SeriesKey,
    quantity: Decimal,
    price: Decimal,
) -> Decimal | None:
    """Leva o negócio ao custo médio fiscal da série; devolve o resultado do que ele encerrou."""
    position, cost = held.get(key, (ZERO, ZERO))
    result = None
    if position * quantity < 0:
        closed = min(abs(quantity), abs(position))
        signed = closed.copy_sign(quantity)
        average = cost / position
        result = (average - price) * signed * key.multiplier
        position, cost = position + signed, cost + signed * average
        quantity -= signed
    held[key] = (position + quantity, cost + quantity * price)
    return result


def _day_trade(
    legs: list[tuple[Decimal, Decimal]],
) -> tuple[Decimal | None, list[tuple[Decimal, Decimal]]]:
    """
    Casa as compras e as vendas do dia, as primeiras primeiro: o resultado por unidade de
    preço do que casou e o que sobrou de um dos lados.
    """
    bought = sum((q for q, _ in legs if q > 0), ZERO)
    sold = -sum((q for q, _ in legs if q < 0), ZERO)
    matched = min(bought, sold)
    if not matched:
        return None, legs
    left = {True: matched, False: matched}
    value = {True: ZERO, False: ZERO}
    remaining = []
    for quantity, price in legs:
        buying = quantity > 0
        used = min(abs(quantity), left[buying])
        left[buying] -= used
        value[buying] += used * price
        rest = quantity - used.copy_sign(quantity)
        if rest:
            remaining.append((rest, price))
    return value[False] - value[True], remaining


def tax_results(events: Iterable[DerivativeEventDTO]) -> list[ClosedResult]:
    """Os resultados que o imposto de renda enxerga, por dia e separando o day trade."""
    held: dict[SeriesKey, tuple[Decimal, Decimal]] = {}
    results: list[ClosedResult] = []
    for day, group in groupby(events, key=attrgetter("event_date")):
        trades: dict[SeriesKey, list[tuple[Decimal, Decimal]]] = {}
        expiries: list[DerivativeEventDTO] = []
        for event in group:
            key = SeriesKey.of(event)
            if event.event_type in _MOVE_TYPES:
                position, cost = held.get(key, (ZERO, ZERO))
                held[key] = (position + event.quantity, cost + event.cost)
            elif event.event_type in _TRADE_TYPES and event.quantity:
                trades.setdefault(key, []).append((event.quantity, event.price))
            elif event.event_type in _EXPIRY_TYPES and event.quantity:
                expiries.append(event)
        for key, day_legs in trades.items():
            paired, legs = _day_trade(day_legs)
            if paired is not None:
                results.append(ClosedResult(day, paired * key.multiplier, True))
            for quantity, price in legs:
                result = _apply_leg(held, key, quantity, price)
                if result is not None:
                    results.append(ClosedResult(day, result, False))
        for event in expiries:
            result = _apply_leg(
                held, SeriesKey.of(event), event.quantity, _intrinsic(event)
            )
            if result is not None:
                results.append(ClosedResult(day, result, False))
    return results
