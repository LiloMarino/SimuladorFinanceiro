"""O estado diário da nota: o motor grava a linha com o snapshot e o reconstrutor repete o mesmo passo sobre os snapshots."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import Engine

from backend.core import repository
from backend.core.daily_stats import DailyPoint, DailyStats, MonthClose
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.enum import CashflowEventType, GameType
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.statistics.report import (
    build_highlights,
    build_overview_report,
    build_returns_report,
    build_risk_report,
    build_score_history_report,
)
from backend.features.statistics.score import (
    build_score,
    rebuild,
    score_dto,
    score_total,
    score_values,
)
from tests.conftest import SetIndicator
from tests.fakes import (
    client,
    closes_of,
    points_of,
    simulation_settings,
    snapshot_row,
    stats_for,
)
from tests.test_bots import person, room, rules, started  # noqa: F401
from tests.test_simulation_loader import in_match

DAY = date(2020, 1, 6)

# O aporte mensal da partida clássica e o salário, a despesa e o imprevisto da de independência
MODES = {
    "monthly-contribution": (GameType.CLASSIC, {CashflowEventType.CONTRIBUTION}),
    "salary-expense-unexpected": (
        GameType.FINANCIAL_INDEPENDENCE,
        {CashflowEventType.SALARY, CashflowEventType.EXPENSE},
    ),
}


@pytest.fixture(params=MODES.values(), ids=list(MODES))
def lived_match(request, room):  # noqa: F811
    """Uma partida com 5 meses de pregões vividos, com aporte ou salário; devolve a partida e o jogador."""
    game_type, expected = request.param
    ana = person("Ana")
    SimulationLoader.create(
        rules(
            game_type=game_type,
            life_enabled=game_type.has_independence_goal,
            starting_cash=Decimal(10000),
            monthly_contribution=Decimal(1000),
            unexpected_per_year=12,
        )
    )
    sim = SimulationManager.get_active_simulation()
    for _ in range(110):
        sim.next_tick()
    EventManager.flush()
    simulation_id = SimulationManager.get_active_simulation_id()
    kinds = {
        event.event_type
        for event in repository.event.get_cashflow_events(
            simulation_id, in_match(ana).id
        )
    }
    assert expected <= kinds
    return sim, ana


def stored(
    simulation_id: int,
) -> list[
    tuple[list[PatrimonialHistoryDTO], DailyStats, list[DailyPoint], list[MonthClose]]
]:
    """O histórico, o último dia, a série das curvas e os fechamentos de mês de cada jogador, como o banco os guarda."""
    daily = repository.statistics.get_players_daily([simulation_id])
    closes = repository.statistics.get_players_month_closes([simulation_id])
    return [
        (player.history, player.stats, daily[key], closes[key])
        for player in repository.statistics.get_players_history([simulation_id])
        if (key := (player.simulation_id, player.player_nickname))
    ]


def test_the_row_of_the_engine_equals_the_rebuilt_row_of_the_stored_snapshots(
    lived_match,
):
    sim, _ = lived_match
    simulation_id = sim.settings.id

    players = stored(simulation_id)

    assert players
    for history, stats, points, closes in players:
        rebuilt = rebuild(history, simulation_id)
        assert len(points) == len(history) > 100
        assert stats == rebuilt[-1]
        assert points == points_of(rebuilt)
        assert closes == closes_of(rebuilt)


def test_the_state_of_a_given_day_is_the_row_stored_for_it(lived_match):
    sim, _ = lived_match
    simulation_id = sim.settings.id
    players = repository.statistics.get_players_history([simulation_id])
    days = {
        (p.simulation_id, p.player_nickname): p.history[50].snapshot_date
        for p in players
    }

    stats = repository.statistics.get_players_stats_on(days)

    assert set(stats) == set(days)
    for player in players:
        key = (player.simulation_id, player.player_nickname)
        assert stats[key] == rebuild(player.history, simulation_id)[50]


def test_writing_the_day_twice_leaves_the_row_of_a_single_write(
    lived_match, monkeypatch: pytest.MonkeyPatch
):
    sim, ana = lived_match
    simulation_id = sim.settings.id
    player = in_match(ana)
    before = stored(simulation_id)

    # O mesmo dia gravado de novo, agora com o caixa maior
    original = sim._balance_snapshot

    def richer(p) -> SnapshotDTO:
        snapshot = original(p)
        return snapshot.model_copy(
            update={
                "total_cash": snapshot.total_cash + 500,
                "total_networth": snapshot.total_networth + 500,
            }
        )

    monkeypatch.setattr(sim, "_balance_snapshot", richer)
    sim._snapshot_users([player])

    after = stored(simulation_id)
    assert [len(p) for _, _, p, _ in after] == [len(p) for _, _, p, _ in before]
    for history, stats, points, closes in after:
        rebuilt = rebuild(history, simulation_id)
        assert stats == rebuilt[-1]
        assert points == points_of(rebuilt)
        assert closes == closes_of(rebuilt)
    assert after != before


def test_a_resumed_match_continues_the_row_as_the_uninterrupted_one(lived_match):
    sim, _ = lived_match
    simulation_id = sim.settings.id
    resumed = Simulation(
        sim.settings, sim.get_current_date(), random_seed=sim._random_seed
    )

    sim.next_tick()
    today = sim.get_current_date()
    snapshots = [s for s in sim._last_snapshots.values() if s.snapshot_date == today]
    assert snapshots
    recorded = {
        player.player_nickname: player.stats
        for player in repository.statistics.get_players_history([simulation_id])
    }
    nickname_of = {
        p.id: p.nickname for p in repository.player.participants(simulation_id)
    }

    # A retomada lê a última linha do banco: o dia seguinte sai igual ao da partida contínua
    resumed._current_date = today
    rows = resumed._daily_stats(snapshots)

    assert {
        nickname_of[s.player_id]: row for s, row in zip(snapshots, rows, strict=True)
    } == {
        nickname_of[s.player_id]: recorded[nickname_of[s.player_id]] for s in snapshots
    }
    assert all(row.day == today for row in rows)


@pytest.fixture
def saved_pair(market: Engine, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    """Uma partida salva, com 80 dias de snapshots e linhas, e outra partida, sem nada gravado; nenhuma ativa."""
    monkeypatch.setattr(SimulationManager, "_active_simulation", None)
    monkeypatch.setattr(SimulationManager, "_simulation_id", None)
    users = [repository.user.create_user(client(name), name) for name in ("Ana", "Bia")]
    ids = []
    for name in ("Salva", "Ativa"):
        settings = simulation_settings().model_copy(update={"name": name})
        ids.append(repository.simulation.create_simulation(settings))
    saved, other = ids
    player_of_user = repository.player.open(
        saved,
        {u.id: f"chart-{i + 1}" for i, u in enumerate(users)},
        DAY,
        Decimal(10000),
    )
    snapshots = []
    for offset in range(80):
        for i, player_id in enumerate(player_of_user.values()):
            cash = Decimal(10000 + offset * (3 + i) + (offset % 5) * 11)
            snapshots.append(
                snapshot_row(player_id, DAY + timedelta(days=offset), cash=cash)
            )
    repository.snapshot.create_many(saved, snapshots, stats_for(snapshots, saved))
    return saved, other


def all_reports(simulation_id: int):
    ids = [simulation_id]
    return (
        build_overview_report(ids),
        build_returns_report(ids),
        build_risk_report(ids),
        build_score_history_report(ids),
        build_highlights(ids, None),
    )


def test_the_statistics_of_a_saved_match_do_not_depend_on_the_active_match(
    saved_pair: tuple[int, int], monkeypatch: pytest.MonkeyPatch
):
    saved, other = saved_pair
    calls: list[int | None] = []
    original = repository.economic.get_history

    def recording(series, simulation_id=None, *, stored=False):
        calls.append(simulation_id)
        return original(series, simulation_id, stored=stored)

    monkeypatch.setattr(repository.economic, "get_history", recording)

    without_active = all_reports(saved)
    monkeypatch.setattr(SimulationManager, "_active_simulation", object())
    monkeypatch.setattr(SimulationManager, "_simulation_id", other)
    with_other_active = all_reports(saved)

    assert with_other_active == without_active
    assert calls
    assert set(calls) == {saved}


def test_the_total_of_the_score_values_is_the_total_of_the_detailed_score(
    indicators: SetIndicator,
):
    history = [
        PatrimonialHistoryDTO(
            snapshot_date=date(2020, 1, 1) + timedelta(days=i),
            total_networth=Decimal(10000 + (i % 7) * 37 + i * 3),
            total_equity=Decimal(0),
            total_fixed=Decimal(0),
            total_cash=Decimal(10000 + (i % 7) * 37 + i * 3),
            total_contribution=Decimal(0),
        )
        for i in range(150)
    ]
    last = rebuild(history, scored=False)[-1]
    values = score_values(last)

    assert values is not None
    assert score_total(values) == build_score(values).total
    assert score_dto(last) is not None
    assert rebuild(history)[-1].score == score_total(values)


def test_a_day_with_the_networth_gone_advances_only_the_calendar_and_the_markets(
    indicators: SetIndicator,
):
    networths = ["10000", "10500", "0", "0", "9000", "9500"]
    history = [
        PatrimonialHistoryDTO(
            snapshot_date=date(2020, 1, 1) + timedelta(days=i),
            total_networth=Decimal(n),
            total_equity=Decimal(0),
            total_fixed=Decimal(0),
            total_cash=Decimal(n),
            total_contribution=Decimal(0),
        )
        for i, n in enumerate(networths)
    ]

    rows = rebuild(history)

    # O dia 2 é a queda a zero e entra como retorno; os dias 3 e 4 partem de patrimônio zero
    assert [r.periods for r in rows] == [0, 1, 2, 3, 4, 5]
    assert [r.returns for r in rows] == [0, 1, 2, 2, 2, 3]
    assert rows[3].quota == rows[2].quota
    assert rows[4].quota == rows[2].quota
    assert rows[3].log_return is None and rows[4].log_return is None
    assert rows[5].returns == 3
