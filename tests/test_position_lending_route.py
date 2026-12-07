"""A rota que liga o empréstimo das ações de uma posição e a posição que ela devolve."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.core.dto.position import PositionDTO, PositionLendingDTO
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.routes.dependencies.auth import get_client_id
from backend.routes.dependencies.simulation import get_active_simulation
from backend.routes.portfolio import portfolio_router

PLAYER = uuid.uuid4()


class _Simulation:
    """A partida que guarda o último pedido e devolve a posição emprestada ou com a devolução marcada."""

    def __init__(self) -> None:
        self.asked: list[tuple[uuid.UUID, str, bool]] = []

    def set_position_lending(
        self, client_id: uuid.UUID, ticker: str, lent: bool
    ) -> PositionDTO:
        self.asked.append((client_id, ticker, lent))
        if ticker == "NOPE3":
            raise UnprocessableEntityError("Você não tem ações deste ativo.")
        return PositionDTO(
            ticker=ticker,
            size=Decimal(100),
            reserved=Decimal(0),
            avg_price=Decimal(40),
            total_cost=Decimal(4000),
            current_price=Decimal(40),
            current_value=Decimal(4000),
            return_value=Decimal(0),
            return_pct=Decimal(0),
            lending=PositionLendingDTO(
                enabled=True,
                lent=Decimal(100),
                return_on=None if lent else date(2024, 3, 5),
                monthly_income=Decimal("3.33"),
            ),
        )


@pytest.fixture
def lending() -> tuple[TestClient, _Simulation]:
    simulation = _Simulation()
    app = FastAPI()
    app.include_router(portfolio_router)
    app.dependency_overrides[get_active_simulation] = lambda: simulation
    app.dependency_overrides[get_client_id] = lambda: PLAYER
    return TestClient(app), simulation


def test_lending_on_asks_the_simulation_and_returns_the_position(
    lending: tuple[TestClient, _Simulation],
):
    client, simulation = lending

    response = client.put("/api/portfolio/positions/ABCD3/lending", json={"lent": True})

    assert response.status_code == 200
    assert simulation.asked == [(PLAYER, "ABCD3", True)]
    assert response.json()["lending"] == {
        "enabled": True,
        "lent": "100",
        "return_on": None,
        "monthly_income": "3.33",
    }


def test_asking_the_return_carries_the_day_the_shares_come_back(
    lending: tuple[TestClient, _Simulation],
):
    client, simulation = lending

    response = client.put(
        "/api/portfolio/positions/ABCD3/lending", json={"lent": False}
    )

    assert simulation.asked == [(PLAYER, "ABCD3", False)]
    assert response.json()["lending"]["return_on"] == "2024-03-05"


def test_a_refused_change_answers_422(lending: tuple[TestClient, _Simulation]):
    client, _ = lending

    response = client.put("/api/portfolio/positions/NOPE3/lending", json={"lent": True})

    assert response.status_code == 422


def test_the_body_needs_the_lent_flag(lending: tuple[TestClient, _Simulation]):
    client, simulation = lending

    response = client.put("/api/portfolio/positions/ABCD3/lending", json={})

    assert response.status_code == 422
    assert simulation.asked == []
