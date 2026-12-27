"""
O que cada jogador fez com opções e contratos futuros, lido do livro de derivativos dele.
Tudo sai dos eventos gravados, e a retomada da partida chega às mesmas contas.
"""

from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from backend.core.dto.events.derivative import DerivativeEventDTO
from backend.core.enum import DerivativeEventType, OptionKind
from backend.features.derivatives.book import (
    ClosedDerivative,
    DerivativeBook,
    SeriesKey,
)

ZERO = Decimal(0)
ONE = Decimal(1)
# O passo em que o custo de um encerramento é gravado
COST_STEP = Decimal("0.000001")
# Quantas vezes o custo a opção comprada devolve no bilhete premiado
WINNING_MULTIPLE = 10
# O lucro, em fração do valor do contrato, que mantém a sequência do contrato futuro
FUTURE_STREAK_PROFIT = Decimal("0.02")

# Os eventos que mudam uma posição de lugar sem encerrar nada
_MOVES = frozenset(
    {DerivativeEventType.OPTION_ADJUSTMENT, DerivativeEventType.TRANSFER}
)


@dataclass(frozen=True)
class DerivativeFacts:
    """Os marcos de um jogador com opções e contratos futuros."""

    put_protected: bool = False
    winning_ticket: bool = False
    worthless_option: bool = False
    covered_calls_expired: int = 0
    # A maior sequência de operações de contrato futuro com o lucro pedido
    future_streak: int = 0


NO_FACTS = DerivativeFacts()


@dataclass
class _Put:
    """Uma posição aberta em put, com o caminho do fechamento do pregão em que ela abriu
    até os preços de hoje, depois dos ajustes por evento da empresa."""

    quantity: Decimal
    opened_on: date
    scale: Decimal = ONE
    shift: Decimal = ZERO


@dataclass
class _Operation:
    """Uma posição de contrato futuro, de zero a zero."""

    quantity: Decimal = ZERO
    # O valor dos contratos encerrados, pelo preço de entrada, e o resultado deles
    value: Decimal = ZERO
    result: Decimal = ZERO


def _cost(closed: ClosedDerivative) -> Decimal:
    return (closed.entry_price * closed.quantity).quantize(COST_STEP)


def _winning_ticket(closed: ClosedDerivative) -> bool:
    cost = _cost(closed)
    return cost > 0 and closed.result + cost >= WINNING_MULTIPLE * cost


def _worthless(closed: ClosedDerivative) -> bool:
    """A opção vencida sem valor: o preço à vista não passou o preço combinado."""
    if closed.reason is not DerivativeEventType.OPTION_EXPIRY:
        return False
    strike = closed.key.strike or ZERO
    if closed.key.kind is OptionKind.CALL:
        return closed.price <= strike
    return closed.price >= strike


def _covered_call_expired(closed: ClosedDerivative) -> bool:
    return (
        not closed.bought
        and closed.key.kind is OptionKind.CALL
        and closed.covered > 0
        and _worthless(closed)
    )


def future_streak(events: list[DerivativeEventDTO]) -> int:
    """A maior sequência de operações de contrato futuro com lucro de pelo menos a fração
    pedida do valor do contrato. A operação é a posição inteira num vencimento."""
    open_operations: dict[SeriesKey, _Operation] = {}
    streak = best = 0
    for event in events:
        if event.contract is None:
            continue
        key = SeriesKey.of(event)
        operation = open_operations.setdefault(key, _Operation())
        moved = event.event_type in _MOVES
        if not moved and operation.quantity * event.quantity < 0:
            operation.value += abs(event.cost) * key.multiplier
            operation.result += event.result
        operation.quantity += event.quantity
        if operation.quantity:
            continue
        del open_operations[key]
        # A posição que sai para outra conta não encerra a operação
        if operation.value and not moved:
            won = operation.result >= FUTURE_STREAK_PROFIT * operation.value
            streak = streak + 1 if won else 0
            best = max(best, streak)
    return best


def put_protected(
    events: list[DerivativeEventDTO],
    close_on: Callable[[str, date], Decimal | None],
    held_shares: Callable[[str, date], Decimal],
) -> bool:
    """
    Se uma put comprada venceu pagando depois de a ação cair: o preço à vista abaixo do
    preço combinado e do fechamento do pregão em que a posição abriu, com ações da empresa
    na carteira no dia do vencimento.
    """
    puts: dict[SeriesKey, _Put] = {}
    # As posições que o ajuste tirou e ainda vai repor, na mesma ordem
    adjusting: defaultdict[tuple[str | None, date], deque[tuple[_Put, Decimal]]]
    adjusting = defaultdict(deque)
    for event in events:
        if event.option_kind is not OptionKind.PUT or not event.quantity:
            continue
        key = SeriesKey.of(event)
        held = puts.get(key)
        adjusted = event.event_type is DerivativeEventType.OPTION_ADJUSTMENT
        if held is None:
            moved = adjusting[key.ticker, key.expiry] if adjusted else None
            if not moved:
                puts[key] = _Put(event.quantity, event.event_date)
                continue
            # A série volta com o preço combinado novo: o fechamento antigo acompanha
            old, strike = moved.popleft()
            new_strike = key.strike or ZERO
            if abs(event.quantity) != abs(old.quantity):
                ratio = new_strike / strike
                scale, shift = old.scale * ratio, old.shift * ratio
            else:
                scale, shift = old.scale, old.shift + new_strike - strike
            puts[key] = _Put(event.quantity, old.opened_on, scale, shift)
            continue
        if adjusted and held.quantity * event.quantity < 0:
            adjusting[key.ticker, key.expiry].append((held, key.strike or ZERO))
            del puts[key]
            continue
        strike, ticker = key.strike or ZERO, key.ticker or ""
        if (
            event.event_type is DerivativeEventType.OPTION_EXPIRY
            and held.quantity > 0
            and event.price < strike
        ):
            close = close_on(ticker, held.opened_on)
            if (
                close is not None
                and event.price < held.scale * close + held.shift
                and held_shares(ticker, event.event_date) > 0
            ):
                return True
        held.quantity += event.quantity
        if not held.quantity:
            del puts[key]
    return False


class DerivativeFactsCache:
    """Os marcos de cada jogador, refeitos quando a conta dele encerra alguma posição."""

    def __init__(
        self,
        book_of: Callable[[int], DerivativeBook],
        close_on: Callable[[str, date], Decimal | None],
        held_shares: Callable[[int, str, date], Decimal],
    ) -> None:
        self._book_of = book_of
        self._close_on = close_on
        self._held_shares = held_shares
        # Os encerramentos que a conta tinha e os marcos deles
        self._facts: dict[int, tuple[int, DerivativeFacts]] = {}

    def __call__(self, player_id: int) -> DerivativeFacts:
        book = self._book_of(player_id)
        if not book.closed:
            return NO_FACTS
        cached = self._facts.get(player_id)
        if cached is None or cached[0] != len(book.closed):
            cached = (len(book.closed), self._compute(player_id, book))
            self._facts[player_id] = cached
        return cached[1]

    def _compute(self, player_id: int, book: DerivativeBook) -> DerivativeFacts:
        bought = [c for c in book.closed if c.bought and c.key.contract is None]
        return DerivativeFacts(
            put_protected=put_protected(
                book.events,
                self._close_on,
                lambda ticker, day: self._held_shares(player_id, ticker, day),
            ),
            winning_ticket=any(map(_winning_ticket, bought)),
            worthless_option=any(map(_worthless, bought)),
            covered_calls_expired=sum(map(_covered_call_expired, book.closed)),
            future_streak=future_streak(book.events),
        )
