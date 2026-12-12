"""O pregão grava numa transação só: a falha no meio do dia não deixa nada dele no banco, e a retomada o refaz."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest
from sqlalchemy import Engine, text

from backend.core import repository
from backend.core.enum import NewsType
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.simulation.saved_simulation import resume_point
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from tests.test_bots import person, room, rules, started  # noqa: F401

_TABLES_OF_A_MATCH = text(
    "SELECT table_name FROM information_schema.columns "
    "WHERE table_schema = 'public' AND column_name = 'simulation_id' "
    "ORDER BY table_name"
)


def fingerprint(engine: Engine, simulation_id: int) -> dict[str, str | None]:
    """O conteúdo de cada tabela da partida e da linha dela, resumido num hash por tabela."""
    with engine.connect() as connection:
        tables = connection.execute(_TABLES_OF_A_MATCH).scalars().all()
        rows = {
            table: connection.execute(
                text(
                    f"SELECT md5(string_agg(t::text, '|' ORDER BY t::text)) "  # noqa: S608
                    f"FROM {table} t WHERE simulation_id = :id"
                ),
                {"id": simulation_id},
            ).scalar()
            for table in tables
        }
        rows["simulations"] = connection.execute(
            text("SELECT md5(t::text) FROM simulations t WHERE id = :id"),
            {"id": simulation_id},
        ).scalar()
    return rows


def test_a_failure_in_the_middle_of_the_day_leaves_nothing_of_it_and_the_resume_redoes_it(
    room,  # noqa: F811
    market: Engine,
    monkeypatch: pytest.MonkeyPatch,
):
    person("Ana")
    SimulationLoader.create(rules(starting_cash=Decimal(10000)))
    sim = SimulationManager.get_active_simulation()
    for _ in range(3):
        sim.next_tick()
    simulation_id = sim.settings.id
    last_day = sim.get_current_date()
    assert resume_point(simulation_id) == last_day
    before = fingerprint(market, simulation_id)

    sent: list[str] = []
    monkeypatch.setattr(
        RealtimeBrokerManager,
        "get_broker",
        lambda: SimpleNamespace(
            subscribed_clients=lambda _event: set(),
            notify=lambda event, *_args, **_kwargs: sent.append(event),
        ),
    )

    # A conquista é o último passo do pregão: eventos, snapshots e avisos do dia já saíram
    def broken(*_args: object) -> None:
        raise RuntimeError("falha no fim do pregão")

    monkeypatch.setattr(sim, "_unlock_achievements", broken)
    with pytest.raises(RuntimeError):
        sim.next_tick()
    failed_day = sim.get_current_date()

    assert fingerprint(market, simulation_id) == before
    assert resume_point(simulation_id) == last_day
    assert sent == []

    # A retomada parte do último dia gravado e refaz inteiro o dia que falhou
    Simulation(sim.settings, last_day, random_seed=sim._random_seed)
    assert resume_point(simulation_id) == failed_day
    assert fingerprint(market, simulation_id) != before
    assert "simulation_update" in sent


def test_an_extra_that_fails_undoes_only_what_it_wrote_and_the_day_is_saved(
    room,  # noqa: F811
    market: Engine,
    monkeypatch: pytest.MonkeyPatch,
):
    person("Ana")
    SimulationLoader.create(rules(starting_cash=Decimal(10000)))
    sim = SimulationManager.get_active_simulation()
    simulation_id = sim.settings.id

    def broken_newsroom(today: date, _stocks: object) -> None:
        repository.news.create(
            simulation_id,
            today,
            next(iter(NewsType)),
            "Manchete desfeita",
            None,
            [],
            [],
        )
        raise RuntimeError("falha no noticiário")

    monkeypatch.setattr(sim, "_newsroom", SimpleNamespace(on_tick=broken_newsroom))
    sim.next_tick()

    assert resume_point(simulation_id) == sim.get_current_date()
    with market.connect() as connection:
        assert not connection.execute(
            text("SELECT count(*) FROM news WHERE headline = 'Manchete desfeita'")
        ).scalar()
