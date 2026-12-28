"""O banco de um jogador emprestando a quem joga: o dinheiro, os limites, as recusas, o
atraso e o que sobrevive ao fechar e abrir a partida."""

from __future__ import annotations

import asyncio
import threading
from dataclasses import dataclass, replace
from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest
from socketio import AsyncServer

from backend.core import repository
from backend.core.dto.bank import (
    BankCellDTO,
    BankDepositDTO,
)
from backend.core.dto.credit import LoanOfferDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    BankBreakReason,
    BankCreditLine,
    BankProduct,
    CreditGrade,
    PrepaymentMode,
)
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.indicators import period_rate
from backend.core.money import CENT
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import required
from backend.features.banks.book import Bank
from backend.features.banks.day import reserved_cash
from backend.features.banks.rules import PRODUCTS, player_loan_floor
from backend.features.credit.credit_book import Loan
from backend.features.realtime import ws_broker
from backend.features.realtime.ws_broker import SocketBroker
from backend.features.simulation.credit_preview_kinds import LOAN_QUOTE
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from tests.fakes import move_cash
from tests.test_bank_book import book, found
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

CAPITAL = Decimal(10000)
# 25% do patrimônio de um banco com o capital acima
PERSON_LIMIT = Decimal(2500)
# Sem salário nem imprevisto, o caixa de quem deve só muda pelo empréstimo
RULES: dict[str, object] = {
    "bank_enabled": True,
    "funds_enabled": False,
    "monthly_salary": Decimal(0),
    "monthly_expense": Decimal(0),
    "unexpected_per_year": 0,
}


@dataclass
class Room:
    sim: Simulation
    ana: PlayerDTO
    beto: PlayerDTO
    caio: PlayerDTO
    bank: Bank

    def cash(self, client_id) -> Decimal:
        return self.sim._engine.get_cash(client_id)

    def both_sides(self) -> Decimal:
        return self.cash(self.beto.client_id) + self.cash(self.bank.account.client_id)

    def borrow(
        self, player: PlayerDTO, amount: Decimal = Decimal(2000), months: int = 12
    ) -> Loan:
        return book(self.sim).lending.lend(
            player.client_id, self.bank.terms.id, amount, months
        )

    def entry(self):
        return self.bank.terms.state.player_loans[0]

    def reload(self) -> Room:
        EventManager.flush()
        summary = required(repository.simulation.get_simulation(self.sim.settings.id))
        SimulationManager.clear_simulation()
        SimulationLoader.load(summary)
        sim = SimulationManager.get_active_simulation()
        bank = book(sim).market.get("AURA3")
        return Room(sim, self.ana, self.beto, self.caio, bank)


def seats(sim: Simulation) -> dict[str, PlayerDTO]:
    return {p.nickname: p for p in repository.player.participants(sim.settings.id)}


def lending_room(*bots: str, rules: dict[str, object] | None = None) -> Room:
    sim, ana = empty_match("Beto", "Caio", bots=bots, rules={**RULES, **(rules or {})})
    players = seats(sim)
    bank = found(sim, ana, CAPITAL)
    return Room(sim, ana, players["Beto"], players["Caio"], bank)


def set_credit(
    room: Room,
    *,
    adjustment: str = "0",
    grades: dict[CreditGrade, Decimal] | None = None,
    lines: dict[BankCreditLine, Decimal] | None = None,
) -> None:
    plan = room.bank.terms.plan
    book(room.sim).change_credit(
        room.bank,
        grades=grades or plan.grades,
        lines=lines or plan.lines,
        target_basel=plan.target_basel,
        cash_reserve=plan.cash_reserve,
        credit_adjustment=Decimal(adjustment),
    )


def grade_of(room: Room, player: PlayerDTO) -> CreditGrade:
    day = room.sim._current_date
    return room.sim._engine.credit_book.offer(player.client_id, day).tier.grade


def other_grade(room: Room) -> CreditGrade:
    """Uma nota que não é a de quem pede: o crédito dela não se troca pelo dele."""
    return next(
        g for g in (CreditGrade.CCC, CreditGrade.B) if g != grade_of(room, room.beto)
    )


def bank_offer(room: Room, player: PlayerDTO, amount: str = "100") -> LoanOfferDTO:
    quote = room.sim.quote_loan(player, player.client_id, Decimal(amount), 12)
    return next(o for o in quote.offers if o.bank_id == room.bank.terms.id)


