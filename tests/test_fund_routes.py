"""Rotas das gestoras sem banco: expansão desligada, permissões, tetos de taxa e a conta que opera."""

from __future__ import annotations

import threading
from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, ClassVar, cast

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.core.dto.fund import (
    FundAssemblyPanelDTO,
    FundDetailsDTO,
    FundDistributionPlanDTO,
    FundFeesDTO,
    FundIssuanceRulesDTO,
    FundLeverageDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.simulation import SimulationDTO
from backend.core.enum import AssetClass, FundAssemblyAgenda, FundRiskType, OrderAction
from backend.core.exceptions.http_exceptions import ConflictError
from backend.features.simulation.simulation import Simulation
from backend.features.variable_income.entities.order import MarketOrder
from backend.features.ventures.share_views import share_rules
from backend.routes.dependencies import (
    ActingClient,
    get_current_player,
    get_current_user,
)
from backend.routes.dependencies.auth import get_client_id
from backend.routes.dependencies.simulation import get_active_simulation
from backend.routes.funds import funds_router
from tests.fakes import bare_simulation, client

ANA = PlayerDTO(id=1, user_id=1, client_id=client("ana"), nickname="Ana")
BRUNO = PlayerDTO(id=2, user_id=2, client_id=client("bruno"), nickname="Bruno")
ANA_FUND = client("fundo-da-ana")
FOUND_BODY = {
    "name": "Aura",
    "ticker": "AURA11",
    "management_fee": "0.01",
    "performance_fee": "0.10",
}
DISABLED = "Esta partida não usa a expansão Gestoras."


class _Book:
    """O livro de gestoras com o que as rotas leem: a gestora da Ana, de id 5."""

    client_ids: ClassVar[list] = [ANA_FUND]

    def __init__(self) -> None:
        self.calls: list[tuple] = []
        self.eliminated: dict[int, date] = {}

    def held_by(self, user_id: int) -> list:
        return []

    def closed(self, ticker: str) -> None:
        return None

    def audiences_view(self, fund: object, distribution_rate: Decimal) -> None:
        """A cota da gestora da Ana ainda não é negociada no mercado."""
        return None

    def founding_blocked_until(self, user_id: int) -> date | None:
        return None

    def convene_assembly(
        self, ticker: str, convener: PlayerDTO, candidate_nickname: str | None
    ) -> None:
        self.calls.append(("convene", ticker, convener.id, candidate_nickname))

    def cancel_assembly(self, ticker: str, user: PlayerDTO) -> None:
        self.calls.append(("cancel", ticker, user.id))

    def answer_assembly_invite(
        self, ticker: str, user: PlayerDTO, accept: bool
    ) -> None:
        self.calls.append(("answer", ticker, user.id, accept))

    def cast_assembly_vote(
        self, ticker: str, agenda: FundAssemblyAgenda, user: PlayerDTO, in_favor: bool
    ) -> None:
        self.calls.append(("vote", ticker, user.id, in_favor))

    def accept_directed(self, ticker: str, user: PlayerDTO) -> None:
        raise ConflictError("Caixa insuficiente para comprar as cotas")

    def frozen_until(self, fund: Any) -> date | None:
        return None

    def operators(self, fund: Any) -> list[int]:
        return [fund.terms.manager_player_id]

    def by_id(self, fund_id: int) -> Any:
        if fund_id != 5:
            raise ConflictError("Gestora não encontrada")
        return SimpleNamespace(
            ticker="AURA11",
            terms=SimpleNamespace(manager_player_id=ANA.id),
            account=SimpleNamespace(client_id=ANA_FUND),
        )


def _simulation(funds: object | None) -> Simulation:
    simulation = bare_simulation()
    simulation._engine = SimpleNamespace(  # type: ignore[assignment]
        _lock=threading.RLock(), asset_class=lambda _ticker: AssetClass.FUND
    )
    simulation.settings = cast(
        "SimulationDTO",
        SimpleNamespace(
            fund_max_management_fee=Decimal("0.02"),
            fund_max_performance_fee=Decimal("0.20"),
        ),
    )
    simulation._funds = funds  # type: ignore[assignment]
    simulation._government = None
    simulation._client_of_player = lambda player_id: (
        ANA.client_id if player_id == ANA.id else BRUNO.client_id
    )
    return simulation


def _app(simulation: Simulation, user: PlayerDTO) -> TestClient:
    app = FastAPI()
    app.include_router(funds_router)

    @app.get("/acting")
    def acting(account: ActingClient) -> str:
        return str(account)

    app.dependency_overrides[get_active_simulation] = lambda: simulation
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[get_current_player] = lambda: user
    app.dependency_overrides[get_client_id] = lambda: user.client_id
    return TestClient(app)


@pytest.fixture
def disabled() -> Iterator[TestClient]:
    yield _app(_simulation(None), ANA)


@pytest.fixture
def with_funds() -> Iterator[TestClient]:
    yield _app(_simulation(_Book()), ANA)


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("get", "/api/funds", None),
        ("get", "/api/funds/5", None),
        ("get", "/api/funds/accounts", None),
        ("get", "/api/funds/ticker-check?ticker=AURA11", None),
        ("post", "/api/funds", FOUND_BODY),
        ("post", "/api/funds/5/contributions", {"cash": "100"}),
        ("post", "/api/funds/5/offer", {"quotas": 10}),
        ("delete", "/api/funds/5/offer", None),
        (
            "put",
            "/api/funds/5/fees",
            {"management_fee": "0.01", "performance_fee": "0.10"},
        ),
        ("put", "/api/funds/5/distribution", {"distribution_rate": "0.5"}),
        ("post", "/api/funds/5/directed-issuance", {"quotas": 10}),
        ("post", "/api/funds/5/directed-issuance/acceptance", None),
        ("post", "/api/funds/5/directed-issuance/refusal", None),
        ("delete", "/api/funds/5/directed-issuance", None),
        ("get", "/api/funds/5/directed-issuance/preview?quotas=10", None),
        ("get", "/api/funds/5/distribution/preview?distribution_rate=0.5", None),
    ],
)
def test_every_route_is_refused_when_the_expansion_is_off(
    disabled: TestClient, method: str, path: str, body: dict | None
):
    response = disabled.request(method, path, json=body)

    assert response.status_code == 409
    assert response.json()["detail"] == DISABLED


