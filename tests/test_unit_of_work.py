"""Os avisos da unidade de trabalho: o que roda depois do commit e o que roda no rollback."""

from __future__ import annotations

import pytest
from sqlalchemy import Engine

from backend.core.decorators.transactional_method import (
    after_commit,
    on_rollback,
    savepoint,
    unit_of_work,
)


def test_on_rollback_runs_when_the_unit_is_undone(database: Engine):
    calls: list[str] = []

    with pytest.raises(RuntimeError), unit_of_work():
        on_rollback(lambda: calls.append("undone"))
        raise RuntimeError

    assert calls == ["undone"]


def test_on_rollback_does_not_run_when_the_unit_is_committed(database: Engine):
    calls: list[str] = []

    with unit_of_work():
        on_rollback(lambda: calls.append("undone"))

    assert calls == []


def test_on_rollback_outside_a_unit_does_nothing():
    calls: list[str] = []

    on_rollback(lambda: calls.append("undone"))

    assert calls == []


def test_a_nested_block_joins_the_undo_of_the_outer_one(database: Engine):
    calls: list[str] = []

    with pytest.raises(RuntimeError), unit_of_work():
        with unit_of_work():
            on_rollback(lambda: calls.append("inner"))
        assert calls == []
        raise RuntimeError

    assert calls == ["inner"]


def test_after_commit_does_not_run_when_the_unit_is_undone(database: Engine):
    calls: list[str] = []

    with pytest.raises(RuntimeError), unit_of_work():
        after_commit(lambda: calls.append("committed"))
        on_rollback(lambda: calls.append("undone"))
        raise RuntimeError

    assert calls == ["undone"]


def _fail_inside_a_savepoint(calls: list[str]) -> None:
    with pytest.raises(RuntimeError), savepoint():
        after_commit(lambda: calls.append("inner committed"))
        on_rollback(lambda: calls.append("inner undone"))
        raise RuntimeError


def test_a_savepoint_that_fails_runs_the_undo_of_the_block_and_only_it(
    database: Engine,
):
    calls: list[str] = []

    with unit_of_work():
        on_rollback(lambda: calls.append("outer undone"))
        _fail_inside_a_savepoint(calls)
        assert calls == ["inner undone"]

    assert calls == ["inner undone"]


def test_the_undo_of_a_failed_savepoint_does_not_run_again_with_the_unit(
    database: Engine,
):
    calls: list[str] = []

    with pytest.raises(RuntimeError), unit_of_work():
        on_rollback(lambda: calls.append("outer undone"))
        _fail_inside_a_savepoint(calls)
        raise RuntimeError

    assert calls == ["inner undone", "outer undone"]


def test_a_savepoint_that_fails_drops_only_the_notices_of_the_block(database: Engine):
    calls: list[str] = []

    with unit_of_work():
        after_commit(lambda: calls.append("outer committed"))
        _fail_inside_a_savepoint(calls)

    assert calls == ["inner undone", "outer committed"]


def test_a_nested_savepoint_that_passed_belongs_to_the_outer_one(database: Engine):
    calls: list[str] = []

    with unit_of_work():
        on_rollback(lambda: calls.append("unit undone"))
        with pytest.raises(RuntimeError), savepoint():
            with savepoint():
                after_commit(lambda: calls.append("passed committed"))
                on_rollback(lambda: calls.append("passed undone"))
            _fail_inside_a_savepoint(calls)
            raise RuntimeError

    assert calls == ["inner undone", "passed undone"]
