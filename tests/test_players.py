"""Os jogadores da partida: o que a tabela `players` e as chaves compostas que dependem dela recusam."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.snapshot import DayBalanceDTO
from backend.core.enum import CashflowEventType, PlayerKind
from backend.core.models.models import Players
from backend.core.repository.player import add_account_player
from tests.fakes import client, open_players, simulation_settings

DAY = date(2020, 1, 6)


@pytest.fixture
def matches(database: Engine) -> tuple[int, int, int]:
    """Dois jogos, com a Ana só no primeiro; devolve `(match_a, match_b, player_of_ana)`."""
    ana = repository.user.create_user(client("Ana"), "Ana")
    match_a = repository.simulation.create_simulation(simulation_settings())
    match_b = repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": "Outra partida"})
    )
    return match_a, match_b, open_players(match_a, [ana.id])[ana.id]


def test_an_event_of_another_match_is_refused_by_the_composite_key(
    matches: tuple[int, int, int],
):
    _, match_b, player = matches
    stray = CashflowEventDTO(
        simulation_id=match_b,
        player_id=player,
        event_date=DAY,
        event_type=CashflowEventType.CAPITAL_INCOME,
        amount=Decimal(100),
    )

    with pytest.raises(IntegrityError, match="event_cashflow_player_fkey"):
        repository.event.insert_many([stray])


def test_a_snapshot_of_another_match_is_refused_by_the_composite_key(
    matches: tuple[int, int, int],
):
    _, match_b, player = matches

    with pytest.raises(IntegrityError, match="snapshots_player_fkey"):
        repository.snapshot.create_snapshots(
            match_b,
            DAY,
            {
                player: DayBalanceDTO(
                    Decimal(0),
                    Decimal(0),
                    Decimal(0),
                    {},
                    Decimal(0),
                    Decimal(0),
                    Decimal(0),
                    Decimal(0),
                )
            },
        )


def _player(
    match: int,
    kind: PlayerKind,
    user_id: int | None,
    color: str | None,
    nickname: str | None = None,
):
    return Players(
        simulation_id=match,
        kind=kind.value,
        user_id=user_id,
        nickname=nickname,
        client_id=uuid.uuid4(),
        color=color,
        starting_cash=Decimal(0),
    )


def test_a_human_without_a_user_is_refused(database: Engine, matches):
    match_a, _, _ = matches

    with Session(database) as session, pytest.raises(IntegrityError, match="players_"):
        session.add(_player(match_a, PlayerKind.HUMAN, None, "chart-5"))
        session.commit()


def test_a_bot_without_a_nickname_is_refused(database: Engine, matches):
    match_a, _, _ = matches

    with Session(database) as session, pytest.raises(IntegrityError, match="players_"):
        session.add(_player(match_a, PlayerKind.BOT, None, "chart-6"))
        session.commit()


def test_a_bot_with_a_user_is_refused(database: Engine, matches):
    match_a, _, _ = matches
    bia = repository.user.create_user(client("Bia"), "Bia")

    with Session(database) as session, pytest.raises(IntegrityError, match="players_"):
        session.add(_player(match_a, PlayerKind.BOT, bia.id, "chart-6", "Robô"))
        session.commit()


def test_a_human_with_a_nickname_of_its_own_is_refused(database: Engine, matches):
    match_a, _, _ = matches
    bia = repository.user.create_user(client("Bia"), "Bia")

    with Session(database) as session, pytest.raises(IntegrityError, match="players_"):
        session.add(_player(match_a, PlayerKind.HUMAN, bia.id, "chart-6", "Bia"))
        session.commit()


def test_a_bot_with_a_nickname_and_no_user_is_accepted(database: Engine, matches):
    match_a, _, _ = matches

    with Session(database) as session:
        session.add(_player(match_a, PlayerKind.BOT, None, "chart-6", "Robô"))
        session.commit()


def test_a_fund_with_a_user_is_refused(database: Engine, matches):
    match_a, _, _ = matches
    bia = repository.user.create_user(client("Bia"), "Bia")

    with Session(database) as session, pytest.raises(IntegrityError, match="players_"):
        session.add(_player(match_a, PlayerKind.FUND, bia.id, None))
        session.commit()


def test_a_fund_only_takes_the_id_of_a_fund_player(database: Engine, matches):
    match_a, _, human = matches
    stock = repository.fund.claim_stock(match_a, "OMEG11", "Omega")
    assert stock is not None
    fund = repository.fund.create(
        simulation_id=match_a,
        stock=stock,
        client_id=uuid.uuid4(),
        founder_player_id=human,
        manager_player_id=human,
        management_fee=Decimal("0.01"),
        performance_fee=Decimal("0.10"),
    )

    # A gestora nasce com o id do jogador dela
    assert fund.id == fund.player_id
    with (
        database.begin() as connection,
        pytest.raises(IntegrityError, match="funds_player_kind_fkey"),
    ):
        connection.execute(
            text("UPDATE funds SET id = :human WHERE id = :fund"),
            {"human": human, "fund": fund.id},
        )


def test_a_match_has_one_sovereign_fund_only(database: Engine, matches):
    match_a, _, _ = matches

    first = repository.sovereign_fund.ensure(match_a)
    assert repository.sovereign_fund.ensure(match_a) == first
    with (
        Session(database) as session,
        pytest.raises(IntegrityError, match="players_sovereign_fund_key"),
    ):
        add_account_player(session, match_a, PlayerKind.SOVEREIGN_FUND, uuid.uuid4())
        session.commit()


def test_the_profession_of_a_player_of_another_match_is_refused(
    database: Engine, matches
):
    _, match_b, player = matches

    with (
        database.begin() as connection,
        pytest.raises(IntegrityError, match="profession_periods_player_fkey"),
    ):
        connection.execute(
            text(
                "INSERT INTO profession_periods"
                " (simulation_id, player_id, start_date, profession)"
                " VALUES (:match, :player, :day, 'CLT')"
            ),
            {"match": match_b, "player": player, "day": DAY},
        )


def test_the_same_account_cannot_play_twice_in_a_match(database: Engine, matches):
    match_a, _, _ = matches
    same = uuid.uuid4()
    with Session(database) as session:
        add_account_player(session, match_a, PlayerKind.FUND, same)
        session.commit()
    with Session(database) as session, pytest.raises(IntegrityError, match="client_id"):
        add_account_player(session, match_a, PlayerKind.FUND, same)
        session.commit()
