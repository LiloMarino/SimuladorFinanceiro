"""A empresa da calibração anda 10 anos com a conta do mês fechando a cada mês."""

from __future__ import annotations

from backend.core.enum import CompanySector
from scripts.company_prototype import (
    CAREFUL,
    POLICIES,
    YEARS,
    simulate,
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