@pytest.mark.parametrize("ticker", ["ABC11", "ABCD12", "abcd11", "ABCD3", "ABCDE11"])
def test_ticker_outside_four_letters_and_suffix_eleven_is_unprocessable(
    with_funds: TestClient, ticker: str
):
    response = with_funds.post("/api/funds", json={**FOUND_BODY, "ticker": ticker})

    assert response.status_code == 422


def test_fee_above_the_match_ceiling_is_unprocessable(with_funds: TestClient):
    response = with_funds.post(
        "/api/funds", json={**FOUND_BODY, "management_fee": "0.03"}
    )

    assert response.status_code == 422
    assert "administração" in response.json()["detail"]


@pytest.mark.parametrize("rate", ["-0.01", "1.01"])
def test_distribution_rate_outside_zero_to_one_hundred_percent_is_unprocessable(
    with_funds: TestClient, rate: str
):
    response = with_funds.put(
        "/api/funds/5/distribution", json={"distribution_rate": rate}
    )
    preview = with_funds.get(
        f"/api/funds/5/distribution/preview?distribution_rate={rate}"
    )

    assert response.status_code == preview.status_code == 422


def test_the_audiences_preview_of_a_fund_without_net_worth_is_a_conflict():
    with pytest.raises(ConflictError, match="patrimônio"):
        _simulation(_Book()).preview_fund_audiences(ANA, 5, Decimal("0.5"))


