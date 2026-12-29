"""O corpo grande demais é recusado antes de a rota, e a permissão dela, rodarem."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from backend.core import body_limit
from main import create_api

LIMIT = 1000
ROUTE = "/api/import-assets/csv"


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(body_limit, "MAX_BODY_BYTES", LIMIT)
    return TestClient(create_api())


def upload(size: int) -> dict[str, tuple[str, bytes]]:
    return {"csv_file": ("ativo.csv", b"x" * size)}


def test_a_large_upload_is_refused_even_without_a_session(client: TestClient):
    refused = client.post(ROUTE, data={"ticker": "PETR4"}, files=upload(LIMIT))

    assert refused.status_code == 413
    assert "tamanho" in refused.json()["message"]


def test_a_body_without_a_declared_size_is_counted_as_it_arrives(client: TestClient):
    def chunks() -> Iterator[bytes]:
        for _ in range(LIMIT):
            yield b"x" * 10

    kind = {"content-type": "multipart/form-data; boundary=b"}
    assert client.post(ROUTE, content=chunks(), headers=kind).status_code == 413


def test_an_upload_within_the_limit_reaches_the_permission(client: TestClient):
    reached = client.post(ROUTE, data={"ticker": "PETR4"}, files=upload(10))

    assert reached.status_code == 401
