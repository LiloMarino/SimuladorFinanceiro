"""Recuperar a conta de outro navegador: a sala e a partida guardam a pessoa pela conta nova."""

from __future__ import annotations

import uuid

import pytest
from fastapi import HTTPException

from backend.core import repository
from backend.core.enum import PlayerGrouping
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.user_manager import UserManager
from tests.fakes import simulation_settings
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


@pytest.mark.usefixtures("team_room")
def test_a_disconnected_player_of_the_saved_match_keeps_color_and_team():
    ana, bia = new_user("Ana"), new_user("Bia")
    simulation_id = saved_match([ana, bia], buyer=ana)
    colors = repository.player.colors(simulation_id)
    UserManager.apply_saved_colors(colors, {ana.client_id: 4, bia.client_id: 2})

    other_browser = uuid.uuid4()
    UserManager.claim(ana, other_browser)
    UserManager.player_auth(other_browser)

    assert UserManager.get_color(other_browser) == colors[ana.client_id]
    assert UserManager._saved_teams == {other_browser: 4, bia.client_id: 2}
    assert UserManager.get_color(ana.client_id) is None
    claimed = repository.user.get_by_client_id(other_browser)
    assert claimed is not None
    assert claimed.id == ana.id


@pytest.mark.usefixtures("team_room")
def test_a_disconnected_player_of_the_lobby_keeps_the_team():
    ana = new_user("Ana")
    UserManager.player_auth(ana.client_id)
    UserManager.set_team(ana.client_id, 3)
    UserManager.unregister(ana.client_id)

    other_browser = uuid.uuid4()
    UserManager.claim(ana, other_browser)
    UserManager.player_auth(other_browser)

    assert UserManager.get_team(other_browser) == 3
    assert UserManager.get_team(ana.client_id) is None
    assert [p.nickname for p in UserManager.list_active_players()] == ["Ana"]


@pytest.mark.usefixtures("started")
def test_a_connected_player_cannot_be_claimed():
    ana = new_user("Ana")
    UserManager.player_auth(ana.client_id)

    with pytest.raises(HTTPException) as refused:
        UserManager.claim(ana, uuid.uuid4())

    assert refused.value.status_code == 409
    assert UserManager.get_user(ana.client_id) is not None