def test_performance_fee_above_the_match_ceiling_is_unprocessable(
    with_funds: TestClient,
):
    response = with_funds.put(
        "/api/funds/5/fees",
        json={"management_fee": "0.01", "performance_fee": "0.25"},
    )

    assert response.status_code == 422
    assert "performance" in response.json()["detail"]


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("post", "/api/funds/5/contributions", {"cash": "100"}),
        ("post", "/api/funds/5/offer", {"quotas": 10}),
        ("delete", "/api/funds/5/offer", None),
        (
            "put",
            "/api/funds/5/fees",
            {"management_fee": "0.01", "performance_fee": "0.10"},
        ),
        ("put", "/api/funds/5/distribution", {"distribution_rate": "0.5"}),
        ("post", "/api/funds/5/directed-issuance", {"quotas": 10}),
        (
            "post",
            "/api/funds/5/directed-issuance",
            {"quotas": 10, "buyer_nickname": "Bruno"},
        ),
        ("delete", "/api/funds/5/directed-issuance", None),
        ("get", "/api/funds/5/directed-issuance/preview?quotas=10", None),
        ("get", "/api/funds/5/distribution/preview?distribution_rate=0.5", None),
    ],
)
def test_only_the_manager_operates_the_fund(method: str, path: str, body: dict | None):
    other = _app(_simulation(_Book()), BRUNO)

    response = other.request(method, path, json=body)

    assert response.status_code == 403


@pytest.mark.parametrize(
    ("method", "path", "body", "call"),
    [
        (
            "post",
            "/api/funds/5/assembly",
            {"candidate_nickname": "Bruno"},
            ("convene", "AURA11", 2, "Bruno"),
        ),
        ("post", "/api/funds/5/assembly", {}, ("convene", "AURA11", 2, None)),
        ("delete", "/api/funds/5/assembly", None, ("cancel", "AURA11", 2)),
        (
            "post",
            "/api/funds/5/assembly/acceptance",
            None,
            ("answer", "AURA11", 2, True),
        ),
        (
            "post",
            "/api/funds/5/assembly/refusal",
            None,
            ("answer", "AURA11", 2, False),
        ),
        (
            "put",
            "/api/funds/5/assembly/vote",
            {"agenda": "REPLACE_MANAGER", "in_favor": False},
            ("vote", "AURA11", 2, False),
        ),
    ],
)
def test_assembly_routes_forward_the_shareholder_to_the_book(
    monkeypatch: pytest.MonkeyPatch,
    method: str,
    path: str,
    body: dict | None,
    call: tuple,
):
    """Convocar, responder ao convite e votar são de cotista: nenhuma passa pelo acesso de gestor."""
    monkeypatch.setattr(Simulation, "_notify_funds_update", lambda _self: None)
    book = _Book()
    other = _app(_simulation(book), BRUNO)

    response = other.request(method, path, json=body)

    assert response.status_code == 204
    assert book.calls == [call]


