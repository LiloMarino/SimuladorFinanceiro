"""O contrato das debêntures e das empresas: a rota sem servidor responde 501 e a partida
salva antes da expansão abre com ela desligada."""

from __future__ import annotations

from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from backend.core.dto.simulation import SimulationSettingsDTO
from backend.routes.companies import companies_router
from backend.routes.debentures import debentures_router
from backend.routes.dependencies import get_current_player
from backend.routes.dependencies.simulation import get_active_simulation
from main import create_api
from tests.fakes import simulation_settings

SAMPLE_PARAMS = {
    "company_id": "1",
    "factory_id": "1",
    "contract_id": "1",
    "claim_id": "1",
    "asset_uuid": "00000000-0000-0000-0000-000000000001",
    "ticker": "PETR4",
}
SAMPLE_QUERY = {
    "amount": "100",
    "ticker": "AURA3",
    "price": "100",
    "production": "10",
    "quality_budget": "0",
    "payout": "0",
    "volume": "1000",
    "term_months": "24",
    "quotas": "1",
    "quantity": "1",
    "max_price": "1",
}
SAMPLE_BODIES = {
    "/api/companies": {
        "name": "Aura",
        "ticker": "AURA3",
        "sector": "RETAIL",
        "capital": "10000",
    },
    "/api/companies/{company_id}/contributions": {"amount": "100"},
    "/api/companies/{company_id}/plan": {
        "price": "100",
        "production": 10,
        "quality_budget": "0",
        "payout": "0",
    },
    "/api/companies/{company_id}/contracts": {
        "partner_id": 2,
        "price": "40",
        "units_per_month": 500,
    },
    "/api/companies/{company_id}/debentures": {"volume": "1000", "term_months": 24},
    "/api/companies/{company_id}/offer": {"quotas": 1},
    "/api/companies/{company_id}/issuance": {"quotas": 1},
    "/api/companies/{company_id}/issuance/subscriptions": {"quotas": 1},
    "/api/companies/{company_id}/buyback": {"quantity": 1, "max_price": "1"},
    "/api/companies/{company_id}/assembly": {},
    "/api/companies/{company_id}/assembly/vote": {
        "agenda": "REPLACE_MANAGER",
        "in_favor": True,
    },
}
# As rotas que já têm servidor, cada uma com o próprio teste
IMPLEMENTED = {
    "GET /api/companies",
    "POST /api/companies",
    "GET /api/companies/ticker-check",
    "GET /api/companies/{company_id}",
    "GET /api/companies/{company_id}/months",
    "POST /api/companies/{company_id}/contributions",
    "PUT /api/companies/{company_id}/plan",
    "GET /api/companies/{company_id}/plan-preview",
    "POST /api/companies/{company_id}/factories",
    "DELETE /api/companies/{company_id}/factories/{factory_id}",
    "GET /api/companies/{company_id}/contracts",
    "POST /api/companies/{company_id}/contracts",
    "POST /api/companies/{company_id}/contracts/{contract_id}/accept",
    "POST /api/companies/{company_id}/contracts/{contract_id}/refuse",
    "POST /api/companies/{company_id}/contracts/{contract_id}/break",
    "GET /api/companies/{company_id}/shares",
    "POST /api/companies/{company_id}/offer",
    "DELETE /api/companies/{company_id}/offer",
    "GET /api/companies/{company_id}/offer/preview",
    "POST /api/companies/{company_id}/issuance",
    "GET /api/companies/{company_id}/issuance/preview",
    "POST /api/companies/{company_id}/issuance/subscriptions",
    "GET /api/companies/{company_id}/issuance/subscription-preview",
    "POST /api/companies/{company_id}/buyback",
    "DELETE /api/companies/{company_id}/buyback",
    "GET /api/companies/{company_id}/buyback/preview",
    "POST /api/companies/{company_id}/assembly",
    "DELETE /api/companies/{company_id}/assembly",
    "POST /api/companies/{company_id}/assembly/acceptance",
    "POST /api/companies/{company_id}/assembly/refusal",
    "PUT /api/companies/{company_id}/assembly/vote",
}


def declared_only(path: str) -> bool:
    """As rotas declaradas antes do servidor: as das empresas e a venda do crédito do calote."""
    return not path.startswith("/api/debentures") or "/claims/" in path


def test_saved_match_without_the_expansion_opens_with_it_off():
    saved = simulation_settings().model_dump(mode="json")
    saved.pop("company_enabled")
    saved.pop("bot_companies")

    settings = SimulationSettingsDTO.model_validate(saved)

    assert settings.company_enabled is False
    assert settings.bot_companies == 0


def test_every_declared_route_answers_not_implemented():
    app = create_api()
    app.dependency_overrides[get_active_simulation] = lambda: object()
    app.dependency_overrides[get_current_player] = lambda: object()
    http = TestClient(app)
    routes = [
        (method, route)
        for router in (debentures_router, companies_router)
        for route in router.routes
        if isinstance(route, APIRoute) and declared_only(route.path)
        for method in route.methods or ()
        if f"{method} {route.path}" not in IMPLEMENTED
    ]

    answered = {}
    for method, route in routes:
        url = route.path.format(**SAMPLE_PARAMS)
        body = SAMPLE_BODIES.get(route.path) if method != "GET" else None
        response = http.request(method, url, params=SAMPLE_QUERY, json=body)
        answered[f"{method} {route.path}"] = response.status_code

    assert len(routes) + len(IMPLEMENTED) > 35
    assert {k: v for k, v in answered.items() if v != 501} == {}
