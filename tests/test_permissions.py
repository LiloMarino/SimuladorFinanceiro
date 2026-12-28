"""Quem pode o quê: o mapa de papéis, a permissão que cada rota declara, a promoção na
sala e o apelido do host, que só entra pelo próprio computador."""

from __future__ import annotations

import re
import uuid
from collections.abc import Callable, Iterable, Iterator
from typing import Any, cast
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from starlette.routing import BaseRoute
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from backend import config
from backend.core import repository
from backend.core.dto.user import UserDTO
from backend.core.enum import Permission, Role
from backend.core.metrics import metrics
from backend.core.permissions import ROLE_PERMISSIONS
from backend.core.runtime.user_manager import BotConfig, UserManager
from backend.features.simulation.simulation_loop import simulation_controller
from backend.routes.auth import auth_router
from backend.routes.dependencies import get_client_id
from backend.routes.dependencies.auth import (
    PermissionCheck,
    get_current_player,
    get_current_user,
)
from backend.routes.dependencies.simulation import get_active_simulation
from backend.routes.simulation import simulation_router
from backend.routes.timespeed import timespeed_router
from main import create_api
from tests.conftest import Join
from tests.fakes import client

HOST = config.toml.host.nickname
LOCAL = ("127.0.0.1", 50000)
OUTSIDE = ("203.0.113.7", 50000)

MODERATOR_PERMISSIONS = {
    Permission.EDIT_RULES,
    Permission.MANAGE_ROOM,
    Permission.RUN_MATCH,
    Permission.IMPORT_DATA,
}

# Tudo o que muda dados sob estes caminhos pede a mesma permissão
PERMISSION_BY_PREFIX = {
    "/api/import-assets/": Permission.IMPORT_DATA,
    "/api/presets": Permission.EDIT_RULES,
    "/api/backtest": Permission.BACKTEST,
    "/api/monte-carlo": Permission.BACKTEST,
    "/api/tunnel/": Permission.OPEN_TUNNEL,
    "/api/debug/": Permission.DEBUG,
}

PERMISSION_BY_ROUTE = {
    ("PUT", "/api/simulation/settings"): Permission.EDIT_RULES,
    ("DELETE", "/api/simulation/settings"): Permission.EDIT_RULES,
    ("POST", "/api/simulation/bots"): Permission.MANAGE_ROOM,
    ("POST", "/api/simulation/bots/batch"): Permission.MANAGE_ROOM,
    ("PUT", "/api/simulation/bots/{nickname}"): Permission.MANAGE_ROOM,
    ("DELETE", "/api/simulation/bots/{nickname}"): Permission.MANAGE_ROOM,
    ("DELETE", "/api/simulation/players/{nickname}"): Permission.MANAGE_ROOM,
    ("POST", "/api/simulation/teams/distribute"): Permission.MANAGE_ROOM,
    ("PUT", "/api/simulation/selection"): Permission.RUN_MATCH,
    ("DELETE", "/api/simulation/selection"): Permission.RUN_MATCH,
    ("POST", "/api/simulation/create"): Permission.RUN_MATCH,
    ("POST", "/api/simulation/continue"): Permission.RUN_MATCH,
    ("POST", "/api/simulation/stop"): Permission.RUN_MATCH,
    ("DELETE", "/api/simulation/{simulation_id}"): Permission.DELETE_MATCH,
    ("PUT", "/api/simulation/players/{nickname}/role"): Permission.PROMOTE,
    ("POST", "/api/settings/open-folder"): Permission.APP_FOLDERS,
}

# As leituras que não são de qualquer visitante, com a dependência que confere quem pede
READS = {
    "/api/news": get_current_player,
    "/api/variable-income/{asset}/news": get_current_player,
    "/api/variable-income/{asset}/trades": get_current_player,
    "/api/variable-income/{asset}/orders": get_current_player,
    "/api/funds/closed": get_current_player,
    "/api/backtest/{simulation_id}": get_current_user,
    "/api/candle-challenge": get_current_user,
    "/api/economy": get_current_user,
    "/api/economic-indicators": get_current_user,
    "/api/import-assets/coverage": get_current_user,
    "/api/import-assets/sectors": get_current_user,
    "/api/import-assets/settings": get_current_user,
    "/api/import-assets/stocks/{ticker}/state": get_current_user,
    "/api/import-assets/stocks/{ticker}/suggestion": PermissionCheck(
        Permission.IMPORT_DATA
    ),
    "/api/import-assets/tickers": PermissionCheck(Permission.IMPORT_DATA),
    "/api/import-assets/future": PermissionCheck(Permission.IMPORT_DATA),
}

