"""O efeito do governo na bolsa de um dia que já passou não muda com nada que acontece depois."""

# As fixtures do livro vêm do módulo dos testes dele e entram como parâmetro de cada teste
# ruff: noqa: F401, F811

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.enum import MeasureKind
from backend.core.utils import required
from backend.features.government.government_book import GovernmentBook
from tests.test_deals_book import (
    AFTER_DEMAND,
    FULL_RAMP,
    NEXT_DAY,
    ally_deal,
    weak_deal,
)
from tests.test_government_book import (
    ALICE,
    FIRST_VOTE,
    SECTORS,
    TERM_START,
    USERS,
    bleak,
    book,
    congress_says,
    engine,
    govern,
    headlines,
    hold_vote_day,
    market,
    notices,
    office,
    settings,
    stored,
)
from tests.test_spending_measures import (
    AUX,
    WORKS,
    approve_first,
    holds_energy,
    no_frozen_portfolio,
    propose,
    propose_works,
)

# Os dias lidos antes do evento: do início do mandato até um ano depois
WINDOW = [TERM_START + timedelta(days=offset) for offset in range(0, 366, 5)]


@pytest.fixture(autouse=True)
def national_stocks(monkeypatch: pytest.MonkeyPatch) -> None:
    """Todas as ações do teste são nacionais: a origem não consulta o banco."""
    monkeypatch.setattr(repository.stock, "get_origins", lambda: {})


def market_on(book: GovernmentBook, days: list[date]) -> list[float]:
    """O fator do governo nos `days` para as ações de cada setor, na ordem dos dias."""
    layer = book._linked.layer
    layer._classification = SECTORS
    layer._betas = {}
    return [layer.stock_factor(ticker, day) for day in days for ticker in SECTORS]


def past_of(days: list[date], today: date) -> list[date]:
    return [day for day in days if day < today]


def test_a_deal_broken_or_ended_leaves_the_past_days_as_they_were(
    book: GovernmentBook, engine, market
):
    govern(book, engine)
    deal = ally_deal(book)
    breaking = NEXT_DAY + timedelta(days=100)
    past = past_of(WINDOW, breaking)
    before = market_on(book, past)
    assert any(value != 1.0 for value in before)

    book.break_deal(ALICE, breaking, deal.id)

    assert market_on(book, past) == before


def test_a_deal_that_reaches_the_end_of_the_term_leaves_the_past_days_as_they_were(
    book: GovernmentBook, engine, market
):
    govern(book, engine)
    deal = ally_deal(book)
    end = required(deal.end)
    past = past_of([*WINDOW, end - timedelta(days=1), end], end + timedelta(days=1))
    before = market_on(book, past)
    assert any(value != 1.0 for value in before)

    book.on_tick(USERS, end + timedelta(days=1), False)

    assert market_on(book, past) == before


def test_a_deal_renegotiated_leaves_the_past_days_as_they_were(
    book: GovernmentBook, engine, market, bleak
):
    old = weak_deal(book, engine)
    past = past_of([*WINDOW, AFTER_DEMAND - timedelta(days=1)], AFTER_DEMAND)
    before = market_on(book, past)
    assert any(value != 1.0 for value in before)

    book.answer_demand(ALICE, AFTER_DEMAND, old.id, True)

    assert market_on(book, past) == before


def test_an_approved_spending_measure_leaves_the_past_days_as_they_were(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    book.propose(ALICE, TERM_START, AUX, Decimal("0.02"), None, None)
    past = past_of(WINDOW, FIRST_VOTE)
    before = market_on(book, past)

    effective = approve_first(book, monkeypatch)

    assert market_on(book, past) == before
    book.on_tick(USERS, effective, False)
    assert market_on(book, past) == before


@pytest.mark.parametrize("sector_exempt", [False, True])
def test_an_approved_sector_measure_leaves_the_past_days_as_they_were(
    book: GovernmentBook, engine, market, monkeypatch, sector_exempt: bool
):
    govern(book, engine)
    holds_energy(monkeypatch, engine)
    if sector_exempt:
        book.propose(
            ALICE, TERM_START, MeasureKind.SECTOR_EXEMPT, None, "Energia", None
        )
    else:
        propose_works(book)
    past = past_of(WINDOW, FIRST_VOTE)
    before = market_on(book, past)

    effective = approve_first(book, monkeypatch)

    assert market_on(book, past) == before
    book.on_tick(USERS, effective + FULL_RAMP, False)
    assert market_on(book, past) == before
    # A medida já vale nos dias seguintes: o que mudou foi só o futuro
    assert market_on(book, [effective + FULL_RAMP]) != market_on(book, [FIRST_VOTE])