def put_on_the_book(
    room: Room,
    grade: CreditGrade,
    credit: str,
    *,
    deposits: str = "0",
    product: BankProduct = BankProduct.DAILY_CDB,
    cash: str = "0",
) -> None:
    """O banco com `credit` emprestado ao público da nota, `deposits` captados em `product`
    e o caixa mudado em `cash`."""
    cell = BankCellDTO(
        line=BankCreditLine.PERSONAL, grade=grade, current=Decimal(credit), overdue=[]
    )
    state = room.bank.terms.state.model_copy(update={"cells": [cell]})
    if Decimal(deposits):
        held = BankDepositDTO(
            product=product, balance=Decimal(deposits), rate=Decimal(1)
        )
        state = state.model_copy(update={"deposits": [held]})
    book(room.sim).record(room.bank, state)
    if Decimal(cash):
        move_cash(room.sim._engine, room.bank.account.client_id, Decimal(cash))


def public_balance(room: Room, grade: CreditGrade) -> Decimal:
    return next(
        cell.current
        for cell in room.bank.terms.state.cells
        if (cell.line, cell.grade) == (BankCreditLine.PERSONAL, grade)
    )


@pytest.fixture
def room(started) -> Room:  # noqa: F811
    return lending_room()


def run_late(room: Room, loan: Loan) -> None:
    """Tira o caixa de quem deve e roda até a primeira parcela atrasar."""
    while not loan.overdue:
        cash = room.cash(room.beto.client_id)
        if cash > 0:
            move_cash(room.sim._engine, room.beto.client_id, -cash)
        room.sim.next_tick()


def month_losses(room: Room) -> Decimal:
    return room.bank.terms.state.month.losses


def test_the_money_leaves_the_bank_and_comes_back_to_it(room):
    before = room.both_sides()
    equity = book(room.sim).balance(room.bank).equity
    credit = room.sim._engine.credit_book

    loan = room.borrow(room.beto)

    assert room.cash(room.beto.client_id) == 12000
    assert room.cash(room.bank.account.client_id) == 8000
    assert room.both_sides() == before
    assert room.entry().carried == 2000
    assert book(room.sim).balance(room.bank).equity == equity
    assert credit.lender_of(loan.loan_id) == "Aura"

    room.sim.prepay_loan(
        room.beto,
        room.beto.client_id,
        loan.loan_id,
        Decimal(500),
        PrepaymentMode.SHORTEN_TERM,
    )
    assert room.both_sides() == before
    assert room.entry().carried == pytest.approx(Decimal(1500), abs=CENT)

    room.sim.payoff_loan(room.beto, room.beto.client_id, loan.loan_id)
    assert room.both_sides() == before
    assert room.bank.terms.state.player_loans == []


def test_each_installment_reaches_the_bank(room, monkeypatch):
    engine = room.sim._engine
    lending = book(room.sim).lending
    received: list[Decimal] = []
    paid: list[Decimal] = []
    repaid = lending.repaid
    pay = engine.pay_loan

    def spy_repaid(loan, amount):
        before = room.cash(room.bank.account.client_id)
        repaid(loan, amount)
        received.append(room.cash(room.bank.account.client_id) - before)

    def spy_pay(client_id, amount):
        paid.append(amount)
        pay(client_id, amount)

    monkeypatch.setattr(lending, "repaid", spy_repaid)
    monkeypatch.setattr(engine, "pay_loan", spy_pay)
    room.borrow(room.beto, months=6)

    while room.bank.terms.state.player_loans:
        room.sim.next_tick()

    assert len(paid) == 6
    assert received == paid
    assert sum(received) > 2000


def test_late_payment_fees_go_to_the_bank(room):
    loan = room.borrow(room.beto)
    run_late(room, loan)
    for _ in range(5):
        room.sim.next_tick()
    move_cash(room.sim._engine, room.beto.client_id, Decimal(5000))
    before = room.both_sides()

    room.sim.pay_overdue(room.beto, room.beto.client_id, loan.loan_id)

    assert loan.overdue == []
    assert room.both_sides() == before


def test_a_person_owes_up_to_a_quarter_of_the_bank_equity(room):
    lending = book(room.sim).lending
    assert lending.person_limit(room.bank) == PERSON_LIMIT

    with pytest.raises(ConflictError, match="uma pessoa só"):
        room.borrow(room.beto, PERSON_LIMIT + CENT)

    room.borrow(room.beto, PERSON_LIMIT)

    with pytest.raises(ConflictError, match="uma pessoa só"):
        room.borrow(room.beto, CENT)
    # O limite é de cada pessoa: outro jogador tem o dele
    room.borrow(room.caio, Decimal(200))


