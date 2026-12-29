"""Banco e empresa preparados no lobby: o que pode ligar, os conflitos de sigla e a fundação no 1º dia."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace

import pytest

from backend.core.dto.fund import FundContributionRequest
from backend.core.dto.preparation import (
    BankIdentityDTO,
    CompanyIdentityDTO,
    FundIdentityDTO,
)
from backend.core.dto.user import UserDTO
from backend.core.enum import CompanySector, GameType, VentureKind
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.funds.fees import management_fee
from backend.features.funds.fund_book import Fund, FundBook
from backend.features.government.room_preparation import RoomPreparation
from backend.features.simulation import simulation_loader
from backend.features.simulation.room_fund_preparation import RoomFundPreparation
from backend.features.simulation.room_venture_preparation import RoomVenturePreparation
from backend.features.simulation.simulation_loader import SimulationLoader
from tests.test_bots import person, refusal, room, rules  # noqa: F401
from tests.test_simulation_loader import in_match, started  # noqa: F401

BANK = VentureKind.BANK
COMPANY = VentureKind.COMPANY


def everything(**changes: object):
    return rules(funds_enabled=True, bank_enabled=True, company_enabled=True, **changes)


def bank(ticker: str = "AURB3", share: str = "0.5") -> BankIdentityDTO:
    return BankIdentityDTO(
        name="Banco Aurora", ticker=ticker, capital_share=Decimal(share)
    )


def company(ticker: str = "AURT3", share: str = "0.5") -> CompanyIdentityDTO:
    return CompanyIdentityDTO(
        name="Aurora Indústria",
        ticker=ticker,
        sector=CompanySector.INDUSTRY,
        capital_share=Decimal(share),
    )


def snapshot(humans: list[UserDTO]):
    return RoomVenturePreparation.apply(
        RoomFundPreparation.apply(RoomPreparation.snapshot(humans), humans), humans
    )


@pytest.fixture(autouse=True)
def lobby(room, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    """Sala com as três expansões ligadas e nada preparado."""
    monkeypatch.setattr(RoomFundPreparation, "_entries", {})
    monkeypatch.setattr(RoomVenturePreparation, "_entries", {BANK: {}, COMPANY: {}})
    monkeypatch.setattr(SettingsManager, "_settings", everything())


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> list[SimpleNamespace]:
    """Os avisos de fundação recusada que o loader manda, com o destinatário."""
    notices: list[SimpleNamespace] = []

    def notify(event: str, payload: dict, to: object = None) -> None:
        if event == "founding_skipped":
            notices.append(SimpleNamespace(to=to, **payload))

    monkeypatch.setattr(simulation_loader, "notify", notify)
    return notices


def test_each_prepared_business_is_founded_on_day_one_with_its_capital(sent):
    ana = person("Ana")
    RoomVenturePreparation.choose(ana, BANK, True, bank())
    RoomVenturePreparation.choose(ana, COMPANY, True, company())

    SimulationLoader.create(everything())

    sim = SimulationManager.get_active_simulation()
    assert sim._banks is not None
    assert sim._companies is not None
    [founded_bank] = sim._banks.market.ventures.values()
    [founded_company] = sim._companies.market.ventures.values()
    assert founded_bank.ticker == "AURB3"
    assert founded_company.ticker == "AURT3"
    half = everything().starting_cash / 2
    assert sim._engine.get_cash(in_match(ana).client_id) == (
        everything().starting_cash - 2 * half
    )
    assert sent == []
    assert RoomVenturePreparation.prepared(BANK, [ana], everything()) == []


def fund(share: str) -> FundIdentityDTO:
    return FundIdentityDTO(name="Aurora", ticker="AURA11", capital_share=Decimal(share))


def test_the_fund_capital_becomes_quotas_of_the_founder_on_day_one(sent):
    ana = person("Ana")
    RoomFundPreparation._entries[ana.id] = fund("0.3")
    RoomVenturePreparation.choose(ana, BANK, True, bank())

    SimulationLoader.create(everything())

    sim = SimulationManager.get_active_simulation()
    assert sim._funds is not None
    assert sim._banks is not None
    [founded] = sim._funds.funds()
    start = everything().starting_cash
    capital = start * Decimal("0.3")
    assert founded.account.quotas == capital // 100
    assert founded.nav is not None
    assert founded.nav * founded.account.quotas == capital
    assert list(sim._banks.market.ventures) == ["AURB3"]
    assert sim._engine.get_cash(in_match(ana).client_id) == start - capital - start / 2
    assert sent == []


def test_a_capital_below_one_quota_stays_with_the_player():
    ana = person("Ana")
    RoomFundPreparation._entries[ana.id] = fund("0.0001")

    SimulationLoader.create(everything())

    sim = SimulationManager.get_active_simulation()
    assert sim._funds is not None
    [founded] = sim._funds.funds()
    assert founded.account.quotas == 0
    assert sim._engine.get_cash(in_match(ana).client_id) == everything().starting_cash


def test_the_fund_capital_counts_against_the_cash_of_the_bank():
    ana = person("Ana")
    RoomFundPreparation._entries[ana.id] = fund("0.6")

    detail = refusal(lambda: RoomVenturePreparation.choose(ana, BANK, True, bank()))

    assert "caixa" in detail
    off = everything().model_copy(update={"funds_enabled": False})
    SettingsManager._settings = off
    RoomVenturePreparation.choose(ana, BANK, True, bank())
    assert [b.ticker for b in snapshot([ana]).banks] == ["AURB3"]


def test_the_chosen_fund_fees_are_charged_from_the_first_month(
    monkeypatch: pytest.MonkeyPatch,
):
    """A gestora nasce com as taxas escolhidas, e a primeira virada de mês na bolsa já cobra."""
    ana = person("Ana")
    RoomFundPreparation._entries[ana.id] = FundIdentityDTO(
        name="Aurora",
        ticker="AURA11",
        management_fee=Decimal("0.015"),
        performance_fee=Decimal("0.2"),
    )
    charges: list[tuple[Decimal, Decimal]] = []
    pay = FundBook._pay

    def spy(book: FundBook, fund: Fund, fee: Decimal, *, performance: bool) -> None:
        assert fund.nav is not None
        chosen = management_fee(fund.nav, fund.account.quotas, Decimal("0.015"))
        charges.append((fee, chosen))
        pay(book, fund, fee, performance=performance)

    monkeypatch.setattr(FundBook, "_pay", spy)

    SimulationLoader.create(everything())

    sim = SimulationManager.get_active_simulation()
    assert sim._funds is not None
    [fund] = sim._funds.funds()
    terms = fund.terms
    assert (terms.management_fee, terms.performance_fee) == (
        Decimal("0.015"),
        Decimal("0.2"),
    )
    assert terms.pending_management_fee is None
    founder = in_match(ana)
    sim.contribute_to_fund(
        founder, terms.id, FundContributionRequest(cash=Decimal(5000))
    )
    sim.open_fund_offer(founder, terms.id, 20)
    opened = sim._current_date

    while sim._current_date.month == opened.month:
        sim.next_tick()

    [(fee, chosen)] = charges
    assert fee == chosen > 0


def test_a_room_with_a_lower_ceiling_founds_at_the_ceiling():
    ana = person("Ana")
    RoomFundPreparation._entries[ana.id] = FundIdentityDTO(
        name="Aurora",
        ticker="AURA11",
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.2"),
    )

    SimulationLoader.create(
        everything(
            fund_max_management_fee=Decimal("0.005"),
            fund_max_performance_fee=Decimal("0.1"),
        )
    )

    sim = SimulationManager.get_active_simulation()
    assert sim._funds is not None
    [fund] = sim._funds.funds()
    assert (fund.terms.management_fee, fund.terms.performance_fee) == (
        Decimal("0.005"),
        Decimal("0.1"),
    )


def test_the_second_business_stays_off_when_the_capitals_pass_the_cash():
    ana = person("Ana")
    RoomVenturePreparation.choose(ana, BANK, True, bank(share="0.6"))

    detail = refusal(
        lambda: RoomVenturePreparation.choose(ana, COMPANY, True, company(share="0.5"))
    )

    assert "caixa" in detail
    assert snapshot([ana]).companies == []


def test_what_no_longer_fits_the_cash_is_skipped_and_the_owner_hears_why(sent):
    """Ligado, o capital editado passa do caixa: a partida começa sem a empresa."""
    ana = person("Ana")
    RoomVenturePreparation.choose(ana, BANK, True, bank())
    RoomVenturePreparation.choose(ana, COMPANY, True, company())
    RoomVenturePreparation.choose(ana, BANK, True, bank(share="1"))

    SimulationLoader.create(everything())

    sim = SimulationManager.get_active_simulation()
    assert sim._banks is not None
    assert sim._companies is not None
    assert list(sim._banks.market.ventures) == ["AURB3"]
    assert sim._companies.market.ventures == {}
    [notice] = sent
    assert (notice.venture, notice.name, notice.to) == (
        "company",
        "Aurora Indústria",
        ana.client_id,
    )
    assert notice.reason


def test_the_same_letters_are_refused_among_the_three_types():
    ana, bia = person("Ana"), person("Bia")
    RoomFundPreparation._entries[ana.id] = FundIdentityDTO(
        name="Aurora", ticker="AURA11"
    )
    RoomVenturePreparation.choose(ana, BANK, True, bank("AURA3"))
    RoomVenturePreparation.choose(bia, COMPANY, True, company("AURA3"))

    conflicts = snapshot([ana, bia]).venture_conflicts

    assert len(conflicts) == 3
    assert any(m.startswith("Ana: a gestora e o banco") for m in conflicts)
    assert any(m.startswith("Ana e Bia") for m in conflicts)
    refusal(lambda: SimulationLoader.create(everything()))
    assert not SimulationManager.has_active_simulation()


def test_letters_of_an_existing_asset_block_the_start():
    ana = person("Ana")
    RoomVenturePreparation.choose(ana, BANK, True, bank("BANK3"))

    detail = refusal(lambda: SimulationLoader.create(everything()))

    assert "BANK" in detail


def test_the_hostile_takeover_keeps_bank_and_company_out():
    ana = person("Ana")
    RoomVenturePreparation.choose(ana, BANK, True, bank())
    takeover = everything(game_type=GameType.FUND_TAKEOVER)
    SettingsManager._settings = takeover

    detail = refusal(
        lambda: RoomVenturePreparation.choose(ana, COMPANY, True, company())
    )

    assert "aquisição hostil" in detail
    assert snapshot([ana]).banks == []
    assert RoomVenturePreparation.prepared(BANK, [ana], takeover) == []


def test_an_expansion_off_keeps_the_choice_out_of_the_match(sent):
    ana = person("Ana")
    RoomVenturePreparation.choose(ana, BANK, True, bank())
    off = everything().model_copy(update={"bank_enabled": False})
    SettingsManager._settings = off

    assert snapshot([ana]).banks == []
    refusal(lambda: RoomVenturePreparation.choose(ana, BANK, True, bank()))
    SimulationLoader.create(off)

    assert SimulationManager.get_active_simulation()._banks is None
    assert sent == []