def test_the_buyer_without_cash_gets_a_conflict_on_the_acceptance(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(Simulation, "_ensure_can_operate", lambda *_: None)
    other = _app(_simulation(_Book()), BRUNO)

    response = other.post("/api/funds/5/directed-issuance/acceptance")

    assert response.status_code == 409
    assert "Caixa insuficiente" in response.json()["detail"]


def test_acting_client_without_the_header_is_the_player(with_funds: TestClient):
    assert with_funds.get("/acting").json() == str(ANA.client_id)


def test_acting_client_with_the_header_is_the_fund_of_the_manager(
    with_funds: TestClient,
):
    response = with_funds.get("/acting", headers={"X-Account": "5"})

    assert response.json() == str(ANA_FUND)


def test_acting_client_with_the_header_of_a_fund_run_by_someone_else_is_forbidden():
    other = _app(_simulation(_Book()), BRUNO)

    response = other.get("/acting", headers={"X-Account": "5"})

    assert response.status_code == 403


def test_fund_account_does_not_buy_fund_quotas(monkeypatch: pytest.MonkeyPatch):
    simulation = _simulation(_Book())
    monkeypatch.setattr(Simulation, "_ensure_can_operate", lambda *_: None)
    order = MarketOrder(
        client_id=ANA_FUND,
        ticker="ZETA11",
        size=Decimal(1),
        action=OrderAction.BUY,
        placed_on=date(2020, 1, 6),
    )

    with pytest.raises(ConflictError, match="não compra cota de gestora"):
        simulation.create_order(order)


def test_ticker_check_outside_the_format_is_answered_without_touching_anything(
    with_funds: TestClient,
):
    response = with_funds.get("/api/funds/ticker-check", params={"ticker": "ABC11"})

    assert response.status_code == 200
    assert response.json() == {
        "ticker": "ABC11",
        "status": "format",
        "owner_name": None,
    }


def _page(fund_id: int) -> FundDetailsDTO:
    zero = Decimal(0)
    return FundDetailsDTO(
        id=fund_id,
        ticker="AURA11",
        founder_player_id=ANA.id,
        manager_player_id=ANA.id,
        name="Aura",
        quotas=zero,
        maker_quotas=zero,
        offer_remaining=None,
        listed_on=None,
        offer_quotas=None,
        offer_price=None,
        offer_closed_on=None,
        management_fee=zero,
        performance_fee=zero,
        pending_management_fee=None,
        pending_performance_fee=None,
        pending_from=None,
        high_water_mark=None,
        high_water_mark_on=None,
        last_performance_on=None,
        nav=None,
        ranking_price=None,
        price=None,
        manager_nickname="Ana",
        offer_session=None,
        offer_ends_on=None,
        issuance=None,
        share_rules=share_rules(),
        issuance_rules=FundIssuanceRulesDTO(
            preference_sessions=10,
            leftover_sessions=5,
            bot_premium_limit=0.2,
            bot_opinion_range=0.05,
        ),
        investor_money=None,
        audiences=None,
        buyback=None,
        assembly=FundAssemblyPanelDTO(
            current=[],
            history=[],
            options=[],
            automatic_vote=None,
            merge_partners=[],
            convene_quotas=zero,
            my_quotas=zero,
            blocked_founding_until=None,
        ),
        frozen_until=None,
        comanagers=[],
        directed_issuance=None,
        manager_share=Decimal(1),
        my_role="manager",
        my_share=None,
        holders=[],
        control_quotas=Decimal(1),
        sellable_keeping_control=None,
        composition=[],
        series=[],
        last_report=None,
        fees=FundFeesDTO(
            management_fee=zero,
            management_monthly_estimate=zero,
            performance_fee=zero,
            performance_estimate=None,
            next_performance_on=None,
            high_water_mark=None,
            high_water_mark_on=None,
            received_12m=zero,
            received_12m_per_quota=zero,
            payable=zero,
            loan_debt=zero,
            margin_loan=zero,
            short_obligation=zero,
            derivative_obligation=zero,
        ),
        distribution=FundDistributionPlanDTO(
            rate=Decimal("0.95"),
            pending_rate=None,
            pending_from=None,
            dividends=zero,
            interest=zero,
            sales_gain=zero,
            leverage_costs=zero,
            fees=zero,
            realized_profit=zero,
            projected=zero,
            projected_per_quota=zero,
            cash=zero,
            cash_enough=True,
            cum_date_on=date(2020, 1, 31),
            pay_on=date(2020, 2, 3),
        ),
        movements=[],
        offer_sold=None,
        offer_raised=None,
        offer_buyers=None,
        positions=None,
        my_quotas=zero,
        my_value=zero,
        my_return=None,
        leverage=FundLeverageDTO(
            risk_type=FundRiskType.CONSERVATIVE,
            limit=Decimal("0.20"),
            net_worth=zero,
            limit_amount=zero,
            used=zero,
            pending=zero,
            opening_share=Decimal("0.5"),
            operators_share=zero,
            operators_min_share=Decimal("0.10"),
            blocked=None,
        ),
    )


def test_fund_page_is_built_for_the_player_who_asks(monkeypatch: pytest.MonkeyPatch):
    seen: list[tuple[int, int]] = []

    def page(self: Simulation, user: PlayerDTO, fund_id: int) -> FundDetailsDTO:
        seen.append((user.id, fund_id))
        return _page(fund_id)

    monkeypatch.setattr(Simulation, "get_fund", page)

    response = _app(_simulation(_Book()), BRUNO).get("/api/funds/5")

    assert response.status_code == 200
    assert seen == [(BRUNO.id, 5)]