def test_the_bank_lends_down_to_the_minimum_basel(room):
    # Crédito e depósito do mesmo valor: o patrimônio fica e o ativo de risco sobe
    # O CDB com prazo não pede caixa guardado: só a Basileia prende
    put_on_the_book(
        room,
        other_grade(room),
        "126000",
        deposits="126000",
        product=BankProduct.TERM_CDB,
    )
    most = bank_offer(room, room.beto).max_amount
    assert 0 < most < PERSON_LIMIT

    with pytest.raises(ConflictError, match="Basileia"):
        room.borrow(room.beto, most + CENT)
    room.borrow(room.beto, most)

    assert book(room.sim).balance(room.bank).healthy


def test_below_the_minimum_basel_the_bank_lends_nothing_even_by_swapping(room):
    grade = grade_of(room, room.beto)
    put_on_the_book(room, grade, "200000", deposits="200000")
    assert not book(room.sim).balance(room.bank).healthy

    assert bank_offer(room, room.beto).max_amount == 0
    with pytest.raises(ConflictError, match="Basileia"):
        room.borrow(room.beto, Decimal(100))
    assert public_balance(room, grade) == 200000


def test_the_paused_credit_refuses_new_loans_and_keeps_the_open_ones(room):
    loan = room.borrow(room.beto, Decimal(500))
    book(room.sim).change_pause(room.bank, "credit", True)

    offer = bank_offer(room, room.beto)
    assert (offer.unavailable, offer.max_amount) == ("O banco pausou os empréstimos", 0)
    with pytest.raises(ConflictError, match="pausou os empréstimos"):
        room.borrow(room.beto, Decimal(100))

    owed = loan.balance_on(room.sim._current_date)
    for _ in range(30):
        room.sim.next_tick()
    assert loan.balance_on(room.sim._current_date) < owed

    book(room.sim).change_pause(room.bank, "credit", False)
    assert bank_offer(room, room.beto).unavailable is None


def test_the_paused_bank_leaves_the_whole_demand_to_the_others(room):
    other = book(room.sim).found(
        ticker="BRUM3", name="Bruma", founder=room.beto, capital=CAPITAL
    )

    def lent() -> tuple[Decimal, Decimal]:
        before = [bank.terms.state.month.lent for bank in (room.bank, other)]
        room.sim.next_tick()
        return (
            room.bank.terms.state.month.lent - before[0],
            other.terms.state.month.lent - before[1],
        )

    shared, split = lent()
    book(room.sim).change_pause(other, "credit", True)
    alone, paused = lent()

    # Bancos iguais dividem a procura ao meio; pausado um, o outro leva a procura inteira
    assert shared == pytest.approx(split, abs=CENT)
    assert paused == 0
    assert alone == pytest.approx(shared + split, rel=Decimal("0.01"))


def test_the_bank_lends_only_the_cash_above_the_reserve(room):
    put_on_the_book(room, other_grade(room), "9000", cash="-9000")

    with pytest.raises(ConflictError, match="caixa livre"):
        room.borrow(room.beto, Decimal("1000.01"))
    room.borrow(room.beto, Decimal(1000))


def test_without_cash_the_public_of_the_grade_gives_way_to_the_player(room):
    grade = grade_of(room, room.beto)
    put_on_the_book(room, grade, "10000", cash="-10000")
    before = book(room.sim).balance(room.bank)
    assert bank_offer(room, room.beto).max_amount == PERSON_LIMIT

    room.borrow(room.beto, Decimal(2000))

    after = book(room.sim).balance(room.bank)
    assert room.cash(room.bank.account.client_id) == 0
    assert public_balance(room, grade) == 8000
    assert room.entry().carried == 2000
    assert room.bank.terms.state.month.lent == 2000
    # O crédito só muda de devedor: o patrimônio e a Basileia ficam
    assert (after.equity, after.basel) == (before.equity, before.basel)


