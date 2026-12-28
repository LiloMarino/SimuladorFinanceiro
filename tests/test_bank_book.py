"""O banco na partida real: fundar, aportar, o plano do dono e o dia do banco."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.bank import BankCaptureDTO, BankMarketDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    BankCreditLine,
    BankProduct,
    CashflowEventType,
    CreditGrade,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.money import CENT
from backend.core.utils import required
from backend.features.banks.balance import month_result
from backend.features.banks.book import Bank, BankBook, default_plan
from backend.features.banks.day import deposit
from backend.features.simulation.simulation import Simulation
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

# A sala começa com 10.000 por jogador: o capital mínimo é a metade
MINIMUM = Decimal(5000)


@pytest.fixture
def match(started) -> tuple[Simulation, PlayerDTO]:  # noqa: F811
    return empty_match(rules={"bank_enabled": True, "funds_enabled": False})


def book(sim: Simulation) -> BankBook:
    return required(sim._banks)


def found(
    sim: Simulation,
    founder: PlayerDTO,
    capital: Decimal = MINIMUM,
    ticker: str = "AURA3",
) -> Bank:
    return book(sim).found(ticker=ticker, name="Aura", founder=founder, capital=capital)


def assert_nothing_founded(sim: Simulation, founder: PlayerDTO) -> None:
    assert not book(sim).market.ventures
    assert "AURA3" not in sim._engine.stocks
    assert sim._engine.get_cash(founder.client_id) == 10000


def test_founding_moves_the_capital_into_the_bank_and_gives_the_shares(match):
    sim, ana = match
    engine = sim._engine

    bank = found(sim, ana, Decimal(6000))

    assert engine.get_cash(ana.client_id) == 4000
    assert engine.get_cash(bank.account.client_id) == 6000
    assert bank.account.quotas == 60
    assert engine.broker.get_positions(ana.client_id)["AURA3"].size == 60
    assert book(sim).balance(bank).equity == 6000
    assert bank.terms.manager_player_id == ana.id


@pytest.mark.parametrize(
    ("capital", "message"),
    [
        (MINIMUM - Decimal("0.01"), "capital mínimo"),
        (Decimal("10000.01"), "Caixa insuficiente"),
    ],
)
def test_the_refused_capital_leaves_nothing_behind(match, capital, message):
    sim, ana = match

    with pytest.raises(UnprocessableEntityError, match=message):
        found(sim, ana, capital)

    assert_nothing_founded(sim, ana)


@pytest.mark.parametrize("ticker", ["AURA4", "AUR3", "AURA11", "aura3"])
def test_a_bank_ticker_is_four_letters_and_the_three(match, ticker):
    sim, ana = match

    with pytest.raises(UnprocessableEntityError, match="ticker"):
        found(sim, ana, ticker=ticker)

    assert_nothing_founded(sim, ana)


def test_a_new_bank_that_only_has_its_capital_pays_the_month_turns(match):
    sim, ana = match
    bank = found(sim, ana)

    while sim._current_date < date(2004, 7, 2):
        sim.next_tick()

    assert list(book(sim).market.ventures) == ["AURA3"]
    assert [month.tax > 0 for month in repository.bank.months(bank.terms.id)] == [
        True
    ] * 4


def test_a_bank_without_daily_deposits_pays_the_public_titles_that_mature(match):
    sim, ana = match
    bank = found(sim, ana)
    state = deposit(
        bank.terms.state, BankProduct.TERM_CDB, Decimal("1.08"), Decimal(20000)
    )
    book(sim)._set_state(bank, state)
    sim._engine.move_bank_cash(
        bank.account.client_id, Decimal(20000), CashflowEventType.BANK_DEPOSIT_RECEIVED
    )

    while sim._current_date < date(2004, 7, 2):
        sim.next_tick()

    assert list(book(sim).market.ventures) == ["AURA3"]


def test_each_player_has_one_bank(match):
    sim, ana = match
    found(sim, ana)

    with pytest.raises(ConflictError, match="já tem um banco"):
        found(sim, ana, ticker="BRUM3")

    assert list(book(sim).market.ventures) == ["AURA3"]
    assert sim._engine.get_cash(ana.client_id) == 5000


def test_the_player_blocked_from_founding_waits(match, monkeypatch):
    sim, ana = match
    monkeypatch.setattr(
        book(sim).market.founding,
        "blocked_until",
        lambda player_id, today: date(2005, 1, 3),
    )

    with pytest.raises(ConflictError, match="03/01/2005"):
        found(sim, ana)

    assert_nothing_founded(sim, ana)


def test_the_listed_bank_takes_the_contribution_at_the_equity_per_share(match):
    sim, ana = match
    bank = found(sim, ana)
    book(sim).market.offer.open(bank, Decimal(100))
    sim.next_tick()
    cash = sim._engine.get_cash(ana.client_id)
    nav = required(book(sim).market.nav(bank))
    quotas = bank.account.quotas

    minted = book(sim).contribute("AURA3", ana.client_id, Decimal(1000))

    assert minted == bank.account.quotas - quotas
    assert abs(minted - Decimal(1000) / nav) <= 1
    assert sim._engine.get_cash(ana.client_id) == cash - 1000


def test_the_match_without_the_rule_has_no_bank(started):  # noqa: F811
    sim, _ = empty_match()

    assert sim._banks is None


def test_the_bank_share_trades_only_after_the_offer(match):
    sim, ana = match
    found(sim, ana)

    assert sim.get_stock_details("AURA3") is None

    book(sim).market.offer.open(book(sim).market.get("AURA3"), Decimal(100))

    assert required(sim.get_stock_details("AURA3")).ticker == "AURA3"


def open_capture(
    volume: str, rate: str | None = None
) -> dict[BankProduct, BankCaptureDTO]:
    """Os quatro títulos ligados, cada um com `volume` por mês."""
    return {
        product: choice.model_copy(
            update={
                "enabled": True,
                "rate": Decimal(rate) if rate else choice.rate,
                "monthly_volume": Decimal(volume),
            }
        )
        for product, choice in default_plan().capture.items()
    }


def test_the_equity_follows_the_monthly_results_and_the_withdrawals(match):
    sim, ana = match
    bank = found(sim, ana, Decimal(10000))
    # A sala de um conta 4 lugares no mercado: o público precisa trazer mais do que o banco
    # consegue emprestar para sobrar caixa à retirada
    book(sim).change_capture(bank, open_capture("10000"))
    book(sim).change_payout(bank, Decimal(1))

    for _ in range(50):
        sim.next_tick()

    months = repository.bank.months(bank.terms.id)
    balance = book(sim).balance(bank)
    running = month_result(bank.terms.state.month) - balance.tax
    kept = sum((month.profit - month.payout for month in months), Decimal(0))
    withdrawn = sum((month.payout for month in months), Decimal(0))
    assert len(months) >= 2
    assert balance.total_current > 0
    assert balance.total_deposits > 0
    assert withdrawn > 0
    assert balance.equity == pytest.approx(10000 + kept + running, abs=CENT)
    assert sim._engine.get_cash(ana.client_id) == pytest.approx(withdrawn, abs=CENT)


def test_the_public_buys_up_to_the_volume_and_the_lci_up_to_the_mortgages(match):
    sim, ana = match
    bank = found(sim, ana, Decimal(10000))
    book(sim).change_capture(bank, open_capture("50"))

    assert book(sim).open_issuance(bank, BankProduct.DAILY_CDB) is None
    for _ in range(5):
        sim.next_tick()

    state = bank.terms.state
    mortgages = sum(
        (
            cell.current + sum(cell.overdue, Decimal(0))
            for cell in state.cells
            if cell.line is BankCreditLine.MORTGAGE
        ),
        Decimal(0),
    )
    for product in BankProduct:
        issuance = required(book(sim).open_issuance(bank, product))
        assert 0 < issuance.sold <= issuance.volume == 50
    assert book(sim).outstanding(bank, BankProduct.LCI) <= mortgages


def test_the_changed_capture_reissues_with_the_volume_left_in_the_month(match):
    sim, ana = match
    bank = found(sim, ana, Decimal(10000))
    book(sim).change_capture(bank, open_capture("5000"))
    sim.next_tick()
    product = BankProduct.DAILY_CDB
    first = required(book(sim).open_issuance(bank, product))

    book(sim).change_capture(bank, open_capture("5000", "1.05"))
    sim.next_tick()

    second = required(book(sim).open_issuance(bank, product))
    assert second.id != first.id
    assert second.rate == Decimal("1.05")
    assert second.volume == 5000 - first.sold
    assert bank.terms.state.deposits[0].rate == Decimal("1.05")


@pytest.mark.parametrize(
    ("product", "rate", "message"),
    [
        (BankProduct.DAILY_CDB, "1.3001", "130%"),
        (BankProduct.TERM_CDB, "1.3001", "130%"),
        (BankProduct.LCI, "1.1001", "110%"),
        (BankProduct.LCA, "1.1001", "110%"),
    ],
)
def test_the_rate_has_a_ceiling(match, product, rate, message):
    sim, ana = match
    bank = found(sim, ana)
    capture = default_plan().capture
    capture[product] = capture[product].model_copy(update={"rate": Decimal(rate)})

    with pytest.raises(UnprocessableEntityError, match=message):
        book(sim).change_capture(bank, capture)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"grades": {CreditGrade.A: Decimal("0.9")}}, "notas"),
        ({"lines": {BankCreditLine.RURAL: Decimal("1.1")}}, "linhas"),
        ({"grades": {CreditGrade.D: Decimal(1)}}, "nota D"),
        ({"target_basel": Decimal("0.1049")}, "10,5%"),
        ({"credit_adjustment": Decimal("0.0225")}, "juro do banco"),
        ({"credit_adjustment": Decimal("-0.0225")}, "juro do banco"),
        ({"credit_adjustment": Decimal("0.001")}, "juro do banco"),
    ],
)
def test_the_credit_plan_is_refused(match, changes, message):
    sim, ana = match
    bank = found(sim, ana)
    plan = default_plan()
    choice = {
        "grades": plan.grades,
        "lines": plan.lines,
        "target_basel": plan.target_basel,
        "cash_reserve": plan.cash_reserve,
        "credit_adjustment": plan.credit_adjustment,
        **changes,
    }

    with pytest.raises(UnprocessableEntityError, match=message):
        book(sim).change_credit(bank, **choice)

    assert bank.terms.plan == plan


@pytest.mark.parametrize(
    ("invested", "base"),
    [
        # Sala de um: o aportado dele e três lugares vazios
        ({1: 10000}, 40000),
        ({1: 12000}, 42000),
        # Com os quatro lugares ocupados ou mais, só o aportado
        ({1: 10000, 2: 10000, 3: 10000, 4: 10000}, 40000),
        ({1: 10000, 2: 10000, 3: 10000, 4: 10000, 5: 15000}, 55000),
    ],
)
def test_the_public_market_counts_at_least_four_seats(
    match, monkeypatch, invested, base
):
    sim, _ = match
    money = {player: Decimal(amount) for player, amount in invested.items()}
    monkeypatch.setattr(book(sim), "_invested", lambda: money)

    assert book(sim).market_base() == base


def test_who_joins_takes_an_empty_seat_and_who_leaves_keeps_it(match, monkeypatch):
    sim, ana = match
    money = {ana.id: Decimal(10000)}
    monkeypatch.setattr(book(sim), "_invested", lambda: money)
    sim.next_tick()
    assert book(sim).public.total == 40000

    money[ana.id + 1] = Decimal(12000)
    sim.next_tick()
    assert book(sim).public.total == 42000

    del money[ana.id + 1]
    sim.next_tick()
    assert book(sim).public.total == 42000


def test_the_saved_match_without_empty_seats_gets_them(match):
    sim, ana = match
    book(sim).public = BankMarketDTO(
        total=Decimal(10000), counted={ana.id: Decimal(10000)}
    )

    sim.next_tick()

    assert book(sim).public.total == 40000
    assert repository.bank.market(sim.settings.id) == book(sim).public


def lending_bank(sim: Simulation, founder: PlayerDTO) -> Bank:
    """Um banco captando e emprestando há alguns pregões."""
    bank = found(sim, founder, Decimal(10000))
    book(sim).change_capture(bank, open_capture("5000"))
    for _ in range(5):
        sim.next_tick()
    return bank


def on_sale(sim: Simulation, bank: Bank) -> list[BankProduct]:
    return [p for p in BankProduct if book(sim).open_issuance(bank, p) is not None]


def test_the_paused_credit_lends_nothing_and_opens_room_to_buy_back(match):
    sim, ana = match
    bank = lending_bank(sim, ana)
    book(sim).change_pause(bank, "credit", True)
    before = book(sim).balance(bank)
    room = book(sim).buyback_room(bank)

    for _ in range(10):
        current = book(sim).balance(bank).total_current
        sim.next_tick()
        assert book(sim).balance(bank).total_current <= current

    after = book(sim).balance(bank)
    assert bank.terms.state.limit is None
    assert after.cash > before.cash
    assert required(after.basel) > required(before.basel)
    assert book(sim).buyback_room(bank) > room

    book(sim).change_pause(bank, "credit", False)
    sim.next_tick()

    assert book(sim).balance(bank).total_current > after.total_current
    assert bank.terms.state.limit is not None


def test_the_paused_capture_sells_nothing_new_and_keeps_the_choices(match):
    sim, ana = match
    bank = lending_bank(sim, ana)
    capture = bank.terms.plan.capture
    assert on_sale(sim, bank) == list(BankProduct)

    book(sim).change_pause(bank, "capture", True)
    sim.next_tick()

    assert not on_sale(sim, bank)
    assert not book(sim).offered_assets()
    held = book(sim).balance(bank).total_deposits
    # Passa por uma virada de mês, que também não abre emissão
    for _ in range(25):
        sim.next_tick()
    assert not on_sale(sim, bank)
    assert book(sim).balance(bank).total_deposits <= held
    assert bank.terms.plan.capture == capture

    # Salvar o crédito, a captação e a retirada guarda a pausa
    plan = bank.terms.plan
    book(sim).change_credit(
        bank,
        grades=plan.grades,
        lines=plan.lines,
        target_basel=plan.target_basel,
        cash_reserve=plan.cash_reserve,
        credit_adjustment=plan.credit_adjustment,
    )
    book(sim).change_capture(bank, open_capture("6000"))
    book(sim).change_payout(bank, Decimal(1))
    sim.next_tick()
    assert bank.terms.plan.capture_paused
    assert not on_sale(sim, bank)

    book(sim).change_pause(bank, "capture", False)
    sim.next_tick()

    assert on_sale(sim, bank) == list(BankProduct)
