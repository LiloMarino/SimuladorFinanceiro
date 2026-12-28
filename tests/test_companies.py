"""A expansão Empresas na partida real: fundação, plano, fábricas, fechamento do mês, quebra,
rotas, avisos e retomada."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import astuple
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import Any
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.company import CompanyMarketDTO, CompanyPlanDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import AchievementCode, CompanySector
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import next_business_day, required
from backend.features.achievements.company_facts import (
    NO_COMPANY_FACTS,
    CompanyFacts,
)
from backend.features.companies.book import Company, CompanyBook
from backend.features.companies.market import (
    average_price,
    demand_factor,
    factory_cost,
    factory_wages,
    quality_reference,
    start_price,
)
from backend.features.companies.rules import (
    FACTORY_BUILD_MONTHS,
    FACTORY_CLOSE_REFUND,
    SECTORS,
    SEVERANCE_WAGES,
)
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.ventures.payout import PER_QUOTA_STEP
from backend.routes.companies import companies_router
from backend.routes.dependencies import get_current_player
from backend.routes.dependencies.simulation import get_active_simulation
from tests.fakes import move_cash
from tests.test_bank_routes import _Radio
from tests.test_fund_simulation import CASH, empty_match
from tests.test_simulation_loader import started  # noqa: F401

TICKER = "LOJA3"
SECTOR = CompanySector.RETAIL
MATCH_RULES = {"company_enabled": True, "funds_enabled": False}
CENT = Decimal("0.01")

type Room = tuple[Simulation, PlayerDTO, PlayerDTO]


def open_room(host: str = "Ana", other: str = "Beto") -> Room:
    """Partida com a expansão Empresas: a dona, sem empresa ainda, e outro jogador com caixa."""
    rules = {**MATCH_RULES, "name": f"Partida de {host}"}
    sim, ana = empty_match(other, rules=rules, host=host)
    beto = next(
        player
        for player in repository.player.participants(sim.settings.id)
        if player.nickname == other
    )
    move_cash(sim._engine, beto.client_id, Decimal(40000))
    return sim, ana, beto


@pytest.fixture
def room(started) -> Room:  # noqa: F811
    return open_room()


def book(sim: Simulation) -> CompanyBook:
    return required(sim._companies)


def found(
    sim: Simulation,
    player: PlayerDTO,
    capital: Decimal = CASH,
    ticker: str = TICKER,
    sector: CompanySector = SECTOR,
) -> Company:
    return book(sim).found(
        ticker=ticker, name="Loja", sector=sector, founder=player, capital=capital
    )


def next_month(sim: Simulation) -> None:
    """Anda até o primeiro pregão do mês seguinte, que fecha o mês."""
    month = sim._current_date.month
    while sim._current_date.month == month:
        sim.next_tick()


def last_session(sim: Simulation) -> None:
    """Anda até o último pregão do mês."""
    while next_business_day(sim._current_date).month == sim._current_date.month:
        sim.next_tick()


def run_to(sim: Simulation, day: date) -> None:
    while sim._current_date < day:
        sim.next_tick()


def cash_of(sim: Simulation, company: Company) -> Decimal:
    return book(sim).state(company).cash


def set_cash(sim: Simulation, company: Company, amount: Decimal) -> None:
    move_cash(sim._engine, company.account.client_id, amount - cash_of(sim, company))


def plan_of(company: Company, **changes: object) -> CompanyPlanDTO:
    return company.terms.plan.model_copy(update=changes)


def months(company: Company):
    return repository.company.months(company.terms.id)


def capacity(sim: Simulation) -> int:
    return book(sim).factory_capacities[SECTOR]


def wages(sim: Simulation) -> Decimal:
    return factory_wages(SECTOR, capacity(sim), book(sim).economy(sim._current_date))


# =========================
# Fundação e aporte
# =========================


def test_founding_buys_the_first_factory_and_keeps_the_rest_in_cash(room: Room):
    sim, ana, _ = room
    economy = book(sim).economy(sim._current_date)
    cost = factory_cost(book(sim).base_capital, economy)

    company = found(sim, ana)

    state = book(sim).state(company)
    [factory] = state.factories
    assert factory.ready(sim._current_date)
    assert factory.cost == factory.book_value == cost
    assert state.cash == CASH - cost
    assert state.equity == CASH
    assert company.nav == 100
    assert company.account.quotas == 100
    assert sim._engine.get_cash(ana.client_id) == 0
    plan = company.terms.plan
    assert plan.price == average_price(SECTOR, economy).quantize(CENT)
    assert plan.production == capacity(sim)
    assert plan.quality_budget == quality_reference(
        SECTOR, capacity(sim), economy
    ).quantize(CENT)
    assert plan.payout == 0
    assert company.terms.next_plan is None


def test_every_refusal_of_the_founding_leaves_nothing_behind(room: Room):
    sim, ana, beto = room
    minimum = book(sim).minimum_capital

    with pytest.raises(UnprocessableEntityError, match="capital mínimo"):
        found(sim, ana, minimum - CENT)
    with pytest.raises(UnprocessableEntityError, match="Caixa insuficiente"):
        found(sim, ana, CASH + CENT)
    with pytest.raises(UnprocessableEntityError, match="ticker"):
        found(sim, ana, ticker="LOJA4")
    assert not book(sim).market.ventures
    assert sim._engine.get_cash(ana.client_id) == CASH

    company = found(sim, ana, minimum)

    assert cash_of(sim, company) == minimum - factory_cost(
        book(sim).base_capital, book(sim).economy(sim._current_date)
    )
    with pytest.raises(ConflictError, match="já tem uma empresa"):
        found(sim, ana, minimum, ticker="OUTR3")
    with pytest.raises(ConflictError):
        found(sim, beto)


def test_a_room_too_small_for_a_factory_refuses_the_sector(room: Room):
    sim, ana, _ = room
    book(sim).factory_capacities[SECTOR] = 0

    with pytest.raises(UnprocessableEntityError, match="saldo inicial"):
        found(sim, ana)
    assert not book(sim).market.ventures


def test_the_contribution_issues_shares_at_the_equity_per_share(room: Room):
    sim, ana, _ = room
    company = found(sim, ana, Decimal(8000))

    quotas = book(sim).contribute(company, ana.client_id, Decimal(2000))

    assert quotas == 20
    assert company.account.quotas == 100
    assert book(sim).state(company).equity == CASH
    assert sim._engine.get_cash(ana.client_id) == 0


def test_the_company_share_stays_out_of_the_strategies(room: Room):
    sim, ana, _ = room

    found(sim, ana)

    assert TICKER in sim._engine.stocks
    assert TICKER not in sim._strategies._universe()
    assert sim.get_stock_details(TICKER) is None


# =========================
# Plano e fechamento do mês
# =========================


def test_the_new_plan_holds_from_the_next_month(room: Room):
    sim, ana, _ = room
    company = found(sim, ana)
    old = company.terms.plan
    new = plan_of(company, price=old.price * 2)

    book(sim).change_plan(company, new)
    assert (company.terms.plan, company.terms.next_plan) == (old, new)
    book(sim).change_plan(company, old)
    assert company.terms.next_plan is None
    book(sim).change_plan(company, new)

    next_month(sim)

    assert (company.terms.plan, company.terms.next_plan) == (new, None)
    [month] = months(company)
    assert month.price == old.price

    next_month(sim)

    assert months(company)[-1].price == new.price


def test_the_preview_changes_nothing(room: Room):
    sim, ana, _ = room
    company = found(sim, ana)
    before = (company.terms, book(sim).state(company))

    preview = book(sim).preview(company, plan_of(company, production=0))

    assert preview.sold == 0
    assert (company.terms, book(sim).state(company)) == before
    assert not months(company)


@pytest.mark.parametrize("payout", [Decimal(0), Decimal("0.5"), Decimal(1)])
def test_the_profit_minus_the_payout_is_the_change_of_the_equity(
    room: Room, monkeypatch: pytest.MonkeyPatch, payout: Decimal
):
    sim, ana, _ = room
    company = found(sim, ana)
    book(sim).change_plan(company, plan_of(company, payout=payout))
    next_month(sim)
    cash = cash_of(sim, company)
    paid: list[tuple[UUID, Decimal]] = []
    pay = sim._engine.pay_dividend

    def spy(client_id: UUID, ticker: str, amount: Decimal) -> None:
        paid.append((client_id, amount))
        pay(client_id, ticker, amount)

    monkeypatch.setattr(sim._engine, "pay_dividend", spy)

    next_month(sim)

    first, second = months(company)
    assert second.profit > 0
    assert second.equity - first.equity == second.profit - second.payout
    assert (
        second.cash + second.stock_value + second.factories_value - second.debt
        == second.equity
    )
    assert cash_of(sim, company) == second.cash == cash + second.cash_change
    # Tudo o que saiu como retirada chegou ao dono das ações
    assert sum((amount for _, amount in paid), Decimal(0)) == second.payout
    assert {client_id for client_id, _ in paid} <= {ana.client_id}
    assert (second.payout > 0) == (payout > 0)
    assert second.payout <= (second.profit * payout).quantize(CENT, ROUND_DOWN)


def test_the_company_founded_in_the_last_session_starts_in_the_next_month(
    room: Room,
):
    sim, ana, _ = room
    last_session(sim)
    company = found(sim, ana)

    next_month(sim)

    assert not months(company)
    next_month(sim)
    assert len(months(company)) == 1


def test_the_companies_of_a_sector_dispute_the_same_market(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    """Sem os concorrentes do computador e com a procura do tamanho de uma fábrica, a empresa
    sozinha vende tudo e as rivais repartem."""
    sim, ana, beto = room
    monkeypatch.setattr("backend.features.companies.market.COMPUTER_WEIGHT", Decimal(0))
    company = found(sim, ana)
    units = capacity(sim)
    price = start_price(SECTOR, book(sim).start_dollar)
    economy = book(sim).economy(sim._current_date)
    demand = demand_factor(SECTOR, economy) * economy.real_index
    book(sim).public = CompanyMarketDTO(
        total=(units + Decimal("0.5"))
        * price
        / (SECTORS[SECTOR].market_revenue_share * demand),
        counted=dict(book(sim)._invested()),
    )
    plan = company.terms.plan
    assert book(sim).preview(company, plan).sold == units

    rival = found(sim, beto, ticker="RIVA3")

    assert book(sim).preview(company, plan).sold == units // 2
    cheaper = book(sim).preview(company, plan_of(company, price=plan.price / 2))
    assert cheaper.sold > units // 2

    next_month(sim)

    sold = [months(c)[-1].sold for c in (company, rival)]
    assert sold == [units // 2, units // 2]


# =========================
# Fábricas
# =========================


def test_the_new_factory_produces_after_six_months(room: Room):
    sim, ana, _ = room
    company = found(sim, ana)
    today = sim._current_date
    cost = factory_cost(book(sim).base_capital, book(sim).economy(today))
    cash = cash_of(sim, company)

    book(sim).open_factory(company)

    state = book(sim).state(company)
    assert state.cash == cash - cost
    assert state.equity == CASH
    _, new = state.factories
    assert new.ready_on == add_months(today, FACTORY_BUILD_MONTHS)
    book(sim).change_plan(company, plan_of(company, production=2 * capacity(sim)))
    next_month(sim)
    next_month(sim)
    assert months(company)[-1].produced == capacity(sim)

    run_to(sim, add_months(new.ready_on, 2))

    assert months(company)[-1].produced == 2 * capacity(sim)


def test_the_factory_needs_the_cash_of_the_company(room: Room):
    sim, ana, _ = room
    company = found(sim, ana)
    cost = factory_cost(book(sim).base_capital, book(sim).economy(sim._current_date))
    set_cash(sim, company, cost - CENT)

    with pytest.raises(UnprocessableEntityError, match="não paga a fábrica"):
        book(sim).open_factory(company)

    set_cash(sim, company, cost)
    book(sim).open_factory(company)
    assert cash_of(sim, company) == 0


def test_closing_a_ready_factory_pays_the_severance(room: Room):
    sim, ana, _ = room
    company = found(sim, ana)
    [factory] = book(sim).factories(company)
    refund = factory.cost * FACTORY_CLOSE_REFUND
    severance = wages(sim) * SEVERANCE_WAGES
    cash = cash_of(sim, company)

    with pytest.raises(NotFoundError):
        book(sim).close_factory(company, factory.factory_id + 1000)
    book(sim).close_factory(company, factory.factory_id)

    state = book(sim).state(company)
    assert state.factories == ()
    assert state.cash == cash + refund - severance
    assert not repository.company.factories(company.terms.id)

    next_month(sim)

    # A fábrica fechada ainda produz no mês do fechamento, e a perda entra no lucro dele
    [month] = months(company)
    assert month.produced == capacity(sim)
    assert month.severance == severance
    assert month.depreciation == factory.cost - refund
    next_month(sim)
    assert months(company)[-1].produced == 0


def test_closing_needs_the_cash_of_the_severance(room: Room):
    sim, ana, _ = room
    company = found(sim, ana)
    [factory] = book(sim).factories(company)
    missing = wages(sim) * SEVERANCE_WAGES - factory.cost * FACTORY_CLOSE_REFUND
    set_cash(sim, company, max(Decimal(0), missing - CENT))

    if missing > 0:
        with pytest.raises(UnprocessableEntityError, match="rescisão"):
            book(sim).close_factory(company, factory.factory_id)
    set_cash(sim, company, max(Decimal(0), missing))
    book(sim).close_factory(company, factory.factory_id)

    assert cash_of(sim, company) == max(Decimal(0), -missing)


def test_closing_a_factory_under_construction_has_no_severance(room: Room):
    sim, ana, _ = room
    company = found(sim, ana)
    book(sim).open_factory(company)
    new = book(sim).factories(company)[-1]
    cash = cash_of(sim, company)

    book(sim).close_factory(company, new.factory_id)

    assert cash_of(sim, company) == cash + new.cost * FACTORY_CLOSE_REFUND
    next_month(sim)
    [month] = months(company)
    assert month.severance == 0
    assert month.produced == capacity(sim)


# =========================
# Quebra e aviso de caixa
# =========================


@pytest.mark.parametrize("short", [Decimal(0), CENT])
def test_the_company_breaks_when_the_cash_does_not_pay_the_bills(
    room: Room, short: Decimal
):
    """Sem caixa além da folha, a empresa não compra material nem vende: a folha exata a
    mantém de pé, e um centavo a menos a quebra."""
    sim, ana, _ = room
    company = found(sim, ana)
    last_session(sim)
    set_cash(sim, company, wages(sim) - short)

    next_month(sim)

    assert (TICKER in book(sim).market.ventures) == (short == 0)


def test_the_broken_company_is_sold_and_the_rest_goes_to_the_shareholders(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, _ = room
    company = found(sim, ana)
    book(sim).change_plan(company, plan_of(company, price=Decimal(10**6)))
    next_month(sim)
    stock_value = book(sim).state(company).stock_value
    assert stock_value > 0
    last_session(sim)
    payroll = wages(sim)
    set_cash(sim, company, Decimal(0))
    sales: list[tuple[UUID, Decimal, Decimal]] = []
    sell = sim._engine.broker.sell_to_fund

    def spy(client_id: UUID, ticker: str, size: Decimal, price: Decimal) -> None:
        sales.append((client_id, size, price))
        sell(client_id, ticker, size, price)

    monkeypatch.setattr(sim._engine.broker, "sell_to_fund", spy)

    next_month(sim)

    today = sim._current_date
    assert not book(sim).market.ventures
    closed = book(sim).market.closed[company.terms.id]
    assert closed.broken_on == today
    assert not repository.company.factories(company.terms.id)
    # O que sobra é a venda pela metade do estoque e da fábrica, menos a folha sem caixa
    month = months(company)[-1]
    proceeds = (month.factories_value + month.stock_value) / 2
    per_share = ((proceeds - payroll) / 100).quantize(PER_QUOTA_STEP, ROUND_DOWN)
    assert per_share > 0
    assert sales == [(ana.client_id, Decimal(100), per_share)]
    left = sim._engine.get_cash(company.account.client_id)
    assert 0 <= left < 100 * PER_QUOTA_STEP
    assert TICKER not in {
        ticker
        for ticker, position in sim._engine.broker.get_positions(ana.client_id).items()
        if position.size > 0
    }
    with pytest.raises(ConflictError, match="só pode fundar outra empresa"):
        found(sim, ana, ticker="OUTR3")
    [summary] = sim.get_companies(ana).companies
    assert summary.market_share == 0
    # Sem dívida, a sala lê a venda e que não havia credor
    settled = required(summary.liquidation)
    assert settled.proceeds == proceeds
    assert (settled.owed, settled.paid) == (0, 0)


def test_the_owner_still_reads_the_months_of_the_broken_company(room: Room):
    sim, ana, beto = room
    company = found(sim, ana)
    next_month(sim)
    with sim.lock:
        book(sim).break_companies([company], sim._current_date)
        EventManager.flush()
    company_id = company.terms.id

    [month] = sim.get_company_months(ana, company_id).months
    assert month.month < sim._current_date
    with pytest.raises(ForbiddenError):
        sim.get_company_months(beto, company_id)
    with pytest.raises(NotFoundError):
        sim.get_company_months(ana, company_id + 1)


@pytest.mark.parametrize(
    ("cash", "expected"),
    [
        (Decimal(300), Decimal("3.0")),
        (Decimal("299.99"), Decimal("2.9")),
    ],
)
def test_the_panel_counts_the_months_of_cash(
    room: Room, cash: Decimal, expected: Decimal
):
    sim, ana, _ = room
    company = found(sim, ana)
    # Antes do primeiro fechamento não há gasto para medir
    assert sim.get_company(ana, company.terms.id).months_of_cash is None

    book(sim)._set_state(company, burn=Decimal(100))
    set_cash(sim, company, cash)

    assert sim.get_company(ana, company.terms.id).months_of_cash == expected


def test_the_month_that_spends_more_than_it_sells_counts_as_burn(room: Room):
    sim, ana, _ = room
    company = found(sim, ana)

    next_month(sim)

    month = months(company)[-1]
    spent = -month.cash_change
    assert spent > 0
    assert company.terms.state.burn == spent


# =========================
# Retomada, mandato e expansão desligada
# =========================


def resume(sim: Simulation) -> Simulation:
    EventManager.flush()
    summary = required(repository.simulation.get_simulation(sim.settings.id))
    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)
    return SimulationManager.get_active_simulation()


def play_construction(host: str, other: str, *, reopen: bool) -> tuple[Any, ...]:
    """Duas obras, uma delas desistida, e um plano marcado; com `reopen`, a partida fecha e
    abre no meio do mês da desistência."""
    sim, ana, _ = open_room(host, other)
    company = found(sim, ana)
    next_month(sim)
    book(sim).open_factory(company)
    book(sim).open_factory(company)
    next_month(sim)
    book(sim).close_factory(company, book(sim).factories(company)[-1].factory_id)
    book(sim).change_plan(
        company, plan_of(company, production=2 * capacity(sim), payout=Decimal("0.5"))
    )
    if reopen:
        sim = resume(sim)
        company = book(sim).market.ventures[TICKER]
    run_to(sim, date(2004, 12, 1))
    state = book(sim).state(company)
    result = (
        months(company),
        company.terms.plan,
        company.terms.state.model_dump(exclude={"book_values"}),
        [astuple(factory)[1:] for factory in state.factories],
        state.cash,
        company.nav,
        book(sim).public.total,
        sim._engine.get_cash(ana_user(sim, host).client_id),
    )
    SimulationManager.clear_simulation()
    return result


def ana_user(sim: Simulation, nickname: str) -> PlayerDTO:
    return next(
        player
        for player in repository.player.participants(sim.settings.id)
        if player.nickname == nickname
    )


def test_resuming_in_the_middle_of_a_construction_gives_the_same_result(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    straight = play_construction("Ana", "Beto", reopen=False)
    # A sala esvazia para a segunda partida
    for room_state in (
        "_active_players",
        "_colors",
        "_saved_colors",
        "_professions",
        "_saved_professions",
    ):
        monkeypatch.setattr(UserManager, room_state, {})
    resumed = play_construction("Bia", "Caio", reopen=True)

    assert len(straight[0]) == 9
    assert resumed == straight


def test_the_governing_owner_leaves_the_company_on_automatic(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, _ = room
    api = client_of(sim)(ana)
    company = found(sim, ana, Decimal(8000))
    company_id = company.terms.id
    monkeypatch.setattr(sim, "_manager_frozen_until", lambda _: date(2004, 12, 31))
    path = f"/api/companies/{company_id}"
    plan = company.terms.plan.model_dump(mode="json")
    [factory] = book(sim).factories(company)

    for response in (
        api.post(f"{path}/contributions", json={"amount": "10"}),
        api.put(f"{path}/plan", json=plan),
        api.post(f"{path}/factories"),
        api.delete(f"{path}/factories/{factory.factory_id}"),
    ):
        assert response.status_code == 409
        assert "automático" in response.json()["detail"]
    assert api.get(path).status_code == 200

    next_month(sim)

    assert len(months(company)) == 1


def test_a_match_without_the_rule_has_no_companies(started):  # noqa: F811
    sim, ana = empty_match()

    assert sim._companies is None
    response = client_of(sim)(ana).get("/api/companies")
    assert response.status_code == 409
    assert response.json()["detail"] == "Esta partida não usa a expansão Empresas."
    next_month(sim)
    assert repository.company.market(sim.settings.id) is None


# =========================
# Rotas e avisos
# =========================


def client_of(sim: Simulation) -> Callable[[PlayerDTO], TestClient]:
    def build(player: PlayerDTO) -> TestClient:
        app = FastAPI()
        app.include_router(companies_router)
        app.dependency_overrides[get_active_simulation] = lambda: sim
        app.dependency_overrides[get_current_player] = lambda: player
        return TestClient(app)

    return build


def test_the_ranking_puts_the_room_against_the_computer(room: Room):
    sim, ana, beto = room
    company = found(sim, ana)
    next_month(sim)
    [closed] = months(company)

    response = client_of(sim)(beto).get("/api/companies/ranking")

    assert response.status_code == 200
    sectors = {item["sector"]: item["rows"] for item in response.json()["sectors"]}
    assert set(sectors) == {sector.value for sector in CompanySector}
    [mine] = [row for row in sectors["RETAIL"] if row["company_id"] is not None]
    assert (mine["name"], mine["is_mine"]) == ("Loja", False)
    assert abs(Decimal(mine["share"]) - closed.market_share) <= Decimal("0.001")
    assert all(row["company_id"] is None for row in sectors["BUILDER"])


def test_the_company_gives_marks_to_who_runs_it_since_taking_over(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    """Sozinha no setor, a empresa lidera todo mês; quem a assume conta só os meses dele."""
    sim, ana, beto = room
    monkeypatch.setattr("backend.features.companies.market.COMPUTER_WEIGHT", Decimal(0))
    company = found(sim, ana)
    assert sim._company_facts(beto.id) == NO_COMPANY_FACTS
    assert sim._company_facts(ana.id) == CompanyFacts(founded=True)

    next_month(sim)
    next_month(sim)

    assert sim._company_facts(ana.id).lead_streak == 2
    assert AchievementCode.FIRST_COMPANY in repository.achievements.unlocked_codes(
        required(ana.user_id)
    )

    company.terms = company.terms.model_copy(
        update={"manager_player_id": beto.id, "manager_since": sim._current_date}
    )
    next_month(sim)

    assert sim._company_facts(ana.id) == NO_COMPANY_FACTS
    assert sim._company_facts(beto.id) == CompanyFacts(founded=False, lead_streak=1)


def test_the_room_sees_the_public_side_and_only_the_owner_the_panel(room: Room):
    sim, ana, beto = room
    api = client_of(sim)

    found_response = api(ana).post(
        "/api/companies",
        json={
            "ticker": TICKER,
            "name": "Loja",
            "sector": "RETAIL",
            "capital": "8000",
        },
    )

    assert found_response.status_code == 201
    panel = found_response.json()
    path = f"/api/companies/{panel['company_id']}"
    assert Decimal(panel["balance"]["equity"]) == 8000
    seen = api(beto).get("/api/companies").json()
    assert seen["blocked_until"] is None
    [item] = seen["companies"]
    assert (item["ticker"], item["owner_nickname"], item["grade"]) == (
        TICKER,
        "Ana",
        None,
    )
    assert len(seen["sectors"]) == len(CompanySector)
    check = "/api/companies/ticker-check?ticker="
    assert api(beto).get(check + TICKER).json()["status"] != "FREE"

    bought = api(ana).post(f"{path}/contributions", json={"amount": "2000"})
    assert Decimal(bought.json()["quotas"]) == 20
    plan = {**panel["plan"], "price": "90.00", "payout": "0.5"}
    changed = api(ana).put(f"{path}/plan", json=plan)
    assert changed.status_code == 200
    assert Decimal(changed.json()["next_plan"]["price"]) == 90
    preview = api(ana).get(f"{path}/plan-preview", params=plan)
    assert preview.status_code == 200
    assert preview.json()["limit"] in {"DEMAND", "CAPACITY", "CASH"}
    opened = api(ana).post(f"{path}/factories")
    assert opened.status_code == 201
    new = opened.json()["factories"][-1]
    assert new["ready"] is False
    closed = api(ana).delete(f"{path}/factories/{new['factory_id']}")
    assert len(closed.json()["factories"]) == 1
    assert api(ana).get(f"{path}/months").json() == {"months": []}

    for response in (
        api(beto).get(path),
        api(beto).get(f"{path}/months"),
        api(beto).post(f"{path}/contributions", json={"amount": "10"}),
        api(beto).put(f"{path}/plan", json=plan),
        api(beto).get(f"{path}/plan-preview", params=plan),
        api(beto).post(f"{path}/factories"),
        api(beto).delete(f"{path}/factories/{new['factory_id']}"),
    ):
        assert response.status_code == 403
    assert api(ana).get("/api/companies/999999").status_code == 404

    next_month(sim)

    [month] = api(ana).get(f"{path}/months").json()["months"]
    assert month["sold"] > 0
    assert Decimal(api(ana).get(path).json()["last_month"]["profit"]) == Decimal(
        month["profit"]
    )


def test_the_panel_goes_to_the_owner_and_the_list_to_the_room(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto = room
    company = found(sim, ana)
    event = f"company_update:{company.terms.id}"
    radio = _Radio()
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)
    radio.listen(event, ana, beto)
    radio.listen("companies_list_update", beto)

    last_session(sim)
    radio.sent.clear()
    next_month(sim)

    [(panel, to)] = radio.received(event)
    assert to == ana.client_id
    assert panel["last_month"]["sold"] > 0
    [(listed, to)] = radio.received("companies_list_update")
    assert to == beto.client_id
    assert listed["companies"][0]["ticker"] == TICKER
