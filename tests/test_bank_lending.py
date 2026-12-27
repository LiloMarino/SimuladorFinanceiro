"""O banco de um jogador emprestando a quem joga: o dinheiro, os limites, as recusas, o
atraso e o que sobrevive ao fechar e abrir a partida."""

from __future__ import annotations

import threading
from dataclasses import dataclass, replace
from datetime import timedelta
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.bank import (
    BankCellDTO,
    BankDepositDTO,
    BankMonthTotalsDTO,
    BankPlanDTO,
    BankPlayerReserveDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    BankBreakReason,
    BankCreditLine,
    BankProduct,
    CreditGrade,
    PrepaymentMode,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.indicators import period_rate
from backend.core.money import CENT
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.utils import required
from backend.features.banks.book import Bank
from backend.features.banks.day import (
    MonthClose,
    credit_wish,
    payout_amount,
)
from backend.features.banks.day import player_reserve_status as reserve_of
from backend.features.banks.rules import (
    MAX_PLAYER_DISCOUNT,
    PRODUCTS,
    player_loan_floor,
)
from backend.features.credit.credit_book import Loan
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
    set_lending(sim, bank)
    return Room(sim, ana, players["Beto"], players["Caio"], bank)


def set_lending(
    sim: Simulation,
    bank: Bank,
    *,
    lends: bool = True,
    discount: Decimal = Decimal(0),
    reserve: Decimal = Decimal("0.25"),
) -> None:
    book(sim).change_lending(
        bank,
        lend_to_players=lends,
        player_discount=discount,
        player_reserve=reserve,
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
    room.borrow(room.caio, Decimal(1000))


def test_the_bank_lends_down_to_the_minimum_basel(room):
    cells = [
        BankCellDTO(
            line=BankCreditLine.PERSONAL,
            grade=CreditGrade.A,
            current=Decimal(126000),
            overdue=[],
        )
    ]
    # Crédito e depósito do mesmo valor: o patrimônio fica e o ativo de risco sobe
    state = room.bank.terms.state.model_copy(
        update={
            "cells": cells,
            "deposits": [
                BankDepositDTO(product=BankProduct.TERM_CDB, balance=Decimal(126000))
            ],
        }
    )
    book(room.sim).record(room.bank, state)
    most = book(room.sim).lending.room(room.bank)
    assert 0 < most < PERSON_LIMIT

    with pytest.raises(ConflictError, match="Basileia"):
        room.borrow(room.beto, most + CENT)
    room.borrow(room.beto, most)

    assert book(room.sim).balance(room.bank).healthy


def test_the_bank_lends_only_the_cash_above_the_reserve(room):
    move_cash(room.sim._engine, room.bank.account.client_id, Decimal(-9000))
    book(room.sim).record(
        room.bank,
        room.bank.terms.state.model_copy(
            update={
                "cells": [
                    BankCellDTO(
                        line=BankCreditLine.PERSONAL,
                        grade=CreditGrade.A,
                        current=Decimal(9000),
                        overdue=[],
                    )
                ]
            }
        ),
    )

    with pytest.raises(ConflictError, match="caixa livre"):
        room.borrow(room.beto, Decimal("1000.01"))
    room.borrow(room.beto, Decimal(1000))


def test_two_requests_at_once_share_the_same_cash(room):
    move_cash(room.sim._engine, room.bank.account.client_id, Decimal(-9000))
    book(room.sim).record(
        room.bank,
        room.bank.terms.state.model_copy(
            update={
                "cells": [
                    BankCellDTO(
                        line=BankCreditLine.PERSONAL,
                        grade=CreditGrade.A,
                        current=Decimal(9000),
                        overdue=[],
                    )
                ]
            }
        ),
    )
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

    reason = lending._refusal(room.bank, account)

    assert (reason == "É o banco de quem gere a gestora") is refused


def test_the_bank_lends_only_when_the_owner_turns_it_on(room):
    set_lending(room.sim, room.bank, lends=False)

    with pytest.raises(ConflictError, match="não empresta"):
        room.borrow(room.beto)
    quote = room.sim.quote_loan(room.beto, room.beto.client_id, Decimal(1000), 12)
    assert quote.offers == []


def test_the_discount_stops_at_the_floor_of_the_day(room, monkeypatch):
    with pytest.raises(UnprocessableEntityError, match="desconto"):
        set_lending(
            room.sim, room.bank, discount=MAX_PLAYER_DISCOUNT + Decimal("0.0001")
        )
    set_lending(room.sim, room.bank, discount=MAX_PLAYER_DISCOUNT)
    day = room.sim._current_date
    credit = room.sim._engine.credit_book
    offer_of = credit.offer

    # Uma nota de spread alto, para o desconto inteiro caber acima do piso
    def weak_grade(client_id, on):
        offer = offer_of(client_id, on)
        spread = Decimal("0.10")
        return replace(
            offer,
            tier=replace(offer.tier, spread=spread),
            annual_rate=offer.selic + spread,
        )

    monkeypatch.setattr(credit, "offer", weak_grade)
    offer = credit.offer(room.beto.client_id, day)
    floor = player_loan_floor(offer.selic, offer.best_fixed_income_rate)

    quote = room.sim.quote_loan(
        room.beto, room.beto.client_id, Decimal(1000), 12, room.bank.terms.id
    )
    house, bank = quote.offers

    assert bank.annual_rate == pytest.approx(floor, abs=Decimal("0.000001"))
    assert bank.annual_rate >= offer.selic + Decimal("0.02") - Decimal("0.000001")
    assert quote.annual_rate == bank.annual_rate
    assert bank.annual_rate < house.annual_rate
    assert bank.cheapest and not house.cheapest
    loan = room.borrow(room.beto, Decimal(1000))
    assert loan.annual_rate == bank.annual_rate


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
# Caixa reservado a quem joga
# =========================

SIX_MONTHS = 126


def reserve_status(room: Room) -> BankPlayerReserveDTO:
    lending = book(room.sim).lending
    preview = lending.preview(
        room.bank,
        Decimal(0),
        room.bank.terms.plan.player_reserve,
        room.sim._current_date,
    )
    return preview.reserve


def run(room: Room, sessions: int) -> None:
    for _ in range(sessions):
        room.sim.next_tick()


def test_a_bank_with_only_capital_still_serves_a_friend_months_later(room):
    run(room, SIX_MONTHS)
    bank = book(room.sim)
    equity = bank.balance(room.bank).equity
    reserved = reserve_status(room)

    assert bank.balance(room.bank).total_current > 0
    assert reserved.missing == 0
    assert reserved.cash == pytest.approx(equity / 4, abs=CENT)
    assert bank.lending.room(room.bank) == pytest.approx(equity / 4, abs=Decimal(1))
    room.borrow(room.beto, Decimal(2000))


@pytest.mark.parametrize(("lends", "reserve"), [(True, "0"), (False, "0.25")])
def test_without_a_reserve_the_public_takes_all_the_cash(room, lends, reserve):
    set_lending(room.sim, room.bank, lends=lends, reserve=Decimal(reserve))

    run(room, SIX_MONTHS)

    # Só fica no caixa a conta da próxima virada do mês
    bill = book(room.sim).balance(room.bank).turn_bill
    assert bill > 0
    assert room.cash(room.bank.account.client_id) == pytest.approx(bill, abs=Decimal(1))


def test_the_reserve_changes_the_public_credit_and_the_payout_only_when_on(room):
    # R$ 3.000 de caixa livre num patrimônio de R$ 10.000
    balance = replace(book(room.sim).balance(room.bank), held=Decimal(7000))
    plan = room.bank.terms.plan
    close = MonthClose(
        room.bank.terms.state,
        BankMonthTotalsDTO(),
        Decimal(0),
        Decimal(0),
        profit=Decimal(10000),
        tax=Decimal(0),
    )
    off = plan.model_copy(update={"lend_to_players": False})
    zero = plan.model_copy(update={"player_reserve": Decimal(0)})

    for same_as_before in (off, zero):
        assert (
            credit_wish(balance, same_as_before, Decimal(0), Decimal(0)).by_cash == 3000
        )
        assert (
            payout_amount(close, balance, same_as_before, Decimal(0), Decimal(0))
            == 3000
        )
    assert credit_wish(balance, plan, Decimal(0), Decimal(0)).by_cash == 500
    assert payout_amount(close, balance, plan, Decimal(0), Decimal(0)) == 500
    # A reserva vem depois do caixa guardado para saques: R$ 1.750 de R$ 5.000 no CDB
    saving = reserve_of(balance, plan, Decimal(5000), Decimal(0))
    assert (saving.cash, saving.missing) == (1250, 1250)


def test_what_the_players_owe_uses_up_the_reserve(room):
    assert reserve_status(room).cash == PERSON_LIMIT

    room.borrow(room.beto, Decimal(2000))
    assert reserve_status(room).cash == 500

    room.borrow(room.caio, Decimal(1000))
    assert reserve_status(room) == BankPlayerReserveDTO(
        cash=Decimal(0), missing=Decimal(0)
    )


def test_the_reserve_forms_with_the_installments_of_the_public(room):
    set_lending(room.sim, room.bank, lends=False)
    run(room, 20)
    credit = book(room.sim).balance(room.bank).total_current
    set_lending(room.sim, room.bank)
    before = reserve_status(room)

    run(room, 40)
    after = reserve_status(room)

    assert before.cash < 100
    assert before.missing > 2000
    assert after.cash > before.cash
    assert after.missing < before.missing
    assert book(room.sim).balance(room.bank).total_current < credit


@pytest.mark.parametrize("reserve", ["0.03", "0.55"])
def test_the_reserve_goes_from_zero_to_half_in_steps(room, reserve):
    with pytest.raises(UnprocessableEntityError, match="reserva"):
        set_lending(room.sim, room.bank, reserve=Decimal(reserve))


def test_a_plan_saved_without_the_lending_opens_off_with_the_default(room):
    saved = room.bank.terms.plan.model_dump(mode="json")
    for field in ("lend_to_players", "player_discount", "player_reserve"):
        del saved[field]

    plan = BankPlanDTO.model_validate(saved)

    assert not plan.lend_to_players
    assert plan.player_reserve == Decimal("0.25")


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