# Quem ainda não tem sessão precisa alcançar só a rota que a cria
OPEN_ROUTES = {("POST", "/api/session/init")}


def walk(routes: Iterable[BaseRoute]) -> Iterator[APIRoute]:
    """As rotas da aplicação, inclusive as que ficam dentro dos routers incluídos."""
    for route in routes:
        included = getattr(route, "original_router", None)
        if included is not None:
            yield from walk(included.routes)
        elif isinstance(route, APIRoute):
            yield route


def dependencies(dependant: Dependant) -> Iterator[Callable[..., Any]]:
    for sub in dependant.dependencies:
        if sub.call is not None:
            yield sub.call
        yield from dependencies(sub)


def mutating_routes() -> dict[tuple[str, str], list[Callable[..., Any]]]:
    return {
        (method, route.path): list(dependencies(route.dependant))
        for route in walk(create_api().routes)
        for method in set(route.methods or ()) - {"GET"}
    }


def reading_routes() -> dict[str, list[Callable[..., Any]]]:
    return {
        route.path: list(dependencies(route.dependant))
        for route in walk(create_api().routes)
        if "GET" in (route.methods or ())
    }


def test_the_match_the_reports_and_the_data_center_are_read_by_who_belongs():
    routes = reading_routes()
    statistics = {p: get_current_user for p in routes if "/statistics/" in p}

    assert len(statistics) >= 10
    for path, guard in (READS | statistics).items():
        assert guard in routes[path], path


def expected_permission(method: str, path: str) -> Permission | None:
    by_prefix = next(
        (p for prefix, p in PERMISSION_BY_PREFIX.items() if path.startswith(prefix)),
        None,
    )
    return PERMISSION_BY_ROUTE.get((method, path), by_prefix)


def test_every_mutating_route_identifies_who_asks():
    routes = mutating_routes()

    # O piso garante que a varredura alcança os routers incluídos
    assert len(routes) > 180
    anonymous = {key for key, calls in routes.items() if get_client_id not in calls}
    assert anonymous == OPEN_ROUTES


def test_each_route_declares_the_permission_of_its_area():
    for (method, path), calls in mutating_routes().items():
        declared = [c.permission for c in calls if isinstance(c, PermissionCheck)]
        expected = expected_permission(method, path)

        assert declared == ([expected] if expected else []), f"{method} {path}"


def test_the_role_map():
    assert {
        Role.HOST: frozenset(Permission),
        Role.MODERATOR: MODERATOR_PERMISSIONS,
        Role.PLAYER: frozenset(),
    } == ROLE_PERMISSIONS


def ask_as(app: FastAPI, nickname: str, user_id: int) -> None:
    user = UserDTO(id=user_id, client_id=client(nickname), nickname=nickname)
    app.dependency_overrides[get_current_user] = lambda: user


@pytest.mark.parametrize("role", [Role.MODERATOR, Role.PLAYER])
def test_a_role_is_refused_on_every_route_it_lacks(
    role: Role, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(UserManager, "_roles", {7: role})
    monkeypatch.setattr(config.toml.debug, "enabled", True)
    # Montar o app com o debug ligado liga a coleta de desempenho do processo inteiro
    monkeypatch.setattr(metrics, "enabled", metrics.enabled)
    app = create_api()
    ask_as(app, "Bia", 7)
    http = TestClient(app, client=LOCAL)

    refused = {
        (method, path)
        for (method, path) in mutating_routes()
        if (permission := expected_permission(method, path))
        and permission not in ROLE_PERMISSIONS[role]
    }

    assert refused
    for method, path in refused:
        response = http.request(method, re.sub(r"\{\w+\}", "1", path))
        assert response.status_code == 403, f"{method} {path}"


@pytest.fixture
def events(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, Any, uuid.UUID | None]]:
    sent: list[tuple[str, Any, uuid.UUID | None]] = []
    monkeypatch.setattr(
        "backend.core.runtime.user_manager.notify",
        lambda event, payload, to=None: sent.append((event, payload, to)),
    )
    return sent


