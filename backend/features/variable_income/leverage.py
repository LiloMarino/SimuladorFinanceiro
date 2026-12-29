"""
Operações alavancadas: a venda a descoberto (lado SHORT) e a compra com margem (lado MARGIN).

O sinal da posição é o lado: tamanho negativo é venda a descoberto. O que a operação guarda
além da posição (garantia, bloqueio da renda fixa, empréstimo) é o livro daqui, refeito dos
lançamentos de caixa com ativo que cada passo grava.

Uma única medida governa os dois lados, "sua parte na operação":
    (garantia + valor comprado - empréstimo - valor vendido) / valor da posição,
ao preço de fechamento. Abre em 50%; abaixo de 30% vem a chamada de margem, e na abertura
seguinte a operação inteira fecha. A conferência e a chamada são um caminho só, parametrizado
pelo lado.
"""

from __future__ import annotations

import threading
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_CEILING, Decimal
from typing import TYPE_CHECKING, NamedTuple
from uuid import UUID

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.position import PositionLeverageDTO
from backend.core.enum import (
    CashflowEventType,
    IndicatorSeries,
    LeveragedSide,
)
from backend.core.exceptions import InsufficentCashError
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.indicators import annual_index_rate
from backend.core.money import cents, round_cents
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import next_business_day
from backend.core.utils.lazy_dict import LazyDict
from backend.features.variable_income.entities.position import (
    covering_shares_refusal,
    lent_shares_refusal,
)

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine
    from backend.features.variable_income.entities.position import Position

ZERO = Decimal(0)

# A parte do jogador na operação ao abrir, e o piso abaixo do qual vem a chamada de margem
OPENING_SHARE = Decimal("0.5")
CALL_FLOOR = Decimal("0.3")
# Dias úteis do ano nos encargos diários
BUSINESS_DAYS = Decimal(252)
# O mês de pregões que a boleta usa para mostrar o custo mensal
MONTH_SESSIONS = Decimal(21)
# O motivo da recusa da venda a descoberto enquanto outra ordem reserva as ações do jogador
RESERVED_SHARES_REFUSAL = (
    "Cancele a ordem que reserva suas ações antes de vender a descoberto."
)

# O motivo da recusa da compra com margem enquanto há venda a descoberto no ativo
MARGIN_BUY_WHILE_COVERING_REFUSAL = (
    "Recompre a opção de compra (call) que você vendeu antes de comprar este ativo "
    "com margem."
)
MARGIN_BUY_WHILE_SHORT_REFUSAL = (
    "Recompre a venda a descoberto antes de comprar com margem"
)

Kind = CashflowEventType


def opening_own_money(value: Decimal) -> Decimal:
    """O dinheiro próprio que abrir uma operação deste valor prende.

    O arredondamento é para cima: o valor cabe no limite em centavos exatamente quando a
    quantidade cabe, e quantidade zero sempre vem com o motivo.
    """
    return round_cents(value * OPENING_SHARE, ROUND_CEILING)


class LeverageRates(NamedTuple):
    """As três taxas que o lobby ajusta: o aluguel da venda, o ganho de quem empresta e o spread da margem."""

    short_rental: Decimal = Decimal("0.03")
    lending_income: Decimal = Decimal("0.01")
    margin_spread: Decimal = Decimal("0.04")


@dataclass
class LeveredState:
    """O que uma operação alavancada guarda além da posição."""

    # Caixa separado como garantia
    collateral: Decimal = ZERO
    # Renda fixa de liquidez diária bloqueada como garantia, ainda rendendo
    fi_block: Decimal = ZERO
    # O que se deve ao mercado na compra com margem
    loan: Decimal = ZERO
    opened_on: date | None = None
    # Aluguel ou juro pago desde a abertura
    charges_paid: Decimal = ZERO
    # Proventos que a venda a descoberto pagou ao dono das ações desde a abertura
    dividends_paid: Decimal = ZERO

    @property
    def alive(self) -> bool:
        return self.collateral > 0 or self.fi_block > 0 or self.loan > 0

    @property
    def guarantee(self) -> Decimal:
        return self.collateral + self.fi_block