def test_the_swap_leaves_the_cash_kept_for_withdrawals(room):
    grade = grade_of(room, room.beto)
    # R$ 10.000 no CDB diário: 35% ficam guardados, e sobram R$ 500 livres
    put_on_the_book(room, grade, "12000", deposits="10000", cash="-6000")

    room.borrow(room.beto, Decimal(1500))

    bank = book(room.sim)
    kept = reserved_cash(bank.balance(room.bank), room.bank.terms.plan, Decimal(10000))
    assert room.cash(room.bank.account.client_id) == pytest.approx(kept, abs=CENT)
    assert public_balance(room, grade) == pytest.approx(
        12000 - (1500 - (4000 - kept)), abs=CENT
    )


def test_two_requests_at_once_share_the_same_cash(room):
    put_on_the_book(room, other_grade(room), "9000", cash="-9000")
    refused: list[Exception] = []
    barrier = threading.Barrier(2)

    def ask(player: PlayerDTO) -> None:
        barrier.wait()
        try:
            room.sim.contract_loan(
                player, player.client_id, Decimal(1000), 12, room.bank.terms.id
            )
        except ConflictError as error:
            refused.append(error)

    threads = [
        threading.Thread(target=ask, args=(player,))
        for player in (room.beto, room.caio)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)

    assert len(refused) == 1
    assert room.cash(room.bank.account.client_id) == 0
    assert len(room.bank.terms.state.player_loans) == 1


def test_the_owner_and_the_bots_are_refused(started):  # noqa: F811
    room = lending_room("Bot")
    bot = seats(room.sim)["Bot"]

    with pytest.raises(ConflictError, match="seu banco"):
        room.borrow(room.ana)
    with pytest.raises(ConflictError, match="bot"):
        room.borrow(bot)

    assert room.bank.terms.state.player_loans == []


def test_the_team_of_the_owner_is_refused(room, monkeypatch):
    lending = book(room.sim).lending
    teams = {room.ana.id: 1, room.beto.id: 1, room.caio.id: 2}
    monkeypatch.setattr(lending, "_teams", lambda: teams)

    with pytest.raises(ConflictError, match="equipe"):
        room.borrow(room.beto)
    room.borrow(room.caio)


@pytest.mark.parametrize(
    ("operators", "refused"), [([1], True), ([2, 1], True), ([2], False)]
)
def test_the_fund_the_owner_manages_is_refused(room, monkeypatch, operators, refused):
    """`operators` diz quem gere a gestora, gestor principal primeiro; 1 é o dono do banco."""
    lending = book(room.sim).lending
    people = {1: room.ana.id, 2: room.beto.id}
    account = room.caio.client_id
    monkeypatch.setattr(lending, "_fund_of", lambda _: (people[operators[0]], "Gest"))
    monkeypatch.setattr(
        lending, "_fund_operators", lambda _: [people[i] for i in operators]
    )

    reason = lending._refusal(room.bank, account, CreditGrade.A)

    assert (reason == "É o banco de quem gere a gestora") is refused


@pytest.mark.parametrize("closed", ["grade", "line"])
def test_the_bank_lends_to_the_grades_it_gives_personal_credit_to(room, closed):
    grade = grade_of(room, room.beto)
    if closed == "grade":
        set_credit(room, grades={other_grade(room): Decimal(1)})
    else:
        set_credit(room, lines={BankCreditLine.MORTGAGE: Decimal(1)})

    with pytest.raises(ConflictError, match="sua nota"):
        room.borrow(room.beto)

    offer = bank_offer(room, room.beto)
    assert (offer.unavailable, offer.max_amount) == (
        "Este banco não empresta à sua nota",
        0,
    )
    assert grade_of(room, room.beto) == grade


def test_every_bank_of_the_room_shows_the_open_offers_first(room):
    other = found(room.sim, room.beto, CAPITAL, ticker="BETO3")

    quote = room.sim.quote_loan(room.beto, room.beto.client_id, Decimal(1000), 12)

    house, open_offer, own = quote.offers
    assert house.bank_id is None
    assert (open_offer.bank_id, open_offer.unavailable) == (room.bank.terms.id, None)
    assert (own.bank_id, own.unavailable) == (other.terms.id, "É o seu banco")