@pytest.fixture
def room(team_room: Join) -> Join:
    """Sala com o host, a Bia e o Caio."""
    for nickname in (HOST, "Bia", "Caio"):
        team_room(nickname)
    return team_room


@pytest.fixture
def app() -> FastAPI:
    app = FastAPI()
    app.include_router(simulation_router)
    app.include_router(auth_router)
    return app


def as_person(app: FastAPI, join: Join, nickname: str) -> TestClient:
    user = join(nickname)
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[get_client_id] = lambda: user.client_id
    return TestClient(app)


def set_role(http: TestClient, nickname: str, role: str = "MODERATOR") -> int:
    return http.put(
        f"/api/simulation/players/{nickname}/role", json={"role": role}
    ).status_code


def role_listed(http: TestClient, nickname: str) -> str:
    people = http.get("/api/simulation/players").json()
    return next(p["role"] for p in people if p["nickname"] == nickname)


def test_the_host_promotes_and_demotes(
    app: FastAPI, room: Join, events: list[tuple[str, Any, uuid.UUID | None]]
):
    http = as_person(app, room, HOST)

    assert set_role(http, "Bia") == 204
    assert role_listed(http, "Bia") == "MODERATOR"
    # A sala recebe o selo novo; a pessoa, o papel e o que ele permite
    (card, permissions) = events[-2:]
    assert card[0] == "player_role"
    assert card[1]["role"] == "MODERATOR"
    assert card[2] is None
    assert permissions == (
        "role_update",
        {"role": "MODERATOR", "permissions": sorted(MODERATOR_PERMISSIONS)},
        client("Bia"),
    )

    assert set_role(http, "Bia", "PLAYER") == 204
    assert role_listed(http, "Bia") == "PLAYER"
    assert events[-1][1] == {"role": "PLAYER", "permissions": []}


def test_the_host_role_is_fixed(app: FastAPI, room: Join):
    http = as_person(app, room, HOST)

    assert set_role(http, HOST, "PLAYER") == 409
    assert set_role(http, "Bia", "HOST") == 409
    assert role_listed(http, HOST) == "HOST"


def test_only_people_in_the_room_are_promoted(app: FastAPI, room: Join):
    UserManager.add_bot("Robô", BotConfig("buy_and_hold", "Comprar e segurar", {}))
    http = as_person(app, room, HOST)

    assert set_role(http, "Robô") == 404
    assert set_role(http, "Ninguém") == 404


def test_the_settings_say_what_the_person_can_do(app: FastAPI, room: Join):
    http = as_person(app, room, HOST)
    set_role(http, "Bia")

    def told(nickname: str) -> tuple[str, list[str], str]:
        body = as_person(app, room, nickname).get("/api/simulation/settings").json()
        return body["role"], body["permissions"], body["host_nickname"]

    assert told(HOST) == ("HOST", sorted(Permission), HOST)
    assert told("Bia") == ("MODERATOR", sorted(MODERATOR_PERMISSIONS), HOST)
    assert told("Caio") == ("PLAYER", [], HOST)


def test_the_promoted_player_runs_the_room_but_does_not_promote(
    app: FastAPI, room: Join
):
    set_role(as_person(app, room, HOST), "Bia")
    http = as_person(app, room, "Bia")

    assert http.post("/api/simulation/teams/distribute").status_code == 204
    assert set_role(http, "Caio") == 403


def test_the_promoted_player_removes_only_common_players(app: FastAPI, room: Join):
    host = as_person(app, room, HOST)
    set_role(host, "Bia")
    set_role(host, "Caio")
    http = as_person(app, room, "Bia")

    assert http.delete("/api/simulation/players/Caio").status_code == 403
    assert http.delete(f"/api/simulation/players/{HOST}").status_code == 409

    set_role(as_person(app, room, HOST), "Caio", "PLAYER")
    http = as_person(app, room, "Bia")
    assert http.delete("/api/simulation/players/Caio").status_code == 204


def test_the_host_removes_a_promoted_player(app: FastAPI, room: Join):
    http = as_person(app, room, HOST)
    set_role(http, "Bia")

    assert http.delete("/api/simulation/players/Bia").status_code == 204