class LeveredBook(dict[str, LeveredState]):
    """O estado alavancado de uma conta, por ativo."""

    def apply(
        self, ticker: str, kind: CashflowEventType, amount: Decimal, day: date
    ) -> None:
        """Aplica um lançamento ao estado do ativo; a mesma regra refaz o livro e o mantém vivo."""
        state = self.setdefault(ticker, LeveredState())
        was_alive = state.alive
        match kind:
            case Kind.LEVERAGE_COLLATERAL_LOCK:
                state.collateral += amount
            case Kind.LEVERAGE_COLLATERAL_RELEASE:
                state.collateral -= amount
            case Kind.LEVERAGE_FI_BLOCK:
                state.fi_block += amount
            case Kind.LEVERAGE_FI_UNBLOCK:
                state.fi_block -= amount
            case Kind.LEVERAGE_LOAN_PROCEEDS:
                state.loan += amount
            case Kind.LEVERAGE_LOAN_CAPITALIZED:
                # O juro que entrou no empréstimo também é juro pago pela operação
                state.loan += amount
                state.charges_paid += amount
            case Kind.LEVERAGE_LOAN_PAYMENT:
                state.loan -= amount
            case Kind.SHORT_RENTAL_PAID | Kind.MARGIN_INTEREST:
                state.charges_paid += amount
            case Kind.SHORT_DIVIDEND_PAID:
                state.dividends_paid += amount
        if not was_alive and state.alive:
            state.opened_on = day
        if not state.alive:
            del self[ticker]

    @property
    def fi_block(self) -> Decimal:
        return sum((s.fi_block for s in self.values()), ZERO)

    @property
    def collateral(self) -> Decimal:
        return sum((s.collateral for s in self.values()), ZERO)

    @property
    def loan(self) -> Decimal:
        return sum((s.loan for s in self.values()), ZERO)


def replay_leverage(events: Iterable[CashflowEventDTO]) -> LeveredBook:
    """O livro depois de repetir os lançamentos da conta."""
    book = LeveredBook()
    for event in events:
        if event.ticker is not None:
            book.apply(event.ticker, event.event_type, event.amount, event.event_date)
    return book


@dataclass(frozen=True)
class LeverageStatus:
    """A situação de uma operação alavancada ao preço dado."""

    side: LeveragedSide
    ticker: str
    size: Decimal
    price: Decimal
    # Valor da posição ao preço
    value: Decimal
    # O que sobra ao jogador se a operação fechasse agora
    equity: Decimal
    # Sua parte na operação (0.5 = 50%)
    share: Decimal
    # Preço em que a chamada de margem dispara, com a garantia e o empréstimo de agora
    call_price: Decimal | None

    @property
    def called(self) -> bool:
        return self.share < CALL_FLOOR


class LeveragePlan(NamedTuple):
    """O que a ordem abre, para a boleta mostrar e a execução conferir."""

    side: LeveragedSide | None
    # Quantidade que abre a operação alavancada (vendida a descoberto ou comprada com margem)
    quantity: Decimal
    value: Decimal
    # A parte que o jogador põe: em caixa e em renda fixa bloqueada
    own_cash: Decimal
    own_fi: Decimal
    loan: Decimal
    # Aluguel ou juro de um mês de pregões
    monthly_cost: Decimal
    call_price: Decimal | None
    # A renda fixa que ainda dá para bloquear na hora de abrir a operação
    fi_room: Decimal


class SaleFunds(NamedTuple):
    """O que a venda das ações próprias deixa para garantir a parte vendida a descoberto."""

    # Negativo quando o prejuízo da compra com margem passa do que o caixa cobre
    cash: Decimal
    fi_room: Decimal


# A ordem que não abre operação alavancada
NOTHING_LEVERAGED = LeveragePlan(None, ZERO, ZERO, ZERO, ZERO, ZERO, ZERO, None, ZERO)


