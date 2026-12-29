"""Recuperar a conta de outro navegador: ele passa a ser o jogador que a conta já era."""

from __future__ import annotations

import uuid
from decimal import Decimal

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.core import repository
from backend.core.enum import OrderAction, PlayerGrouping
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.user_manager import UserManager
from backend.features.variable_income.entities.order import LimitOrder
from backend.routes.auth import auth_router
from tests.fakes import simulation_settings
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import (  # noqa: F401
    new_user,
    saved_match,
    started,
)


@pytest.fixture
def team_room(started, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    """A sala joga em equipes."""
    monkeypatch.setattr(
        SettingsManager,
        "_settings",
        simulation_settings().model_copy(
            update={"player_grouping": PlayerGrouping.TEAMS}
        ),
    )


def new_browser() -> TestClient:
    """Um navegador que acabou de abrir o jogo, com o client_id próprio no cookie."""
    app = FastAPI()
    app.include_router(auth_router)
    browser = TestClient(app)
    assert browser.post("/api/session/init").status_code == 204
    return browser


def claim(browser: TestClient, nickname: str):
    return browser.post("/api/user/claim", json={"nickname": nickname})


@pytest.mark.usefixtures("team_room")
def test_the_new_browser_becomes_the_same_player_with_color_and_team():
    ana, bia = new_user("Ana"), new_user("Bia")
    simulation_id = saved_match([ana, bia], buyer=ana)
    colors = repository.player.colors(simulation_id)
    UserManager.apply_saved_colors(colors, {ana.client_id: 4, bia.client_id: 2})
    browser = new_browser()
    assert browser.cookies["client_id"] != str(ana.client_id)

    assert claim(browser, "Ana").json()["id"] == ana.id

    assert browser.cookies["client_id"] == str(ana.client_id)
    session = browser.get("/api/session/me").json()
    assert session["authenticated"]
    assert session["user"]["nickname"] == "Ana"
    assert UserManager.get_color(ana.client_id) == colors[ana.client_id]
    assert UserManager._saved_teams == {ana.client_id: 4, bia.client_id: 2}


@pytest.mark.usefixtures("team_room")
def test_a_disconnected_player_of_the_lobby_keeps_the_team():
    ana = new_user("Ana")
    UserManager.player_auth(ana.client_id)
    UserManager.set_team(ana.client_id, 3)
    UserManager.unregister(ana.client_id)
    browser = new_browser()

    assert claim(browser, "Ana").status_code == 200
    browser.get("/api/session/me")

    assert UserManager.get_team(ana.client_id) == 3
    assert [p.nickname for p in UserManager.list_active_players()] == ["Ana"]


@pytest.mark.usefixtures("started")
def test_the_match_in_progress_keeps_the_player_and_the_open_order():
    sim, _ = empty_match("Bia")
    bia = next(p for p in sim._participants() if p.nickname == "Bia")
    placed = LimitOrder(
        client_id=bia.client_id,
        ticker="BANK_A",
        price=1.0,
        size=Decimal(10),
        action=OrderAction.BUY,
        placed_on=sim._current_date,
    )
    sim.create_order(placed)
    UserManager.unregister(bia.client_id)
    browser = new_browser()

    assert claim(browser, "Bia").status_code == 200
    session = browser.get("/api/session/me").json()

    assert session["player_id"] == bia.id
    assert not session["pending_join"]
    returned = uuid.UUID(browser.cookies["client_id"])
    assert sim._engine.matching_engine.order_book.orders_of(returned) == [placed]


@pytest.mark.usefixtures("started")
def test_a_connected_player_cannot_be_claimed():
    ana = new_user("Ana")
    UserManager.player_auth(ana.client_id)
    browser = new_browser()
    before = browser.cookies["client_id"]

    assert claim(browser, "Ana").status_code == 409

    assert browser.cookies["client_id"] == before


def test_a_cookie_that_is_not_an_id_is_replaced():
    app = FastAPI()
    app.include_router(auth_router)
    browser = TestClient(app, cookies={"client_id": "lixo"})
    assert browser.get("/api/session/me").status_code == 401

    created = browser.post("/api/session/init")

    assert uuid.UUID(created.cookies["client_id"])


def test_a_valid_cookie_stays():
    browser = new_browser()
    before = browser.cookies["client_id"]

    assert "set-cookie" not in browser.post("/api/session/init").headers
    assert browser.cookies["client_id"] == before
