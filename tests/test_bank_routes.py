"""As rotas e os avisos da expansão Banco, na partida real."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.core import repository
from backend.core.dates import short_date
from backend.core.dto.bank import BankMonthDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import BankProduct, CashflowEventType
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.features.banks import views
from backend.features.banks.rules import BACKING_LINE, PRODUCTS
from backend.features.simulation.simulation import Simulation
from backend.features.ventures.room_money import STORED
from backend.routes.banks import banks_router
from backend.routes.credit import credit_router
from backend.routes.dependencies import get_acting_client_id, get_current_player
from backend.routes.dependencies.simulation import get_active_simulation
from tests.fakes import move_cash
from tests.test_bank_book import book
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

FOUND = {"ticker": "AURA3", "name": "Aura", "capital": "10000"}
CAPTURE = {
    "capture": {
        product: {"enabled": True, "rate": rate, "monthly_volume": "100000"}
        for product, rate in (
            ("DAILY_CDB", "1.00"),
            ("TERM_CDB", "1.08"),
            ("LCI", "0.90"),
            ("LCA", "0.90"),
        )
    }
}
CREDIT = {
    "grades": {"AAA": "0.5", "BBB": "0.5"},
    "lines": {"PERSONAL": "1"},
    "target_basel": "0.20",
    "cash_reserve": "0.5",
    "credit_adjustment": "-0.01",
}

type As = Callable[[PlayerDTO], TestClient]


@pytest.fixture
def room(started) -> tuple[Simulation, PlayerDTO, PlayerDTO]:  # noqa: F811
    """Ana e Beto numa partida com a expansão Banco, Beto com caixa para aplicar."""
    sim, ana = empty_match("Beto", rules={"bank_enabled": True})
    beto = next(
        player
        for player in repository.player.participants(sim.settings.id)
        if player.nickname == "Beto"
    )
    move_cash(sim._engine, beto.client_id, Decimal(10**6))
    return sim, ana, beto


def client_of(sim: Simulation) -> As:
    def build(player: PlayerDTO) -> TestClient:
        app = FastAPI()
        app.include_router(banks_router)
        app.include_router(credit_router)
        app.dependency_overrides[get_active_simulation] = lambda: sim
        app.dependency_overrides[get_current_player] = lambda: player
        app.dependency_overrides[get_acting_client_id] = lambda: player.client_id
        return TestClient(app)

    return build


class _Radio:
    """O broker com os eventos que cada cliente assina e o que chegou a cada um."""

    def __init__(self) -> None:
        self.listeners: dict[str, set] = {}
        self.sent: list[tuple[str, Any, object]] = []

    def listen(self, event: str, *players: PlayerDTO) -> None:
        self.listeners[event] = {player.client_id for player in players}

    def subscribed_clients(self, event: str) -> set:
        return self.listeners.get(event, set())

    def requests(self, event: str) -> dict:
        return {}

    def remember_request(self, event: str, client_id: object, request: object) -> None:
        pass

    def notify(self, event: str, payload: Any, to: object | None = None) -> None:
        self.sent.append((event, payload, to))

    def received(self, event: str) -> list[tuple[Any, object]]:
        return [(payload, to) for name, payload, to in self.sent if name == event]


def test_a_match_without_the_rule_has_no_banks(started):  # noqa: F811
    sim, ana = empty_match()
    response = client_of(sim)(ana).get("/api/banks")
    assert response.status_code == 409
    assert response.json()["detail"] == "Esta partida não usa a expansão Banco."


def test_the_room_sees_the_public_side_and_only_the_owner_the_panel(room):
    sim, ana, beto = room
    api = client_of(sim)

    found = api(ana).post("/api/banks", json=FOUND)

    assert found.status_code == 201
    panel = found.json()
    assert Decimal(panel["equity"]) == 10000
    assert Decimal(panel["cash"]) == 10000
    assert panel["basel"] is None
    assert len(panel["cells"]) == 21
    seen = api(beto).get("/api/banks").json()
    assert seen["blocked_until"] is None
    assert Decimal(seen["minimum_capital"]) == 5000
    [item] = seen["banks"]
    assert (item["name"], item["owner"], item["ticker"]) == ("Aura", "Ana", "AURA3")
    assert item["owner_player_id"] == ana.id
    assert set(item) == {
        "id",
        "ticker",
        "name",
        "owner_player_id",
        "owner",
        "basel",
        "credit",
        "capture",
        "credit_adjustment",
        "equity",
        "quotas",
        "nav",
        "price",
        "my_quotas",
        "viewer_share",
        "listed_on",
        "offer_quotas",
        "offer_remaining",
        "offer_price",
        "offer_ends_on",
        "frozen_until",
    }
    # As ações de quem consulta: o dono tem todas, quem não as comprou não tem
    assert (Decimal(item["viewer_share"]), item["listed_on"]) == (0, None)
    [own] = api(ana).get("/api/banks").json()["banks"]
    assert (Decimal(own["viewer_share"]), Decimal(own["equity"])) == (1, 10000)
    bank = f"/api/banks/{panel['id']}"
    assert api(ana).get(bank).status_code == 200
    assert api(ana).get(f"{bank}/months").json() == {
        "months": [],
        "roe": None,
        "roe_months": 0,
    }
    for response in (
        api(beto).get(bank),
        api(beto).get(f"{bank}/months"),
        api(beto).post(f"{bank}/contributions", json={"cash": "10"}),
        api(beto).put(f"{bank}/capture", json=CAPTURE),
        api(beto).put(f"{bank}/credit", json=CREDIT),
        api(beto).put(f"{bank}/payout", json={"payout": "1"}),
        api(beto).put(f"{bank}/pause", json={"area": "credit", "paused": True}),
    ):
        assert response.status_code == 403
    assert api(ana).get("/api/banks/999999").status_code == 404
    assert api(ana).post("/api/banks", json=FOUND).status_code == 409


def test_the_owner_contributes_and_changes_the_plan(room):
    sim, ana, _ = room
    api = client_of(sim)(ana)
    # Sobra caixa para o aporte
    founded = api.post("/api/banks", json={**FOUND, "capital": "8000"}).json()
    bank = f"/api/banks/{founded['id']}"
    cash = sim._engine.get_cash(ana.client_id)

    bought = api.post(f"{bank}/contributions", json={"cash": "2000"})

    assert bought.status_code == 200
    assert Decimal(bought.json()["quotas"]) > 0
    assert sim._engine.get_cash(ana.client_id) == cash - 2000
    assert Decimal(api.get(bank).json()["equity"]) == 10000

    plan = api.put(f"{bank}/capture", json=CAPTURE).json()["plan"]
    assert plan["capture"]["LCI"]["enabled"] is True
    plan = api.put(f"{bank}/credit", json=CREDIT).json()["plan"]
    assert Decimal(plan["target_basel"]) == Decimal("0.20")
    assert Decimal(plan["credit_adjustment"]) == Decimal("-0.01")
    plan = api.put(f"{bank}/payout", json={"payout": "0.8"}).json()["plan"]
    assert Decimal(plan["payout"]) == Decimal("0.8")

    uneven = {**CREDIT, "lines": {"PERSONAL": "0.9"}}
    assert api.put(f"{bank}/credit", json=uneven).status_code == 422
    too_cheap = {**CREDIT, "credit_adjustment": "-0.04"}
    refused = api.put(f"{bank}/credit", json=too_cheap)
    assert refused.status_code == 422
    assert "juro do banco" in refused.json()["detail"]
    costly = {
        "capture": {
            **CAPTURE["capture"],
            "LCA": {"enabled": True, "rate": "1.11", "monthly_volume": "1"},
        }
    }
    assert api.put(f"{bank}/capture", json=costly).status_code == 422


def test_the_panel_follows_the_sessions_and_the_months(room):
    sim, ana, _ = room
    api = client_of(sim)(ana)
    bank = f"/api/banks/{api.post('/api/banks', json=FOUND).json()['id']}"
    api.put(f"{bank}/capture", json=CAPTURE)

    for _ in range(25):
        sim.next_tick()

    panel = api.get(bank).json()
    assert panel["limit"] in {"basel", "cash", "demand"}
    assert Decimal(panel["credit_current"]) > 0
    assert {issuance["product"] for issuance in panel["issuances"]} >= {
        "DAILY_CDB",
        "TERM_CDB",
    }
    cell = next(
        cell
        for cell in panel["cells"]
        if (cell["line"], cell["grade"]) == ("PERSONAL", "BBB")
    )
    assert Decimal(cell["current"]) > 0
    assert Decimal(cell["rate"]) > 0
    assert cell["contract_rate"] == cell["rate"]
    assert Decimal(cell["market_cap"]) > Decimal(cell["market_lent"]) > 0
    prices = panel["credit_prices"]
    assert len(prices) == 17
    assert Decimal(prices[0]["adjustment"]) == Decimal("-0.02")
    assert Decimal(prices[8]["demand"]) == 1
    history = api.get(f"{bank}/months").json()
    [month] = history["months"]
    assert Decimal(month["interest_income"]) > 0
    assert Decimal(month["overdue"]) > 0
    assert history["roe_months"] == 1
    assert Decimal(history["roe"]) == (
        Decimal(month["profit"]) / Decimal(month["equity"])
    ).quantize(STORED)


def _bank_offers(radio: _Radio) -> list[dict]:
    """Os títulos de banco da última lista de renda fixa entregue."""
    listing = radio.received("fixed_income_list_update")[-1][0]["offers"]
    return [offer for offer in listing if offer["bank_id"] is not None]


def test_each_session_and_each_sale_reach_who_is_watching(room, monkeypatch):
    sim, ana, beto = room
    api = client_of(sim)
    bank_id = api(ana).post("/api/banks", json=FOUND).json()["id"]
    api(ana).put(f"/api/banks/{bank_id}/capture", json=CAPTURE)
    sim.next_tick()
    radio = _Radio()
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)
    radio.listen(f"bank_update:{bank_id}", ana, beto)
    radio.listen("banks_list_update", beto)
    radio.listen("fixed_income_list_update", beto)

    sim.next_tick()

    [(panel, to)] = radio.received(f"bank_update:{bank_id}")
    assert to == ana.client_id
    assert panel["id"] == bank_id
    [(listed, to)] = radio.received("banks_list_update")
    assert to == beto.client_id
    assert [item["name"] for item in listed["banks"]] == ["Aura"]
    offers = _bank_offers(radio)
    assert offers
    assert all(offer["bank_id"] == bank_id for offer in offers)

    asset = next(
        issuance for issuance in book(sim).offered_assets() if issuance.daily_liquidity
    )
    left = next(
        Decimal(offer["available"])
        for offer in offers
        if offer["asset_uuid"] == str(asset.asset_uuid)
    )
    radio.sent.clear()

    sim.buy_fixed_income(beto.client_id, asset, Decimal(1000))

    [(panel, to)] = radio.received(f"bank_update:{bank_id}")
    assert to == ana.client_id
    assert Decimal(panel["securities"]) == 1000
    offers = _bank_offers(radio)
    assert (
        next(
            Decimal(offer["available"])
            for offer in offers
            if offer["asset_uuid"] == str(asset.asset_uuid)
        )
        == left - 1000
    )


def test_the_panel_tells_the_expected_default_and_what_each_security_allows(room):
    sim, ana, _ = room
    panel = client_of(sim)(ana).post("/api/banks", json=FOUND).json()

    assert all(Decimal(cell["default_rate"]) > 0 for cell in panel["cells"])
    assert [
        (
            item["product"],
            Decimal(item["rate_cap"]),
            item["term_months"],
            item["backing_line"],
        )
        for item in panel["products"]
    ] == [
        (
            product.value,
            rules.rate_cap,
            rules.term_months,
            BACKING_LINE[product].value if product in BACKING_LINE else None,
        )
        for product, rules in PRODUCTS.items()
    ]
    bank = book(sim).market.get("AURA3")
    assert sim._engine.audience(bank.account.client_id) == ((), bank.terms.id)


def test_the_preview_tells_what_a_rate_would_bring_and_writes_nothing(room):
    sim, ana, beto = room
    api = client_of(sim)
    bank = f"/api/banks/{api(ana).post('/api/banks', json=FOUND).json()['id']}"
    stored = repository.bank.of_simulation(sim.settings.id)
    public = book(sim).public

    def preview(player: PlayerDTO, rate: Decimal):
        return api(player).get(
            f"{bank}/capture-preview", params={"product": "LCI", "rate": str(rate)}
        )

    low, high = (preview(ana, Decimal(r)).json() for r in ("0.80", "0.95"))

    assert Decimal(high["target"]) > Decimal(low["target"]) > 0
    assert Decimal(high["held"]) == 0
    assert 0 < Decimal(high["first_month"]) <= Decimal(high["target"])
    assert repository.bank.of_simulation(sim.settings.id) == stored
    assert book(sim).public == public
    assert book(sim).offered_assets() == []
    assert preview(beto, Decimal("0.95")).status_code == 403
    over = PRODUCTS[BankProduct.LCI].rate_cap + Decimal("0.01")
    assert preview(ana, over).status_code == 422


def test_the_return_looks_at_the_last_twelve_closed_months():
    def month(number: int, profit: str, equity: str) -> BankMonthDTO:
        return BankMonthDTO(
            month=date(2000 + number // 12, number % 12 + 1, 1),
            closed_on=date(2000 + number // 12, number % 12 + 1, 1),
            tax=Decimal(0),
            profit=Decimal(profit),
            payout=Decimal(0),
            credit=Decimal(0),
            deposits=Decimal(0),
            securities=Decimal(0),
            equity=Decimal(equity),
            cash=Decimal(0),
            basel=None,
        )

    old = month(0, "-1000000", "1")
    year = [month(number, "100", "10000") for number in range(1, 13)]

    history = views.history([old, *year])

    assert history.roe_months == 12
    assert history.roe == Decimal("0.12")
    assert history.months == [old, *year]


def test_the_ticker_of_a_bank_is_checked_without_the_funds(started):  # noqa: F811
    sim, ana = empty_match(rules={"bank_enabled": True, "funds_enabled": False})
    api = client_of(sim)(ana)

    def status(ticker: str) -> str:
        response = api.get("/api/banks/ticker-check", params={"ticker": ticker})
        assert response.status_code == 200
        return response.json()["status"]

    listed = next(iter(sim._engine.stocks))

    assert status("AURA11") == "format"
    assert status(f"{listed[:4]}3") == "asset"
    assert status("AURA3") == "free"
    api.post("/api/banks", json=FOUND)
    assert status("AURA3") == "asset"


def test_the_owner_money_goes_in_the_statement_as_bank_capital(room):
    sim, ana, _ = room
    api = client_of(sim)(ana)
    bank = f"/api/banks/{api.post('/api/banks', json={**FOUND, 'capital': '8000'}).json()['id']}"
    api.post(f"{bank}/contributions", json={"cash": "500"})
    EventManager.flush()
    [terms] = repository.bank.of_simulation(sim.settings.id)

    def capital(player_id: int) -> list[tuple[CashflowEventType, Decimal]]:
        return [
            (event.event_type, event.amount)
            for event in repository.event.get_cashflow_events(
                sim.settings.id, player_id
            )
            if event.event_type
            in (CashflowEventType.BANK_CAPITAL_OUT, CashflowEventType.BANK_CAPITAL_IN)
        ]

    out, into = CashflowEventType.BANK_CAPITAL_OUT, CashflowEventType.BANK_CAPITAL_IN
    assert capital(ana.id) == [(out, 8000), (out, 500)]
    assert capital(terms.id) == [(into, 8000), (into, 500)]


def test_the_owner_pauses_and_resumes_the_credit_and_the_capture(room):
    sim, ana, _ = room
    api = client_of(sim)(ana)
    bank = f"/api/banks/{api.post('/api/banks', json=FOUND).json()['id']}"
    api.put(f"{bank}/capture", json=CAPTURE)

    def pause(area: str, paused: bool) -> dict:
        response = api.put(f"{bank}/pause", json={"area": area, "paused": paused})
        assert response.status_code == 200, response.json()
        return response.json()

    pause("credit", True)
    panel = pause("capture", True)

    assert (panel["plan"]["credit_paused"], panel["plan"]["capture_paused"]) == (
        True,
        True,
    )
    assert api.get(f"{bank}/shares").json()["credit_paused"] is True
    # A sala vê o banco sem título à venda, e o dono segue com as escolhas dele
    [item] = api.get("/api/banks").json()["banks"]
    assert not any(choice["enabled"] for choice in item["capture"].values())
    assert all(choice["enabled"] for choice in panel["plan"]["capture"].values())
    assert api.put(f"{bank}/credit", json=CREDIT).json()["plan"]["credit_paused"]
    [stored] = repository.bank.of_simulation(sim.settings.id)
    assert stored.plan.credit_paused and stored.plan.capture_paused

    panel = pause("credit", False)

    assert (panel["plan"]["credit_paused"], panel["plan"]["capture_paused"]) == (
        False,
        True,
    )
    assert (
        api.put(f"{bank}/pause", json={"area": "payout", "paused": True}).status_code
        == 422
    )


def test_the_bank_runs_on_its_own_while_the_owner_governs(room, monkeypatch):
    sim, ana, _ = room
    api = client_of(sim)(ana)
    bank = f"/api/banks/{api.post('/api/banks', json={**FOUND, 'capital': '8000'}).json()['id']}"
    api.put(f"{bank}/capture", json=CAPTURE)
    sim.next_tick()
    term_end = date(2004, 12, 31)
    office: dict[str, date | None] = {"until": term_end}
    monkeypatch.setattr(
        sim,
        "_manager_frozen_until",
        lambda player_id: office["until"] if player_id == ana.id else None,
    )
    before = api.get(bank).json()

    def operate() -> list:
        return [
            api.put(f"{bank}/capture", json=CAPTURE),
            api.put(f"{bank}/credit", json=CREDIT),
            api.put(f"{bank}/payout", json={"payout": "0.8"}),
            api.put(f"{bank}/pause", json={"area": "capture", "paused": False}),
            api.post(f"{bank}/contributions", json={"cash": "500"}),
        ]

    back_on = short_date(term_end + timedelta(days=1))
    for refused in operate():
        assert refused.status_code == 409
        assert refused.json()["detail"] == (
            "O banco segue no automático enquanto o dono governa: você volta a operar "
            f"nele em {back_on}."
        )
    assert before["frozen_until"] == term_end.isoformat()
    [item] = api.get("/api/banks").json()["banks"]
    assert item["frozen_until"] == term_end.isoformat()
    assert (
        api.get(
            f"{bank}/capture-preview", params={"product": "LCI", "rate": "0.9"}
        ).status_code
        == 200
    )

    for _ in range(25):
        sim.next_tick()

    after = api.get(bank).json()
    assert after["plan"] == before["plan"]
    assert Decimal(after["credit_current"]) > Decimal(before["credit_current"])
    assert len(api.get(f"{bank}/months").json()["months"]) == 1

    # O fim do mandato e o impeachment tiram o dono da presidência
    office["until"] = None

    assert api.get(bank).json()["frozen_until"] is None
    for released in operate():
        assert released.status_code == 200, released.json()


def test_taking_and_leaving_office_reach_the_owner_screen(room, monkeypatch):
    sim, ana, beto = room
    api = client_of(sim)(ana)
    bank_id = api.post("/api/banks", json=FOUND).json()["id"]
    radio = _Radio()
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)
    radio.listen(f"bank_update:{bank_id}", ana)
    term_end = date(2004, 12, 31)
    office = {"president": ana}
    sim._government = SimpleNamespace(
        president=lambda: office["president"],
        term_end=lambda: term_end,
    )

    sim._take_office(ana, sim._current_date)

    [(panel, to)] = radio.received(f"bank_update:{bank_id}")
    assert to == ana.client_id
    assert panel["frozen_until"] == term_end.isoformat()

    # No impeachment o vice assume até o fim do mandato
    office["president"] = beto
    radio.sent.clear()

    sim._leave_office(ana, sim._current_date)

    [(panel, to)] = radio.received(f"bank_update:{bank_id}")
    assert panel["frozen_until"] is None


def test_the_room_borrows_from_the_bank_the_owner_opens(room):
    sim, ana, beto = room
    api = client_of(sim)
    bank = api(ana).post("/api/banks", json=FOUND).json()
    path = f"/api/banks/{bank['id']}"

    plan = api(ana).get(path).json()["plan"]
    cheaper = {
        **{key: plan[key] for key in CREDIT},
        "credit_adjustment": "-0.01",
    }

    changed = api(ana).put(f"{path}/credit", json=cheaper)

    assert changed.status_code == 200
    [item] = api(beto).get("/api/banks").json()["banks"]
    assert Decimal(item["credit_adjustment"]) == Decimal("-0.01")

    query = f"amount=1000&term_months=12&bank_id={bank['id']}"
    quote = api(beto).get(f"/api/credit/quote?{query}").json()
    assert [offer["lender"] for offer in quote["offers"]] == [None, "Aura"]
    assert quote["bank_id"] == bank["id"]

    signed = api(beto).post(
        "/api/credit/loans",
        json={"amount": "1000", "term_months": 12, "bank_id": bank["id"]},
    )

    assert signed.status_code == 204
    [loan] = api(beto).get("/api/credit").json()["loans"]
    assert loan["lender"] == "Aura"
    [debtor] = api(ana).get(path).json()["debtors"]
    assert (debtor["name"], Decimal(debtor["balance"])) == ("Beto", Decimal(1000))