def test_the_player_pays_the_note_plus_the_price_of_the_bank(room, monkeypatch):
    day = room.sim._current_date
    credit = room.sim._engine.credit_book
    offer_of = credit.offer

    # Uma nota de spread alto, para o ajuste inteiro caber acima do piso
    def weak_spread(client_id, on):
        offer = offer_of(client_id, on)
        spread = Decimal("0.10")
        return replace(
            offer,
            tier=replace(offer.tier, spread=spread),
            annual_rate=offer.selic + spread,
        )

    monkeypatch.setattr(credit, "offer", weak_spread)
    market = bank_offer(room, room.beto).annual_rate
    set_credit(room, adjustment="0.02")
    dear = bank_offer(room, room.beto).annual_rate
    set_credit(room, adjustment="-0.02")
    cheap = bank_offer(room, room.beto).annual_rate

    near = Decimal("0.000002")
    assert dear == pytest.approx(market + Decimal("0.02"), abs=near)
    assert cheap == pytest.approx(market - Decimal("0.02"), abs=near)
    floor = player_loan_floor(
        credit.offer(room.beto.client_id, day).selic,
        credit.offer(room.beto.client_id, day).best_fixed_income_rate,
    )
    assert cheap >= floor - near
    loan = room.borrow(room.beto, Decimal(1000))
    assert loan.annual_rate == cheap


def test_the_price_stops_at_the_floor_of_the_day(room, monkeypatch):
    day = room.sim._current_date
    credit = room.sim._engine.credit_book
    offer_of = credit.offer

    # Uma nota de spread baixo: o juro de mercado menos o ajuste passa do piso
    def strong_spread(client_id, on):
        offer = offer_of(client_id, on)
        spread = Decimal("0.02")
        return replace(
            offer,
            tier=replace(offer.tier, spread=spread),
            annual_rate=offer.selic + spread,
        )

    monkeypatch.setattr(credit, "offer", strong_spread)
    set_credit(room, adjustment="-0.02")
    offer = credit.offer(room.beto.client_id, day)
    floor = player_loan_floor(offer.selic, offer.best_fixed_income_rate)

    assert bank_offer(room, room.beto).annual_rate == pytest.approx(
        floor, abs=Decimal("0.000001")
    )


def test_the_price_of_the_credit_already_given_stays(room):
    set_credit(room, adjustment="0.02")
    run(room, 5)
    held = {
        (cell.line, cell.grade): cell.adjustment for cell in room.bank.terms.state.cells
    }
    assert held and set(held.values()) == {Decimal("0.02")}

    set_credit(room, adjustment="-0.02")

    for cell in room.bank.terms.state.cells:
        assert cell.adjustment == Decimal("0.02")
    run(room, 1)
    for cell in room.bank.terms.state.cells:
        assert Decimal("-0.02") < cell.adjustment < Decimal("0.02")


def test_the_late_balance_turns_into_loss_after_ninety_days(room):
    loan = room.borrow(room.beto)
    run_late(room, loan)
    lending = book(room.sim).lending
    due = loan.overdue[0].due_date
    lending.accrue([room.bank], due + timedelta(days=90))
    carried = room.entry().carried
    assert carried > 0 and not room.entry().written_off
    losses = month_losses(room)
    day = due + timedelta(days=91)
    debt = loan.debt_on(day)

    lending.accrue([room.bank], day)

    assert room.entry().written_off and room.entry().carried == 0
    assert month_losses(room) == losses + carried
    # A dívida de quem deve é a mesma
    assert loan.debt_on(day) == debt

    move_cash(room.sim._engine, room.beto.client_id, Decimal(5000))
    before = room.both_sides()
    income = room.bank.terms.state.month.interest_income
    bank_cash = room.cash(room.bank.account.client_id)

    room.sim.payoff_loan(room.beto, room.beto.client_id, loan.loan_id)

    received = room.cash(room.bank.account.client_id) - bank_cash
    assert received > 0
    assert room.both_sides() == before
    assert room.bank.terms.state.month.interest_income == income + received
    assert room.bank.terms.state.player_loans == []


@pytest.mark.parametrize("gone", ["eliminated", "vanished"])
def test_the_debtor_who_leaves_turns_the_balance_into_loss(room, monkeypatch, gone):
    room.borrow(room.beto)
    lending = book(room.sim).lending
    carried = room.entry().carried
    if gone == "eliminated":
        monkeypatch.setattr(lending, "_eliminated", lambda: {room.beto.id})
    else:
        monkeypatch.setattr(lending, "_contracts", lambda: {})

    lending.accrue([room.bank], room.sim._current_date)

    assert month_losses(room) == carried
    assert sum((e.carried for e in room.bank.terms.state.player_loans), Decimal(0)) == 0


