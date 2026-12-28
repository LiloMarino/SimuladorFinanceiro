"""A empresa da calibração anda 10 anos com a conta do mês fechando a cada mês."""

from __future__ import annotations

from backend.core.enum import CompanySector
from scripts.company_prototype import (
    BOT_STYLES,
    CAREFUL,
    POLICIES,
    TRIO_ROOM,
    YEARS,
    recessions_survived,
    simulate,
    simulate_bots,
    simulate_pair,
    synthetic_future,
)


def test_careful_company_runs_ten_years() -> None:
    future = synthetic_future(1, "ajuste")
    run = simulate(CompanySector.RETAIL, POLICIES[CAREFUL], future)
    assert len(run.roe) == YEARS
    assert run.wealth > 0


def test_synthetic_future_repeats_with_the_seed() -> None:
    assert synthetic_future(7, "ajuste") == synthetic_future(7, "ajuste")
    assert synthetic_future(7, "ajuste") != synthetic_future(8, "ajuste")


def test_contract_pair_delivers() -> None:
    future = synthetic_future(2, "ajuste")
    _, delivered, margin = simulate_pair(future, contracted=True)
    assert delivered > 0
    assert margin > 0


def test_three_bot_styles_run_ten_years_in_the_same_sector() -> None:
    future = synthetic_future(3, "ajuste")
    runs = simulate_bots(CompanySector.INDUSTRY, BOT_STYLES, future, TRIO_ROOM)
    assert set(runs) == set(BOT_STYLES)
    for run in runs.values():
        assert len(run.roe) == YEARS
        assert run.wealth > 0
        survived, total = recessions_survived(run)
        assert survived <= total
