"""Rodada de muitos futuros: um backtest por futuro sorteado, ao lado do 100% CDI, apagado ao fim."""

from __future__ import annotations

import threading
import time
import uuid
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import pandas as pd
import pytest
from pydantic import ValidationError
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.dto.backtest import BacktestParticipantDTO
from backend.core.dto.generated_future import FutureParamsDTO
from backend.core.dto.monte_carlo import (
    MAX_ROUND_PARTICIPANTS,
    NEW_SEED_FLOOR,
    MonteCarloConfigDTO,
)
from backend.core.dto.simulation import GOVERNMENT_MIN_YEARS
from backend.core.enum import (
    BacktestPriceImpact,
    DataOrigin,
    IndicatorSeries,
    StateCompanySize,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.models.models import (
    EconomicIndicatorHistory,
    Simulations,
    Snapshots,
    StockCorporateEvent,
    StockPriceHistory,
)
from backend.core.player_colors import PLAYER_COLORS
from backend.core.repository import series_version
from backend.core.repository.generated_swap import played_periods
from backend.core.repository.memory_future import stored_value
from backend.core.repository.series_version import (
    forget_in_memory,
    keep_in_memory,
    seen_by,
    series_view,
)
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.backtest import monte_carlo
from backend.features.backtest import monte_carlo_service as service
from backend.features.backtest.fund_managers import FUND_MANAGERS, preset_of
from backend.features.backtest.state_companies import FOUNDED_LEVERS
from backend.features.import_data import future
from backend.features.simulation.simulation import Simulation
from tests.fakes import open_players, simulation_settings
from tests.test_backtest import (  # noqa: F401
    Events,
    events,
    names,
    participant,
    wait_released,
)
from tests.test_simulation_loader import started  # noqa: F401

TIMEOUT = 120
COMMON_UNTIL = date(2005, 6, 30)
SERIES = (StockPriceHistory, EconomicIndicatorHistory, StockCorporateEvent)


def two_participants() -> list[BacktestParticipantDTO]:
    return [
        participant("Comprar e segurar", "chart-1"),
        participant("Grafista", "chart-2", "moving_average_cross"),
    ]


def plan_of(
    seed_start: int = 1,
    count: int = 1,
    participants: list[BacktestParticipantDTO] | None = None,
    **changes: object,
) -> monte_carlo.RoundPlan:
    options = {
        "years": 1,
        "price_impact": BacktestPriceImpact.OFF,
        "starting_cash": Decimal(10000),
        "monthly_contribution": Decimal(500),
        **changes,
    }
    return monte_carlo.build_plan(
        participants or two_participants(),
        seed_start=seed_start,
        future_count=count,
        **options,
    )


def count_rows(engine: Engine, *, own: bool | None = None) -> list[int]:
    """Quantas linhas há em cada tabela de série: todas, ou só as de partida (`own`), ou só as comuns."""
    counts = []
    with Session(engine) as session:
        for model in SERIES:
            query = select(func.count()).select_from(model)
            if own is True:
                query = query.where(model.simulation_id.is_not(None))
            if own is False:
                query = query.where(model.simulation_id.is_(None))
            counts.append(session.scalar(query) or 0)
    return counts


def count_simulations(engine: Engine) -> int:
    with Session(engine) as session:
        return session.scalar(select(func.count()).select_from(Simulations)) or 0


@pytest.fixture(autouse=True)
def fresh_draft_marks(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cada teste tem o próprio banco, com os ids recomeçando: o futuro em memória por versão também recomeça."""
    monkeypatch.setattr(series_version, "_in_memory", {})


@pytest.fixture(autouse=True)
def no_last_round(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cada teste começa sem rodada iniciada na sala."""
    monkeypatch.setattr(service, "_last_config", None)


@pytest.fixture
def local_round(monkeypatch: pytest.MonkeyPatch) -> None:
    """A rodada pelo serviço corre neste processo."""
    # Os processos da rodada têm teste próprio, com o banco de teste passado a eles
    monkeypatch.setattr(monte_carlo, "round_processes", lambda _count, _chosen=None: 1)


def test_the_same_seed_with_the_same_setup_gives_the_same_result(events):  # noqa: F811
    first = monte_carlo.run(plan_of(seed_start=7), threading.Event())
    second = monte_carlo.run(plan_of(seed_start=7), threading.Event())
    other = monte_carlo.run(plan_of(seed_start=8), threading.Event())

    assert first == second
    assert first != other


def test_the_temperature_of_the_plan_reaches_the_generator(events):  # noqa: F811
    generator = future.get_generator()
    until = plan_of().end_date

    calm = future.round_rows(generator, 3, until, 0.5)
    hot = future.round_rows(generator, 3, until, 1.5)

    assert calm != hot
    assert future.round_rows(generator, 3, until) == future.round_rows(
        generator, 3, until, 1.0
    )
    assert plan_of().temperature == future.ROUND_TEMPERATURE
    assert plan_of(temperature=0.5).temperature == 0.5


def test_each_future_of_the_round_is_generated_with_the_temperature_of_the_plan(
    events,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    asked: list[tuple[int, float]] = []

    def record(_generator, seed, _until, temperature=future.ROUND_TEMPERATURE):
        asked.append((seed, temperature))
        raise monte_carlo.RoundCancelledError

    monkeypatch.setattr(future, "round_rows", record)

    for plan in (plan_of(seed_start=5, temperature=1.5), plan_of(seed_start=6)):
        with pytest.raises(monte_carlo.RoundCancelledError):
            monte_carlo.run(plan, threading.Event())

    assert asked == [(5, 1.5), (6, future.ROUND_TEMPERATURE)]


@pytest.mark.parametrize("temperature", [-0.1, 3.1])
def test_a_temperature_outside_the_generator_range_is_refused(
    events,  # noqa: F811
    temperature: float,
):
    with pytest.raises(UnprocessableEntityError):
        plan_of(temperature=temperature)


def test_the_geometric_mean_of_the_ratios_compounds_the_futures():
    ratios = [Decimal("4.0"), Decimal("0.25")]

    assert monte_carlo.geometric_mean_ratio_of(ratios) == pytest.approx(1.0)
    assert monte_carlo.median_ratio_of(ratios) == pytest.approx(2.125)


def test_a_ratio_below_the_floor_counts_as_the_floor_in_the_geometric_mean():
    floor = monte_carlo.RATIO_FLOOR

    assert monte_carlo.geometric_mean_ratio_of(
        [Decimal(0), Decimal(1)]
    ) == pytest.approx(floor**0.5)
    # Patrimônio negativo (alavancagem) entra como o piso, e não como erro do logaritmo
    assert monte_carlo.geometric_mean_ratio_of([Decimal("-3"), Decimal("-3")]) == (
        pytest.approx(floor)
    )


def test_the_draft_round_records_no_daily_state_and_writes_no_snapshot_rows(
    events,  # noqa: F811
    market: Engine,
    monkeypatch: pytest.MonkeyPatch,
):
    stored: list[int] = []
    daily_stats = Simulation._daily_stats
    monkeypatch.setattr(
        Simulation,
        "_daily_stats",
        lambda self, snapshots: (
            stored.append(len(snapshots)) or daily_stats(self, snapshots)
        ),
    )

    outcomes = monte_carlo.run(plan_of(), threading.Event())

    assert outcomes[0].groups[0].net_worths
    assert stored == []
    with Session(market) as session:
        assert session.scalar(select(func.count()).select_from(Snapshots)) == 0


@pytest.mark.parametrize(
    ("cores", "futures", "expected"),
    [(24, 30, 6), (24, 3, 3), (6, 30, 4), (3, 30, 1), (2, 30, 1), (None, 30, 1)],
)
def test_the_round_processes_leave_two_cores_free_and_never_exceed_the_futures(
    monkeypatch: pytest.MonkeyPatch, cores: int | None, futures: int, expected: int
):
    monkeypatch.setattr(monte_carlo.os, "cpu_count", lambda: cores)

    assert monte_carlo.round_processes(futures) == expected


@pytest.mark.parametrize(
    ("chosen", "futures", "expected"),
    [(1, 30, 1), (12, 30, 12), (24, 30, 24), (12, 10, 10), (None, 30, 6)],
)
def test_the_chosen_processes_replace_the_automatic_ones_but_never_exceed_the_futures(
    monkeypatch: pytest.MonkeyPatch, chosen: int | None, futures: int, expected: int
):
    monkeypatch.setattr(monte_carlo.os, "cpu_count", lambda: 24)

    assert monte_carlo.round_processes(futures, chosen) == expected


@pytest.mark.parametrize("chosen", [0, -1])
def test_the_configuration_refuses_processes_below_one(chosen: int):
    with pytest.raises(ValidationError):
        round_config(processes=chosen)


def test_the_processes_go_from_one_to_the_cores_of_the_computer(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(monte_carlo.os, "cpu_count", lambda: 8)

    monte_carlo.check_processes(None)
    monte_carlo.check_processes(1)
    monte_carlo.check_processes(8)
    with pytest.raises(UnprocessableEntityError):
        monte_carlo.check_processes(9)


def test_a_round_with_more_processes_than_cores_is_refused_and_frees_the_engine(
    events,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(monte_carlo.os, "cpu_count", lambda: 4)

    with pytest.raises(UnprocessableEntityError):
        service.start(round_config(processes=5))

    assert service.status().progress is None
    assert not SimulationManager.is_engine_reserved()


def test_the_setup_hands_the_cores_the_memory_and_the_memory_per_process(
    market: Engine,
):
    setup = service.setup()

    assert setup.cores == monte_carlo.core_count()
    assert setup.auto_processes == monte_carlo.auto_processes()
    assert setup.total_memory_mb == monte_carlo.total_memory_mb() > 0
    assert setup.process_memory_base_mb == monte_carlo.PROCESS_MEMORY_BASE_MB


@pytest.fixture
def worker_database(market: Engine, monkeypatch: pytest.MonkeyPatch) -> None:
    """Os processos da rodada abrem o banco de teste, o mesmo que o pai usa."""
    url = market.url.render_as_string(hide_password=False)
    monkeypatch.setattr(monte_carlo, "resolve_database_url", lambda: url)


def test_the_processes_give_the_same_outcomes_as_one_process_and_report_each_future(
    events,  # noqa: F811
    market: Engine,
    worker_database,
):
    plan = plan_of(seed_start=3, count=3)
    reported: list[tuple[int, int]] = []

    alone = monte_carlo.run(plan, threading.Event())
    together = monte_carlo.run(
        plan,
        threading.Event(),
        lambda done, outcome: reported.append((done, outcome.seed)),
        processes=2,
    )

    assert together == alone
    assert [done for done, _ in reported] == [1, 2, 3]
    assert sorted(seed for _, seed in reported) == [3, 4, 5]
    assert monte_carlo.consolidate(plan, together) == monte_carlo.consolidate(
        plan, alone
    )
    assert count_simulations(market) == 0
    assert count_rows(market, own=True) == [0, 0, 0]


def test_cancelling_a_round_in_processes_leaves_no_draft_behind(
    events,  # noqa: F811
    market: Engine,
    worker_database,
):
    cancel = threading.Event()

    def cancel_when_a_draft_exists() -> None:
        deadline = time.monotonic() + TIMEOUT
        while count_simulations(market) == 0 and time.monotonic() < deadline:
            time.sleep(0.05)
        cancel.set()

    watcher = threading.Thread(target=cancel_when_a_draft_exists)
    watcher.start()
    with pytest.raises(monte_carlo.RoundCancelledError):
        monte_carlo.run(plan_of(count=4), cancel, processes=2)
    watcher.join()

    assert count_simulations(market) == 0
    assert count_rows(market, own=True) == [0, 0, 0]


def test_the_round_leaves_no_draft_series_or_match_and_the_common_data_intact(
    events,  # noqa: F811
    market: Engine,
):
    saved = repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": "Partida salva"})
    )
    common_before = count_rows(market, own=False)
    matches_before = count_simulations(market)

    monte_carlo.run(plan_of(count=2), threading.Event())

    assert count_rows(market, own=True) == [0, 0, 0]
    assert count_rows(market, own=False) == common_before
    assert count_simulations(market) == matches_before
    saved_match = repository.simulation.get_simulation(saved)
    assert saved_match is not None and saved_match.name == "Partida salva"
    assert [s.name for s in repository.simulation.list_simulations()] == [
        "Partida salva"
    ]
    assert not SimulationManager.has_backtest()


@pytest.fixture
def draft_in_memory(market: Engine, monkeypatch: pytest.MonkeyPatch):
    """
    O futuro da semente 3 gravado na série comum e o mesmo futuro na memória de um rascunho:
    devolve o rascunho e uma partida comum que lê o futuro do banco.
    """
    monkeypatch.setattr(future, "notify", lambda _event, _payload: None)
    params = FutureParamsDTO(
        until=COMMON_UNTIL,
        seed=3,
        temperature=1,
        inflation_level=0,
        surge_frequency=0,
        surge_intensity=6,
    )
    future.record(params)
    draft = repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": "rf-rascunho"}),
        is_backtest=True,
        is_draft=True,
    )
    common = repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": "Comum"}), is_backtest=True
    )
    rows = future.round_rows(future.get_generator(), params.seed, params.until)
    keep_in_memory(draft, repository.generated_future.in_memory(rows))
    yield draft, common
    forget_in_memory(draft)


def test_the_draft_sees_the_real_common_data_and_never_the_common_generated_future(
    events,  # noqa: F811
    market: Engine,
    draft_in_memory: tuple[int, int],
):
    draft, common = draft_in_memory

    with Session(market) as session:
        for model in (StockPriceHistory, EconomicIndicatorHistory):
            generated = session.scalar(
                select(func.count())
                .select_from(model)
                .where(
                    model.simulation_id.is_(None),
                    model.origin == DataOrigin.GENERATED.value,
                )
            )
            real = session.scalar(
                select(func.count())
                .select_from(model)
                .where(
                    model.simulation_id.is_(None),
                    model.origin == DataOrigin.REAL.value,
                )
            )
            stored_by_draft, _ = series_view(model, draft)
            seen_by_common = session.scalar(
                select(func.count()).select_from(model).where(seen_by(model, common))
            )
            assert generated is not None and real is not None
            assert (
                session.scalar(
                    select(func.count()).select_from(model).where(stored_by_draft)
                )
                == real
            )
            assert seen_by_common == real + generated


def test_a_draft_future_in_memory_refuses_the_database_filter(
    events,  # noqa: F811
    draft_in_memory: tuple[int, int],
):
    draft, _ = draft_in_memory

    with pytest.raises(ValueError, match="StockPriceHistory"):
        seen_by(StockPriceHistory, draft)


def test_the_draft_reads_the_future_from_memory_as_the_common_series_reads_it_from_the_database(
    events,  # noqa: F811
    draft_in_memory: tuple[int, int],
):
    draft, common = draft_in_memory
    real_end = repository.achievements.real_market_end(common)
    assert real_end is not None
    start, today = real_end - timedelta(days=10), real_end + timedelta(days=90)
    tickers = [
        bar.stock.ticker for bar in repository.stock.get_price_carry(common, today)
    ][:8]
    days = [real_end + timedelta(days=offset) for offset in (3, 20, 60, 90)]
    ticker = tickers[0]
    stock = repository.stock.get_by_ticker(ticker)
    assert stock is not None

    def read(sim: int) -> list[Any]:
        stock_repo = repository.stock
        return [
            stock_repo.get_price_bars(sim, start, COMMON_UNTIL),
            stock_repo.get_price_carry(sim, today),
            stock_repo.get_price_carry(sim, real_end + timedelta(days=1)),
            stock_repo.get_recent_closes(today, 20, simulation_id=sim),
            stock_repo.get_recent_closes(real_end, 20, simulation_id=sim),
            stock_repo.get_price_frame(tickers, today, sim),
            stock_repo.get_most_traded(today, 10, 5, sim),
            stock_repo.get_closes_between(tickers, start, today, sim),
            stock_repo.get_highs_lows_between(tickers, start, today, sim),
            stock_repo.get_closes_on(today, sim),
            stock_repo.get_closes_on(real_end, sim),
            stock_repo.get_average_volume(ticker, today, 10, sim),
            stock_repo.get_average_volumes(ticker, days, 10, sim),
            stock_repo.get_stock_details(ticker, today, sim),
            repository.corporate_event.get_all(sim),
            repository.corporate_event.get_for_stock(stock.id, today, sim),
            repository.achievements.real_market_end(sim),
            *(
                repository.economic._load_history(series, sim)
                for series in IndicatorSeries
            ),
        ]

    from_memory, from_database = read(draft), read(common)

    # O futuro está na leitura: o carry de `today` traz pregões depois do último real
    assert tickers
    assert any(bar.price_date > real_end for bar in from_memory[1])

    for memory_result, database_result in zip(from_memory, from_database, strict=True):
        if isinstance(memory_result, dict) and all(
            isinstance(value, pd.DataFrame) for value in memory_result.values()
        ):
            assert memory_result.keys() == database_result.keys()
            for name, frame in memory_result.items():
                pd.testing.assert_frame_equal(frame, database_result[name])
        else:
            assert memory_result == database_result


def test_the_indicator_and_the_event_in_memory_keep_the_eight_places_of_the_column():
    assert stored_value(Decimal("0.123456785")) == Decimal("0.12345679")
    assert stored_value(Decimal("-0.123456785")) == Decimal("-0.12345679")
    assert stored_value(Decimal("0.123456784")) == Decimal("0.12345678")


def test_the_cdi_enters_alone_and_takes_a_seat(market: Engine):
    eleven = [participant(f"P{i}", PLAYER_COLORS[i]) for i in range(11)]

    plan = plan_of(participants=eleven)

    assert len(plan.groups) == 1
    assert len(plan.groups[0]) == MAX_ROUND_PARTICIPANTS + 1
    last, bot = plan.groups[0][-1]
    assert last.nickname == "100% CDI"
    assert bot.strategy_key == "fixed_income"
    assert [p.nickname for p, _ in plan.groups[0][:-1]] == [p.nickname for p in eleven]

    twelve = [participant(f"P{i}", PLAYER_COLORS[i]) for i in range(12)]
    with pytest.raises(UnprocessableEntityError):
        plan_of(participants=twelve, group_size=12)
    with pytest.raises(ValidationError):
        MonteCarloConfigDTO(
            name="Rodada",
            years=1,
            future_count=10,
            new_futures=False,
            starting_cash=Decimal(1000),
            monthly_contribution=Decimal(0),
            price_impact=BacktestPriceImpact.OFF,
            participants=twelve,
        )


def test_more_participants_than_a_group_split_into_matches_of_the_same_future(
    market: Engine,
):
    many = [participant(f"P{i}", "") for i in range(14)]

    plan = plan_of(participants=many)

    assert [len(group) for group in plan.groups] == [12, 4]
    assert all(group[-1][0].nickname == "100% CDI" for group in plan.groups)


def test_the_consolidation_matches_a_hand_calculation():
    grouped = SimpleNamespace(
        groups=[
            [
                (participant("A", "chart-1"), None),
                (participant("B", "chart-2"), None),
                (participant("100% CDI", "chart-3", "fixed_income"), None),
            ]
        ]
    )
    # Patrimônio final de A, B e do CDI em quatro futuros
    table = [
        (Decimal(120), Decimal(90), Decimal(100)),
        (Decimal(80), Decimal(110), Decimal(100)),
        (Decimal(150), Decimal(100), Decimal(100)),
        (Decimal(110), Decimal(50), Decimal(100)),
    ]
    outcomes = [
        monte_carlo.FutureOutcome(
            seed=index + 1,
            groups=[monte_carlo.GroupOutcome(Decimal(100), list(row))],
        )
        for index, row in enumerate(table)
    ]

    a, b, cdi = monte_carlo.consolidate(grouped, outcomes)  # type: ignore[arg-type]

    # A: razões 1,2 0,8 1,5 1,1 -> ganhou 3 de 4; mediana (1,1 + 1,2) / 2
    assert (a.nickname, a.wins, a.futures) == ("A", 3, 4)
    assert a.median_ratio == pytest.approx(1.15)
    assert (a.worst.net_worth, a.median.net_worth, a.best.net_worth) == (
        Decimal(80),
        Decimal(115),
        Decimal(150),
    )
    # Retorno sobre o aportado: 80 sobre 100 aportados é -20%
    assert a.worst.return_on_contributed == pytest.approx(-0.2)
    assert a.best.return_on_contributed == pytest.approx(0.5)
    # B: razões 0,9 1,1 1,0 0,5 -> 1,0 não é vitória
    assert (b.wins, b.median_ratio) == (1, pytest.approx(0.95))
    assert (b.worst.net_worth, b.best.net_worth) == (Decimal(50), Decimal(110))
    # O 100% CDI é a régua e vem por último
    assert cdi.is_reference
    assert cdi.wins is None
    assert cdi.median_ratio is None
    assert cdi.median.net_worth == Decimal(100)


def ten_futures() -> tuple[Any, list[monte_carlo.FutureOutcome]]:
    """Um plano de dois participantes mais o 100% CDI e dez futuros já jogados, sem rodar o motor."""
    plan = SimpleNamespace(
        groups=[
            [
                (participant("A", "chart-1"), None),
                (participant("B", "chart-2"), None),
                (participant("100% CDI", "chart-3", "fixed_income"), None),
            ]
        ]
    )
    outcomes = [
        monte_carlo.FutureOutcome(
            seed=index + 1,
            groups=[
                monte_carlo.GroupOutcome(
                    Decimal(100),
                    [Decimal(80 + index * 7), Decimal(130 - index * 5), Decimal(100)],
                )
            ],
        )
        for index in range(10)
    ]
    return plan, outcomes


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def progress_notices(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    sent: list[dict[str, Any]] = []
    monkeypatch.setattr(
        service, "notify", lambda event, payload: sent.append({event: payload})
    )
    return sent


def test_the_partial_of_five_futures_is_the_consolidation_of_those_five(
    progress_notices: list[dict[str, Any]],
):
    plan, outcomes = ten_futures()
    clock = FakeClock()
    current = service._Round(round_config(), plan, clock)

    for index, outcome in enumerate(outcomes[:5]):
        clock.now += service.PARTIAL_INTERVAL
        current.finished(index + 1, outcome)

    progress = current.progress()
    assert progress.done_futures == 5
    assert progress.partial == monte_carlo.consolidate(plan, outcomes[:5])
    assert progress.partial is not None
    assert {row.futures for row in progress.partial} == {5}


def test_the_progress_notice_carries_the_partial_only_from_three_futures(
    progress_notices: list[dict[str, Any]],
):
    plan, outcomes = ten_futures()
    clock = FakeClock()
    current = service._Round(round_config(), plan, clock)

    for index, outcome in enumerate(outcomes[:4]):
        clock.now += service.PARTIAL_INTERVAL
        current.finished(index + 1, outcome)

    partials = [
        notice["monte_carlo_progress"]["partial"] for notice in progress_notices
    ]
    assert [partial is None for partial in partials] == [True, True, False, False]
    assert [row["futures"] for row in partials[2]] == [3, 3, 3]
    assert [row["futures"] for row in partials[3]] == [4, 4, 4]


def test_the_partial_is_held_for_a_second_and_the_next_notice_carries_the_latest_futures(
    progress_notices: list[dict[str, Any]],
):
    plan, outcomes = ten_futures()
    clock = FakeClock()
    current = service._Round(round_config(), plan, clock)

    for index in range(4):
        current.finished(index + 1, outcomes[index])
    # Os quatro chegaram no mesmo instante: só o primeiro avisou
    assert len(progress_notices) == 1
    assert current.progress().done_futures == 4

    clock.now += 0.5
    current.finished(5, outcomes[4])
    assert len(progress_notices) == 1

    clock.now += 0.5
    current.finished(6, outcomes[5])
    assert len(progress_notices) == 2
    notice = progress_notices[1]["monte_carlo_progress"]
    assert notice["done_futures"] == 6
    assert notice["partial"] == [
        row.to_json() for row in monte_carlo.consolidate(plan, outcomes[:6])
    ]


def test_the_status_of_a_round_in_progress_carries_the_partial(
    progress_notices: list[dict[str, Any]],
    monkeypatch: pytest.MonkeyPatch,
):
    plan, outcomes = ten_futures()
    clock = FakeClock()
    current = service._Round(round_config(), plan, clock)
    for index in range(3):
        clock.now += service.PARTIAL_INTERVAL
        current.finished(index + 1, outcomes[index])
    monkeypatch.setattr(service, "_current", current)

    progress = service.status().progress

    assert progress is not None
    assert progress.partial == monte_carlo.consolidate(plan, outcomes[:3])


def test_new_futures_use_a_block_of_seeds_no_saved_round_used():
    taken = [(NEW_SEED_FLOOR, 50), (NEW_SEED_FLOOR + 50, 20)]

    for _ in range(20):
        start = monte_carlo.pick_seed_start(30, taken)
        assert start >= NEW_SEED_FLOOR
        assert all(start + 30 <= used or used + count <= start for used, count in taken)
    assert monte_carlo.seed_start_of(False, 50) == 1


def test_a_draft_match_is_not_a_played_period(market: Engine):
    def with_snapshot(name: str, *, draft: bool) -> int:
        simulation_id = repository.simulation.create_simulation(
            simulation_settings().model_copy(
                update={"name": name, "start_date": date(2020, 1, 1)}
            ),
            is_draft=draft,
        )
        user = repository.user.create_user(uuid.uuid4(), f"J{uuid.uuid4().hex[:6]}")
        player_id = open_players(simulation_id, [user.id])[user.id]
        with Session(market) as session:
            session.add(
                Snapshots(
                    simulation_id=simulation_id,
                    player_id=player_id,
                    snapshot_date=date(2020, 2, 3),
                    total_fixed=Decimal(0),
                    total_cash=Decimal(0),
                    total_contribution=Decimal(0),
                    total_debt=Decimal(0),
                )
            )
            session.commit()
        return simulation_id

    kept = with_snapshot("Salva", draft=False)
    with_snapshot("rf-rascunho", draft=True)

    with Session(market) as session:
        assert [period[0] for period in played_periods(session)] == [kept]
    assert [s.name for s in repository.simulation.list_simulations()] == ["Salva"]


def test_the_years_follow_the_generator_horizon_not_the_common_coverage(
    market: Engine,
):
    limit = monte_carlo.max_years()

    # Sem futuro comum gravado, qualquer prazo até o horizonte do gerador vale
    assert limit >= 1
    assert repository.generated_future.get() is None
    assert plan_of(years=limit).end_date > plan_of(years=1).end_date
    with pytest.raises(UnprocessableEntityError):
        plan_of(years=limit + 1)
    with pytest.raises(UnprocessableEntityError):
        plan_of(years=0)
    assert plan_of().start_date == future.round_start(future.get_generator())


def round_config(**changes: object) -> MonteCarloConfigDTO:
    base = {
        "name": "Rodada de teste",
        "years": 1,
        "future_count": 10,
        "new_futures": False,
        "starting_cash": Decimal(10000),
        "monthly_contribution": Decimal(500),
        "price_impact": BacktestPriceImpact.OFF,
        "participants": two_participants(),
    }
    return MonteCarloConfigDTO.model_validate({**base, **changes})


def wait_round_ended(events: Events) -> dict:  # noqa: F811
    deadline = time.monotonic() + TIMEOUT
    while "monte_carlo_ended" not in names(events):
        assert time.monotonic() < deadline, "a rodada não avisou o fim"
        time.sleep(0.05)
    return next(payload for event, payload in events if event == "monte_carlo_ended")


def test_a_cancelled_round_saves_nothing_and_leaves_no_draft(
    events,  # noqa: F811
    market: Engine,
    local_round,
):
    matches_before = count_simulations(market)

    service.start(round_config())
    deadline = time.monotonic() + TIMEOUT
    while count_simulations(market) == matches_before:
        assert time.monotonic() < deadline, "o futuro não começou"
        time.sleep(0.05)
    service.cancel()
    ended = wait_round_ended(events)

    assert ended["reason"] == "cancelled"
    assert repository.monte_carlo.list_runs() == []
    assert count_simulations(market) == matches_before
    assert count_rows(market, own=True) == [0, 0, 0]
    assert service.status().progress is None
    assert not SimulationManager.is_engine_reserved()


def test_the_setup_after_a_cancelled_round_carries_the_cancelled_configuration(
    events,  # noqa: F811
    market: Engine,
    local_round,
):
    config = round_config(
        name="Cancelada",
        new_futures=True,
        price_impact=BacktestPriceImpact.REALISTIC,
        processes=1,
    )
    assert service.setup().config is None
    matches_before = count_simulations(market)

    service.start(config)
    deadline = time.monotonic() + TIMEOUT
    while count_simulations(market) == matches_before:
        assert time.monotonic() < deadline, "o futuro não começou"
        time.sleep(0.05)
    service.cancel()
    wait_round_ended(events)

    assert repository.monte_carlo.list_runs() == []
    assert service.setup().config == config


def test_a_saved_round_hands_back_its_whole_configuration(market: Engine):
    config = round_config(
        name="Salva",
        future_count=12,
        new_futures=True,
        price_impact=BacktestPriceImpact.REALISTIC,
        starting_cash=Decimal("25000.50"),
        monthly_contribution=Decimal("750"),
    )
    saved = repository.monte_carlo.save(
        config, NEW_SEED_FLOOR + 5, [], datetime.now(UTC)
    )
    other = repository.monte_carlo.save(
        round_config(name="Outra", years=2), 1, [], datetime.now(UTC)
    )

    assert service.setup(saved.id).config == config
    assert service.setup(other.id).config == round_config(name="Outra", years=2)
    with pytest.raises(NotFoundError):
        service.setup(saved.id + other.id + 1)


def test_a_finished_round_is_saved_and_can_be_deleted(
    events,  # noqa: F811
    market: Engine,
    local_round,
):
    # Dois futuros bastam; o mínimo de 10 vale na entrada da rota, não na rodada
    config = round_config().model_copy(update={"future_count": 2})
    plan = monte_carlo.build_plan(
        config.participants,
        years=config.years,
        seed_start=1,
        future_count=2,
        price_impact=config.price_impact,
        starting_cash=config.starting_cash,
        monthly_contribution=config.monthly_contribution,
    )
    outcomes = monte_carlo.run(plan, threading.Event())
    summary = monte_carlo.consolidate(plan, outcomes)

    saved = repository.monte_carlo.save(
        config, plan.seed_start, summary, datetime.now(UTC)
    )

    assert [row.nickname for row in saved.summary] == [
        "Comprar e segurar",
        "Grafista",
        "100% CDI",
    ]
    assert saved.future_count == 2
    assert saved.new_futures is False
    assert repository.monte_carlo.get(saved.id) == saved
    assert [row.id for row in repository.monte_carlo.list_runs()] == [saved.id]
    service.delete_run(saved.id)
    assert repository.monte_carlo.list_runs() == []
    with pytest.raises(NotFoundError):
        service.delete_run(saved.id)


def test_a_round_does_not_start_beside_a_match_in_progress(
    events,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(SimulationManager, "reserve_engine", lambda: False)

    with pytest.raises(ConflictError):
        service.start(round_config())


@pytest.fixture
def seen_at_drop(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """O que a partida de rascunho tinha quando a rodada a apagou: uma entrada por partida jogada."""
    held: list[Simulation] = []
    seen: list[dict[str, Any]] = []
    register = SimulationManager.register_simulation.__func__

    def remember(cls, sim, *args, **kwargs):
        held.append(sim)
        return register(cls, sim, *args, **kwargs)

    drop = monte_carlo._drop

    def look_then_drop(simulation_id: int) -> None:
        sim = held[-1]
        funds = sim._funds.funds() if sim._funds is not None else []
        by_client = {f.account.client_id: f for f in funds}
        seen.append(
            {
                "settings": sim.settings,
                "has_government": sim._government is not None,
                "state_companies": (
                    sim._government.state_companies().companies()
                    if sim._government is not None
                    else []
                ),
                "maker_tickers": set(sim._engine.broker.maker_accounts),
                "funds": [f.ticker for f in funds],
                "fund_strategies": {
                    by_client[a.account.client_id].ticker: a.cls.key
                    for a in sim._strategies._active.values()
                    if a.account.client_id in by_client
                },
                "quotas_held": {
                    p.nickname: {
                        ticker
                        for ticker, position in sim._engine.broker.get_positions(
                            p.client_id
                        ).items()
                        if position.size != 0 and ticker in {f.ticker for f in funds}
                    }
                    for p in sim._participants()
                },
            }
        )
        drop(simulation_id)

    monkeypatch.setattr(SimulationManager, "register_simulation", classmethod(remember))
    monkeypatch.setattr(monte_carlo, "_drop", look_then_drop)
    return seen


def expansion_participants() -> list[BacktestParticipantDTO]:
    return [
        participant("Cotas", "chart-1", "fund_quotas"),
        participant("Comprar e segurar", "chart-2"),
    ]


def test_the_round_keeps_the_expansions_off_unless_asked(
    events,  # noqa: F811
    seen_at_drop: list[dict[str, Any]],
):
    plan = plan_of()

    outcomes = monte_carlo.run(plan, threading.Event())

    assert plan.expansions is False
    assert seen_at_drop[0]["settings"].government_enabled is False
    assert seen_at_drop[0]["settings"].funds_enabled is False
    assert seen_at_drop[0]["has_government"] is False
    assert seen_at_drop[0]["funds"] == []
    assert seen_at_drop[0]["state_companies"] == []
    assert len(outcomes[0].groups[0].net_worths) == len(two_participants()) + 1


@pytest.mark.slow
def test_a_round_with_expansions_opens_the_government_and_the_three_manager_funds(
    events,  # noqa: F811
    seen_at_drop: list[dict[str, Any]],
):
    plan = plan_of(
        participants=expansion_participants(),
        years=GOVERNMENT_MIN_YEARS,
        expansions=True,
    )

    outcomes = monte_carlo.run(plan, threading.Event())

    seen = seen_at_drop[0]
    assert seen["settings"].government_enabled and seen["settings"].funds_enabled
    assert seen["has_government"]
    assert seen["funds"] == [manager.ticker for manager in FUND_MANAGERS]
    assert seen["fund_strategies"] == {
        manager.ticker: preset_of(manager).strategy_key for manager in FUND_MANAGERS
    }
    # Os gestores jogam mas não entram no resultado: os participantes mais o 100% CDI
    assert len(outcomes[0].groups[0].net_worths) == len(expansion_participants()) + 1


@pytest.mark.slow
def test_a_round_with_expansions_founds_two_state_companies_on_the_first_session(
    events,  # noqa: F811
    seen_at_drop: list[dict[str, Any]],
):
    plan = plan_of(
        participants=expansion_participants(),
        years=GOVERNMENT_MIN_YEARS,
        expansions=True,
    )

    monte_carlo.run(plan, threading.Event())

    founded = seen_at_drop[0]["state_companies"]
    assert [(c.lever, c.size) for c in founded] == [
        (lever, StateCompanySize.MEDIUM) for lever in FOUNDED_LEVERS
    ]
    assert [c.founded_on for c in founded] == [plan.start_date] * len(founded)
    assert {c.ticker for c in founded} <= seen_at_drop[0]["maker_tickers"]


@pytest.mark.slow
def test_the_same_seed_founds_the_same_state_companies(
    events,  # noqa: F811
    seen_at_drop: list[dict[str, Any]],
):
    plan = plan_of(
        participants=expansion_participants(),
        years=GOVERNMENT_MIN_YEARS,
        expansions=True,
    )

    monte_carlo.run(plan, threading.Event())
    monte_carlo.run(plan, threading.Event())

    first, second = (
        [(c.ticker, c.lever) for c in seen["state_companies"]] for seen in seen_at_drop
    )
    assert first == second


@pytest.mark.slow
def test_the_fund_quotas_bot_ends_holding_quotas_of_the_manager_funds(
    events,  # noqa: F811
    seen_at_drop: list[dict[str, Any]],
):
    plan = plan_of(
        participants=expansion_participants(),
        years=GOVERNMENT_MIN_YEARS,
        expansions=True,
    )

    monte_carlo.run(plan, threading.Event())

    held = seen_at_drop[0]["quotas_held"]
    assert held["Cotas"]
    assert held["Cotas"] <= {manager.ticker for manager in FUND_MANAGERS}
    assert held["Comprar e segurar"] == set()


def test_a_round_with_expansions_needs_the_years_of_the_government(
    events,  # noqa: F811
):
    with pytest.raises(UnprocessableEntityError):
        plan_of(years=GOVERNMENT_MIN_YEARS - 1, expansions=True)

    assert plan_of(years=GOVERNMENT_MIN_YEARS, expansions=True).expansions is True


def test_a_group_with_expansions_leaves_three_seats_to_the_managers(market: Engine):
    limit = monte_carlo.max_group_size(True)
    many = [participant(f"P{i}", "") for i in range(limit + 1)]

    plan = plan_of(participants=many, years=GOVERNMENT_MIN_YEARS, expansions=True)

    assert limit == MAX_ROUND_PARTICIPANTS - len(FUND_MANAGERS)
    assert [len(group) for group in plan.groups] == [limit + 1, 2]
    with pytest.raises(UnprocessableEntityError):
        plan_of(
            participants=many,
            years=GOVERNMENT_MIN_YEARS,
            expansions=True,
            group_size=limit + 1,
        )