def test_the_loan_of_a_broken_bank_stays_with_the_debtor(room):
    loan = room.borrow(room.beto)
    credit = room.sim._engine.credit_book

    before = room.cash(room.bank.account.client_id)
    book(room.sim).settle_debts(room.bank)

    # O contrato em dia de R$ 2.000 é vendido por 80%
    bank_cash = room.cash(room.bank.account.client_id)
    assert bank_cash - before == 1600
    assert room.bank.terms.state.player_loans == []
    assert credit.lender_of(loan.loan_id) is None
    assert credit.loans(room.beto.client_id) == [loan]
    room.sim.payoff_loan(room.beto, room.beto.client_id, loan.loan_id)
    assert room.cash(room.bank.account.client_id) == bank_cash


def test_the_late_loan_of_a_broken_bank_is_sold_for_what_is_recovered(room):
    loan = room.borrow(room.beto)
    run_late(room, loan)
    client_id = room.bank.account.client_id
    before = room.cash(client_id)

    book(room.sim).settle_debts(room.bank)

    owed = loan.balance_on(room.sim._current_date)
    assert room.cash(client_id) - before == pytest.approx(
        owed * Decimal("0.3"), abs=CENT
    )
    assert room.sim._engine.credit_book.loans(room.beto.client_id) == [loan]


def test_the_sold_loans_go_to_whoever_the_broken_bank_owes(room):
    sim, bank = room.sim, room.bank
    client_id = bank.account.client_id
    room.borrow(room.beto)
    move_cash(sim._engine, client_id, -room.cash(client_id))
    owed = [
        BankDepositDTO(
            product=BankProduct.DAILY_CDB, balance=Decimal(3200), rate=Decimal(1)
        )
    ]
    book(sim)._set_state(
        bank, bank.terms.state.model_copy(update={"cells": [], "deposits": owed})
    )

    book(sim)._fail(bank, BankBreakReason.DEADLINE)
    assert room.cash(client_id) == 1600
    [estate] = book(sim)._estates.open()
    settlement = book(sim)._estates.settle_due(required(estate.state.payday))

    # R$ 1.600 da venda para R$ 3.200 devidos ao público
    assert settlement[0].fraction == Decimal("0.5")


def contracts(room: Room) -> list[tuple[object, ...]]:
    """Cada empréstimo em aberto da sala, com o credor e o que está atrasado."""
    credit = room.sim._engine.credit_book
    return [
        (
            loan.loan_id,
            loan.annual_rate,
            loan.principal,
            [(late.number, late.amount) for late in loan.overdue],
            credit.lender_of(loan.loan_id),
        )
        for player in (room.beto, room.caio)
        for loan in credit.loans(player.client_id)
    ]


def test_the_late_loans_come_back_the_same_after_reopening(room):
    loan = room.borrow(room.beto)
    room.sim.contract_loan(room.caio, room.caio.client_id, Decimal(1000), 12)
    run_late(room, loan)
    open_contracts = contracts(room)
    plan = room.bank.terms.plan
    on_the_bank = [e.loan_id for e in room.bank.terms.state.player_loans]

    after = room.reload()

    # A retomada já roda o pregão seguinte: contratos, credor e atraso são os mesmos
    assert contracts(after) == open_contracts
    assert after.bank.terms.plan == plan
    assert [e.loan_id for e in after.bank.terms.state.player_loans] == on_the_bank


# =========================
# Troca de devedor com o banco em uso
# =========================

SIX_MONTHS = 126


def run(room: Room, sessions: int) -> None:
    for _ in range(sessions):
        room.sim.next_tick()


def test_a_bank_that_lent_all_the_cash_still_serves_a_friend_months_later(room):
    run(room, SIX_MONTHS)
    bill = book(room.sim).balance(room.bank).turn_bill
    assert room.cash(room.bank.account.client_id) == pytest.approx(bill, abs=Decimal(1))
    grade = grade_of(room, room.beto)
    lent = public_balance(room, grade)
    cash = room.cash(room.bank.account.client_id)
    amount = bank_offer(room, room.beto).max_amount
    assert amount > 0

    room.borrow(room.beto, amount)

    assert public_balance(room, grade) == pytest.approx(lent - amount, abs=CENT)
    assert room.cash(room.bank.account.client_id) == pytest.approx(cash, abs=CENT)


# =========================
# Ganho certo
# =========================