class LeverageDesk:
    """O livro e as regras das operações alavancadas de todas as contas da partida, pessoais e de gestoras."""

    def __init__(self, engine: SimulationEngine, lock: threading.RLock):
        self._engine = engine
        self._lock = lock
        self._books: LazyDict[UUID, LeveredBook] = LazyDict(
            lambda client_id: replay_leverage(
                repository.portfolio.get_leverage_events(
                    engine.simulation_id, UserManager.get_player_id(client_id)
                )
            )
        )
        self._rates: Callable[[], LeverageRates] = LeverageRates
        # Por conta e ativo, as ordens de compra pendentes que contam com a garantia da venda a
        # descoberto, e quantas ações da venda cada uma conta
        self._cover_holds: dict[tuple[UUID, str], dict[str, Decimal]] = {}

    # =========================
    # Fontes
    # =========================

    def use_rates(self, source: Callable[[], LeverageRates]) -> None:
        self._rates = source

    @property
    def rates(self) -> LeverageRates:
        return self._rates()

    def book(self, client_id: UUID) -> LeveredBook:
        with self._lock:
            return self._books[client_id]

    def state(self, client_id: UUID, ticker: str) -> LeveredState | None:
        return self.book(client_id).get(ticker)

    def fi_blocked(self, client_id: UUID) -> Decimal:
        return self.book(client_id).fi_block

    def collateral_cash(self, client_id: UUID) -> Decimal:
        return self.book(client_id).collateral

    def loans(self, client_id: UUID) -> Decimal:
        return self.book(client_id).loan

    def own_money(self, client_id: UUID) -> Decimal:
        """O dinheiro próprio preso nas operações.

        Na venda a descoberto, a metade do valor vendido na abertura; na compra com margem, o
        empréstimo menos a renda fixa bloqueada. A oscilação do preço fica de fora.
        """
        shorts = sum(
            (
                cents(abs(p.total_cost) * OPENING_SHARE)
                for p in self._engine.broker.get_positions(client_id).values()
                if p.size < 0
            ),
            ZERO,
        )
        margins = sum(
            (max(s.loan - s.fi_block, ZERO) for s in self.book(client_id).values()),
            ZERO,
        )
        return shorts + margins

    def blockable(self, client_id: UUID) -> Decimal:
        """O que da renda fixa de liquidez diária ainda pode virar bloqueio."""
        broker = self._engine.fixed_broker
        return max(ZERO, broker.daily_total(client_id) - self.fi_blocked(client_id))

    # =========================
    # Lado e medida
    # =========================

    def _position(self, client_id: UUID, ticker: str) -> Position | None:
        return self._engine.broker.get_positions(client_id).get(ticker)

    def side(self, client_id: UUID, ticker: str) -> LeveragedSide | None:
        position = self._position(client_id, ticker)
        if position is None:
            return None
        if position.size < 0:
            return LeveragedSide.SHORT
        state = self.state(client_id, ticker)
        if state is not None and state.loan > 0:
            return LeveragedSide.MARGIN
        return None

    @staticmethod
    def _equity(side: LeveragedSide, state: LeveredState, value: Decimal) -> Decimal:
        """O que sobra ao jogador: a venda a descoberto vale a garantia menos o que custaria recomprar; a margem, a garantia mais a posição menos o empréstimo."""
        if side is LeveragedSide.SHORT:
            return state.guarantee - value
        return state.guarantee + value - state.loan

    def status(
        self, client_id: UUID, ticker: str, price: Decimal
    ) -> LeverageStatus | None:
        side = self.side(client_id, ticker)
        position = self._position(client_id, ticker)
        state = self.state(client_id, ticker)
        if side is None or position is None or state is None:
            return None
        size = abs(position.size)
        value = size * price
        equity = self._equity(side, state, value)
        share = equity / value if value > 0 else ZERO
        return LeverageStatus(
            side=side,
            ticker=ticker,
            size=size,
            price=price,
            value=value,
            equity=equity,
            share=share,
            call_price=self._call_price(side, state, size),
        )

    @staticmethod
    def _call_price(
        side: LeveragedSide, state: LeveredState, size: Decimal
    ) -> Decimal | None:
        """O preço em que a parte cai a 30%: a venda a descoberto sobe até lá, a margem desce."""
        if size <= 0:
            return None
        if side is LeveragedSide.SHORT:
            return state.guarantee / (1 + CALL_FLOOR) / size
        debt = state.loan - state.guarantee
        return debt / (1 - CALL_FLOOR) / size if debt > 0 else None

    def _last_price(self, position: Position) -> Decimal:
        return self._engine.get_current_price(position)

    def position_info(
        self, client_id: UUID, ticker: str, price: Decimal
    ) -> PositionLeverageDTO | None:
        """A operação alavancada como a posição a mostra, medida ao preço dado."""
        status = self.status(client_id, ticker, price)
        state = self.state(client_id, ticker)
        position = self._position(client_id, ticker)
        if status is None or state is None or position is None:
            return None
        # Fechar agora devolve o dinheiro da garantia e da posição e desbloqueia a renda fixa;
        # o que a operação vale ao jogador (`equity`) é essa soma, e a renda fixa não vira caixa
        return PositionLeverageDTO(
            side=status.side,
            collateral=state.collateral,
            fi_block=state.fi_block,
            loan=state.loan,
            share=status.share,
            charges_paid=state.charges_paid,
            price_result=price * position.size - position.total_cost,
            dividends_paid=state.dividends_paid,
            close_cash=status.equity - state.fi_block,
            close_fixed_income=state.fi_block,
            call_price=status.call_price,
            called=status.called,
            deadline=next_business_day(self._engine.current_date)
            if status.called
            else None,
        )

    def status_now(self, client_id: UUID, ticker: str) -> LeverageStatus | None:
        position = self._position(client_id, ticker)
        if position is None:
            return None
        return self.status(client_id, ticker, self._last_price(position))

    # =========================
    # Abertura
    # =========================

    def plan(
        self,
        client_id: UUID,
        ticker: str,
        selling: bool,
        quantity: Decimal,
        price: Decimal,
        owned: Decimal,
        free_cash: Decimal | None = None,
    ) -> LeveragePlan:
        """O que abre uma ordem alavancada de `quantity` ao preço: a parte vendida a descoberto ou comprada com margem.

        `owned` é o que a ordem de venda tira da posição comprada; a compra cobre antes a venda a
        descoberto. `free_cash` é o caixa que a parte do jogador encontra na compra (o de agora,
        por padrão); na venda, ele é o que a venda das ações próprias deixa.
        """
        if selling:
            borrowed = max(ZERO, quantity - max(owned, ZERO))
            if borrowed <= 0:
                return NOTHING_LEVERAGED
            funds = self.funds_after_sale(client_id, ticker, owned, price)
            value = borrowed * price
            complement = cents(value * OPENING_SHARE)
            own_cash = min(complement, max(funds.cash, ZERO))
            own_fi = complement - own_cash
            rate = self.rates.short_rental
            call = value * (1 + OPENING_SHARE) / (1 + CALL_FLOOR) / borrowed
            return LeveragePlan(
                LeveragedSide.SHORT,
                borrowed,
                value,
                own_cash,
                own_fi,
                ZERO,
                cents(value * rate / BUSINESS_DAYS * MONTH_SESSIONS),
                call,
                funds.fi_room,
            )
        position = self._position(client_id, ticker)
        held = position.size if position else ZERO
        cash = max(
            self._engine.get_cash(client_id) if free_cash is None else free_cash, ZERO
        )
        margin_part = max(ZERO, quantity - max(-held, ZERO))
        if margin_part <= 0:
            return NOTHING_LEVERAGED
        value = margin_part * price
        own = cents(value * OPENING_SHARE)
        own_cash = min(own, cash)
        own_fi = own - own_cash
        loan = value - own_cash
        rate = self._margin_rate(self._engine.current_date)
        call = (loan - own_fi) / (1 - CALL_FLOOR) / margin_part
        return LeveragePlan(
            LeveragedSide.MARGIN,
            margin_part,
            value,
            own_cash,
            own_fi,
            loan,
            cents(loan * rate / BUSINESS_DAYS * MONTH_SESSIONS),
            call,
            self.blockable(client_id),
        )

    def funds_after_sale(
        self, client_id: UUID, ticker: str, owned: Decimal, price: Decimal
    ) -> SaleFunds:
        """O caixa e a renda fixa bloqueável depois de vender `owned` ações próprias ao preço.

        A conta é a de `settle_margin_sale`: a venda da posição inteira solta a garantia e quita
        o empréstimo, e o que faltar ao caixa sai da renda fixa.
        """
        proceeds = price * max(owned, ZERO)
        cash = self._engine.get_cash(client_id) + proceeds
        room = self.blockable(client_id)
        state = self.state(client_id, ticker)
        if owned <= 0 or state is None or state.loan <= 0:
            return SaleFunds(cash, room)
        position = self._position(client_id, ticker)
        closing = position is None or owned >= position.size
        payment = state.loan if closing else min(state.loan, cents(proceeds))
        cash -= payment
        if payment >= state.loan:
            cash += state.collateral
            room += state.fi_block
        return SaleFunds(cash, max(room - max(-cash, ZERO), ZERO))

    def require_free_shares(
        self, client_id: UUID, ticker: str, quantity: Decimal
    ) -> None:
        """A venda alavancada que passa das ações livres só segue sem ações reservadas por ordens no ativo, emprestadas nem presas."""
        position = self._position(client_id, ticker)
        if position is None or not (
            position.reserved > 0 or position.lent > 0 or position.covering > 0
        ):
            return
        if quantity > position.free:
            unreserved = max(position.size - position.reserved, ZERO)
            if position.lent > 0 and quantity <= unreserved - position.covering:
                raise UnprocessableEntityError(lent_shares_refusal(position.lent))
            if position.covering > 0 and quantity <= unreserved:
                raise UnprocessableEntityError(
                    covering_shares_refusal(position.covering)
                )
            raise UnprocessableEntityError(RESERVED_SHARES_REFUSAL)

    def require_no_covering(self, client_id: UUID, ticker: str) -> None:
        """A compra com margem só segue sem ações presas no ativo: as presas são compradas à vista."""
        position = self._position(client_id, ticker)
        if position is not None and position.covering > 0:
            raise UnprocessableEntityError(MARGIN_BUY_WHILE_COVERING_REFUSAL)

    def require_no_short(self, client_id: UUID, ticker: str) -> None:
        """A compra com margem em ordem pendente só segue sem venda a descoberto no ativo."""
        if self.short_size(client_id, ticker) > 0:
            raise UnprocessableEntityError(MARGIN_BUY_WHILE_SHORT_REFUSAL)

    @staticmethod
    def validate_open(plan: LeveragePlan) -> None:
        """A parte em renda fixa da operação cabe no que ainda se pode bloquear."""
        if plan.own_fi > plan.fi_room:
            raise InsufficentCashError()

    def open_short(
        self,
        client_id: UUID,
        ticker: str,
        quantity: Decimal,
        price: Decimal,
    ) -> None:
        """
        A venda a descoberto: o dinheiro da venda vira garantia junto do complemento de 50%,
        do caixa e depois da renda fixa.

        A ordem a mercado confere antes de executar que o complemento cabe (`validate_open`);
        daqui em diante a operação abre com a garantia que couber, e a chamada de margem do
        próximo pregão completa.
        """
        with self._lock:
            sale = price * quantity
            complement = cents(sale * OPENING_SHARE)
            free = max(self._engine.get_cash(client_id), ZERO)
            from_cash = min(complement, free)
            from_fi = min(complement - from_cash, self.blockable(client_id))
            self._engine.add_cash(
                client_id,
                sale,
                CashflowEventType.STOCK_SHORT_SELL,
                ticker=ticker,
                quantity=quantity,
            )
            self._write(
                client_id,
                ticker,
                Kind.LEVERAGE_COLLATERAL_LOCK,
                cents(sale) + from_cash,
            )
            self._write(client_id, ticker, Kind.LEVERAGE_FI_BLOCK, from_fi)

    def open_margin(
        self, client_id: UUID, ticker: str, quantity: Decimal, price: Decimal
    ) -> None:
        """A compra com margem: metade em dinheiro do jogador (caixa, depois renda fixa bloqueada) e o resto emprestado."""
        with self._lock:
            cost, from_cash, from_fi = self.margin_split(
                client_id, quantity, price, self._engine.get_cash(client_id)
            )
            self._write(
                client_id, ticker, Kind.LEVERAGE_LOAN_PROCEEDS, cost - from_cash
            )
            self._write(client_id, ticker, Kind.LEVERAGE_FI_BLOCK, from_fi)

    def margin_split(
        self, client_id: UUID, quantity: Decimal, price: Decimal, cash: Decimal
    ) -> tuple[Decimal, Decimal, Decimal]:
        """O custo da compra com margem e a parte do jogador, do `cash` e depois da renda fixa; recusa a que não dá para bloquear."""
        cost = cents(price * quantity)
        own = cents(cost * OPENING_SHARE)
        from_cash = min(own, max(cash, ZERO))
        from_fi = own - from_cash
        if from_fi > 0 and from_fi > self.blockable(client_id):
            raise InsufficentCashError()
        return cost, from_cash, from_fi

    # =========================
    # Fechamento
    # =========================

    def cover_release(
        self,
        client_id: UUID,
        ticker: str,
        quantity: Decimal,
        counted: Decimal = ZERO,
    ) -> Decimal:
        """O que a recompra voluntária de `quantity` solta da garantia, em dinheiro e em renda fixa desbloqueada.

        `counted` são as ações da venda que ordens pendentes já contam: a recompra de `quantity`
        solta a garantia da fatia seguinte a elas, e a mesma garantia não conta duas vezes.
        """
        position = self._position(client_id, ticker)
        state = self.state(client_id, ticker)
        if position is None or state is None or position.size >= 0:
            return ZERO
        size = abs(position.size)

        def share(shares: Decimal) -> Decimal:
            released = self._share_release(state, min(shares, size), size)
            return sum(released, ZERO)

        return share(counted + quantity) - share(counted)

    def short_size(self, client_id: UUID, ticker: str) -> Decimal:
        """As ações vendidas a descoberto que a compra ainda recompra."""
        position = self._position(client_id, ticker)
        return max(-position.size, ZERO) if position else ZERO

    def cover_funds(
        self,
        client_id: UUID,
        ticker: str,
        cash: Decimal,
        quantity: Decimal,
        counted: Decimal = ZERO,
    ) -> Decimal:
        """O que a compra de `quantity` encontra para pagar: o caixa e a garantia que a recompra da parte que cobre solta.

        É a conta única da checagem da ordem, da reserva da limitada e da stop, do Máx e da prévia.
        """
        left = max(self.short_size(client_id, ticker) - counted, ZERO)
        return cash + self.cover_release(
            client_id, ticker, min(quantity, left), counted
        )

    def max_buy(
        self,
        client_id: UUID,
        ticker: str,
        cash: Decimal,
        price: Decimal | None,
        *,
        leveraged: bool = False,
        counted: Decimal = ZERO,
    ) -> Decimal:
        """
        A maior quantidade que a compra paga com o caixa e, havendo venda a descoberto, com o que a recompra solta da garantia.

        A garantia solta cresce com a quantidade recomprada (`cover_release`): a compra que cobre
        a venda inteira conta com a garantia inteira, e a que cobre parte, com a fatia
        proporcional. Com margem, o que sobra depois de recomprar tudo (mais a renda fixa
        bloqueável) é a parte do jogador, que sustenta o dobro em compra nova.
        """
        engine = self._engine
        left = max(self.short_size(client_id, ticker) - counted, ZERO)
        if not price or left <= 0:
            money = (
                (max(cash, ZERO) + self.blockable(client_id)) / OPENING_SHARE
                if leveraged
                else cash
            )
            return engine.affordable(ticker, money, price)
        released_whole = self.cover_release(client_id, ticker, left, counted)
        after_cover = cash + released_whole - price * left
        if after_cover >= 0:
            money = price * left + (
                (after_cover + self.blockable(client_id)) / OPENING_SHARE
                if leveraged
                else after_cover
            )
            return engine.affordable(ticker, money, price)
        net_price = price - released_whole / left
        if net_price <= 0:
            return ZERO
        quantity = engine.affordable(ticker, max(cash, ZERO), net_price)
        asset_class = engine.asset_class(ticker)
        step = Decimal("1e-8") if asset_class and asset_class.fractional else Decimal(1)
        # O arredondamento em centavos da garantia solta pode tirar uma unidade da conta
        while quantity > 0 and price * quantity > self.cover_funds(
            client_id, ticker, cash, quantity, counted
        ):
            quantity -= step
        return max(quantity, ZERO)

    # =========================
    # Compra pendente sobre a venda a descoberto
    # =========================

    def counted_cover(self, client_id: UUID, ticker: str) -> Decimal:
        """As ações da venda a descoberto que as ordens de compra pendentes já contam."""
        holds = self._cover_holds.get((client_id, ticker))
        return sum(holds.values(), ZERO) if holds else ZERO

    def hold_cover(
        self, client_id: UUID, ticker: str, order_id: str, shares: Decimal
    ) -> None:
        """A ordem pendente passa a contar `shares` ações da venda: a garantia delas paga a compra."""
        self._cover_holds.setdefault((client_id, ticker), {})[order_id] = shares

    def take_cover(
        self, client_id: UUID, ticker: str, order_id: str, size: Decimal
    ) -> None:
        """A execução de `size` da ordem consome o que ela contava da venda; sem nada a contar, a ordem sai do registro."""
        holds = self._cover_holds.get((client_id, ticker))
        if holds is None or order_id not in holds:
            return
        holds[order_id] = max(holds[order_id] - size, ZERO)
        if holds[order_id] <= 0:
            self.drop_cover(client_id, ticker, order_id)

    def drop_cover(self, client_id: UUID, ticker: str, order_id: str) -> None:
        holds = self._cover_holds.get((client_id, ticker))
        if holds is None:
            return
        holds.pop(order_id, None)
        if not holds:
            del self._cover_holds[(client_id, ticker)]

    def uncovered_holds(self, client_id: UUID, ticker: str) -> list[str]:
        """As ordens pendentes, da mais antiga à mais nova, cuja parte da venda a descoberto não existe mais."""
        holds = self._cover_holds.get((client_id, ticker))
        if not holds:
            return []
        short = self.short_size(client_id, ticker)
        counted = ZERO
        lost: list[str] = []
        for order_id, shares in holds.items():
            if counted + shares <= short:
                counted += shares
            else:
                lost.append(order_id)
        return lost

    @staticmethod
    def _share_release(
        state: LeveredState, quantity: Decimal, size: Decimal
    ) -> tuple[Decimal, Decimal]:
        """(renda fixa desbloqueada, caixa devolvido) da fatia `quantity/size` da garantia, o dinheiro primeiro."""
        if quantity >= size:
            return state.fi_block, state.collateral
        amount = cents(state.guarantee * quantity / size)
        cash = min(state.collateral, amount)
        return min(state.fi_block, amount - cash), cash

    def cover_short(
        self,
        client_id: UUID,
        ticker: str,
        quantity: Decimal,
        price: Decimal,
        *,
        forced: bool,
    ) -> None:
        """
        A recompra libera a garantia antes de o dinheiro da recompra sair do caixa.

        Voluntária, devolve a fatia proporcional da garantia (dinheiro primeiro, renda fixa
        depois); o que a recompra não paga volta ao caixa e à renda fixa livre. Forçada,
        devolve exatamente o que a recompra custa, primeiro o caixa separado e depois a renda
        fixa bloqueada; o que faltar vem da cobertura automática, e o caixa pode ficar negativo.
        """
        with self._lock:
            position = self._position(client_id, ticker)
            state = self.state(client_id, ticker)
            if position is None or state is None or position.size >= 0:
                return
            size = abs(position.size)
            if forced:
                cost = cents(price * quantity)
                from_cash = min(state.collateral, cost)
                from_fi = min(state.fi_block, cost - from_cash)
                if quantity >= size:
                    from_cash, from_fi = state.collateral, state.fi_block
            else:
                from_fi, from_cash = self._share_release(state, quantity, size)
            self._write(client_id, ticker, Kind.LEVERAGE_FI_UNBLOCK, from_fi)
            self._write(client_id, ticker, Kind.LEVERAGE_COLLATERAL_RELEASE, from_cash)

    def settle_margin_sale(
        self,
        client_id: UUID,
        ticker: str,
        proceeds: Decimal,
        *,
        closing: bool,
    ) -> None:
        """
        O dinheiro da venda paga o empréstimo primeiro; quitado, a garantia inteira se solta.

        Vendendo a posição toda, a garantia solta antes e o empréstimo que sobrar sai do caixa
        (com a cobertura automática), ainda que fique negativo.
        """
        with self._lock:
            state = self.state(client_id, ticker)
            if state is None or state.loan <= 0:
                return
            proceeds = cents(proceeds)
            if closing:
                self.release_all(client_id, ticker)
                state = self.state(client_id, ticker)
                if state is None:
                    return
            payment = state.loan if closing else min(state.loan, proceeds)
            self._engine.cover_before_debit(
                client_id, payment, Kind.LEVERAGE_LOAN_PAYMENT
            )
            self._write(client_id, ticker, Kind.LEVERAGE_LOAN_PAYMENT, payment)
            state = self.state(client_id, ticker)
            if state is not None and state.loan <= 0:
                self.release_all(client_id, ticker)

    def release_lost_fixed_income(self, client_id: UUID, lost: Decimal) -> None:
        """O título que saiu da carteira porque o emissor quebrou deixa de garantir: o
        bloqueio cai até o que a renda fixa que sobrou cobre."""
        excess = min(
            lost,
            self.fi_blocked(client_id)
            - self._engine.fixed_broker.daily_total(client_id),
        )
        for ticker, state in list(self.book(client_id).items()):
            if excess <= 0:
                return
            released = min(state.fi_block, excess)
            self._write(client_id, ticker, Kind.LEVERAGE_FI_UNBLOCK, released)
            excess -= released

    def release_all(self, client_id: UUID, ticker: str) -> None:
        """Solta a garantia inteira do ativo: o caixa volta e a renda fixa desbloqueia."""
        state = self.state(client_id, ticker)
        if state is None:
            return
        self._write(client_id, ticker, Kind.LEVERAGE_FI_UNBLOCK, state.fi_block)
        self._write(
            client_id, ticker, Kind.LEVERAGE_COLLATERAL_RELEASE, state.collateral
        )

    # =========================
    # Chamada de margem
    # =========================

    def calls(self, client_id: UUID) -> list[LeverageStatus]:
        """As operações abaixo de 30% ao último fechamento."""
        found: list[LeverageStatus] = []
        for ticker in list(self.book(client_id)):
            status = self.status_now(client_id, ticker)
            if status is not None and status.called:
                found.append(status)
        return found

    def closing_result(self, client_id: UUID, ticker: str, price: Decimal) -> Decimal:
        """O que a operação rendeu ao jogador se fechasse ao preço: o resultado do preço menos o aluguel ou juro e os proventos pagos."""
        position = self._position(client_id, ticker)
        state = self.state(client_id, ticker)
        if position is None or state is None:
            return ZERO
        price_result = price * position.size - position.total_cost
        return price_result - state.charges_paid - state.dividends_paid

    # =========================
    # Encargos diários
    # =========================

    def _margin_rate(self, day: date) -> Decimal:
        return annual_index_rate(IndicatorSeries.SELIC, day) + self.rates.margin_spread

    def charge_day(self, clients: Iterable[UUID]) -> None:
        """Cobra o aluguel e o juro de um pregão e paga o ganho de quem empresta; no dia da abertura não cobra."""
        today = self._engine.current_date
        selic_rate = self._margin_rate(today)
        clients = list(clients)
        for client_id in clients:
            for ticker, state in list(self.book(client_id).items()):
                if state.opened_on is None or state.opened_on >= today:
                    continue
                side = self.side(client_id, ticker)
                if side is LeveragedSide.SHORT:
                    position = self._position(client_id, ticker)
                    if position is None:
                        continue
                    base = abs(position.total_cost)
                    amount = cents(base * self.rates.short_rental / BUSINESS_DAYS)
                    self.charge(client_id, ticker, amount, Kind.SHORT_RENTAL_PAID)
                elif side is LeveragedSide.MARGIN:
                    amount = cents(state.loan * selic_rate / BUSINESS_DAYS)
                    self.charge(
                        client_id, ticker, amount, Kind.MARGIN_INTEREST, capitalize=True
                    )
        self._pay_lenders(clients)

    def charge(
        self,
        client_id: UUID,
        ticker: str,
        amount: Decimal,
        kind: CashflowEventType,
        *,
        capitalize: bool = False,
    ) -> None:
        """
        O débito da operação sai do caixa livre (com a cobertura automática), depois do caixa da garantia.

        Com `capitalize`, o que não coube entra no empréstimo; sem ele, o caixa fica negativo.
        """
        if amount <= 0:
            return
        with self._lock:
            self._engine.cover_before_debit(client_id, amount, kind)
            missing = max(ZERO, amount - self._engine.get_cash(client_id))
            state = self.state(client_id, ticker)
            if state is not None and missing > 0:
                released = min(state.collateral, missing)
                self._write(
                    client_id, ticker, Kind.LEVERAGE_COLLATERAL_RELEASE, released
                )
                missing -= released
            unpaid = ZERO
            if capitalize and missing > 0:
                unpaid = missing
                self._write(client_id, ticker, Kind.LEVERAGE_LOAN_CAPITALIZED, unpaid)
            self._write(client_id, ticker, kind, amount - unpaid)
            # O custo cobrado abate o lucro realizado, o que entrou no empréstimo também
            self._engine.record_realized(client_id, "leverage_costs", -amount)

    def _pay_lenders(self, clients: Iterable[UUID]) -> None:
        """Quem empresta as ações de uma posição recebe o ganho de empréstimo sobre o valor de agora das ações emprestadas."""
        rate = self.rates.lending_income
        if rate <= 0:
            return
        for client_id in clients:
            for ticker, position in list(
                self._engine.broker.get_positions(client_id).items()
            ):
                if position.lent <= 0 or not self.leasable(ticker):
                    continue
                value = position.lent * self._last_price(position)
                amount = cents(value * rate / BUSINESS_DAYS)
                if amount > 0:
                    self._engine.move_leverage_cash(
                        client_id, amount, Kind.SHORT_RENTAL_INCOME, ticker
                    )

    def lending_income_month(self, position: Position) -> Decimal:
        """O que o empréstimo da posição rende em um mês ao último preço: as ações emprestadas, ou as livres quando ainda não emprestou."""
        shares = position.lent if position.lending else position.free
        value = shares * self._last_price(position)
        return cents(value * self.rates.lending_income / BUSINESS_DAYS * MONTH_SESSIONS)

    def leasable(self, ticker: str) -> bool:
        asset_class = self._engine.asset_class(ticker)
        return asset_class is not None and asset_class.leasable

    # =========================
    # Gravação
    # =========================

    def _write(
        self, client_id: UUID, ticker: str, kind: CashflowEventType, amount: Decimal
    ) -> None:
        """Grava o lançamento do ativo e o aplica ao livro: o caixa anda quando o tipo tem sinal."""
        amount = cents(amount)
        if amount <= 0:
            return
        if kind.sign != 0:
            self._engine.move_leverage_cash(client_id, amount * kind.sign, kind, ticker)
        else:
            self._engine.record_leverage(client_id, kind, amount, ticker)
        self.book(client_id).apply(ticker, kind, amount, self._engine.current_date)
        self._engine.broker.publish_position(client_id, ticker)
