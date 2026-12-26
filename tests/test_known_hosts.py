"""O servidor atende quem chega por um endereço conhecido; os demais param antes das rotas e do socket."""

from __future__ import annotations

import asyncio
import socket
from typing import Any

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from backend.core.known_hosts import KnownHostMiddleware, is_known_host
from main import create_app

COMPUTER = "Sala-PC"


@pytest.fixture(autouse=True)
def computer(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(socket, "gethostname", lambda: COMPUTER)


@pytest.mark.parametrize(
    "host",
    [
        "localhost",
        "localhost:8000",
        "LOCALHOST:8000",
        "127.0.0.1:8000",
        "192.168.0.12:8000",
        "26.10.20.30",
        "[::1]:8000",
        "[fe80::1]",
        "sala-pc:8000",
        "SALA-PC.local",
        "nome-do-link.trycloudflare.com",
    ],
)
def test_the_addresses_of_the_game_are_known(host: str):
    assert is_known_host(host)


@pytest.mark.parametrize(
    "host",
    [
        "",
        "exemplo.com",
        "exemplo.com:8000",
        "localhost.exemplo.com",
        "127.0.0.1.exemplo.com",
        "trycloudflare.com",
        "trycloudflare.com.exemplo.com",
        "falsotrycloudflare.com",
        "[exemplo.com]",
    ],
)
def test_any_other_name_is_unknown(host: str):
    assert not is_known_host(host)


@pytest.mark.parametrize(("host", "status"), [("localhost", 204), ("exemplo.com", 400)])
def test_the_app_answers_only_by_a_known_name(host: str, status: int):
    app = TestClient(create_app(), base_url=f"http://{host}:8000")

    assert app.post("/api/session/init").status_code == status


def test_the_socket_refuses_an_unknown_name():
    app = TestClient(create_app(), base_url="http://exemplo.com")

    with (
        pytest.raises(WebSocketDisconnect),
        app.websocket_connect("/socket.io/?EIO=4&transport=websocket"),
    ):
        pass


@pytest.mark.parametrize(
    ("page", "status"),
    [("http://localhost:8000", 200), ("http://localhost:9000", 400)],
)
def test_the_socket_accepts_only_the_page_of_the_same_address(page: str, status: int):
    app = TestClient(create_app(), base_url="http://localhost:8000")

    answer = app.get("/socket.io/?EIO=4&transport=polling", headers={"Origin": page})

    assert answer.status_code == status


def test_the_socket_accepts_the_page_of_the_internet_link():
    link = "nome-do-link.trycloudflare.com"
    app = TestClient(create_app(), base_url=f"http://{link}")

    # O túnel recebe em https e entrega em http, com o protocolo original no cabeçalho
    answer = app.get(
        "/socket.io/?EIO=4&transport=polling",
        headers={"Origin": f"https://{link}", "X-Forwarded-Proto": "https"},
    )

    assert answer.status_code == 200


@pytest.mark.parametrize(
    "hosts", [[], [b"localhost", b"exemplo.com"], [b"localhost", b"localhost"]]
)
def test_the_request_carries_exactly_one_host(hosts: list[bytes]):
    sent: list[dict[str, Any]] = []

    async def app(scope: Any, receive: Any, send: Any) -> None:
        raise AssertionError("não chega ao app")

    async def send(message: Any) -> None:
        sent.append(message)

    scope = {"type": "http", "headers": [(b"host", h) for h in hosts]}
    asyncio.run(KnownHostMiddleware(app)(scope, None, send))  # pyright: ignore[reportArgumentType]

    assert sent[0]["status"] == 400