# (percentual do CDI mais alto da vitrine, se o título é isento de IR)
MARKET_CDI_TITLES = [(Decimal("1.20"), False), (Decimal("1.02"), True)]
# Prazo em anos e a alíquota de IR de quem resgata nele
HORIZONS = [
    (Decimal("0.5"), Decimal("0.225")),
    (Decimal(1), Decimal("0.175")),
    (Decimal(2), Decimal("0.15")),
    (Decimal(6), Decimal("0.15")),
]
SELICS = [Decimal(percent) / 100 for percent in range(5, 31)]


def cdi_of(selic: Decimal) -> Decimal:
    return selic - Decimal("0.001")


def net_yearly(cdi: Decimal, share: Decimal, years: Decimal, tax: Decimal) -> Decimal:
    """O que um título de `share` do CDI rende por ano, já sem o IR, acumulando dia a dia
    como o jogo acumula."""
    daily = period_rate(cdi, 252) * share
    total = (1 + daily) ** int(years * 252) - 1
    return (1 + total * (1 - tax)) ** (1 / years) - 1


@pytest.mark.parametrize(("share", "exempt"), MARKET_CDI_TITLES)
def test_borrowing_at_the_floor_to_buy_a_market_title_loses(share, exempt):
    for selic in SELICS:
        cdi = cdi_of(selic)
        # O piso enxerga a taxa do título à venda
        floor = player_loan_floor(selic, cdi * share)
        for years, tax in HORIZONS:
            assert net_yearly(cdi, share, years, Decimal(0) if exempt else tax) < floor


def test_another_banks_title_at_the_ceiling_pays_above_the_floor_only_with_high_selic():
    """O título de banco de jogador fica fora do piso: quem paga o teto banca o ganho."""
    ceiling = PRODUCTS[BankProduct.TERM_CDB].rate_cap
    tax = Decimal("0.15")
    years = Decimal(2)
    for selic in SELICS:
        floor = player_loan_floor(selic, None)
        # Pela taxa ao ano que a tela mostra, não há ganho até 18% de SELIC
        if selic <= Decimal("0.18"):
            assert cdi_of(selic) * ceiling * (1 - tax) <= floor
        # Acumulando o CDI dia a dia por 24 meses, o ganho começa perto de 15%
        gain = net_yearly(cdi_of(selic), ceiling, years, tax) - floor
        assert (gain > 0) is (selic >= Decimal("0.15"))
    gain = net_yearly(cdi_of(Decimal("0.30")), ceiling, years, tax) - Decimal("0.32")
    assert gain == pytest.approx(Decimal("0.032"), abs=Decimal("0.001"))


def test_a_change_in_the_bank_recalculates_the_open_quote(
    room, monkeypatch: pytest.MonkeyPatch
):
    sent: list[tuple[str, Any]] = []

    async def emit(event: str, payload: Any, to: str) -> None:
        sent.append((event, payload))

    broker = SocketBroker(cast(AsyncServer, SimpleNamespace(emit=emit)))
    broker.bind_event_loop(cast(asyncio.AbstractEventLoop, object()))
    monkeypatch.setattr(
        ws_broker.asyncio,
        "run_coroutine_threadsafe",
        lambda coro, _loop: asyncio.run(coro),
    )
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: broker)
    monkeypatch.setattr(UserManager, "get_player", lambda _client_id: room.beto)
    bank_id = room.bank.terms.id
    event = f"loan_quote_preview:{bank_id}"
    broker.register_client(room.beto.client_id, "tab")
    broker.update_subscription("tab", [event])
    # Quase todo o dinheiro do banco já está emprestado: o máximo de quem pede é o caixa que sobra
    put_on_the_book(room, other_grade(room), "9000", cash="-9000")
    asked = room.sim.watch_preview(
        LOAN_QUOTE, room.beto, str(bank_id), (Decimal(100), 12, bank_id)
    )

    # O empréstimo de outra pessoa mexe no caixa do banco, e só o livro dele avisa beto
    room.borrow(room.caio, Decimal(200))
    # A próxima operação sincronizada publica o que ficou marcado
    room.sim.get_credit(room.beto, room.beto.client_id)

    [quote] = [p for e, p in sent if e == event]
    [offer] = [o for o in quote["preview"]["offers"] if o["bank_id"] == bank_id]
    [before] = [o for o in asked.offers if o.bank_id == bank_id]
    assert Decimal(offer["max_amount"]) < before.max_amount
