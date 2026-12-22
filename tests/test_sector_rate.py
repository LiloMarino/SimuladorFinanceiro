"""A alíquota própria do setor: o pedido de 0% ao teto, o IR abaixo e acima da geral e o efeito no preço."""

# As fixtures do livro vêm do módulo dos testes dele e entram como parâmetro de cada teste
# ruff: noqa: F401, F811

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.enum import MeasureKind
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.features.government import sector_boost
from backend.features.government.governance import sector_options
from backend.features.government.government_book import (
    SECTOR_EXTRA_LIMIT,
    GovernmentBook,
)
from tests.test_deals_book import FULL_RAMP
from tests.test_government_book import (
    ALICE,
    TERM_START,
    book,
    congress_says,
    engine,
    govern,
    headlines,
    hold_vote_day,
    market,
    notices,
    office,
    stored,
)
from tests.test_spending_measures import approve_first


@pytest.fixture(autouse=True)
def national_stocks(monkeypatch: pytest.MonkeyPatch) -> None:
    """Todas as ações do teste são nacionais: a origem não consulta o banco."""
    monkeypatch.setattr(repository.stock, "get_origins", lambda: {})


def propose_sector(
    book: GovernmentBook, kind: MeasureKind, value: str | None, segment=None
) -> None:
    book.propose(
        ALICE,
        TERM_START,
        kind,
        None if value is None else Decimal(value),
        "Energia",
        segment,
    )


# O pedido


def test_zero_percent_is_the_exemption_and_keeps_no_value(
    book: GovernmentBook, engine, market
):
    govern(book, engine)

    propose_sector(book, MeasureKind.SECTOR_EXEMPT, "0.07")

    [measure] = book.state.measures.values()
    assert (measure.kind, measure.value) == (MeasureKind.SECTOR_EXEMPT, None)


@pytest.mark.parametrize("distance", ["-0.05", "-0.15", "0", "0.05", "0.2"])
def test_a_distance_from_the_minus_general_rate_to_the_cap_is_accepted(
    book: GovernmentBook, engine, market, distance: str
):
    govern(book, engine)

    propose_sector(book, MeasureKind.SECTOR_TAX, distance)

    [measure] = book.state.measures.values()
    assert measure.value == Decimal(distance)
    # A medida guarda a alíquota geral do dia da proposta
    assert measure.before == Decimal("0.15")


@pytest.mark.parametrize("distance", ["0.2001", "0.25", "-0.1501", "-0.2", None])
def test_a_rate_above_the_cap_or_below_zero_is_refused(
    book: GovernmentBook, engine, market, distance: str | None
):
    govern(book, engine)

    with pytest.raises(UnprocessableEntityError, match="vai de 0% a 35%"):
        propose_sector(book, MeasureKind.SECTOR_TAX, distance)

    assert not book.state.measures


def test_the_cap_follows_the_general_rate_in_force(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    book.propose(
        ALICE, TERM_START, MeasureKind.STOCK_PROFIT_RATE, Decimal("0.20"), None, None
    )
    approve_first(book, monkeypatch)
    day = book.state.measures[1].effective
    assert day is not None

    book.propose(ALICE, day, MeasureKind.SECTOR_TAX, Decimal("-0.2"), "Energia", None)

    assert book.state.measures[2].before == Decimal("0.20")
    with pytest.raises(UnprocessableEntityError, match="vai de 0% a 40%"):
        book.propose(
            ALICE, day, MeasureKind.SECTOR_TAX, Decimal("-0.2001"), "Energia", None
        )


def test_the_cap_constant_is_twenty_points():
    assert Decimal("0.2") == SECTOR_EXTRA_LIMIT


# O painel


def test_the_panel_lists_the_current_rate_of_each_sector_and_segment(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    propose_sector(book, MeasureKind.SECTOR_TAX, "-0.05", "Geração")
    approve_first(book, monkeypatch)
    effective = book.state.measures[1].effective
    assert effective is not None

    options = {o.name: o for o in sector_options(engine, book.policy(effective))}

    segments = {s.name: s.rate for s in options["Energia"].segments}
    assert segments["Geração"] == Decimal("0.10")
    assert segments["Transmissão"] == Decimal("0.15")
    assert options["Energia"].rate == Decimal("0.15")


# O preço


def test_a_rate_below_the_general_lifts_the_price_by_the_share_waived(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    # Geral de 15% e setor a 10%: um terço do IR some
    propose_sector(book, MeasureKind.SECTOR_TAX, "-0.05", "Geração")
    effective = approve_first(book, monkeypatch)

    assert book.sector_boost_on("Energia", "Geração", effective) == 0
    assert book.sector_boost_on(
        "Energia", "Geração", effective + FULL_RAMP
    ) == pytest.approx(sector_boost.SECTOR_EXEMPT_BOOST / 3)
    assert book.sector_boost_on("Energia", "Transmissão", effective + FULL_RAMP) == 0


def test_the_exemption_still_lifts_the_whole_boost(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    propose_sector(book, MeasureKind.SECTOR_EXEMPT, None, "Geração")
    effective = approve_first(book, monkeypatch)

    assert book.sector_boost_on(
        "Energia", "Geração", effective + FULL_RAMP
    ) == pytest.approx(sector_boost.SECTOR_EXEMPT_BOOST)


@pytest.mark.parametrize("distance", ["0", "0.05"])
def test_a_rate_at_or_above_the_general_gives_no_boost(
    book: GovernmentBook, engine, market, monkeypatch, distance: str
):
    govern(book, engine)
    propose_sector(book, MeasureKind.SECTOR_TAX, distance, "Geração")
    effective = approve_first(book, monkeypatch)

    assert book.sector_boost_on("Energia", "Geração", effective + FULL_RAMP) == 0
