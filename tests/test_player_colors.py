"""Cor exclusiva por jogador: a sala nunca repete cor, recusa o 11º e trava as cores
de quem já jogou a partida salva selecionada."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date
from decimal import Decimal
from uuid import UUID

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

from backend.core import repository
from backend.core.dto.player import PlayerDTO
from backend.core.dto.simulation import SimulationSettingsDTO
from backend.core.dto.user import UserDTO
from backend.core.enum import (
    GameType,
    PlayerGrouping,
    Profession,
    TeamNaming,
    VictoryCriterion,
)
from backend.core.player_colors import MAX_PLAYERS, PLAYER_COLORS
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.settings_manager import SettingsManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.routes.dependencies import get_client_id
from backend.routes.simulation import simulation_router
from tests.conftest import _SilentRealtimeBroker
from tests.fakes import client, simulation_settings

type Join = Callable[[str], UserDTO]


@pytest.fixture
def join(monkeypatch: pytest.MonkeyPatch, isolated_user_cache: None) -> Join:
    """Sala vazia e sem partida; `join("Ana")` conecta um jogador e devolve o usuário."""
    monkeypatch.setattr(UserManager, "_active_players", {})
    monkeypatch.setattr(UserManager, "_colors", {})
    monkeypatch.setattr(UserManager, "_saved_colors", {})
    monkeypatch.setattr(UserManager, "_teams", {})
    monkeypatch.setattr(UserManager, "_saved_teams", {})
    monkeypatch.setattr(UserManager, "_professions", {})
    monkeypatch.setattr(UserManager, "_saved_professions", {})
    monkeypatch.setattr(SettingsManager, "_settings", simulation_settings())
    monkeypatch.setattr(SettingsManager, "_selected_simulation_id", None)
    monkeypatch.setattr(SimulationManager, "_active_simulation", None)
    monkeypatch.setattr(SimulationManager, "_simulation_id", None)
    monkeypatch.setattr(
        RealtimeBrokerManager, "get_broker", lambda: _SilentRealtimeBroker()
    )
    users: dict[str, UserDTO] = {}

    def _join(nickname: str) -> UserDTO:
        user = users.setdefault(
            nickname,
            UserDTO(id=len(users) + 1, client_id=client(nickname), nickname=nickname),
        )
        UserManager._client_user_cache[user.client_id] = user
        UserManager.player_auth(user.client_id)
        return user

    return _join


def color_of(user: UserDTO) -> str | None:
    return UserManager.get_color(user.client_id)


def refusal(action: Callable[[], object], status: int = 409) -> str:
    with pytest.raises(HTTPException) as error:
        action()
    assert error.value.status_code == status
    return str(error.value.detail)


def test_each_player_joins_with_a_different_color(join: Join):
    players = [join(name) for name in ("Ana", "Bia", "Caio")]

    assert [color_of(p) for p in players] == list(PLAYER_COLORS[:3])


def test_color_taken_by_another_player_is_refused_and_the_previous_stays(join: Join):
    ana, bia = join("Ana"), join("Bia")
    assert color_of(ana) == PLAYER_COLORS[0]

    message = refusal(lambda: UserManager.set_color(bia.client_id, PLAYER_COLORS[0]))

    assert message == "Ana pegou essa cor antes."
    assert color_of(bia) == PLAYER_COLORS[1]


def test_free_color_is_taken_and_the_old_one_is_released(join: Join):
    ana, bia = join("Ana"), join("Bia")

    UserManager.set_color(ana.client_id, PLAYER_COLORS[5])
    UserManager.set_color(bia.client_id, PLAYER_COLORS[0])

    assert (color_of(ana), color_of(bia)) == (PLAYER_COLORS[5], PLAYER_COLORS[0])


def test_color_outside_the_palette_is_rejected(join: Join):
    ana = join("Ana")

    with pytest.raises(HTTPException) as error:
        UserManager.set_color(ana.client_id, "chart-13")

    assert error.value.status_code == 422


def test_player_beyond_the_limit_is_refused(join: Join):
    players = [join(f"P{n}") for n in range(MAX_PLAYERS)]
    assert len({color_of(p) for p in players}) == MAX_PLAYERS

    late = UserDTO(id=99, client_id=client("Late"), nickname="Late")
    UserManager._client_user_cache[late.client_id] = late

    assert "sala está cheia" in refusal(
        lambda: UserManager.player_auth(late.client_id), status=423
    )


def test_leaving_frees_the_color(join: Join):
    ana, bia = join("Ana"), join("Bia")
    UserManager.unregister(ana.client_id)

    carol = join("Carol")

    assert color_of(carol) == PLAYER_COLORS[0]
    assert color_of(bia) == PLAYER_COLORS[1]


def test_saved_match_restores_colors_and_locks_who_played(join: Join):
    ana, bia, caio = join("Ana"), join("Bia"), join("Caio")
    # Ana e Bia jogaram a partida; Caio nunca entrou; Duda jogou e está ausente
    saved = {
        ana.client_id: PLAYER_COLORS[2],
        bia.client_id: PLAYER_COLORS[0],
        client("Duda"): PLAYER_COLORS[1],
    }

    UserManager.apply_saved_colors(saved)

    assert color_of(ana) == PLAYER_COLORS[2]
    assert color_of(bia) == PLAYER_COLORS[0]
    # Caio tinha chart-3, que agora é da Ana: ganha a primeira livre depois das reservadas
    assert color_of(caio) == PLAYER_COLORS[3]
    assert "partida selecionada" in refusal(
        lambda: UserManager.set_color(ana.client_id, PLAYER_COLORS[7])
    )
    # A cor da Duda ausente continua reservada para ela
    assert "partida selecionada" in refusal(
        lambda: UserManager.set_color(caio.client_id, PLAYER_COLORS[1])
    )
    UserManager.set_color(caio.client_id, PLAYER_COLORS[7])
    assert color_of(caio) == PLAYER_COLORS[7]


def test_releasing_the_selection_unlocks_the_colors(join: Join):
    ana = join("Ana")
    UserManager.apply_saved_colors({ana.client_id: PLAYER_COLORS[4]})

    UserManager.release_saved_colors()
    UserManager.set_color(ana.client_id, PLAYER_COLORS[8])

    assert color_of(ana) == PLAYER_COLORS[8]


def test_selection_that_does_not_fit_the_palette_is_refused(join: Join):
    for n in range(4):
        join(f"Novo{n}")
    saved = {client(f"P{n}"): PLAYER_COLORS[n] for n in range(MAX_PLAYERS - 3)}

    assert "só cabem mais 3" in refusal(lambda: UserManager.apply_saved_colors(saved))


def new_simulation(name: str) -> int:
    return repository.simulation.create_simulation(
        SimulationSettingsDTO(
            name=name,
            start_date=date(2020, 1, 1),
            end_date=date(2020, 12, 31),
            starting_cash=Decimal(1000),
            monthly_contribution=Decimal(0),
            price_impact_enabled=False,
            price_impact_k=0.0,
            price_impact_decay_days=1,
            victory_criterion=VictoryCriterion.SCORE,
            game_type=GameType.CLASSIC,
            goal_net_worth=Decimal(10000),
            monthly_salary=Decimal(0),
            monthly_expense=Decimal(0),
            unexpected_per_year=0,
            withdrawal_rate=Decimal("0.04"),
            inflation_adjusted=False,
        )
    )


def test_only_the_room_players_are_participants_with_the_deposit(database: Engine):
    ana = repository.user.create_user(client("Ana"), "Ana")
    bia = repository.user.create_user(client("Bia"), "Bia")
    repository.user.create_user(client("Caio"), "Caio")  # conta fora da sala
    simulation_id = new_simulation("Partida")

    repository.player.open(
        simulation_id,
        {ana.id: PLAYER_COLORS[3], bia.id: PLAYER_COLORS[0]},
        date(2020, 1, 1),
        Decimal(1000),
    )

    assert repository.player.colors(simulation_id) == {
        ana.client_id: PLAYER_COLORS[3],
        bia.client_id: PLAYER_COLORS[0],
    }
    assert {p.nickname for p in repository.player.participants(simulation_id)} == {
        "Ana",
        "Bia",
    }
    with database.connect() as connection:
        deposits = connection.execute(
            text("SELECT count(*) FROM event_cashflow WHERE simulation_id = :id"),
            {"id": simulation_id},
        ).scalar_one()
    assert deposits == 2


def test_saving_again_changes_the_color_of_who_is_already_a_participant(
    database: Engine,
):
    ana = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = new_simulation("Partida")

    repository.player.create(simulation_id, {ana.id: PLAYER_COLORS[0]})
    repository.player.create(simulation_id, {ana.id: PLAYER_COLORS[6]})

    assert repository.player.colors(simulation_id) == {ana.client_id: PLAYER_COLORS[6]}


# =========================
# Overflow da partida salva (partida cheia para a sala)
# =========================


def saved_match(players: int) -> dict[UUID, str]:
    """Partida salva com `players` jogadores (P101...), cada um com uma cor."""
    return {client(f"P{101 + n}"): PLAYER_COLORS[n] for n in range(players)}


def room_with_newcomers(join: Join, newcomers: int) -> list[UserDTO]:
    return [join(f"Novo{n}") for n in range(newcomers)]


@pytest.mark.parametrize(
    ("saved", "newcomers"),
    [(4, 3), (MAX_PLAYERS - 2, 2), (MAX_PLAYERS, 0)],
)
def test_saved_match_that_fits_the_room_is_selectable(
    join: Join, saved: int, newcomers: int
):
    players = room_with_newcomers(join, newcomers)
    colors = saved_match(saved)

    assert UserManager.room_overflow(colors) == []
    UserManager.apply_saved_colors(colors)

    # Cada novato fica com uma cor que a partida não usa
    new_colors = [color_of(p) for p in players]
    assert len(set(new_colors)) == newcomers
    assert not set(new_colors) & set(colors.values())


@pytest.mark.parametrize(
    ("saved", "newcomers"), [(MAX_PLAYERS - 2, 3), (MAX_PLAYERS, 1)]
)
def test_saved_match_that_does_not_fit_is_refused_with_the_names(
    join: Join, saved: int, newcomers: int
):
    players = room_with_newcomers(join, newcomers)
    before = {p.nickname: color_of(p) for p in players}
    colors = saved_match(saved)

    assert sorted(UserManager.room_overflow(colors)) == sorted(before)
    message = refusal(lambda: UserManager.apply_saved_colors(colors))

    assert all(nickname in message for nickname in before)
    # Recusada, a sala fica como estava e nada fica reservado
    assert {p.nickname: color_of(p) for p in players} == before
    assert UserManager._saved_colors == {}


def test_offline_players_of_the_saved_match_still_hold_their_slot(join: Join):
    # Todas as vagas da partida foram jogadas, mas só 4 deles estão na sala, mais 1 que nunca jogou
    colors = saved_match(MAX_PLAYERS)
    for user_id in range(101, 105):
        user = UserDTO(
            id=user_id, client_id=client(f"P{user_id}"), nickname=f"P{user_id}"
        )
        UserManager._client_user_cache[user.client_id] = user
        UserManager.player_auth(user.client_id)
    join("Novato")

    assert UserManager.room_overflow(colors) == ["Novato"]


def test_room_filled_by_reserved_colors_explains_the_reservation(join: Join):
    UserManager.apply_saved_colors(saved_match(MAX_PLAYERS - 1))
    join("Novo")  # pega a única cor que sobra

    late = UserDTO(id=99, client_id=client("Late"), nickname="Late")
    UserManager._client_user_cache[late.client_id] = late

    assert "offline" in refusal(
        lambda: UserManager.player_auth(late.client_id), status=423
    )


# =========================
# Entrar no meio da partida (hot-join)
# =========================


class MatchStore:
    """Participantes da partida em andamento, em memória, no lugar de `players`."""

    def __init__(self, participants: dict[int, tuple[str, str]]):
        # user_id -> (apelido, cor)
        self.participants = participants
        self.saved_teams: dict[int, int] = {}

    def colors(self, _simulation_id: int) -> dict[UUID, str]:
        return {client(nick): color for nick, color in self.participants.values()}

    def participants_of(self, _simulation_id: int) -> list[PlayerDTO]:
        return [
            PlayerDTO(id=100 + uid, user_id=uid, client_id=client(nick), nickname=nick)
            for uid, (nick, _) in self.participants.items()
        ]

    def teams(self, _simulation_id: int) -> dict[UUID, int]:
        return {
            client(self.participants[uid][0]): team
            for uid, team in self.saved_teams.items()
        }

    def save(
        self,
        _simulation_id: int,
        colors: dict[int, str],
        teams: dict[int, int] | None = None,
        professions: dict[int, Profession] | None = None,
        parties: dict[int, str] | None = None,
    ) -> None:
        known = {u.id: u.nickname for u in UserManager._client_user_cache.values() if u}
        for uid, color in colors.items():
            self.participants[uid] = (known.get(uid, f"U{uid}"), color)
        self.saved_teams.update(teams or {})


class FakeRunningSimulation:
    def __init__(self, grouping: PlayerGrouping = PlayerGrouping.INDIVIDUAL):
        self.added: list[PlayerDTO] = []
        # player_id -> o depósito inicial recebido
        self.deposits: dict[int, Decimal] = {}
        # user_id -> o capital inicial gravado na carteira
        self.opened_with: dict[int, Decimal] = {}
        self.settings = simulation_settings(grouping)
        # player_id -> a profissão do primeiro período aberto na entrada
        self.opened_periods: dict[int, Profession] = {}

    def get_current_date(self) -> date:
        return self.settings.start_date

    def starting_cash_for(self, _profession: Profession | None) -> Decimal:
        return self.settings.starting_cash

    def add_player(self, player: PlayerDTO, cash: Decimal) -> None:
        self.added.append(player)
        self.deposits[player.id] = cash


type StartMatch = Callable[..., FakeRunningSimulation]


@pytest.fixture
def start_match(monkeypatch: pytest.MonkeyPatch, join: Join) -> StartMatch:
    """Partida em andamento com os participantes informados (`user_id -> (apelido, cor)`)."""

    def _start(
        participants: dict[int, tuple[str, str]],
        grouping: PlayerGrouping = PlayerGrouping.INDIVIDUAL,
        teams: dict[int, int] | None = None,
    ) -> FakeRunningSimulation:
        store = MatchStore(dict(participants))
        store.saved_teams = dict(teams or {})
        sim = FakeRunningSimulation(grouping)
        monkeypatch.setattr(SimulationManager, "_active_simulation", sim)
        monkeypatch.setattr(SimulationManager, "_simulation_id", 1)
        monkeypatch.setattr(SimulationManager, "_players", {})

        def create(
            simulation_id: int,
            colors: dict[int, str],
            starting_cash: Decimal | dict[int, Decimal] = Decimal(0),
            teams: dict[int, int] | None = None,
            parties: dict[int, str] | None = None,
        ) -> dict[int, int]:
            sim.opened_with.update(
                {
                    uid: starting_cash[uid]
                    if isinstance(starting_cash, dict)
                    else starting_cash
                    for uid in colors
                }
            )
            store.save(simulation_id, colors, teams, None, parties)
            return {u: 100 + u for u in colors}

        monkeypatch.setattr(repository.player, "create", create)
        monkeypatch.setattr(
            repository.profession,
            "open",
            lambda _simulation_id, professions, _start: sim.opened_periods.update(
                professions
            ),
        )
        monkeypatch.setattr(repository.player, "colors", store.colors)
        monkeypatch.setattr(repository.player, "participants", store.participants_of)
        monkeypatch.setattr(repository.player, "teams", store.teams)
        return sim

    return _start


def register(nickname: str, user_id: int) -> UserDTO:
    user = UserDTO(id=user_id, client_id=client(nickname), nickname=nickname)
    UserManager._client_user_cache[user.client_id] = user
    return user


def test_late_player_authenticates_pending_without_a_slot_in_the_room(
    start_match: StartMatch,
):
    start_match({1: ("Ana", PLAYER_COLORS[0])})
    late = register("Duda", 4)

    assert UserManager.player_auth(late.client_id) == late
    assert UserManager.is_pending_join(late)
    assert UserManager.room_colors() == {}
    assert color_of(late) is None


def test_full_match_refuses_the_late_player(
    start_match: StartMatch,
):
    start_match({n: (f"P{n}", PLAYER_COLORS[n - 1]) for n in range(1, MAX_PLAYERS + 1)})
    late = register("Duda", 99)

    message = refusal(lambda: UserManager.player_auth(late.client_id), status=423)

    assert f"{MAX_PLAYERS} jogadores" in message
    assert "está lotada" in message


def test_join_match_takes_the_free_color_and_the_deposit(start_match: StartMatch):
    sim = start_match({1: ("Ana", PLAYER_COLORS[0])})
    late = register("Duda", 4)
    UserManager.player_auth(late.client_id)

    UserManager.join_match(late.client_id, PLAYER_COLORS[3])

    assert sim.added == [UserManager.player_of(late, 100 + late.id)]
    # O depósito do dia é o mesmo capital inicial que a carteira guarda
    cash = sim.settings.starting_cash
    assert sim.opened_with == {late.id: cash}
    assert sim.deposits == {100 + late.id: cash}
    assert sim.opened_periods == {100 + late.id: Profession.CLT}
    assert color_of(late) == PLAYER_COLORS[3]
    assert not UserManager.is_pending_join(late)
    assert repository.player.colors(1)[late.client_id] == PLAYER_COLORS[3]


def test_join_match_with_a_taken_color_is_refused_and_nothing_is_saved(
    start_match: StartMatch,
):
    sim = start_match({1: ("Ana", PLAYER_COLORS[0])})
    late = register("Duda", 4)

    message = refusal(lambda: UserManager.join_match(late.client_id, PLAYER_COLORS[0]))

    assert message == "Ana pegou essa cor antes."
    assert sim.added == []
    assert late.client_id not in repository.player.colors(1)


def test_player_beyond_the_limit_cannot_join_the_match(start_match: StartMatch):
    start_match({n: (f"P{n}", PLAYER_COLORS[n - 1]) for n in range(1, MAX_PLAYERS + 1)})
    late = register("Duda", 99)

    refusal(
        lambda: UserManager.join_match(late.client_id, PLAYER_COLORS[0]), status=423
    )

    assert late.client_id not in repository.player.colors(1)


def test_participant_cannot_join_twice(start_match: StartMatch):
    start_match({1: ("Ana", PLAYER_COLORS[0])})
    ana = register("Ana", 1)

    refusal(lambda: UserManager.join_match(ana.client_id, PLAYER_COLORS[5]))


def test_player_who_left_and_returned_keeps_the_match_color(
    start_match: StartMatch,
):
    start_match({1: ("Ana", PLAYER_COLORS[2])})
    ana = register("Ana", 1)
    UserManager.player_auth(ana.client_id)
    UserManager.unregister(ana.client_id)

    UserManager.player_auth(ana.client_id)

    assert color_of(ana) == PLAYER_COLORS[2]


def test_join_match_in_teams_needs_a_valid_team(start_match: StartMatch):
    start_match(
        {1: ("Ana", PLAYER_COLORS[0])}, grouping=PlayerGrouping.TEAMS, teams={1: 1}
    )
    late = register("Duda", 4)
    UserManager.player_auth(late.client_id)

    refusal(
        lambda: UserManager.join_match(late.client_id, PLAYER_COLORS[3]), status=422
    )
    refusal(
        lambda: UserManager.join_match(late.client_id, PLAYER_COLORS[3], 11),
        status=422,
    )
    assert late.client_id not in repository.player.colors(1)


def test_join_match_in_teams_saves_the_team_with_the_color(start_match: StartMatch):
    start_match(
        {1: ("Ana", PLAYER_COLORS[0])}, grouping=PlayerGrouping.TEAMS, teams={1: 1}
    )
    late = register("Duda", 4)
    UserManager.player_auth(late.client_id)

    UserManager.join_match(late.client_id, PLAYER_COLORS[3], 2)

    assert repository.player.teams(1) == {client("Ana"): 1, late.client_id: 2}
    assert UserManager.get_team(late.client_id) == 2


def test_join_match_individual_has_no_team(start_match: StartMatch):
    start_match({1: ("Ana", PLAYER_COLORS[0])})
    late = register("Duda", 4)
    UserManager.player_auth(late.client_id)

    UserManager.join_match(late.client_id, PLAYER_COLORS[3], 2)

    assert repository.player.teams(1) == {}
    assert UserManager.get_team(late.client_id) is None


def test_team_is_saved_with_the_color_and_read_back(database: Engine):
    ana = repository.user.create_user(client("Ana"), "Ana")
    bia = repository.user.create_user(client("Bia"), "Bia")
    simulation_id = new_simulation("Em equipes")

    repository.player.create(
        simulation_id,
        {ana.id: PLAYER_COLORS[0], bia.id: PLAYER_COLORS[1]},
        teams={ana.id: 3, bia.id: 7},
    )

    assert repository.player.teams(simulation_id) == {
        ana.client_id: 3,
        bia.client_id: 7,
    }


def test_player_without_a_team_is_not_listed_in_teams(database: Engine):
    ana = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = new_simulation("Individual")

    repository.player.create(simulation_id, {ana.id: PLAYER_COLORS[0]})

    assert repository.player.teams(simulation_id) == {}
    assert repository.player.colors(simulation_id) == {ana.client_id: PLAYER_COLORS[0]}


def test_simulation_keeps_the_grouping_and_the_team_naming(database: Engine):
    settings = simulation_settings(PlayerGrouping.TEAMS).model_copy(
        update={"name": "Salva", "team_naming": TeamNaming.NUMBER}
    )

    simulation_id = repository.simulation.create_simulation(settings)

    saved = repository.simulation.get_simulation(simulation_id)
    assert saved is not None
    assert saved.player_grouping is PlayerGrouping.TEAMS
    assert saved.team_naming is TeamNaming.NUMBER


def test_the_colors_of_several_matches_come_in_one_lookup(database: Engine):
    ana = repository.user.create_user(client("Ana"), "Ana")
    bia = repository.user.create_user(client("Bia"), "Bia")
    first = new_simulation("Primeira")
    second = new_simulation("Segunda")
    empty = new_simulation("Vazia")
    repository.player.create(
        first, {ana.id: PLAYER_COLORS[1], bia.id: PLAYER_COLORS[2]}
    )
    repository.player.create(second, {bia.id: PLAYER_COLORS[4]})

    colors = repository.player.colors_by_simulation([first, second, empty, first])

    assert colors == {
        first: {ana.client_id: PLAYER_COLORS[1], bia.client_id: PLAYER_COLORS[2]},
        second: {bia.client_id: PLAYER_COLORS[4]},
        empty: {},
    }
    # O que veio em lote já vale para a consulta de uma partida só
    assert repository.player.colors(second) == colors[second]
    repository.player.create(second, {bia.id: PLAYER_COLORS[5]})
    assert repository.player.colors_by_simulation([second]) == {
        second: {bia.client_id: PLAYER_COLORS[5]}
    }


def test_the_saved_list_tells_per_match_who_of_the_room_does_not_fit(
    join: Join, database: Engine
):
    newcomer = repository.user.create_user(client("Novato"), "Novato")
    UserManager._client_user_cache[newcomer.client_id] = newcomer
    UserManager.player_auth(newcomer.client_id)
    full = new_simulation("Cheia")
    small = new_simulation("Pequena")
    users = [
        repository.user.create_user(client(f"P{n}"), f"P{n}")
        for n in range(MAX_PLAYERS)
    ]
    repository.player.create(
        full, {u.id: PLAYER_COLORS[n] for n, u in enumerate(users)}
    )
    repository.player.create(small, {users[0].id: PLAYER_COLORS[0]})
    app = FastAPI()
    app.include_router(simulation_router)
    app.dependency_overrides[get_client_id] = lambda: client("Novato")

    response = TestClient(app).get("/api/simulation/list")

    assert response.status_code == 200
    overflow = {item["name"]: item["room_overflow"] for item in response.json()}
    assert overflow == {"Cheia": ["Novato"], "Pequena": []}


def test_a_single_saved_match_has_the_same_content_as_its_list_item(
    join: Join, database: Engine
):
    ana = repository.user.create_user(client("Ana"), "Ana")
    other = new_simulation("Outra")
    wanted = new_simulation("Procurada")
    repository.player.create(wanted, {ana.id: PLAYER_COLORS[1]})
    app = FastAPI()
    app.include_router(simulation_router)
    app.dependency_overrides[get_client_id] = lambda: client("Ana")
    api = TestClient(app)

    single = api.get(f"/api/simulation/{wanted}")
    listed = {item["id"]: item for item in api.get("/api/simulation/list").json()}

    assert single.status_code == 200
    assert single.json() == listed[wanted]
    assert single.json()["name"] == "Procurada"
    assert other in listed


def test_a_missing_saved_match_is_not_found(join: Join, database: Engine):
    app = FastAPI()
    app.include_router(simulation_router)
    app.dependency_overrides[get_client_id] = lambda: client("Ana")

    response = TestClient(app).get("/api/simulation/987654")

    assert response.status_code == 404
