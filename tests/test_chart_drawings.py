from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.core import repository
from backend.core.dto.chart import (
    MAX_DRAWINGS_PER_TICKER,
    ChartDrawingDTO,
    ChartDrawingsDTO,
    DrawingPointDTO,
)
from backend.core.enum import AssetClass, DrawingKind, IndicatorSeries
from backend.core.runtime.user_manager import UserManager
from backend.features.simulation.ibovespa import ibovespa_on, ibovespa_until
from backend.routes.chart import chart_router
from backend.routes.dependencies import get_client_id
from backend.routes.dependencies.simulation import get_active_simulation
from tests.fakes import client, open_players, simulation_settings

DAYS = [date(2020, 1, 2), date(2020, 1, 3), date(2020, 1, 6), date(2020, 1, 7)]


def point(day: date = DAYS[0], price: float = 10.0) -> DrawingPointDTO:
    return DrawingPointDTO(date=day, price=price)


def trend() -> ChartDrawingDTO:
    return ChartDrawingDTO(
        kind=DrawingKind.TREND, points=[point(DAYS[0]), point(DAYS[2], 12)]
    )


def label(text: str = "Suporte") -> ChartDrawingDTO:
    return ChartDrawingDTO(kind=DrawingKind.TEXT, points=[point()], text=text)


def drawings(*items: ChartDrawingDTO) -> ChartDrawingsDTO:
    return ChartDrawingsDTO(drawings=list(items))


@pytest.fixture
def users(database: object) -> tuple[int, int]:
    """Duas contas; devolve os ids de usuário."""
    ana = repository.user.create_user(client("Ana"), "Ana")
    bia = repository.user.create_user(client("Bia"), "Bia")
    return ana.id, bia.id


@pytest.fixture
def simulation_id(users: tuple[int, int]) -> int:
    return repository.simulation.create_simulation(simulation_settings())


@pytest.fixture
def stocks(database: object) -> dict[str, int]:
    """Os ativos do catálogo em que os testes desenham; devolve o id de cada ticker."""
    return {
        ticker: repository.stock.add_stock(ticker, ticker, AssetClass.STOCK).id
        for ticker in ("PETR4", "VALE3")
    }


@pytest.fixture
def players(simulation_id: int, users: tuple[int, int]) -> tuple[int, int]:
    """As duas contas como jogadores da partida; devolve os ids de jogador."""
    opened = open_players(simulation_id, list(users))
    return opened[users[0]], opened[users[1]]


def test_drawings_round_trip_in_the_order_they_were_made(
    simulation_id: int, players: tuple[int, int], stocks: dict[str, int]
) -> None:
    ana, _ = players
    saved = drawings(trend(), label(), trend())

    repository.chart_drawings.replace(simulation_id, ana, stocks["PETR4"], saved)

    assert (
        repository.chart_drawings.of_stock(simulation_id, ana, stocks["PETR4"]) == saved
    )


def test_replace_swaps_the_whole_list_of_the_ticker(
    simulation_id: int, players: tuple[int, int], stocks: dict[str, int]
) -> None:
    ana, _ = players
    repository.chart_drawings.replace(
        simulation_id, ana, stocks["PETR4"], drawings(trend())
    )
    repository.chart_drawings.replace(
        simulation_id, ana, stocks["VALE3"], drawings(label())
    )

    repository.chart_drawings.replace(
        simulation_id, ana, stocks["PETR4"], drawings(label("A"))
    )

    assert repository.chart_drawings.of_stock(simulation_id, ana, stocks["PETR4"]) == (
        drawings(label("A"))
    )
    assert repository.chart_drawings.of_stock(simulation_id, ana, stocks["VALE3"]) == (
        drawings(label())
    )
    repository.chart_drawings.replace(simulation_id, ana, stocks["PETR4"], drawings())
    assert (
        repository.chart_drawings.of_stock(simulation_id, ana, stocks["PETR4"]).drawings
        == []
    )


def test_drawings_are_isolated_by_player_and_by_simulation(
    simulation_id: int, players: tuple[int, int], stocks: dict[str, int]
) -> None:
    ana, bia = players
    other_simulation = repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": "Outra"})
    )
    repository.chart_drawings.replace(
        simulation_id, ana, stocks["PETR4"], drawings(trend())
    )

    assert (
        repository.chart_drawings.of_stock(simulation_id, bia, stocks["PETR4"]).drawings
        == []
    )
    assert (
        repository.chart_drawings.of_stock(
            other_simulation, ana, stocks["PETR4"]
        ).drawings
        == []
    )


def test_deleting_the_simulation_removes_its_drawings(
    simulation_id: int,
    players: tuple[int, int],
    users: tuple[int, int],
    stocks: dict[str, int],
) -> None:
    ana, _ = players
    other_simulation = repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": "Outra"})
    )
    other_ana = open_players(other_simulation, [users[0]])[users[0]]
    repository.chart_drawings.replace(
        simulation_id, ana, stocks["PETR4"], drawings(trend())
    )
    repository.chart_drawings.replace(
        other_simulation, other_ana, stocks["PETR4"], drawings(label())
    )

    repository.simulation.delete(simulation_id)

    assert (
        repository.chart_drawings.of_stock(simulation_id, ana, stocks["PETR4"]).drawings
        == []
    )
    assert repository.chart_drawings.of_stock(
        other_simulation, other_ana, stocks["PETR4"]
    ) == (drawings(label()))