def test_the_promotion_survives_a_reconnection(app: FastAPI, room: Join):
    set_role(as_person(app, room, HOST), "Bia")
    bia = room("Bia")

    UserManager.unregister(bia.client_id)
    UserManager.player_auth(bia.client_id)

    assert UserManager.can(bia, Permission.RUN_MATCH)


def test_deleting_the_account_ends_the_promotion(
    app: FastAPI, room: Join, monkeypatch: pytest.MonkeyPatch
):
    set_role(as_person(app, room, HOST), "Bia")
    bia = room("Bia")
    monkeypatch.setattr(repository.user, "delete_user", lambda _: None)

    assert as_person(app, room, "Bia").delete("/api/user").status_code == 204
    assert not UserManager.can(bia, Permission.RUN_MATCH)


@pytest.mark.parametrize(("plays", "status"), [(True, 200), (False, 404)])
def test_only_who_plays_changes_the_speed(
    plays: bool, status: int, monkeypatch: pytest.MonkeyPatch
):
    simulation = MagicMock()
    simulation.get_speed.return_value = 1
    simulation.get_pause_reason.return_value = None
    monkeypatch.setattr(
        UserManager, "get_player", lambda _: MagicMock() if plays else None
    )
    monkeypatch.setattr(simulation_controller, "unpause", lambda: None)
    monkeypatch.setattr("backend.routes.timespeed.notify", lambda *_: None)
    app = FastAPI()
    app.include_router(timespeed_router)
    app.dependency_overrides[get_active_simulation] = lambda: simulation
    app.dependency_overrides[get_client_id] = lambda: client("Bia")

    response = TestClient(app).post("/api/set-speed", json={"speed": 1})

    assert response.status_code == status
    assert simulation.set_speed.called is plays


@pytest.mark.parametrize("speed", [-1, 3, 101, 100000])
def test_the_speed_is_one_of_the_buttons(speed: int, monkeypatch: pytest.MonkeyPatch):
    simulation = MagicMock()
    monkeypatch.setattr(UserManager, "get_player", lambda _: MagicMock())
    app = FastAPI()
    app.include_router(timespeed_router)
    app.dependency_overrides[get_active_simulation] = lambda: simulation
    app.dependency_overrides[get_client_id] = lambda: client("Bia")

    response = TestClient(app).post("/api/set-speed", json={"speed": speed})

    assert response.status_code == 422
    assert not simulation.set_speed.called


@pytest.fixture
def accounts(monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    """Rotas de conta com o banco vazio: registrar cria, recuperar não acha ninguém."""
    monkeypatch.setattr(repository.user, "get_by_nickname", lambda _: None)
    monkeypatch.setattr(
        repository.user,
        "create_user",
        lambda client_id, nickname: UserDTO(
            id=1, client_id=client_id, nickname=nickname
        ),
    )
    app = FastAPI()
    app.include_router(auth_router)
    app.dependency_overrides[get_client_id] = lambda: client("visitante")
    return app


def enter(app: Any, address: tuple[str, int], route: str, nickname: str, **headers):
    return TestClient(app, client=address).post(
        f"/api/user/{route}", json={"nickname": nickname}, headers=headers
    )


@pytest.mark.parametrize(("route", "local_status"), [("register", 200), ("claim", 404)])
def test_the_host_nickname_enters_only_from_this_computer(
    accounts: FastAPI, route: str, local_status: int
):
    refused = enter(accounts, OUTSIDE, route, HOST)

    assert refused.status_code == 403
    assert "computador que roda o jogo" in refused.json()["detail"]
    for address in (LOCAL, ("::1", 50000)):
        assert enter(accounts, address, route, HOST).status_code == local_status


def test_other_nicknames_enter_from_anywhere(accounts: FastAPI):
    assert enter(accounts, OUTSIDE, "register", "Bia").status_code == 200


def test_through_a_local_tunnel_the_visitor_is_from_outside(accounts: FastAPI):
    """O túnel roda neste computador e manda o endereço do visitante no cabeçalho."""
    behind_proxy = ProxyHeadersMiddleware(
        cast(Any, accounts), trusted_hosts="127.0.0.1"
    )
    headers = {"X-Forwarded-For": OUTSIDE[0]}

    response = enter(behind_proxy, LOCAL, "register", HOST, **headers)

    assert response.status_code == 403
