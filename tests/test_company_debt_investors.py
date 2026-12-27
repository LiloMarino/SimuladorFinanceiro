"""Os investidores de fora da sala comprando a dívida das empresas dos jogadores: quanto a nota
deixa vender, o limite do volume e do bolso, o dinheiro que fecha na venda, no vencimento e na
quebra, a retomada e a sala pequena."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from backend.core.enum import CashflowEventType, CreditGrade
from backend.core.money import CENT
from backend.core.runtime.user_manager import UserManager
from backend.features.companies.book import Company
from backend.features.companies.debt import INVESTOR_RISK, investor_demand
from backend.features.companies.rules import INVESTOR_DEBT_SHARE
from backend.features.debentures.rules import MIN_AMOUNT
from backend.features.fixed_income.accrual import redemption_date
from backend.features.simulation.simulation import Simulation
from backend.features.ventures.investor_pool import InvestorPool
from tests.test_companies import book, found, last_session, next_month, resume
from tests.test_company_debt import (
    CAPITAL,
    Room,
    break_now,
    buy,
    company_cash,
    debt_of,
    eve_of,
    issue,
    mid_month,
    open_room,
    set_cash_after_liquidation,
)
from tests.test_debenture_market import cash_moves
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

D = Decimal


@pytest.fixture
def room(started) -> Room:  # noqa: F811
    return open_room()


def pool(sim: Simulation) -> InvestorPool:
    return book(sim)._investor_pool


def free(sim: Simulation) -> Decimal:
    return pool(sim).free(INVESTOR_RISK)


def applied(sim: Simulation) -> Decimal:
    """O que o bolso tem aplicado em papéis."""
    return sum(pool(sim)._state.used.values(), D(0))


def returned(sim: Simulation) -> Decimal:
    """O que voltou ao bolso além do aplicado."""
    return pool(sim)._state.returned


def steady_groups(sim: Simulation, monkeypatch: pytest.MonkeyPatch) -> None:
    """A parte do público de renda fica parada, e com ela o livre de cada grupo."""
    share = pool(sim)._income_share()
    monkeypatch.setattr(pool(sim), "_income_share", lambda: share)


def sold(sim: Simulation, company: Company) -> tuple[Decimal, Decimal]:
    """O vendido à sala e aos investidores de fora, somadas as emissões."""
    issuances = book(sim).debt.view(company).issuances
    return (
        sum((i.sold_to_room for i in issuances), D(0)),
        sum((i.sold_to_investors for i in issuances), D(0)),
    )


# =========================
# A curva da nota
# =========================


def full_month(grade: CreditGrade, room_sold: Decimal | None = None) -> Decimal:
    return investor_demand(
        grade,
        volume=D(100_000),
        room_sold=room_sold or D(0),
        bought=D(0),
        sessions=20,
        elapsed=20,
    )


def test_a_better_grade_sells_more_to_the_investors():
    shares = [full_month(grade) for grade in INVESTOR_DEBT_SHARE]

    assert shares == sorted(shares, reverse=True)
    assert full_month(CreditGrade.AA) > full_month(CreditGrade.BB)
    assert full_month(CreditGrade.CCC) == 0


def test_the_investors_take_a_part_of_what_the_room_left_in_equal_steps():
    share = INVESTOR_DEBT_SHARE[CreditGrade.A]
    halfway = investor_demand(
        CreditGrade.A,
        volume=D(100_000),
        room_sold=D(40_000),
        bought=D(0),
        sessions=20,
        elapsed=10,
    )

    assert halfway == D(60_000) * share / 2
    assert full_month(CreditGrade.A, D(40_000)) == D(60_000) * share
    # O que já levaram sai do pedido, e a sala que compra depois nunca os faz devolver
    assert (
        investor_demand(
            CreditGrade.A,
            volume=D(100_000),
            room_sold=D(90_000),
            bought=halfway,
            sessions=20,
            elapsed=20,
        )
        == 0
    )


# =========================
# Na partida
# =========================


def test_the_investors_buy_after_the_room_with_the_pool(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, _ = room
    steady_groups(sim, monkeypatch)
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(20_000))
    buy(sim, beto, company, D(5000))
    before = company_cash(sim, company), free(sim), pool(sim).total

    last_session(sim)

    to_room, to_investors = sold(sim, company)
    target = D(15_000) * INVESTOR_DEBT_SHARE[CreditGrade.A]
    assert to_room == D(5000)
    assert target - MIN_AMOUNT < to_investors <= target
    # O dinheiro sai do livre do bolso e entra no caixa da empresa; o bolso segue do tamanho
    assert company_cash(sim, company) == before[0] + to_investors
    assert abs(before[1] - free(sim) - to_investors) <= 4 * CENT
    assert pool(sim).total == before[2]
    assert debt_of(sim, company) > D(5000) + to_investors - CENT


def test_the_investors_never_pass_the_volume_on_sale(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(20_000))
    buy(sim, beto, company, D(18_000))

    next_month(sim)

    [issuance] = book(sim).debt.view(company).issuances
    assert issuance.sold_to_investors <= D(2000)
    assert issuance.sold <= issuance.volume


def test_the_investors_never_pass_the_pool(room: Room, monkeypatch: pytest.MonkeyPatch):
    sim, ana, _, _ = room
    steady_groups(sim, monkeypatch)
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(20_000))
    with sim.lock:
        # Quase todo o livre do bolso já está aplicado em outro papel
        pool(sim).maker_bought(INVESTOR_RISK, free(sim) - D(2500))

    last_session(sim)

    _, to_investors = sold(sim, company)
    assert MIN_AMOUNT <= to_investors <= D(2500)
    assert free(sim) <= D(1500)


def test_the_maturity_pays_the_investors_back_into_the_pool(room: Room):
    sim, ana, _, _ = room
    company = found(sim, ana, CAPITAL)
    mid_month(sim)
    issue(sim, company, D(20_000), term_months=1)
    [issuance] = book(sim).debt.view(company).issuances
    eve_of(sim, redemption_date(issuance.maturity_date))
    _, lent = sold(sim, company)
    owed = debt_of(sim, company)
    before = company_cash(sim, company), applied(sim), returned(sim)

    sim.next_tick()

    # A empresa paga a dívida com o juro do dia; o emprestado deixa de estar aplicado e o
    # juro fica no bolso
    paid = before[0] - company_cash(sim, company)
    assert lent > 0
    assert owed < paid < owed * D("1.001")
    assert abs(before[1] - applied(sim) - lent) <= CENT
    assert abs(returned(sim) - before[2] - (paid - lent)) <= CENT
    assert debt_of(sim, company) == 0


def test_the_investors_share_the_bankruptcy_as_creditors(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, _, _ = room
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(100_000))
    last_session(sim)
    _, lent = sold(sim, company)
    owed = debt_of(sim, company)
    set_cash_after_liquidation(sim, company, owed / 2)
    before = applied(sim), returned(sim)
    paid = cash_moves(sim, monkeypatch, CashflowEventType.COMPANY_DEBT_PAID)

    break_now(sim, company)

    # Os investidores são os únicos credores: tudo o que a empresa pagou é deles, e a perda
    # sai do bolso
    received = -sum(paid)
    assert D(0) < received < owed
    assert abs(before[0] - applied(sim) - lent) <= CENT
    assert abs(returned(sim) - before[1] - (received - lent)) <= CENT


def test_a_two_player_room_without_bots_raises_from_the_investors(
    started,  # noqa: F811
):
    sim, ana = empty_match("Beto", rules={"company_enabled": True})
    company = found(sim, ana, D(10_000))
    issue(sim, company, D(2000))

    next_month(sim)

    _, to_investors = sold(sim, company)
    assert to_investors >= MIN_AMOUNT
    assert debt_of(sim, company) >= to_investors


def play_issuance(
    host: str, other: str, third: str, *, reopen: bool
) -> tuple[Any, ...]:
    """Uma emissão vendida aos investidores ao longo do mês; com `reopen`, a partida fecha e
    abre no meio dela."""
    sim, ana, _, _ = open_room(host, other, third)
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(30_000))
    for _ in range(8):
        sim.next_tick()
    if reopen:
        sim = resume(sim)
        company = book(sim).market.ventures[company.ticker]
    next_month(sim)
    return (
        sold(sim, company),
        debt_of(sim, company),
        company_cash(sim, company),
        pool(sim).total,
        free(sim),
    )


def test_a_saved_match_reopens_in_the_middle_of_the_issuance(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    straight = play_issuance("Ana", "Beto", "Carla", reopen=False)
    for room_state in (
        "_active_players",
        "_colors",
        "_saved_colors",
        "_professions",
        "_saved_professions",
    ):
        monkeypatch.setattr(UserManager, room_state, {})
    resumed = play_issuance("Bia", "Caio", "Duda", reopen=True)

    assert straight[0][1] > 0
    assert resumed == straight
