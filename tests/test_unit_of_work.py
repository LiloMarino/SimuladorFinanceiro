"""Os avisos da unidade de trabalho: o que roda depois do commit e o que roda no rollback."""

from __future__ import annotations

import pytest
from sqlalchemy import Engine

from backend.core.decorators.transactional_method import (
    after_commit,
    on_rollback,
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
