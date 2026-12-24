"""O diálogo do turno e o do impeachment leem do painel a mesma manchete que o jornal publicou."""

# As fixtures do livro vêm do módulo dos testes dele e entram como parâmetro de cada teste
# ruff: noqa: F401, F811

from __future__ import annotations

from datetime import date

import pytest

from backend.core.dto.government import ImpeachmentDTO, RoundResultDTO
from backend.core.utils import required
from backend.features.government import (
    caretaker,
    election,
    governance,
    second_round,
)
from backend.features.government.governance import build_governance
from backend.features.government.government_book import GovernmentBook
from backend.features.government.panel import build_panel
from backend.features.notifications.news import Headline
from tests.fakes import no_pay
from tests.test_government_book import (
    ALICE,
    BLUE,
    BOB,
    FIRST_ROUND,
    NICHE,
    RED,
    RUNOFF,
    TERM_START,
    USERS,
    bleak,
    book,
    close_months,
    engine,
    found,
    govern,
    headlines,
    market,
    new_book,
    notices,
    office,
    party_of,
    run_campaign,
    settings,
    stored,
)

IMPEACHMENT_DAY = date(2023, 7, 31)
# Dias depois de cada fato, quando a partida é retomada do banco
AFTER_FIRST_ROUND = date(2021, 10, 11)
AFTER_TERM_START = date(2022, 3, 10)
AFTER_IMPEACHMENT = date(2023, 10, 16)

type Published = list[tuple[date, Headline]]


def titled(headlines: Published) -> Headline:
    """A última manchete publicada que é título de diálogo."""
    return [h for _, h in headlines if h.has_dialog][-1]


def campaign_of_two(book: GovernmentBook) -> None:
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)


def last_round(book: GovernmentBook, today: date) -> RoundResultDTO:
    return required(build_panel(book, settings(), USERS, ALICE, today, {}).last_result)


def assert_same_headline_after_reload(
    engine, office, headlines: Published, book: GovernmentBook, today, later
) -> RoundResultDTO:
    """O painel da partida aberta e o da retomada trazem a manchete publicada."""
    published = titled(headlines)
    reloaded = new_book(engine, office, [])
    for current, day in ((book, today), (reloaded, later)):
        result = last_round(current, day)
        assert (result.headline, result.dek) == (published.text, published.dek)
    return last_round(reloaded, later)


def test_the_panel_repeats_the_headline_of_a_first_round_that_calls_a_runoff(
    book: GovernmentBook, engine, office, headlines
):
    campaign_of_two(book)
    book.on_tick(USERS, FIRST_ROUND, False)

    result = assert_same_headline_after_reload(
        engine, office, headlines, book, FIRST_ROUND, AFTER_FIRST_ROUND
    )

    assert result.round == 1
    assert result.declarations == []


def test_the_panel_repeats_the_headline_of_a_first_round_win(
    book: GovernmentBook, engine, office, headlines, monkeypatch: pytest.MonkeyPatch
):
    campaign_of_two(book)
    winner = party_of(book, ALICE).id
    monkeypatch.setattr(election, "first_round_winner", lambda _shares: winner)
    book.on_tick(USERS, FIRST_ROUND, False)
    book.on_tick(USERS, TERM_START, False)

    result = assert_same_headline_after_reload(
        engine, office, headlines, book, TERM_START, AFTER_TERM_START
    )

    assert "Alice" in required(result.headline)


def test_the_panel_repeats_the_headline_of_a_runoff_turnaround(
    book: GovernmentBook, engine, office, headlines, monkeypatch: pytest.MonkeyPatch
):
    campaign_of_two(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    # Um pregão entre os turnos, em que o computador eliminado declara apoio
    book.on_tick(USERS, AFTER_FIRST_ROUND, False)
    # Quem teve menos voto no 1º turno vence o 2º
    monkeypatch.setattr(
        second_round, "winner", lambda votes, first: min(votes, key=first.__getitem__)
    )
    book.on_tick(USERS, RUNOFF, False)
    book.on_tick(USERS, TERM_START, False)
    first = next(r for r in book.state.results if r.round == 1)
    leader = max(first.finalists, key=first.points.__getitem__)

    result = assert_same_headline_after_reload(
        engine, office, headlines, book, TERM_START, AFTER_TERM_START
    )

    assert result.round == 2
    assert first.tickets[leader].abbr in required(result.dek)
    # O computador eliminado declara apoio entre os turnos, e o 2º turno leva a declaração
    assert result.declarations


def assert_impeachment_after_reload(
    engine, office, headlines: Published, book: GovernmentBook
) -> ImpeachmentDTO:
    """O painel da partida aberta e o da retomada descrevem a mesma queda."""
    published = titled(headlines)
    reloaded = new_book(engine, office, [])
    panels = [
        required(
            build_governance(
                current, engine, USERS, ALICE, day, no_pay
            ).last_impeachment
        )
        for current, day in ((book, IMPEACHMENT_DAY), (reloaded, AFTER_IMPEACHMENT))
    ]
    fresh, later = panels
    assert fresh == later
    assert (later.headline, later.dek) == (published.text, published.dek)
    assert later.date == IMPEACHMENT_DAY
    assert (later.term_end, later.next_election) == (
        date(2025, 12, 31),
        book.cycle(1).first_round,
    )
    assert required(later.president).name == "Alice"
    assert later.party_abbr == "AAA"
    assert later.yes >= later.votes_needed > later.no
    return later


def test_the_impeachment_panel_names_the_vice_who_takes_office(
    book: GovernmentBook,
    engine,
    office,
    headlines,
    market,
    bleak,
    monkeypatch: pytest.MonkeyPatch,
):
    # A carteira congelada de quem governa fica fora do que o diálogo lê
    monkeypatch.setattr(governance, "_portfolio", lambda *_: None)
    govern(book, engine, vice=True)
    close_months(book, 19)

    later = assert_impeachment_after_reload(engine, office, headlines, book)

    assert required(later.successor).name == "Bob"
    assert later.heir is None


def test_the_impeachment_panel_names_the_computer_party_that_takes_office(
    book: GovernmentBook, engine, office, headlines, market, bleak
):
    govern(book, engine)
    assert close_months(book, 19)
    heir = required(book.caretaker())

    later = assert_impeachment_after_reload(engine, office, headlines, book)

    assert later.successor is None
    taking_over = required(later.heir)
    assert (taking_over.abbr, taking_over.color) == (heir.abbr, heir.color)
    assert taking_over.candidate.name == heir.candidate_name
    assert taking_over.seats > 0


def test_the_impeachment_panel_leaves_a_neutral_government_without_heir(
    book: GovernmentBook,
    engine,
    office,
    headlines,
    market,
    bleak,
    monkeypatch: pytest.MonkeyPatch,
):
    govern(book, engine)
    monkeypatch.setattr(caretaker, "successor", lambda *_: None)
    close_months(book, 19)

    later = assert_impeachment_after_reload(engine, office, headlines, book)

    assert (later.successor, later.heir) == (None, None)
