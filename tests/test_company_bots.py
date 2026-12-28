"""Os bots empresários na partida: quem funda, quando e em que setor, a decisão que vale no
mês que começa e os contratos de fornecimento que eles respondem e propõem."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.company import SupplyContractRequest
from backend.core.dto.player import PlayerDTO
from backend.core.enum import CompanySector, PlayerKind, SupplyContractStatus
from backend.core.runtime.event_manager import EventManager
from backend.features.companies import bots as company_bots
from backend.features.companies import manager
from backend.features.companies.book import Company
from backend.features.companies.supply import market_price
from backend.features.simulation.simulation import Simulation
from tests.fakes import move_cash
from tests.test_companies import book, found, next_month
from tests.test_fund_simulation import CASH, empty_match
from tests.test_simulation_loader import started  # noqa: F401

# A sala começa com 10.000 por jogador: o capital mínimo é a metade
MINIMUM = Decimal(5000)


def bot_match(
    *bots: str, rule: int, host: str = "Ana", **rules: object
) -> tuple[Simulation, PlayerDTO, list[PlayerDTO]]:
    sim, ana = empty_match(
        bots=bots,
        host=host,
        rules={
            "company_enabled": True,
            "funds_enabled": False,
            "bot_companies": rule,
            **rules,
        },
    )
    seats = [
        player
        for player in repository.player.participants(sim.settings.id)
        if player.kind == PlayerKind.BOT
    ]
    return sim, ana, seats


def bot_companies(sim: Simulation) -> list[Company]:
    bots = {
        player.id
        for player in repository.player.participants(sim.settings.id)
        if player.kind == PlayerKind.BOT
    }
    return [
        company
        for company in book(sim).market.ventures.values()
        if company.terms.manager_player_id in bots
    ]


def only_sectors(monkeypatch: pytest.MonkeyPatch, *sectors: CompanySector) -> None:
    """Os bots ocupam os setores nesta ordem."""
    monkeypatch.setattr(company_bots, "sectors", lambda _seed: list(sectors))


def test_without_the_rule_no_bot_founds_and_no_cash_is_held(started):  # noqa: F811
    sim, _, [bia] = bot_match("Bia", rule=0)

    next_month(sim)
    next_month(sim)

    assert not bot_companies(sim)
    assert sim._bot_company_capital(bia.client_id) == 0
    assert sim._engine.get_cash(bia.client_id) == CASH


def test_the_bots_found_in_the_second_month_in_different_sectors(started):  # noqa: F811
    sim, _, bots = bot_match("Bia", "Caio", rule=3)
    for bot in bots:
        assert sim._bot_company_capital(bot.client_id) == MINIMUM

    first = sim._current_date.month
    while sim._current_date.month == first:
        assert not bot_companies(sim)
        sim.next_tick()

    companies = bot_companies(sim)
    assert sorted(c.terms.manager_player_id for c in companies) == sorted(
        bot.id for bot in bots
    )
    assert len({c.terms.sector for c in companies}) == 2
    for company in companies:
        assert (company.ticker, company.terms.name) in company_bots.BOT_COMPANY_NAMES
    for bot in bots:
        assert sim._engine.get_cash(bot.client_id) == CASH - MINIMUM
        assert sim._bot_company_capital(bot.client_id) == 0


def test_the_bot_drawn_for_a_bank_is_the_last_to_found_a_company(started):  # noqa: F811
    sim, _, bots = bot_match("Bia", "Caio", rule=1, bank_enabled=True, bot_banks=1)
    [banker] = sim._drawn_bankers()
    [founder] = sim._drawn_company_founders()

    assert founder.id != banker.id
    assert founder.id in {bot.id for bot in bots}


def test_the_decision_of_the_closed_month_holds_in_the_month_that_starts(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    sim, _, _ = bot_match("Bia", rule=1)
    next_month(sim)
    [company] = bot_companies(sim)
    seen: list[manager.ManagerState] = []
    decide = manager.decide

    def recorded(state: manager.ManagerState, rules: manager.ManagerRules):
        seen.append(state)
        decision = decide(state, rules)
        return replace(
            decision, plan=decision.plan.model_copy(update={"price": Decimal("12.34")})
        )

    monkeypatch.setattr(manager, "decide", recorded)

    next_month(sim)

    [state] = seen
    assert state.closed_months == 1
    assert state.history[-1].month == date(sim._current_date.year, 4, 1)
    assert company.terms.plan.price == Decimal("12.34")
    assert company.terms.next_plan is None


def test_the_bot_supplier_answers_the_proposal_at_once(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    only_sectors(monkeypatch, CompanySector.INDUSTRY)
    sim, ana, _ = bot_match("Bia", rule=1)
    move_cash(sim._engine, ana.client_id, Decimal(20000))
    next_month(sim)
    [industry] = bot_companies(sim)
    shop = found(sim, ana)
    price = market_price(book(sim).economy(sim._current_date))

    sim.propose_supply_contract(
        ana,
        shop.terms.id,
        SupplyContractRequest(
            partner_id=industry.terms.id, price=price, units_per_month=50
        ),
    )
    sim.propose_supply_contract(
        ana,
        shop.terms.id,
        SupplyContractRequest(
            partner_id=industry.terms.id,
            price=price - Decimal("0.5"),
            units_per_month=50,
        ),
    )
    EventManager.flush()

    fair, cheap = book(sim).contracts.of_company(shop.terms.id)
    assert fair.status is SupplyContractStatus.ACTIVE
    assert cheap.status is SupplyContractStatus.REFUSED


def test_the_bot_buyer_proposes_to_the_industry_at_the_market_price(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    only_sectors(monkeypatch, CompanySector.RETAIL)
    sim, ana, _ = bot_match("Bia", rule=1)
    move_cash(sim._engine, ana.client_id, Decimal(20000))
    next_month(sim)
    [shop] = bot_companies(sim)
    industry = found(sim, ana, ticker="FABR3", sector=CompanySector.INDUSTRY)

    next_month(sim)

    [proposal] = book(sim).contracts.of_company(industry.terms.id)
    assert proposal.status is SupplyContractStatus.PROPOSED
    assert proposal.proposed_by_id == shop.terms.id
    assert proposal.buyer_id == shop.terms.id
    assert proposal.price == market_price(book(sim).economy(sim._current_date))
    assert proposal.units_per_month > 0


def test_a_year_of_bot_companies_runs_without_error(started):  # noqa: F811
    sim, _, _ = bot_match("Bia", "Caio", "Duda", rule=3)

    while sim._current_date < date(2004, 12, 1):
        sim.next_tick()

    companies = bot_companies(sim)
    assert len(companies) == 3
    assert len({c.terms.sector for c in companies}) == 3
    for company in companies:
        assert len(book(sim).months(company.terms.id)) >= 7


def test_the_bot_raises_money_with_debt_and_with_the_offer(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    sim, _, _ = bot_match("Bia", rule=1)
    next_month(sim)
    [company] = bot_companies(sim)
    decide = manager.decide

    def raising(state: manager.ManagerState, rules: manager.ManagerRules):
        return replace(
            decide(state, rules),
            debenture=Decimal(2000),
            debenture_term_months=manager.MIN_DEBENTURE_TERM_MONTHS,
            offer=Decimal(1000),
        )

    monkeypatch.setattr(manager, "decide", raising)

    next_month(sim)

    view = book(sim).debt.view(company)
    assert [issuance.volume for issuance in view.issuances] == [Decimal(2000)]
    assert company.listed
