"""A corrida para sacar, a quebra do banco, o FGC e o rateio, na partida real."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.bank import (
    BankCellDTO,
    BankDepositDTO,
    BankMarketDTO,
    BankMonthTotalsDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    BankBreakReason,
    BankCreditLine,
    BankProduct,
    CashflowEventType,
    CreditGrade,
)
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.money import CENT
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.utils import required
from backend.features.banks.book import Bank
from backend.features.banks.rules import PRODUCTS, SESSIONS_PER_MONTH
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from tests.fakes import move_cash
from tests.test_bank_book import book, found, open_capture
from tests.test_bank_routes import _Radio
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

DAILY = BankProduct.DAILY_CDB
# O crédito pessoal das contas abaixo, que pesa 75% na Basileia: 75.000 de ativo de risco
LOANS = Decimal(100000)
RISK = Decimal(75000)

type Room = tuple[Simulation, PlayerDTO, PlayerDTO, PlayerDTO, Bank]


def player(sim: Simulation, nickname: str) -> PlayerDTO:
    return next(
        p
        for p in repository.player.participants(sim.settings.id)
        if p.nickname == nickname
    )


@pytest.fixture
def room(started) -> Room:  # noqa: F811
    """O banco de Ana com volume de sobra em cada título; Beto e Caio com caixa para aplicar."""
    sim, ana = empty_match(
        "Beto", "Caio", rules={"bank_enabled": True, "funds_enabled": True}
    )
    beto, caio = player(sim, "Beto"), player(sim, "Caio")
    move_cash(sim._engine, beto.client_id, Decimal(10**6))
    move_cash(sim._engine, caio.client_id, Decimal(10**6))
    bank = found(sim, ana, Decimal(10000))
    book(sim).change_capture(bank, open_capture("10000000"))
    sim.next_tick()
    return sim, ana, beto, caio, bank


def cash(sim: Simulation, client_id) -> Decimal:
    return sim._engine.get_cash(client_id)


def buy(sim: Simulation, bank: Bank, buyer, amount: int, product=DAILY) -> None:
    asset = required(book(sim).open_issuance(bank, product)).asset
    sim.buy_fixed_income(buyer, asset, Decimal(amount))


def set_cash(sim: Simulation, bank: Bank, amount: Decimal) -> None:
    client_id = bank.account.client_id
    delta = amount - cash(sim, client_id)
    # O tipo do lançamento carrega o sinal, que é o que a retomada lê
    kind = (
        CashflowEventType.BANK_LOAN_REPAID
        if delta > 0
        else CashflowEventType.BANK_LOAN_GRANTED
    )
    sim._engine.move_bank_cash(client_id, delta, kind)


def set_state(sim: Simulation, bank: Bank, **changes: object) -> None:
    book(sim)._set_state(bank, bank.terms.state.model_copy(update=changes))
    book(sim).market.save(bank)


def empty_book(sim: Simulation, bank: Bank, amount: Decimal) -> None:
    """O banco só com `amount` no caixa e os títulos de jogador a pagar."""
    set_cash(sim, bank, amount)
    set_state(sim, bank, cells=[], deposits=[])


def at_basel(sim: Simulation, bank: Bank, basel: str) -> Decimal:
    """Põe o banco exatamente nesta Basileia; devolve o saldo do público na liquidez diária."""
    deposits = cash(sim, bank.account.client_id) + LOANS - Decimal(basel) * RISK
    set_state(
        sim,
        bank,
        cells=[
            BankCellDTO(
                line=BankCreditLine.PERSONAL, grade=CreditGrade.AAA, current=LOANS
            )
        ],
        deposits=[BankDepositDTO(product=DAILY, balance=deposits, rate=Decimal(1))],
        securities=Decimal(0),
        month=BankMonthTotalsDTO(),
        tax_loss=Decimal(0),
    )
    return deposits


def fail(sim: Simulation, bank: Bank) -> None:
    book(sim)._fail(bank, BankBreakReason.DEADLINE)


def reload(sim: Simulation) -> Simulation:
    """Fecha a partida e a abre de novo do banco de dados; a retomada roda um pregão."""
    EventManager.flush()
    summary = required(repository.simulation.get_simulation(sim.settings.id))
    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)
    return SimulationManager.get_active_simulation()


def statement_count(sim: Simulation, who: PlayerDTO, kind: CashflowEventType) -> int:
    EventManager.flush()
    return sum(
        event.event_type is kind
        for event in repository.event.get_cashflow_events(sim.settings.id, who.id)
    )


def run_until(sim: Simulation, day: date) -> None:
    while sim._current_date < day:
        sim.next_tick()


@pytest.mark.parametrize(
    ("basel", "rate"),
    [("0.105", "0"), ("0.1049", "0.01"), ("0.08", "0.01"), ("0.0799", "0.05")],
)
def test_the_public_runs_only_below_each_step(room, basel, rate):
    sim, *_, bank = room
    deposits = at_basel(sim, bank, basel)
    # Um bolso enorme: pela taxa o público só traria dinheiro, que o banco em corrida recusa
    book(sim).public = BankMarketDTO(total=Decimal(10**12))
    before = cash(sim, bank.account.client_id)

    assert book(sim).balance(bank).basel == Decimal(basel)
    assert book(sim).balance(bank).run_rate == Decimal(rate)
    book(sim)._capture([bank])

    withdrawn = (deposits * Decimal(rate)).quantize(CENT, "ROUND_DOWN")
    if Decimal(rate):
        assert cash(sim, bank.account.client_id) == before - withdrawn
        [held] = [d for d in bank.terms.state.deposits if d.product is DAILY]
        assert held.balance == deposits - withdrawn


def test_the_fear_and_the_low_rate_together_stop_at_the_balance(room):
    sim, *_, bank = room
    at_basel(sim, bank, "0.0799")
    set_cash(sim, bank, Decimal(10**6))
    # Sem bolso no público, o saque pela taxa já quer o saldo de volta
    book(sim).public = BankMarketDTO()

    for _ in range(400):
        book(sim)._capture([bank])

    assert all(d.balance >= 0 for d in bank.terms.state.deposits)


def test_the_deadline_opens_below_the_critical_step_and_clears_above_it(
    room, monkeypatch
):
    sim, *_, bank = room
    news: list[str] = []
    monkeypatch.setattr(
        book(sim).market, "announce", lambda day, item: news.append(item.text)
    )
    today = sim._current_date

    at_basel(sim, bank, "0.105")
    book(sim)._watch_capital(bank, today)
    assert (bank.terms.state.deadline, news) == (None, [])

    at_basel(sim, bank, "0.08")
    book(sim)._watch_capital(bank, today)
    assert bank.terms.state.deadline is None
    assert len(news) == 1

    at_basel(sim, bank, "0.0799")
    book(sim)._watch_capital(bank, today)
    assert bank.terms.state.deadline == add_months(today, 3)
    assert len(news) == 2

    # Voltou aos 8%: o prazo zera, e a queda seguinte abre um novo, sem repetir a notícia
    at_basel(sim, bank, "0.08")
    book(sim)._watch_capital(bank, today)
    assert bank.terms.state.deadline is None
    later = today + timedelta(days=10)
    at_basel(sim, bank, "0.0799")
    book(sim)._watch_capital(bank, later)
    assert bank.terms.state.deadline == add_months(later, 3)
    assert len(news) == 2


def test_the_expired_deadline_liquidates_the_bank(room):
    sim, *_, bank = room
    today = sim._current_date
    at_basel(sim, bank, "0.0799")
    book(sim)._watch_capital(bank, today)
    deadline = required(bank.terms.state.deadline)

    book(sim)._watch_capital(bank, deadline - timedelta(days=1))
    assert "AURA3" in book(sim).market.ventures

    book(sim)._watch_capital(bank, deadline)

    assert "AURA3" not in book(sim).market.ventures
    [broken] = book(sim).broken_banks()
    assert broken.reason is BankBreakReason.DEADLINE
    assert broken.payday == add_months(today, 2)


def test_the_negative_equity_breaks_at_the_close(room):
    sim, *_, bank = room
    set_state(
        sim, bank, deposits=[BankDepositDTO(product=DAILY, balance=Decimal(10**6))]
    )

    sim.next_tick()

    [broken] = book(sim).broken_banks()
    assert broken.reason is BankBreakReason.NEGATIVE_EQUITY


@pytest.mark.parametrize("payment", ["public", "tax"])
def test_the_payment_without_cash_breaks_on_the_spot(room, payment):
    sim, *_, bank = room
    client_id = bank.account.client_id
    if payment == "public":
        at_basel(sim, bank, "0.0799")
        set_cash(sim, bank, Decimal(100))
        book(sim).public = BankMarketDTO()
        book(sim)._capture([bank])
    else:
        empty_book(sim, bank, Decimal(100))
        set_state(
            sim,
            bank,
            month=BankMonthTotalsDTO(interest_income=Decimal(10**6)),
        )
        book(sim)._close_month(bank, sim._current_date)

    [broken] = book(sim).broken_banks()
    assert broken.reason is BankBreakReason.NO_CASH
    assert cash(sim, client_id) == 100


def test_the_redemption_without_cash_breaks_the_bank_and_tells_why(room):
    sim, _, beto, _, bank = room
    buy(sim, bank, beto.client_id, 5000)
    set_cash(sim, bank, Decimal(1000))
    [(uuid, position)] = sim.get_fixed_positions(beto.client_id).items()
    before = cash(sim, beto.client_id)

    response = sim.redeem_fixed_income(beto.client_id, position.asset, Decimal(3000))

    assert "quebrou" in required(response.message)
    assert uuid not in sim.get_fixed_positions(beto.client_id)
    assert cash(sim, beto.client_id) == before
    assert cash(sim, bank.account.client_id) == 1000
    [claim] = book(sim)._estates.claims_of(beto.client_id)
    assert (claim.value, claim.covered) == (5000, 5000)
    assert sim._engine.receivables(beto.client_id) >= 5000


def test_the_fgc_pays_up_to_the_limit_and_the_estate_a_share_of_the_rest(
    room, monkeypatch
):
    sim, _, beto, _, bank = room
    buy(sim, bank, beto.client_id, 400000)
    # 160.000 no caixa para 400.000 devidos: a massa paga 40%
    empty_book(sim, bank, Decimal(160000))
    fail(sim, bank)
    before = cash(sim, beto.client_id)
    radio = _Radio()
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)
    radio.listen("bank_claim_paid", beto)
    payday = required(book(sim).broken_banks()[0].payday)

    run_until(sim, payday - timedelta(days=4))
    assert statement_count(sim, beto, CashflowEventType.BANK_FGC_PAYMENT) == 0
    assert cash(sim, bank.account.client_id) == 160000
    run_until(sim, payday)

    paid = {
        event.event_type: event.amount
        for event in repository.event.get_cashflow_events(sim.settings.id, beto.id)
        if event.event_type
        in (
            CashflowEventType.BANK_FGC_PAYMENT,
            CashflowEventType.BANK_LIQUIDATION_PAYMENT,
        )
    }
    assert paid == {
        CashflowEventType.BANK_FGC_PAYMENT: 250000,
        CashflowEventType.BANK_LIQUIDATION_PAYMENT: 60000,
    }
    assert cash(sim, bank.account.client_id) == 0
    assert book(sim).broken_banks() == []
    assert not book(sim)._estates.claims_of(beto.client_id)
    [(notice, to)] = radio.received("bank_claim_paid")
    assert to == beto.client_id
    assert Decimal(str(notice["fgc"])) + Decimal(str(notice["share"])) == 310000
    assert cash(sim, beto.client_id) - before >= 310000


def test_the_money_adds_up_and_each_account_has_its_own_limit(room):
    sim, ana, beto, _, bank = room
    funds = required(sim._funds)
    fund = funds.found(
        ticker="BRUM11",
        name="Brum",
        founder_player_id=beto.id,
        manager_player_id=beto.id,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    funds.market.founding.contribute(fund, beto.client_id, Decimal(300000), {})
    move_cash(sim._engine, ana.client_id, Decimal(300000))
    holders = (ana.client_id, beto.client_id, fund.account.client_id)
    for holder in holders:
        buy(sim, bank, holder, 300000)
    # 450.000 no caixa para 900.000 devidos: a massa paga a metade
    empty_book(sim, bank, Decimal(450000))
    before = {holder: cash(sim, holder) for holder in holders}

    fail(sim, bank)
    assert cash(sim, bank.account.client_id) == 450000
    [settlement] = book(sim)._estates.settle_due(add_months(sim._current_date, 2))

    assert settlement.fraction == Decimal("0.5")
    received = {h: cash(sim, h) - before[h] for h in holders}
    # O dono recebe só a fração; o jogador e a gestora, cada um o limite do FGC e a fração do resto
    assert received == {
        ana.client_id: 150000,
        beto.client_id: 275000,
        fund.account.client_id: 275000,
    }
    assert settlement.payments[ana.client_id].fgc == 0
    assert settlement.payments[beto.client_id].fgc == 250000
    fgc = sum((p.fgc for p in settlement.payments.values()), Decimal(0))
    # A massa paga a fração de tudo; o FGC, o que falta até o limite de cada um
    estate_paid = Decimal(450000)
    assert sum(received.values()) == estate_paid + fgc - fgc * settlement.fraction
    assert cash(sim, bank.account.client_id) == 0


def test_the_tax_falls_only_on_what_passes_the_applied(room):
    sim, _, beto, _, bank = room
    buy(sim, bank, beto.client_id, 200000, BankProduct.TERM_CDB)
    for _ in range(40):
        sim.next_tick()
    empty_book(sim, bank, Decimal(10**6))
    before = cash(sim, beto.client_id)

    fail(sim, bank)
    [claim] = book(sim)._estates.claims_of(beto.client_id)
    [settlement] = book(sim)._estates.settle_due(claim.payday)

    payment = settlement.payments[beto.client_id]
    # Aplicado há menos de 180 dias: 22,5% sobre o rendimento
    tax = (claim.value - 200000) * Decimal("0.225")
    assert claim.value > 200000
    assert payment.tax == pytest.approx(tax, abs=CENT)
    assert cash(sim, beto.client_id) - before == claim.value - payment.tax
    # O que sobra com todos pagos fica com a liquidação, e nada volta ao dono
    assert cash(sim, bank.account.client_id) == 0


def test_two_banks_of_the_same_week_have_a_limit_each(room):
    sim, _, beto, caio, first = room
    second = found(sim, beto, Decimal(10000), ticker="BRUM3")
    book(sim).change_capture(second, open_capture("10000000"))
    sim.next_tick()
    for bank in (first, second):
        buy(sim, bank, caio.client_id, 300000)
        empty_book(sim, bank, Decimal(150000))
    before = cash(sim, caio.client_id)

    fail(sim, first)
    sim.next_tick()
    sim.next_tick()
    empty_book(sim, second, Decimal(150000))
    fail(sim, second)

    assert len(book(sim).broken_banks()) == 2
    claims = book(sim)._estates.claims_of(caio.client_id)
    assert [c.covered for c in claims] == [250000, 250000]
    settlements = book(sim)._estates.settle_due(add_months(sim._current_date, 2))
    assert len(settlements) == 2
    assert cash(sim, caio.client_id) - before >= 2 * 275000
    assert book(sim).broken_banks() == []


def test_closing_during_the_run_keeps_the_deadline(room):
    sim, *_, bank = room
    at_basel(sim, bank, "0.05")
    set_cash(sim, bank, Decimal(10**6))
    at_basel(sim, bank, "0.05")
    sim.next_tick()
    state = book(sim).market.get("AURA3").terms.state
    assert state.deadline is not None

    sim = reload(sim)

    resumed = book(sim).market.get("AURA3")
    assert resumed.terms.state.deadline == state.deadline
    assert resumed.terms.state.minimum_reported
    assert resumed.terms.state.critical_reported
    assert book(sim).balance(resumed).run_rate == Decimal("0.05")


def test_the_capture_preview_of_a_bank_in_a_run_only_loses_money(room):
    sim, *_, bank = room
    deposits = at_basel(sim, bank, "0.05")
    book(sim).public = BankMarketDTO(total=Decimal(10**12))
    cap = PRODUCTS[DAILY].rate_cap

    daily = book(sim).preview_capture(bank, DAILY, cap)
    lci = book(sim).preview_capture(bank, BankProduct.LCI, Decimal("0.9"))

    # 5% do saldo por pregão, em 21 pregões
    left = deposits * Decimal("0.95") ** SESSIONS_PER_MONTH
    assert abs(daily.first_month - (left - deposits)) < 1
    assert lci.first_month == 0


def test_closing_while_waiting_and_on_the_payday_pays_once(room):
    sim, _, beto, _, bank = room
    buy(sim, bank, beto.client_id, 400000)
    empty_book(sim, bank, Decimal(160000))
    fail(sim, bank)
    claims = book(sim)._estates.claims_of(beto.client_id)
    broken = book(sim).broken_banks()

    sim = reload(sim)

    assert book(sim)._estates.claims_of(beto.client_id) == claims
    assert book(sim).broken_banks() == broken
    assert not sim.get_fixed_positions(beto.client_id)
    assert cash(sim, bank.account.client_id) == 160000

    run_until(sim, broken[0].payday)
    assert statement_count(sim, beto, CashflowEventType.BANK_FGC_PAYMENT) == 1

    sim = reload(sim)
    sim.next_tick()

    assert statement_count(sim, beto, CashflowEventType.BANK_FGC_PAYMENT) == 1
    assert statement_count(sim, beto, CashflowEventType.BANK_LIQUIDATION_PAYMENT) == 1
    assert not book(sim)._estates.claims_of(beto.client_id)
    assert book(sim).broken_banks() == []
    assert not sim.get_fixed_positions(beto.client_id)
    assert cash(sim, bank.account.client_id) == 0


def test_the_debug_console_lifts_the_ban_of_who_lost_the_bank(room):
    sim, ana, _, _, bank = room
    fail(sim, bank)
    assert (
        book(sim).market.founding.blocked_until(ana.id, sim._current_date) is not None
    )

    sim.debug_unban_fund(ana)

    assert book(sim).market.founding.blocked_until(ana.id, sim._current_date) is None
    with pytest.raises(ConflictError, match="quarentena"):
        sim.debug_unban_fund(ana)
