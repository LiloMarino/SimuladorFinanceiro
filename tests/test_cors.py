"""As rotas HTTP respondem só à própria origem: o front é servido por quem serve a API,
e em desenvolvimento o Vite faz o proxy."""

from __future__ import annotations

from fastapi.testclient import TestClient

from main import create_api


def test_another_origin_gets_no_cors_permission():
    response = TestClient(create_api()).options(
        "/api/session/init",
        headers={
            "Origin": "http://outro.exemplo",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert "access-control-allow-origin" not in response.headers
