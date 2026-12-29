"""A página Ofertas públicas na partida real: gestora, banco e empresa na mesma lista, o número
do menu e o aviso que leva os dois a quem os assina."""

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.core.dto.fund import FundIssuanceRequest, FundOfferRequest
from backend.core.dto.player import PlayerDTO
from backend.core.enum import CompanySector, OrderAction
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.features.simulation.simulation import Simulation
from backend.features.variable_income.entities.order import MarketOrder
from backend.features.ventures.issuance import PREFERENCE_SESSIONS
from tests.fakes import move_cash
from tests.test_bank_book import found as found_bank
from tests.test_bank_estate import player
from tests.test_bank_routes import _Radio
from tests.test_companies import book as company_book
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

FUND = "GEST11"
BANK = "AURA3"
COMPANY = "LOJA3"

type Room = tuple[Simulation, PlayerDTO, PlayerDTO]


def open_room(**rules: bool) -> Room:
    """Ana, que funda as entidades, e Beto, que investe nelas; os dois com caixa de sobra."""
    sim, ana = empty_match("Beto", rules=rules)
    beto = player(sim, "Beto")
    for who in (ana, beto):
        move_cash(sim._engine, who.client_id, Decimal(10**5))
    return sim, ana, beto


def found_all(sim: Simulation, ana: PlayerDTO) -> dict[str, int]:
    """A entidade de Ana em cada expansão ligada, ainda sem oferta: id por tipo."""
    ids: dict[str, int] = {}
    if sim._funds is not None:
        fund = sim._funds.found(
            ticker=FUND,
            name="Gestora Aura",
            founder_player_id=ana.id,
            manager_player_id=ana.id,
            management_fee=Decimal("0.02"),
            performance_fee=Decimal("0.20"),
        )
        fund.account.quotas = Decimal(100)
        move_cash(sim._engine, fund.account.client_id, Decimal(10000))
        ids["fund"] = fund.terms.id
    if sim._banks is not None:
        ids["bank"] = found_bank(sim, ana, Decimal(10000)).terms.id
    if sim._companies is not None:
        ids["company"] = (
            company_book(sim)
            .found(
                ticker=COMPANY,
                name="Empresa Loja",
                sector=CompanySector.RETAIL,
                founder=ana,
                capital=Decimal(10000),
            )
            .terms.id
        )
    EventManager.flush()
    return ids


def open_offers(sim: Simulation, ana: PlayerDTO, ids: dict[str, int]) -> None:
    request = FundOfferRequest(quotas=200)
    if "fund" in ids:
        sim.open_fund_offer(ana, ids["fund"], 200)
    if "bank" in ids:
        sim.open_bank_offer(ana, ids["bank"], request)
    if "company" in ids:
        sim.open_company_offer(ana, ids["company"], request)


def list_on_exchange(
    sim: Simulation, ana: PlayerDTO, beto: PlayerDTO, ids: dict[str, int]
) -> None:
    """A oferta de abertura de cada entidade encerrada com 20 papéis de Beto, um pregão depois."""
    open_offers(sim, ana, ids)
    for ticker in (FUND, BANK, COMPANY):
        sim._engine.matching_engine.submit(
            MarketOrder(
                client_id=beto.client_id,
                ticker=ticker,
                size=Decimal(20),
                action=OrderAction.BUY,
                placed_on=sim._current_date,
            )
        )
    sim.close_fund_offer(ana, ids["fund"])
    sim.close_bank_offer(ana, ids["bank"])
    sim.close_company_offer(ana, ids["company"])
    sim.next_tick()


@pytest.fixture
def full_room(started) -> tuple[Room, dict[str, int]]:  # noqa: F811
    sim, ana, beto = open_room(bank_enabled=True, company_enabled=True)
    return (sim, ana, beto), found_all(sim, ana)


def test_the_opening_offers_of_the_three_kinds_share_the_page(full_room):
    (sim, ana, beto), ids = full_room

    open_offers(sim, ana, ids)

    offers = sim.get_venture_offers(beto)
    assert {(item.issuer_kind, item.issuer_id) for item in offers.open} == set(
        ids.items()
    )
    fees = {item.issuer_kind: item.management_fee for item in offers.open}
    assert fees == {"fund": Decimal("0.02"), "bank": None, "company": None}
    assert sim.get_venture_offers_summary(beto).count == 3


def test_the_issuances_of_the_three_kinds_reach_the_holder_and_then_everyone(
    full_room,
):
    (sim, ana, beto), ids = full_room
    list_on_exchange(sim, ana, beto, ids)
    request = FundIssuanceRequest(quotas=20)

    sim.announce_fund_issuance(ana, ids["fund"], request)
    sim.announce_bank_issuance(ana, ids["bank"], request)
    sim.announce_company_issuance(ana, ids["company"], request)

    offers = sim.get_venture_offers(beto)
    assert {item.issuer_kind for item in offers.preference} == set(ids)
    assert offers.open == []
    assert sim.get_venture_offers_summary(beto).count == 3

    for _ in range(PREFERENCE_SESSIONS):
        sim.next_tick()

    offers = sim.get_venture_offers(beto)
    assert offers.preference == []
    assert {(item.issuer_kind, item.kind) for item in offers.open} == {
        (kind, "leftover") for kind in ids
    }
    assert sim.get_venture_offers_summary(beto).count == 3


def test_a_match_with_only_companies_lists_the_companies(started):  # noqa: F811
    sim, ana, beto = open_room(funds_enabled=False, company_enabled=True)
    ids = found_all(sim, ana)

    open_offers(sim, ana, ids)

    [offer] = sim.get_venture_offers(beto).open
    assert (offer.issuer_kind, offer.ticker) == ("company", COMPANY)


def test_opening_a_bank_offer_sends_the_page_and_the_menu_number(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    sim, ana, beto = open_room(funds_enabled=False, bank_enabled=True)
    ids = found_all(sim, ana)
    radio = _Radio()
    radio.listen("venture_offers_update", beto)
    radio.listen("venture_offers_summary_update", beto)
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)

    open_offers(sim, ana, ids)

    [(page, to)] = radio.received("venture_offers_update")
    assert to == beto.client_id
    assert [item["issuer_kind"] for item in page["open"]] == ["bank"]
    [(summary, _)] = radio.received("venture_offers_summary_update")
    assert summary == {"count": 1}
