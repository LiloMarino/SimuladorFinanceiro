"""Os participantes da partida ficam guardados no motor: o pregão não os consulta e a lista se refaz em cada ponto que muda participante."""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.core import repository
from backend.core.exceptions.http_exceptions import NotFoundError
from backend.core.player_colors import PLAYER_COLORS
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.user_manager import UserManager
from backend.routes.auth import auth_router
from backend.routes.dependencies import get_client_id
from tests.test_fund_simulation import TICKER, empty_match, fund_match
from tests.test_simulation_loader import in_match, new_user, started  # noqa: F401

# Os pregões que cada teste roda depois do ponto que muda participante
DAYS = 3


@pytest.fixture
def participant_reads(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """As partidas cujos participantes o banco leu desde que o teste armou o contador."""
    reads: list[int] = []
    original = repository.player.participants

    def counting(simulation_id: int):
        reads.append(simulation_id)
        return original(simulation_id)

    monkeypatch.setattr(repository.player, "participants", counting)
    return reads


@pytest.fixture
def notices(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, uuid.UUID | None]]:
    """Todo mundo assina a carteira; devolve os avisos como (evento, destinatário)."""
    sent: list[tuple[str, uuid.UUID | None]] = []
    monkeypatch.setattr(
        RealtimeBrokerManager,
        "get_broker",
        lambda: SimpleNamespace(
            subscribed_clients=lambda event: (
                {p.client_id for p in UserManager.list_active_players()}
                if event == "portfolio_update"
                else set()
            ),
            notify=lambda event, _payload, to=None: sent.append((event, to)),
        ),
    )
    return sent


def test_days_without_arrivals_or_departures_do_not_read_participants(
    started,  # noqa: F811
    participant_reads,
):
    sim, _ = empty_match("Bia", bots=("Robô",))
    participant_reads.clear()

    for _ in range(DAYS):
        sim.next_tick()

    assert participant_reads == []


def test_a_player_joining_mid_match_enters_the_list_and_gets_the_notices(
    started,  # noqa: F811
    participant_reads,
    notices,
):
    sim, _ = empty_match()
    caio = new_user("Caio")
    UserManager.player_auth(caio.client_id)
    participant_reads.clear()

    UserManager.join_match(caio.client_id, PLAYER_COLORS[5])
    player = in_match(caio)
    notices.clear()
    for _ in range(DAYS):
        sim.next_tick()

    assert [p.nickname for p in sim._participants()] == ["Ana", "Caio"]
    assert sim._client_of_player(player.id) == caio.client_id
    assert sim._nickname_of(player.id) == "Caio"
    assert ("portfolio_update", caio.client_id) in notices
    # A leitura única é a da entrada; os pregões seguintes usam a lista guardada
    assert len(participant_reads) == 1


def test_claiming_an_account_changes_the_client_that_receives_the_notices(
    started,  # noqa: F811
    participant_reads,
    notices,
):
    sim, ana = fund_match()
    old_client = sim._client_of_player(ana)
    fund_client = sim._funds.get(TICKER).account.client_id  # type: ignore[union-attr]
    fund_id = sim._funds.get(TICKER).terms.id  # type: ignore[union-attr]
    assert sim._engine.audience(fund_client) == ((old_client,), fund_id)
    user = repository.user.get_by_client_id(old_client)
    assert user is not None
    UserManager.unregister(old_client)
    other_browser = uuid.uuid4()
    participant_reads.clear()

    UserManager.claim(user, other_browser)
    UserManager.player_auth(other_browser)
    notices.clear()
    for _ in range(DAYS):
        sim.next_tick()

    assert sim._client_of_player(ana) == other_browser
    assert sim._engine.audience(fund_client) == ((other_browser,), fund_id)
    assert ("portfolio_update", other_browser) in notices
    assert ("portfolio_update", old_client) not in notices
    assert len(participant_reads) == 1


def test_deleting_an_account_removes_the_player_and_the_next_days_run_without_them(
    started,  # noqa: F811
    participant_reads,
):
    sim, _ = empty_match("Bia")
    bia = next(p for p in sim._participants() if p.nickname == "Bia")
    app = FastAPI()
    app.include_router(auth_router)
    app.dependency_overrides[get_client_id] = lambda: bia.client_id
    participant_reads.clear()

    assert TestClient(app).delete("/api/user").status_code == 204
    for _ in range(DAYS):
        sim.next_tick()

    assert [p.nickname for p in sim._participants()] == ["Ana"]
    assert sim._nickname_of(bia.id) is None
    with pytest.raises(NotFoundError):
        sim._client_of_player(bia.id)
    assert len(participant_reads) == 1