@pytest.mark.parametrize(
    ("kind", "count"),
    [("trend", 1), ("trend", 3), ("horizontal", 2), ("channel", 2), ("fibonacci", 1)],
)
def test_drawing_needs_the_points_of_its_kind(kind: Any, count: int) -> None:
    with pytest.raises(ValidationError):
        ChartDrawingDTO(kind=kind, points=[point()] * count)


def test_only_text_drawings_carry_text() -> None:
    with pytest.raises(ValidationError):
        ChartDrawingDTO(kind=DrawingKind.HORIZONTAL, points=[point()], text="oi")
    with pytest.raises(ValidationError):
        ChartDrawingDTO(kind=DrawingKind.TEXT, points=[point()])


def test_a_ticker_holds_a_limited_number_of_drawings() -> None:
    with pytest.raises(ValidationError):
        drawings(*[trend()] * (MAX_DRAWINGS_PER_TICKER + 1))


@pytest.fixture
def api(
    monkeypatch: pytest.MonkeyPatch,
    simulation_id: int,
    players: tuple[int, int],
    stocks: dict[str, int],
) -> TestClient:
    """Rotas do gráfico com o jogador Ana na partida de teste, em 7/1/2020."""
    ana = client("Ana")
    simulation = SimpleNamespace(
        settings=SimpleNamespace(id=simulation_id),
        get_current_date=lambda: DAYS[2],
    )
    monkeypatch.setattr(
        UserManager, "get_player_id", classmethod(lambda _cls, _client: players[0])
    )
    app = FastAPI()
    app.include_router(chart_router)
    app.dependency_overrides[get_client_id] = lambda: ana
    app.dependency_overrides[get_active_simulation] = lambda: simulation
    return TestClient(app)


def test_routes_save_and_read_the_drawings(api: TestClient) -> None:
    body = drawings(trend(), label()).model_dump(mode="json")

    put = api.put("/api/variable-income/PETR4/drawings", json=body)
    read = api.get("/api/variable-income/PETR4/drawings")
    other = api.get("/api/variable-income/VALE3/drawings")

    assert put.status_code == 200
    assert read.json() == body
    assert other.json() == {"drawings": []}


def test_routes_answer_404_for_a_ticker_that_is_not_a_stock_of_the_match(
    api: TestClient,
) -> None:
    body = drawings(trend()).model_dump(mode="json")

    assert api.put("/api/variable-income/ZZZZ3/drawings", json=body).status_code == 404
    assert api.get("/api/variable-income/ZZZZ3/drawings").status_code == 404


def test_each_match_draws_on_the_stock_it_created(
    simulation_id: int, players: tuple[int, int], users: tuple[int, int]
) -> None:
    ana, _ = players
    other_simulation = repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": "Outra"})
    )
    other_ana = open_players(other_simulation, [users[0]])[users[0]]
    mine = repository.venture.claim_stock(
        simulation_id, "NOVA11", "Nova", AssetClass.FUND
    )
    theirs = repository.venture.claim_stock(
        other_simulation, "NOVA11", "Nova", AssetClass.FUND
    )
    assert mine is not None and theirs is not None and mine.id != theirs.id
    assert repository.chart_drawings.stock_id_of(simulation_id, "NOVA11") == mine.id
    assert (
        repository.chart_drawings.stock_id_of(other_simulation, "NOVA11") == theirs.id
    )
    repository.chart_drawings.replace(simulation_id, ana, mine.id, drawings(trend()))
    repository.chart_drawings.replace(
        other_simulation, other_ana, theirs.id, drawings(label())
    )

    assert repository.chart_drawings.of_stock(simulation_id, ana, mine.id) == (
        drawings(trend())
    )
    assert repository.chart_drawings.of_stock(
        other_simulation, other_ana, theirs.id
    ) == (drawings(label()))


def test_route_refuses_a_drawing_with_the_wrong_number_of_points(
    api: TestClient,
) -> None:
    body = {
        "drawings": [
            {"kind": "channel", "points": [{"date": "2020-01-02", "price": 1}]}
        ]
    }

    assert api.put("/api/variable-income/PETR4/drawings", json=body).status_code == 422


def seed_ibovespa() -> None:
    repository.economic.save_history(
        IndicatorSeries.IBOV,
        [(day, Decimal(100_000 + i * 500)) for i, day in enumerate(DAYS)],
    )


def test_ibovespa_series_goes_up_to_the_current_date(
    simulation_id: int, api: TestClient
) -> None:
    seed_ibovespa()

    points = api.get("/api/market/ibovespa").json()

    assert [p["date"] for p in points] == ["2020-01-02", "2020-01-03", "2020-01-06"]
    assert points[-1]["value"] == 101_000
    assert [p.date for p in ibovespa_until(simulation_id, DAYS[0])] == [DAYS[0]]


def test_ibovespa_has_no_point_on_a_day_the_index_did_not_close(
    simulation_id: int,
) -> None:
    seed_ibovespa()

    assert ibovespa_on(simulation_id, DAYS[1]) is not None
    assert ibovespa_on(simulation_id, date(2020, 1, 4)) is None
