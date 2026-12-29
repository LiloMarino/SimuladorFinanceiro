"""Livro do governo: partidos, contribuição mensal, apuração dos dois turnos, doação e retomada."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from contextlib import nullcontext
from copy import deepcopy
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import Engine

from backend.core import repository
from backend.core.decorators.transactional_method import savepoint, unit_of_work
from backend.core.dto.events.government import GovernmentEventDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.sector import StockSegmentDTO
from backend.core.dto.simulation import SimulationDTO
from backend.core.enum import (
    CampaignActionKind,
    CampaignEntryKind,
    CashflowEventType,
    ComputerDifficulty,
    DiceBand,
    ElectionPhase,
    GovernmentEventType,
    GovernmentNoticeKind,
    MeasureKind,
    MeasureStatus,
    MilestoneKind,
    Ministry,
    NewsType,
    PauseReason,
    PlayerKind,
    Region,
    SelicControl,
    TimelinePointKind,
    TimelineYearStatus,
    VicePhase,
    VoterGroup,
    VoterValue,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.utils import format_money, required
from backend.features.government import approval as approval_rules
from backend.features.government import (
    budget_panel,
    campaign,
    caretaker,
    congress,
    election,
    government_book,
    house,
    places,
    presidency,
    promises,
    voters,
)
from backend.features.government import state as government_state
from backend.features.government.calendar import election_cycle
from backend.features.government.campaign_panel import build_campaign, build_history
from backend.features.government.capital import party_capital
from backend.features.government.governance import build_governance
from backend.features.government.government_book import GovernmentBook
from backend.features.government.map_panel import build_map
from backend.features.government.map_timeline import _poll_leaders, build_timeline
from backend.features.government.panel import build_panel
from backend.features.government.state import GovernmentState, Party, Term, replay
from backend.features.notifications.news import Headline
from backend.features.tax_policy import LossPool
from tests.conftest import SetIndicator
from tests.fakes import (
    SOVEREIGN_FUND,
    FakeSimulationEngine,
    client,
    no_pay,
    simulation_settings,
)

ALICE = PlayerDTO(id=1, user_id=1, client_id=client("alice"), nickname="Alice")
BOB = PlayerDTO(id=2, user_id=2, client_id=client("bob"), nickname="Bob")
CARLA = PlayerDTO(id=3, user_id=3, client_id=client("carla"), nickname="Carla")
BOT = PlayerDTO(
    id=4, user_id=None, client_id=client("bot"), nickname="Robo", kind=PlayerKind.BOT
)
USERS = [ALICE, BOB, CARLA, BOT]

CAMPAIGN_OPEN = date(2020, 10, 7)
FIRST_ROUND = date(2021, 10, 7)
RUNOFF = date(2021, 10, 28)
TERM_START = date(2022, 1, 3)
SEED = 7
RED = "#dc2626"
BLUE = "#2563eb"
GREEN = "#15803d"
FLAGS = [VoterValue.STABILITY, VoterValue.DEVELOPMENT, VoterValue.SAVER_PROTECTION]
# Bandeiras que agradam poucos grupos: o partido fica atrás do computador
NICHE = [VoterValue.FREE_MARKET, VoterValue.SAVER_PROTECTION, VoterValue.PUBLIC_SERVICE]
WORKERS = VoterGroup.FORMAL_WORKERS


class PoliticalEngine(FakeSimulationEngine):
    """Motor em memória com o débito de campanha que o livro usa."""

    def pay_campaign(
        self, client_id: uuid.UUID, amount: Decimal, event_type: CashflowEventType
    ) -> None:
        self.add_cash(client_id, -amount)


@pytest.fixture
def stored(
    monkeypatch: pytest.MonkeyPatch, indicators: SetIndicator
) -> list[GovernmentEventDTO]:
    """O repositório em memória: o que o livro grava é o que a retomada devolve, e as séries econômicas vêm vazias."""
    events: list[GovernmentEventDTO] = []
    monkeypatch.setattr(government_book, "unit_of_work", nullcontext)
    monkeypatch.setattr(repository.government, "insert", events.append)
    monkeypatch.setattr(
        repository.government, "get_events", lambda _simulation_id: list(events)
    )
    return events


@pytest.fixture
def notices(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, object]]:
    sent: list[dict[str, object]] = []
    monkeypatch.setattr(
        "backend.features.government.government_book.notify",
        lambda name, payload, **_: sent.append(payload),
    )
    return sent


def settings() -> SimulationDTO:
    rules = simulation_settings().model_dump()
    rules.update(
        start_date=date(2020, 1, 1),
        end_date=date(2025, 12, 31),
        government_enabled=True,
        first_election=FIRST_ROUND,
        computer_difficulty=ComputerDifficulty.EASY,
    )
    return SimulationDTO(id=1, **rules)


@pytest.fixture
def engine() -> PoliticalEngine:
    return PoliticalEngine(
        cash={u.client_id: Decimal(100000) for u in USERS}, current_date=CAMPAIGN_OPEN
    )


@pytest.fixture
def headlines() -> list[tuple[date, Headline]]:
    """As manchetes que o livro mandou ao jornal, com o dia de cada uma."""
    return []


@pytest.fixture
def office() -> list[int]:
    """Quem tomou posse: o livro avisa a partida a cada presidente jogador."""
    return []


def new_book(
    engine, office, headlines, on_change=None, rules: SimulationDTO | None = None
) -> GovernmentBook:
    return GovernmentBook(
        rules or settings(),
        engine,
        lambda user, _day: office.append(user.id),
        lambda *_: Decimal(0),
        lambda day, headline: headlines.append((day, headline)),
        SEED,
        SOVEREIGN_FUND,
        on_change=on_change,
    )


@pytest.fixture
def book(engine, stored, notices, captured_events, office, headlines) -> GovernmentBook:
    return new_book(engine, office, headlines)


@pytest.fixture
def changes() -> list[None]:
    """Cada aviso de mudança que o livro mandou à partida, para ela publicar os painéis."""
    return []


@pytest.fixture
def watched_book(
    engine, stored, notices, captured_events, office, headlines, changes
) -> GovernmentBook:
    """O livro ligado à partida: cada evento gravado chama `on_change`."""
    return new_book(engine, office, headlines, lambda: changes.append(None))


def found(
    book: GovernmentBook,
    user: PlayerDTO,
    abbr: str,
    color: str,
    amount="8000",
    flags: list[VoterValue] = FLAGS,
    day: date = CAMPAIGN_OPEN,
):
    book.found_party(
        user,
        day,
        name=f"Partido {abbr}",
        abbr=abbr,
        color=color,
        flags=flags,
        contribution=Decimal(amount),
    )


def party_of(book: GovernmentBook, user: PlayerDTO) -> Party:
    """O partido de quem já se filiou; o teste falha aqui se a filiação não existe."""
    party = book.state.party_of(user.id)
    assert party is not None
    return party


def test_each_recorded_event_announces_the_change(
    watched_book: GovernmentBook, stored, changes
):
    found(watched_book, ALICE, "AAA", RED)

    assert stored
    assert len(changes) == len(stored)


def test_the_close_of_the_day_does_not_announce_each_event(
    watched_book: GovernmentBook, stored, changes
):
    found(watched_book, ALICE, "AAA", RED)
    recorded, announced = len(stored), len(changes)

    # A cobrança do mês grava eventos no tick: quem publica é o fim do dia da partida
    watched_book.on_tick(USERS, date(2020, 11, 3), True)

    assert len(stored) > recorded
    assert len(changes) == announced


def test_the_three_computer_parties_are_always_in_the_race(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    assert len(book.state.computer_parties()) == 3

    found(book, BOB, "BBB", BLUE)
    found(book, CARLA, "CCC", GREEN)
    assert len(book.state.computer_parties()) == 3
    assert len(book.state.player_parties()) == 3


def test_computer_parties_stay_when_a_player_party_dissolves(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    found(book, BOB, "BBB", BLUE)
    found(book, CARLA, "CCC", GREEN)

    book.leave_party(CARLA, CAMPAIGN_OPEN)

    assert len(book.state.player_parties()) == 2
    assert len(book.state.computer_parties()) == 3


def test_party_opens_from_the_first_day_of_the_match(
    book: GovernmentBook, engine: PoliticalEngine
):
    early = date(2020, 1, 2)
    book.found_party(
        ALICE,
        early,
        name="Cedo",
        abbr="CED",
        color=RED,
        flags=FLAGS,
        contribution=Decimal(8000),
    )
    book.join_party(BOB, early, party_of(book, ALICE).id, Decimal(0))
    book.leave_party(BOB, date(2020, 3, 2))

    # A contribuição só se cobra com a campanha aberta
    book.on_tick(USERS, date(2020, 2, 3), True)
    assert engine.get_cash(ALICE.client_id) == Decimal(100000)
    assert book.state.party_of(BOB.id) is None


def test_ticket_waits_for_the_campaign(book: GovernmentBook):
    book.found_party(
        ALICE,
        date(2020, 1, 2),
        name="Cedo",
        abbr="CED",
        color=RED,
        flags=FLAGS,
        contribution=Decimal(0),
    )

    with pytest.raises(ConflictError, match="campanha"):
        book.set_ticket(ALICE, date(2020, 6, 1), "Alice", USERS)
    book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)


def test_member_who_joins_after_the_deadline_does_not_run(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    party_id = party_of(book, ALICE).id
    # O 1º turno é 07/10/2021: a filiação para concorrer fecha em 07/04/2021
    late = date(2021, 4, 8)
    book.join_party(BOB, late, party_id, Decimal(0))
    book.join_party(CARLA, date(2021, 4, 7), party_id, Decimal(0))

    with pytest.raises(ConflictError, match="não concorre"):
        book.set_ticket(ALICE, late, "Bob", USERS)
    with pytest.raises(ConflictError, match="não concorre"):
        book.invite_vice(ALICE, late, "Bob", USERS)
    book.set_ticket(ALICE, late, "Carla", USERS)


def test_match_born_after_the_deadline_lets_first_day_members_run(
    engine, stored, notices, captured_events
):
    rules = settings().model_dump()
    rules.update(start_date=date(2021, 6, 1), end_date=date(2026, 12, 31))
    late_book = GovernmentBook(
        SimulationDTO(**rules),
        engine,
        lambda *_: None,
        lambda *_: Decimal(0),
        lambda *_: None,
        SEED,
        SOVEREIGN_FUND,
    )
    first_day = date(2021, 6, 1)
    late_book.found_party(
        ALICE,
        first_day,
        name="Tarde",
        abbr="TAR",
        color=RED,
        flags=FLAGS,
        contribution=Decimal(0),
    )
    late_book.join_party(BOB, first_day, party_of(late_book, ALICE).id, Decimal(0))
    late_book.join_party(
        CARLA, date(2021, 6, 2), party_of(late_book, ALICE).id, Decimal(0)
    )

    assert late_book.cycle().affiliation_deadline == first_day
    late_book.set_ticket(ALICE, date(2021, 6, 2), "Bob", USERS)
    with pytest.raises(ConflictError, match="não concorre"):
        late_book.set_ticket(ALICE, date(2021, 6, 2), "Carla", USERS)


def test_party_abbr_takes_two_to_eight_letters(book: GovernmentBook):
    found(book, ALICE, "ABCDEFGH", RED)

    assert party_of(book, ALICE).abbr == "ABCDEFGH"
    with pytest.raises(UnprocessableEntityError, match="2 a 8 letras"):
        found(book, BOB, "ABCDEFGHI", BLUE)
    with pytest.raises(UnprocessableEntityError, match="2 a 8 letras"):
        found(book, BOB, "A", BLUE)


def test_bots_stay_out_of_parties(book: GovernmentBook):
    with pytest.raises(ForbiddenError):
        found(book, BOT, "BOT", RED)


def test_party_identity_is_unique(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)

    with pytest.raises(ConflictError, match="sigla"):
        found(book, BOB, "AAA", BLUE)
    with pytest.raises(ConflictError, match="cor"):
        found(book, BOB, "BBB", RED)
    with pytest.raises(ConflictError, match="já está"):
        found(book, ALICE, "ZZZ", GREEN)


def test_founder_role_passes_to_the_oldest_member_who_stays(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    party_id = party_of(book, ALICE).id
    book.join_party(BOB, CAMPAIGN_OPEN, party_id, Decimal(0))
    book.join_party(CARLA, CAMPAIGN_OPEN, party_id, Decimal(0))

    book.leave_party(ALICE, CAMPAIGN_OPEN)

    assert book.state.parties[party_id].founder_id == BOB.id


def test_only_the_founder_expels(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    party_id = party_of(book, ALICE).id
    book.join_party(BOB, CAMPAIGN_OPEN, party_id, Decimal(0))

    with pytest.raises(ForbiddenError):
        book.expel(BOB, CAMPAIGN_OPEN, "Alice", USERS)
    with pytest.raises(NotFoundError):
        book.expel(ALICE, CAMPAIGN_OPEN, "Carla", USERS)

    book.expel(ALICE, CAMPAIGN_OPEN, "Bob", USERS)
    assert book.state.party_of(BOB.id) is None


def test_monthly_contribution_and_fund_go_to_the_party_cash_once_a_month(
    book: GovernmentBook, engine: PoliticalEngine
):
    found(book, ALICE, "AAA", RED, "8000")
    party = party_of(book, ALICE)

    book.on_tick(USERS, date(2020, 11, 3), True)
    book.on_tick(USERS, date(2020, 11, 4), True)

    assert engine.get_cash(ALICE.client_id) == Decimal(92000)
    # Contribuição de 8.000 mais o fundo de 8.000 (4 concorrentes, sem casa eleita)
    assert party.cash == Decimal(16000)
    assert party.campaign[WORKERS] == 0
    computers = book.state.computer_parties()
    # Dificuldade Fácil: o computador gasta metade do fundo dele
    assert all(c.spent == Decimal(4000) for c in computers)


def test_member_without_cash_skips_the_month(
    book: GovernmentBook, engine: PoliticalEngine
):
    found(book, ALICE, "AAA", RED, "8000")
    engine.cash[ALICE.client_id] = Decimal(500)

    book.on_tick(USERS, date(2020, 11, 3), True)

    assert engine.get_cash(ALICE.client_id) == Decimal(500)
    assert party_of(book, ALICE).campaign[WORKERS] == 0


def test_no_collection_before_the_campaign_opens(
    book: GovernmentBook, engine: PoliticalEngine
):
    found(book, ALICE, "AAA", RED)

    book.on_tick(USERS, date(2020, 8, 3), True)
    book.on_tick(USERS, date(2020, 9, 1), True)

    assert book.state.last_collection is None
    assert engine.get_cash(ALICE.client_id) == Decimal(100000)
    assert party_of(book, ALICE).campaign[WORKERS] == 0


def test_campaign_opening_is_announced_once_and_pauses_the_game(
    book: GovernmentBook, notices
):
    assert book.on_tick(USERS, date(2020, 10, 5), False) is None
    assert notices == []

    assert book.on_tick(USERS, date(2020, 10, 7), False) == PauseReason.CAMPAIGN_OPENED
    assert [notice["kind"] for notice in notices] == ["CAMPAIGN_OPENED"]
    # O aviso leva as datas que o diálogo conta: fecho das chapas e 1º turno
    assert notices[0]["ticket_deadline"] == "2021-09-30"
    assert notices[0]["first_round"] == "2021-10-07"

    assert book.on_tick(USERS, date(2020, 10, 8), False) is None
    assert len(notices) == 1


def test_campaign_opening_on_a_weekend_is_announced_on_the_next_tick(
    engine, stored, notices, captured_events
):
    rules = settings().model_dump()
    # 1º turno numa segunda: a campanha abre num domingo
    rules.update(first_election=date(2021, 10, 4))
    weekend = GovernmentBook(
        SimulationDTO(**rules),
        engine,
        lambda *_: None,
        lambda *_: Decimal(0),
        lambda *_: None,
        SEED,
        SOVEREIGN_FUND,
    )

    weekend.on_tick(USERS, date(2020, 10, 1), False)
    assert weekend.on_tick(USERS, date(2020, 10, 2), False) is None
    assert notices == []
    assert (
        weekend.on_tick(USERS, date(2020, 10, 5), False) == PauseReason.CAMPAIGN_OPENED
    )
    assert [notice["kind"] for notice in notices] == ["CAMPAIGN_OPENED"]


def test_campaign_that_opens_with_the_game_is_announced_on_the_first_day(
    engine, stored, notices, captured_events
):
    rules = settings().model_dump()
    rules.update(first_election=date(2020, 6, 1))
    early = GovernmentBook(
        SimulationDTO(**rules),
        engine,
        lambda *_: None,
        lambda *_: Decimal(0),
        lambda *_: None,
        SEED,
        SOVEREIGN_FUND,
    )

    assert early.on_tick(USERS, date(2020, 1, 1), False) == PauseReason.CAMPAIGN_OPENED
    assert [notice["kind"] for notice in notices] == ["CAMPAIGN_OPENED"]


def test_resumed_game_does_not_repeat_the_campaign_opening(
    engine, stored, notices, captured_events
):
    rules = settings().model_dump()
    rules.update(first_election=date(2020, 6, 1))
    resumed = GovernmentBook(
        SimulationDTO(**rules),
        engine,
        lambda *_: None,
        lambda *_: Decimal(0),
        lambda *_: None,
        SEED,
        SOVEREIGN_FUND,
    )

    assert resumed.on_tick(USERS, date(2020, 2, 3), False) is None
    assert notices == []


def test_reminders_come_before_the_tickets_close_and_on_the_eve_of_the_vote(
    book: GovernmentBook, notices
):
    book.on_tick(USERS, date(2021, 9, 22), False)
    assert notices == []

    # Sem pausa: os lembretes são só toast
    assert book.on_tick(USERS, date(2021, 9, 23), False) is None
    assert [n["kind"] for n in notices] == ["TICKETS_CLOSING"]
    assert notices[0]["ticket_deadline"] == "2021-09-30"

    book.on_tick(USERS, date(2021, 9, 24), False)
    assert len(notices) == 1

    book.on_tick(USERS, date(2021, 10, 5), False)
    assert book.on_tick(USERS, date(2021, 10, 6), False) is None
    kinds = [n["kind"] for n in notices]
    assert kinds == ["TICKETS_CLOSING", "UPDATED", "ELECTION_EVE"]
    assert notices[-1]["first_round"] == "2021-10-07"


def test_election_eve_falls_on_the_last_business_day_before_the_vote():
    # 1º turno numa segunda-feira: a véspera é a sexta
    cycle = election_cycle(date(2021, 10, 4), 0, date(2020, 1, 1))
    assert cycle.first_round == date(2021, 10, 4)
    assert cycle.eve == date(2021, 10, 1)


def test_page_renews_on_the_day_the_tickets_close(book: GovernmentBook, notices):
    book.on_tick(USERS, date(2021, 9, 29), False)
    book.on_tick(USERS, date(2021, 10, 1), False)

    assert [notice["kind"] for notice in notices] == ["UPDATED"]


def run_campaign(book: GovernmentBook) -> None:
    for month in range(11, 13):
        book.on_tick(USERS, date(2020, month, 3), True)
    for month in range(1, 10):
        book.on_tick(USERS, date(2021, month, 3), True)


def test_no_collection_between_the_rounds(
    book: GovernmentBook, engine: PoliticalEngine
):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    assert book.state.runoff is not None
    cash = {u.id: engine.get_cash(u.client_id) for u in (ALICE, BOB)}
    collected = book.state.last_collection

    # Mesmo com a virada do mês entre os turnos, ninguém paga contribuição
    book.on_tick(USERS, date(2021, 10, 15), True)
    book.on_tick(USERS, date(2021, 10, 27), True)

    assert {u.id: engine.get_cash(u.client_id) for u in (ALICE, BOB)} == cash
    assert book.state.last_collection == collected


def test_no_collection_after_the_result(book: GovernmentBook, engine: PoliticalEngine):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    book.on_tick(USERS, RUNOFF, False)
    assert book.state.pending_term is not None
    cash = {u.id: engine.get_cash(u.client_id) for u in (ALICE, BOB)}
    collected = book.state.last_collection

    # Do resultado à posse e durante o mandato: a campanha seguinte só abre em 2023
    for day in (
        date(2021, 11, 3),
        date(2021, 12, 1),
        TERM_START,
        date(2022, 2, 1),
        date(2022, 3, 1),
    ):
        book.on_tick(USERS, day, True)

    assert {u.id: engine.get_cash(u.client_id) for u in (ALICE, BOB)} == cash
    assert book.state.last_collection == collected


def test_two_rounds_end_with_the_term_starting_in_january(
    book: GovernmentBook, notices
):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)

    assert book.on_tick(USERS, FIRST_ROUND, False) == PauseReason.FIRST_ROUND_RESULT
    alice_party = party_of(book, ALICE)
    # Nenhum passou de 50% dos válidos: vão ao 2º turno a Alice e o computador mais votado
    assert alice_party.id in (book.state.runoff or [])
    assert party_of(book, BOB).id not in (book.state.runoff or [])
    assert book.state.pending_term is None

    assert book.on_tick(USERS, RUNOFF, False) == PauseReason.RUNOFF_RESULT
    assert book.state.pending_term is not None
    assert book.state.cycle == 1

    assert book.on_tick(USERS, TERM_START, False) is None
    assert book.state.term is not None
    assert book.state.term.consecutive == 1
    # A posse é 1º de janeiro, mesmo que o primeiro pregão do ano seja o dia 3
    assert book.state.term.start == date(2022, 1, 1)
    assert notices[-1]["kind"] == GovernmentNoticeKind.TERM_STARTED.value


def test_winning_party_keeps_members_but_restarts_the_support(book: GovernmentBook):
    found(book, ALICE, "AAA", RED, "8000")
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    book.on_tick(USERS, RUNOFF, False)

    party = party_of(book, ALICE)

    assert party is not None
    assert party.campaign[WORKERS] == 0
    assert party.spent == 0
    assert book.state.polls == []


def test_donation_goes_only_to_a_finalist_and_only_from_an_eliminated_party(
    book: GovernmentBook, engine: PoliticalEngine
):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    finalist = party_of(book, ALICE).id
    eliminated_cash = engine.get_cash(BOB.client_id)

    with pytest.raises(ConflictError, match="ficou de fora"):
        book.donate(ALICE, date(2021, 10, 10), finalist, Decimal(1000))
    with pytest.raises(ConflictError, match="finalistas"):
        book.donate(BOB, date(2021, 10, 10), party_of(book, BOB).id, Decimal(1000))
    with pytest.raises(ConflictError, match="prazo"):
        book.donate(BOB, date(2021, 10, 28), finalist, Decimal(1000))

    race = book.state.race
    assert race is not None
    before = race.groups[WORKERS].votes[finalist]
    book.donate(BOB, date(2021, 10, 10), finalist, Decimal(1000))

    assert engine.get_cash(BOB.client_id) == eliminated_cash - 1000
    # A doação vira voto do finalista no grupo, tirado dos indecisos
    unit = race.groups[WORKERS].unit
    assert race.groups[WORKERS].votes[finalist] == pytest.approx(
        before + voters.campaign_points(Decimal(1000)) * unit
    )


def test_unspent_party_cash_becomes_ads_at_the_next_month_close(
    book: GovernmentBook, engine: PoliticalEngine
):
    found(book, ALICE, "AAA", RED, "8000")
    party = party_of(book, ALICE)

    book.on_tick(USERS, date(2020, 11, 3), True)
    assert party.cash == Decimal(16000)
    book.on_tick(USERS, date(2020, 12, 1), True)

    # O caixa parado do mês vira propaganda em todos os grupos com √sobra ÷ 128
    expected = voters.leftover_points(Decimal(16000))
    assert expected.quantize(Decimal("0.01")) == Decimal("0.99")
    for group in VoterGroup:
        assert party.campaign[group] == pytest.approx(
            expected * campaign.decay_factor(0), rel=Decimal("0.01")
        )
    # O mês novo traz a contribuição e o fundo de novo
    assert party.cash == Decimal(16000)
    assert engine.get_cash(ALICE.client_id) == Decimal(84000)


def test_replay_rebuilds_the_party_cash(book: GovernmentBook, stored):
    found(book, ALICE, "AAA", RED, "8000")
    mine = party_of(book, ALICE)
    book.on_tick(USERS, date(2020, 11, 3), True)
    book.campaign_action(ALICE, ACTION_DAY, CampaignActionKind.TV, None, None)
    book.on_tick(USERS, date(2020, 12, 1), True)

    again = replay(stored)

    assert again.parties[mine.id].cash == mine.cash
    assert again.parties[mine.id].spent == mine.spent


def test_between_rounds_only_donations_are_open(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    found(book, BOB, "BBB", BLUE)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)

    with pytest.raises(ConflictError, match="só dá para doar"):
        book.leave_party(BOB, date(2021, 10, 10))
    with pytest.raises(ConflictError, match="só dá para doar"):
        book.set_contribution(ALICE, date(2021, 10, 10), Decimal(5))


def test_donation_is_closed_outside_the_gap_between_rounds(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)

    with pytest.raises(ConflictError, match="entre o 1º e o 2º turno"):
        book.donate(ALICE, CAMPAIGN_OPEN, 1, Decimal(10))


def test_vice_counts_only_after_accepting(book: GovernmentBook, notices):
    found(book, ALICE, "AAA", RED)
    party = party_of(book, ALICE)
    book.join_party(BOB, CAMPAIGN_OPEN, party.id, Decimal(0))

    book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)
    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Bob", USERS)
    assert notices[-1]["kind"] == GovernmentNoticeKind.VICE_INVITED.value

    assert election.effective_ticket(book.state, party) == (ALICE.id, None)

    book.answer_vice(BOB, CAMPAIGN_OPEN, True, party.id)
    assert election.effective_ticket(book.state, party) == (ALICE.id, BOB.id)


def test_declined_vice_leaves_the_slot_empty(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    party = party_of(book, ALICE)
    book.join_party(BOB, CAMPAIGN_OPEN, party.id, Decimal(0))
    book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)
    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Bob", USERS)

    book.answer_vice(BOB, CAMPAIGN_OPEN, False, party.id)

    assert party.vice_id is None
    assert party.vice_declined_id == BOB.id
    with pytest.raises(NotFoundError):
        book.answer_vice(BOB, CAMPAIGN_OPEN, True, party.id)


def test_vice_can_come_from_another_party_or_from_no_party(
    book: GovernmentBook, notices
):
    found(book, ALICE, "AAA", RED)
    found(book, CARLA, "CCC", BLUE)
    book.join_party(BOB, CAMPAIGN_OPEN, party_of(book, CARLA).id, Decimal(0))
    party = party_of(book, ALICE)
    book.on_tick(USERS, CAMPAIGN_OPEN, False)

    book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)
    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Bob", USERS)
    assert notices[-1]["kind"] == GovernmentNoticeKind.VICE_INVITED.value
    assert notices[-1]["target"] == "Bob"
    book.answer_vice(BOB, CAMPAIGN_OPEN, True, party.id)
    assert notices[-1]["target"] == "Alice"
    assert election.effective_ticket(book.state, party) == (ALICE.id, BOB.id)
    # O vice segue no partido dele
    assert party_of(book, BOB).abbr == "CCC"
    assert BOB.id not in party.members

    # Sai do partido e segue vice; sem partido, também pode ser convidado
    book.leave_party(BOB, CAMPAIGN_OPEN)
    assert election.effective_ticket(book.state, party) == (ALICE.id, BOB.id)
    book.withdraw_vice(ALICE, CAMPAIGN_OPEN)
    book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)
    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Bob", USERS)
    assert party.vice_id == BOB.id
    assert party.vice_accepted is False
    book.answer_vice(BOB, CAMPAIGN_OPEN, True, party.id)
    assert book.state.party_of(BOB.id) is None
    assert election.effective_ticket(book.state, party) == (ALICE.id, BOB.id)


def test_vice_cannot_be_a_bot_or_someone_on_another_ticket(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    found(book, BOB, "BBB", BLUE)

    with pytest.raises(ForbiddenError, match="Bot"):
        book.invite_vice(ALICE, CAMPAIGN_OPEN, "Robo", USERS)
    with pytest.raises(NotFoundError, match="na sala"):
        book.invite_vice(ALICE, CAMPAIGN_OPEN, "Ninguem", USERS)
    # Bob é o candidato padrão do BBB
    with pytest.raises(ConflictError, match="candidato pelo BBB"):
        book.invite_vice(ALICE, CAMPAIGN_OPEN, "Bob", USERS)

    book.set_ticket(BOB, CAMPAIGN_OPEN, "Bob", USERS)
    book.invite_vice(BOB, CAMPAIGN_OPEN, "Carla", USERS)
    book.answer_vice(CARLA, CAMPAIGN_OPEN, True, party_of(book, BOB).id)
    with pytest.raises(ConflictError, match="já é vice do BBB"):
        book.invite_vice(ALICE, CAMPAIGN_OPEN, "Carla", USERS)


def test_vice_of_another_ticket_does_not_run_for_her_own_party(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    found(book, BOB, "BBB", BLUE)
    book.join_party(CARLA, CAMPAIGN_OPEN, party_of(book, ALICE).id, Decimal(0))
    book.set_ticket(BOB, CAMPAIGN_OPEN, "Bob", USERS)
    book.invite_vice(BOB, CAMPAIGN_OPEN, "Carla", USERS)
    book.answer_vice(CARLA, CAMPAIGN_OPEN, True, party_of(book, BOB).id)

    with pytest.raises(ConflictError, match="é vice do BBB"):
        book.set_ticket(ALICE, CAMPAIGN_OPEN, "Carla", USERS)


def test_panel_lists_every_human_with_the_reason_when_blocked(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    found(book, BOB, "BBB", BLUE)
    networths = {u.id: Decimal(0) for u in USERS}

    def panel(user: PlayerDTO):
        return build_panel(book, settings(), USERS, user, CAMPAIGN_OPEN, networths)

    options = {o.nickname: o for o in panel(ALICE).vice_options}
    assert set(options) == {"Alice", "Bob", "Carla"}
    assert (options["Bob"].party_abbr, options["Bob"].blocked) == (
        "BBB",
        "candidato pelo BBB",
    )
    assert (options["Carla"].party_abbr, options["Carla"].blocked) == (None, None)
    assert panel(CARLA).vice_options == []

    book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)
    assert panel(CARLA).my_vices == []
    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Carla", USERS)
    [invited] = panel(CARLA).my_vices
    assert invited.phase is VicePhase.PENDING
    book.answer_vice(CARLA, CAMPAIGN_OPEN, True, party_of(book, ALICE).id)
    [accepted] = panel(CARLA).my_vices
    assert accepted.phase is VicePhase.ACCEPTED
    assert panel(BOB).my_vices == []
    options = {o.nickname: o for o in panel(BOB).vice_options}
    assert options["Carla"].blocked == "já é vice do AAA"


def test_registering_the_ticket_does_not_invite_the_vice(book: GovernmentBook, notices):
    found(book, ALICE, "AAA", RED)
    party = party_of(book, ALICE)

    book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)

    assert party.vice_id is None
    assert all(n["kind"] != GovernmentNoticeKind.VICE_INVITED.value for n in notices)


def test_withdrawing_the_invite_clears_the_slot_and_tells_the_vice(
    book: GovernmentBook, notices
):
    found(book, ALICE, "AAA", RED)
    party = party_of(book, ALICE)
    book.on_tick(USERS, CAMPAIGN_OPEN, False)
    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Bob", USERS)

    book.withdraw_vice(ALICE, CAMPAIGN_OPEN)

    assert party.vice_id is None
    assert notices[-1]["kind"] == GovernmentNoticeKind.VICE_WITHDRAWN.value
    assert notices[-1]["target"] == "Bob"
    with pytest.raises(ConflictError, match="retirar"):
        book.withdraw_vice(ALICE, CAMPAIGN_OPEN)


def test_two_parties_invite_the_same_person_and_accepting_one_declines_the_other(
    book: GovernmentBook, notices
):
    found(book, ALICE, "AAA", RED)
    found(book, BOB, "BBB", BLUE)
    book.on_tick(USERS, CAMPAIGN_OPEN, False)
    alice_party, bob_party = party_of(book, ALICE), party_of(book, BOB)
    networths = {u.id: Decimal(0) for u in USERS}

    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Carla", USERS)
    book.invite_vice(BOB, CAMPAIGN_OPEN, "Carla", USERS)
    invites = build_panel(
        book, settings(), USERS, CARLA, CAMPAIGN_OPEN, networths
    ).my_vices
    assert {i.party_id for i in invites} == {alice_party.id, bob_party.id}
    assert all(i.phase is VicePhase.PENDING for i in invites)

    book.answer_vice(CARLA, CAMPAIGN_OPEN, True, alice_party.id)

    assert (alice_party.vice_id, alice_party.vice_accepted) == (CARLA.id, True)
    assert (bob_party.vice_id, bob_party.vice_declined_id) == (None, CARLA.id)
    taken = [n for n in notices if n["kind"] == GovernmentNoticeKind.VICE_TAKEN.value]
    assert [n["target"] for n in taken] == ["Bob"]
    with pytest.raises(NotFoundError):
        book.answer_vice(CARLA, CAMPAIGN_OPEN, True, bob_party.id)


def test_new_invite_replaces_the_previous_one_and_tells_the_old_vice(
    book: GovernmentBook, notices
):
    found(book, ALICE, "AAA", RED)
    party = party_of(book, ALICE)
    book.on_tick(USERS, CAMPAIGN_OPEN, False)
    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Bob", USERS)

    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Carla", USERS)

    assert (party.vice_id, party.vice_accepted) == (CARLA.id, False)
    withdrawn = [
        n for n in notices if n["kind"] == GovernmentNoticeKind.VICE_WITHDRAWN.value
    ]
    assert [n["target"] for n in withdrawn] == ["Bob"]


def test_ticket_registration_closes_the_month_before_the_vote(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    book.on_tick(USERS, CAMPAIGN_OPEN, False)

    with pytest.raises(ConflictError, match="inscrição"):
        book.set_ticket(ALICE, date(2021, 10, 1), "Alice", USERS)


def test_only_members_run_on_the_ticket(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)

    with pytest.raises(NotFoundError, match="filiado"):
        book.set_ticket(ALICE, CAMPAIGN_OPEN, "Bob", USERS)
    with pytest.raises(ConflictError, match="diferentes"):
        book.invite_vice(ALICE, CAMPAIGN_OPEN, "Alice", USERS)


def test_replay_rebuilds_the_same_state(book: GovernmentBook, stored):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    book.donate(BOB, date(2021, 10, 10), party_of(book, ALICE).id, Decimal(500))
    book.on_tick(USERS, RUNOFF, False)
    book.on_tick(USERS, TERM_START, False)

    rebuilt = replay(stored)

    assert rebuilt.cycle == book.state.cycle
    assert rebuilt.term == book.state.term
    assert rebuilt.results == book.state.results
    assert {
        p.id: (p.members, p.campaign, p.radar) for p in rebuilt.parties.values()
    } == {p.id: (p.members, p.campaign, p.radar) for p in book.state.parties.values()}


def test_replay_rebuilds_the_ticket_and_the_accepted_vice(book: GovernmentBook, stored):
    found(book, ALICE, "AAA", RED)
    party = party_of(book, ALICE)
    book.join_party(BOB, CAMPAIGN_OPEN, party.id, Decimal(0))
    book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)
    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Bob", USERS)
    book.answer_vice(BOB, CAMPAIGN_OPEN, True, party.id)

    rebuilt = replay(stored)

    again = rebuilt.parties[party.id]
    assert again.founder_id == ALICE.id
    assert again.members == party.members
    assert (again.candidate_id, again.vice_id, again.vice_accepted) == (
        ALICE.id,
        BOB.id,
        True,
    )
    assert election.effective_ticket(rebuilt, again) == (ALICE.id, BOB.id)


def test_replay_rebuilds_the_declined_invite(book: GovernmentBook, stored):
    found(book, ALICE, "AAA", RED)
    party = party_of(book, ALICE)
    book.join_party(BOB, CAMPAIGN_OPEN, party.id, Decimal(0))
    book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)
    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Bob", USERS)
    book.answer_vice(BOB, CAMPAIGN_OPEN, False, party.id)

    declined = replay(stored).parties[party.id]

    assert (declined.vice_id, declined.vice_declined_id) == (None, BOB.id)


def test_resumed_book_starts_from_the_stored_events(
    book: GovernmentBook, engine, stored, notices
):
    found(book, ALICE, "AAA", RED, "8000")
    book.on_tick(USERS, date(2020, 11, 3), True)

    resumed = GovernmentBook(
        settings(),
        engine,
        lambda *_: None,
        lambda *_: Decimal(0),
        lambda *_: None,
        SEED,
        SOVEREIGN_FUND,
    )

    assert party_of(resumed, ALICE).campaign == party_of(book, ALICE).campaign
    assert resumed.state.last_collection == date(2020, 11, 1)


def test_panel_follows_the_phase_of_the_race(book: GovernmentBook):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    networths = {u.id: Decimal(1000 * u.id) for u in USERS}

    def panel(user: PlayerDTO, today: date):
        return build_panel(book, settings(), USERS, user, today, networths)

    assert panel(CARLA, date(2020, 5, 1)).phase is ElectionPhase.BEFORE_CAMPAIGN
    assert panel(CARLA, CAMPAIGN_OPEN).phase is ElectionPhase.CAMPAIGN
    assert panel(CARLA, CAMPAIGN_OPEN).can_found_or_join is True
    assert panel(ALICE, CAMPAIGN_OPEN).can_found_or_join is False
    assert panel(ALICE, CAMPAIGN_OPEN).can_edit_ticket is True
    assert panel(BOT, CAMPAIGN_OPEN).can_found_or_join is False

    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    between = panel(BOB, date(2021, 10, 10))
    assert between.phase is ElectionPhase.BETWEEN_ROUNDS
    assert between.can_donate is True
    assert panel(ALICE, date(2021, 10, 10)).can_donate is False
    assert between.last_result is not None
    assert between.last_result.round == 1

    book.on_tick(USERS, RUNOFF, False)
    assert panel(BOB, RUNOFF).phase is ElectionPhase.AWAITING_TERM

    book.on_tick(USERS, TERM_START, False)
    assert panel(BOB, TERM_START).term is not None


def test_party_standings_rank_player_parties_by_political_capital_and_not_by_networth(
    book: GovernmentBook, engine, market
):
    govern(book, engine)
    book.join_party(BOB, TERM_START, party_of(book, ALICE).id, Decimal(0))
    close_months(book, 2)
    networths = {
        ALICE.id: Decimal(3000),
        BOB.id: Decimal(2000),
        CARLA.id: Decimal(9000),
    }
    day = date(2022, 3, 1)

    panel = build_panel(book, settings(), USERS, ALICE, day, networths)

    [standing] = panel.party_standings
    capital = party_capital(book.state)[0][1]
    assert (standing.abbr, standing.members) == ("AAA", ["Alice", "Bob"])
    assert standing.capital == capital
    assert capital.total > 0
    assert panel.player_standings[0].nickname == "Carla"
    assert panel.player_standings[0].party_id is None


# Governar: medidas, Congresso, aprovação e impeachment

# Inflação na meta, SELIC no ponto neutro e bolsa em alta: os grupos miram acima de 50
GOOD_MARKET = approval_rules.Market(
    inflation=Decimal("0.03"),
    selic=Decimal("0.10"),
    stocks=Decimal("0.15"),
    target=Decimal("0.04"),
)
FIRST_VOTE = date(2022, 1, 31)
SECTORS = {
    "TAEE11": StockSegmentDTO(sector="Energia", segment="Transmissão"),
    "EGIE3": StockSegmentDTO(sector="Energia", segment="Geração"),
    "ITUB4": StockSegmentDTO(sector="Bancos", segment="Bancos"),
}


@pytest.fixture
def market(monkeypatch: pytest.MonkeyPatch):
    """O mercado que a aprovação lê; cada teste escolhe o dele."""

    def use(value: approval_rules.Market) -> None:
        monkeypatch.setattr(approval_rules, "market_on", lambda _day, *_: value)

    use(GOOD_MARKET)
    return use


@pytest.fixture
def bleak(monkeypatch: pytest.MonkeyPatch) -> None:
    """Um governo que nenhum grupo aprova: o alvo de todos é zero e a satisfação só desce."""
    monkeypatch.setattr(
        approval_rules,
        "group_target",
        lambda *_: approval_rules.GroupTarget(Decimal(0), []),
    )


def hold_vote_day(
    book: GovernmentBook, day: date = FIRST_VOTE, month_changed: bool = False
) -> PauseReason | None:
    """O dia de votação e o dia seguinte, em que a casa apura; devolve o motivo da pausa, se houve."""
    paused = book.on_tick(USERS, day, month_changed)
    return book.on_tick(USERS, day + timedelta(days=1), False) or paused


def close_months(book: GovernmentBook, count: int, first: date = FIRST_VOTE):
    """Fecha `count` meses do governo a partir do mês de `first`; devolve o motivo da última pausa."""
    paused = None
    year, month = first.year, first.month
    for _ in range(count):
        paused = hold_vote_day(book, congress.last_business_day(year, month))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return paused


def congress_says(monkeypatch: pytest.MonkeyPatch, approved: bool) -> None:
    """A casa inteira vota Sim (aprova) ou Não (rejeita), sem desobediência."""

    def count(_key, _seed, current: house.House, *_) -> house.Tally:
        blocs = {
            bloc.key: house.BlocVote(
                bloc.seats,
                approved,
                bloc.seats if approved else 0,
                0 if approved else bloc.seats,
                0,
            )
            for bloc in current.seated
        }
        yes = sum(v.yes for v in blocs.values())
        return house.Tally(yes, house.SEATS - yes, blocs)

    monkeypatch.setattr(house, "count", count)


def govern(book: GovernmentBook, engine, *, vice: bool = False) -> None:
    """Alice vence a eleição e toma posse; com `vice`, Bob é o vice dela."""
    engine.classification = SECTORS
    found(book, ALICE, "AAA", RED, "8000")
    if vice:
        book.join_party(BOB, CAMPAIGN_OPEN, party_of(book, ALICE).id, Decimal(0))
        book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)
        book.invite_vice(ALICE, CAMPAIGN_OPEN, "Bob", USERS)
        book.answer_vice(BOB, CAMPAIGN_OPEN, True, party_of(book, ALICE).id)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    book.on_tick(USERS, RUNOFF, False)
    book.on_tick(USERS, TERM_START, False)
    assert book.state.term is not None
    assert book.state.term.president_id == ALICE.id


def propose(book: GovernmentBook, rate="0.20") -> None:
    book.propose(
        ALICE, TERM_START, MeasureKind.STOCK_PROFIT_RATE, Decimal(rate), None, None
    )


def test_term_start_hands_the_office_to_the_player_president(
    book: GovernmentBook, engine, office
):
    govern(book, engine)

    assert office == [ALICE.id]
    assert book.state.term is not None


def test_only_the_president_proposes_and_the_queue_is_public(
    book: GovernmentBook, engine, market
):
    govern(book, engine)

    with pytest.raises(ForbiddenError):
        book.propose(
            BOB, TERM_START, MeasureKind.STOCK_PROFIT_RATE, Decimal("0.2"), None, None
        )
    propose(book)

    [queued] = book.state.measures.values()
    assert (queued.status, queued.before, queued.value) == (
        MeasureStatus.QUEUED,
        Decimal("0.15"),
        Decimal("0.20"),
    )
    with pytest.raises(ConflictError):
        propose(book, "0.25")
    with pytest.raises(ConflictError):
        book.propose(
            ALICE, TERM_START, MeasureKind.DAY_TRADE_RATE, Decimal("0.20"), None, None
        )


def test_sector_measure_needs_a_known_sector_and_segment(
    book: GovernmentBook, engine, market
):
    govern(book, engine)

    with pytest.raises(NotFoundError):
        book.propose(
            ALICE, TERM_START, MeasureKind.SECTOR_EXEMPT, None, "Mineração", None
        )
    with pytest.raises(NotFoundError):
        book.propose(
            ALICE, TERM_START, MeasureKind.SECTOR_EXEMPT, None, "Energia", "Bancos"
        )
    book.propose(ALICE, TERM_START, MeasureKind.SECTOR_EXEMPT, None, "Energia", None)
    assert book.tickers(book.state.measures[1]) == ["EGIE3", "TAEE11"]


def test_approved_measure_binds_only_ninety_days_after_the_vote(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    propose(book)
    congress_says(monkeypatch, True)

    hold_vote_day(book)

    measure = book.state.measures[1]
    assert measure.status is MeasureStatus.APPROVED
    assert measure.tally is not None
    assert measure.tally.yes == house.SEATS
    assert measure.effective == date(2022, 5, 1)
    before, after = date(2022, 4, 29), date(2022, 5, 2)
    assert book.policy(before).rates[LossPool.COMMON] == Decimal("0.15")
    assert book.policy(after).rates[LossPool.COMMON] == Decimal("0.20")
    assert engine.tax_policy_on(after).rates[LossPool.COMMON] == Decimal("0.20")


def test_congress_votes_only_on_the_last_business_day_of_the_month(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    propose(book)
    congress_says(monkeypatch, True)

    book.on_tick(USERS, date(2022, 1, 28), False)
    assert book.state.measures[1].status is MeasureStatus.QUEUED

    hold_vote_day(book)
    assert book.state.measures[1].status is MeasureStatus.APPROVED


def test_rejected_measure_comes_back_to_the_queue(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    propose(book)
    congress_says(monkeypatch, False)
    hold_vote_day(book)
    assert book.state.measures[1].status is MeasureStatus.REJECTED

    book.repropose(ALICE, date(2022, 2, 1), 1)

    assert book.state.measures[2].status is MeasureStatus.QUEUED
    with pytest.raises(ConflictError):
        book.repropose(ALICE, date(2022, 2, 1), 2)


def test_withdrawn_measure_is_not_voted(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    propose(book)
    congress_says(monkeypatch, True)

    book.withdraw(ALICE, TERM_START, 1)
    hold_vote_day(book)

    assert book.state.measures[1].status is MeasureStatus.WITHDRAWN
    with pytest.raises(ConflictError):
        book.withdraw(ALICE, FIRST_VOTE, 1)


def test_approval_is_measured_every_month_and_kept_for_the_chart(
    book: GovernmentBook, engine, market
):
    govern(book, engine)
    start = dict(book.state.satisfaction)

    hold_vote_day(book)

    [point] = book.state.approvals
    assert point.day == FIRST_VOTE
    # Cada grupo andou um terço do caminho até o alvo
    targets = required(book.approval(FIRST_VOTE)).targets
    for group, value in point.satisfaction.items():
        expected = approval_rules.next_satisfaction(start[group], targets[group].target)
        assert value == expected
    assert book.state.low_streak == 0
    # Fechado o mês, a mesma data não mede de novo
    hold_vote_day(book)
    assert len(book.state.approvals) == 1


def test_each_group_starts_satisfied_in_the_proportion_it_voted_for_the_winner(
    book: GovernmentBook, engine
):
    govern(book, engine)

    start = book.state.satisfaction
    assert set(start) == set(VoterGroup)
    assert all(0 < value < 100 for value in start.values())
    # A posse parte da fatia de cada grupo no vencedor: sai do 2º turno, que decidiu
    final = book.state.results[-1]
    assert final.round == 2
    winner_share = final.shares[required(final.winner_id)] * 100
    assert abs(approval_rules.overall(start) - winner_share) < 10


def test_president_wallet_is_frozen_and_the_others_keep_trading(
    book: GovernmentBook, engine
):
    govern(book, engine)

    with pytest.raises(ConflictError, match="carteira volta a operar"):
        book.ensure_can_trade(ALICE.client_id)
    book.ensure_can_trade(BOB.client_id)
    assert book.term_end() == date(2025, 12, 31)


def test_six_closings_below_the_floor_after_the_grace_remove_the_president(
    book: GovernmentBook, engine, market, bleak, office, notices, monkeypatch
):
    govern(book, engine, vice=True)
    propose(book)
    congress_says(monkeypatch, True)

    # No 1º ano o piso não conta: nenhum fechamento soma à contagem
    assert close_months(book, 12) is None
    assert book.state.low_streak == 0
    assert required(book.approval(date(2022, 12, 31))).value < approval_rules.FLOOR

    # Do 13º mês em diante a contagem corre; o aviso vem no 5º fechamento abaixo do piso
    assert close_months(book, 5, date(2023, 1, 31)) is None
    assert book.state.low_streak == 5
    assert GovernmentNoticeKind.IMPEACHMENT_WARNING.value in [
        n["kind"] for n in notices
    ]
    # O 6º fechamento abre o pedido; a casa o vota no dia de votação do mês seguinte
    assert close_months(book, 1, date(2023, 6, 30)) is None
    request = book.state.request
    assert request is not None
    assert request.vote_day == date(2023, 7, 31)
    propose(book, "0.25")
    assert close_months(book, 1, date(2023, 7, 31)) == PauseReason.IMPEACHMENT

    term = book.state.term
    assert term is not None
    assert (term.president_id, term.succession) == (BOB.id, True)
    assert office[-1] == BOB.id
    # A fila não votada de quem saiu some; o sucessor começa no ponto em que o governo caiu
    assert book.state.measures[2].status is MeasureStatus.DROPPED
    assert term.satisfaction == book.state.satisfaction
    assert book.state.approvals == []
    book.ensure_can_trade(ALICE.client_id)
    with pytest.raises(ConflictError):
        book.ensure_can_trade(BOB.client_id)
    assert book.state.impeachments[0].successor_id == BOB.id


# A catástrofe da economia: inflação, juro e desemprego nas alturas e a bolsa no chão
CATASTROPHE = approval_rules.Market(
    inflation=Decimal("0.22"),
    selic=Decimal("0.31"),
    stocks=Decimal("-0.998"),
    target=Decimal("0.03"),
    unemployment=Decimal("0.13"),
    premium=Decimal("0.06"),
)


def test_a_player_government_in_the_catastrophe_opens_the_request_at_the_eighteenth_closing(
    book: GovernmentBook, engine, market
):
    market(CATASTROPHE)
    govern(book, engine)

    # 12 meses de carência e 6 abaixo do piso: o pedido abre no 18º fechamento
    assert close_months(book, 17) is None
    assert book.state.low_streak == 5
    assert book.state.request is None
    assert close_months(book, 1, date(2023, 6, 30)) is None
    assert book.state.low_streak == 6
    assert book.state.request is not None


def test_a_computer_government_in_the_catastrophe_never_counts_the_floor(
    book: GovernmentBook, engine, market
):
    market(CATASTROPHE)
    govern(book, engine)
    heir = required(
        caretaker.successor(
            book.state.house_on(TERM_START),
            {p.id for p in book.state.computer_parties()},
        )
    )
    book._emit(
        GovernmentEventType.TERM_STARTED,
        TERM_START,
        party_id=heir.party_id,
        president_id=None,
        vice_id=None,
        consecutive=1,
    )

    assert close_months(book, 24) is None
    assert required(book.approval(date(2023, 12, 31))).value < approval_rules.FLOOR
    assert book.state.low_streak == 0
    assert book.state.request is None


def test_impeachment_hands_the_office_to_a_vice_from_another_party(
    book: GovernmentBook, engine, market, bleak, office, monkeypatch
):
    engine.classification = SECTORS
    found(book, ALICE, "AAA", RED, "8000")
    book.set_ticket(ALICE, CAMPAIGN_OPEN, "Alice", USERS)
    book.invite_vice(ALICE, CAMPAIGN_OPEN, "Carla", USERS)
    book.answer_vice(CARLA, CAMPAIGN_OPEN, True, party_of(book, ALICE).id)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    book.on_tick(USERS, RUNOFF, False)
    book.on_tick(USERS, TERM_START, False)

    assert close_months(book, 19) == PauseReason.IMPEACHMENT

    term = book.state.term
    assert term is not None
    assert (term.president_id, term.succession) == (CARLA.id, True)
    assert office[-1] == CARLA.id
    assert book.state.party_of(CARLA.id) is None


def test_impeachment_without_a_vice_hands_the_office_to_the_largest_computer_bloc(
    book: GovernmentBook, engine, market, bleak, headlines, monkeypatch
):
    govern(book, engine)

    assert close_months(book, 19) == PauseReason.IMPEACHMENT

    day = date(2023, 7, 31)
    heir = required(
        caretaker.successor(
            book.state.house_on(day), {p.id for p in book.state.computer_parties()}
        )
    )
    term = required(book.state.term)
    assert (term.president_id, term.party_id) == (None, heir.party_id)
    assert required(book.caretaker()).abbr == heir.abbr
    assert headlines[-1][1].text.endswith(f"{heir.abbr} assume o governo")
    # A carteira de quem saiu volta a operar, e jogador nenhum propõe no lugar do computador
    book.ensure_can_trade(ALICE.client_id)
    with pytest.raises(ForbiddenError):
        propose(book, "0.25")


def test_elected_computer_government_proposes_with_an_empty_queue(
    book: GovernmentBook, engine, market
):
    govern(book, engine)
    day = date(2022, 2, 1)
    heir = required(
        caretaker.successor(
            book.state.house_on(day), {p.id for p in book.state.computer_parties()}
        )
    )
    # O partido do computador vence a eleição: posse sem presidente e sem sucessão
    book._emit(
        GovernmentEventType.TERM_STARTED,
        TERM_START,
        party_id=heir.party_id,
        president_id=None,
        vice_id=None,
        consecutive=1,
    )
    term = required(book.state.term)
    assert (term.president_id, term.succession) == (None, False)
    assert required(book.caretaker()).id == heir.party_id
    assert book.governs()

    book.on_tick(USERS, day, False)
    [first] = book._queue()
    assert (first.proposer_id, first.party_id) == (None, heir.party_id)


def test_computer_government_proposes_by_its_voters_and_the_house_votes(
    book: GovernmentBook, engine, market, bleak, stored, monkeypatch
):
    govern(book, engine)
    close_months(book, 19)
    party = required(book.caretaker())

    # No pregão seguinte o computador leva à fila a medida que os eleitores dele mais querem
    book.on_tick(USERS, date(2023, 8, 1), False)
    [first] = book._queue()
    assert (first.proposer_id, first.party_id) == (None, party.id)
    assert book.proposer_name(first) == party.candidate_name
    bloc = required(book.state.house_on(date(2023, 8, 1)).of_party(party.id))
    baselines = {
        kind: required(book.latest_value(kind)) for kind in promises.GENERAL_KINDS
    }
    choice = required(caretaker.pick(bloc.mix, baselines, set()))
    assert (first.kind, first.value) == (choice.kind, choice.value)
    # A bancada do partido que governa vota Sim na medida dele
    orientations, _, _ = book.measure_orientations(first, date(2023, 8, 1))
    assert orientations[bloc.key] is True
    # A sala vê a medida na fila em nome do candidato do computador, e a aprovação corre
    panel = build_governance(book, engine, USERS, ALICE, date(2023, 8, 1), no_pay)
    assert [m.proposer for m in panel.queue] == [party.candidate_name]
    assert panel.approval is not None
    assert not panel.is_president

    # A casa vota no fechamento; a aprovação anda, e o piso não conta para o computador
    congress_says(monkeypatch, True)
    assert close_months(book, 3, date(2023, 8, 31)) is None
    assert book.state.measures[first.id].status is MeasureStatus.APPROVED
    assert len(book.state.approvals) == 3
    assert book.state.low_streak == 0
    assert book.state.request is None
    # Cada tipo de medida anda um passo por governo: a seguinte é de outro tipo
    kinds = [m.kind for m in book.state.measures.values() if book.is_current(m)]
    assert len(kinds) == len(set(kinds)) >= 3

    rebuilt = replay(stored)
    assert rebuilt.measures == book.state.measures
    assert rebuilt.term == book.state.term


def test_a_closing_above_the_floor_resets_the_streak(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    with monkeypatch.context() as bleak_month:
        bleak_month.setattr(
            approval_rules,
            "group_target",
            lambda *_: approval_rules.GroupTarget(Decimal(0), []),
        )
        close_months(book, 14)
    assert book.state.low_streak == 2

    # Um alvo alto leva a aprovação de volta acima do piso em poucos meses
    monkeypatch.setattr(
        approval_rules,
        "group_target",
        lambda *_: approval_rules.GroupTarget(Decimal(100), []),
    )
    close_months(book, 3, date(2023, 3, 31))

    assert book.state.low_streak == 0
    assert book.state.term is not None
    assert book.state.term.president_id == ALICE.id


def test_months_the_groups_approve_or_reprove_move_the_governing_party(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    party = party_of(book, ALICE)
    before = dict(party.rejection)

    def targets(group_targets: dict[VoterGroup, int]):
        monkeypatch.setattr(
            approval_rules,
            "group_target",
            lambda group, *_: approval_rules.GroupTarget(
                Decimal(group_targets[group]), []
            ),
        )

    # Metade dos grupos mira 100 (aprova) e a outra mira 0 (reprova), partindo do meio
    targets({g: 100 if i % 2 else 0 for i, g in enumerate(VoterGroup)})
    close_months(book, 6)

    approving = [g for i, g in enumerate(VoterGroup) if i % 2]
    reproving = [g for i, g in enumerate(VoterGroup) if not i % 2]
    for group in approving:
        assert party.term_support[group] > 0
        assert party.rejection[group] <= before[group]
    for group in reproving:
        assert party.term_support[group] < 0
        assert party.rejection[group] > before[group]


def test_replay_rebuilds_measures_approval_and_policy(
    book: GovernmentBook, engine, stored, market, monkeypatch
):
    govern(book, engine, vice=True)
    propose(book)
    congress_says(monkeypatch, True)
    hold_vote_day(book)

    resumed = GovernmentBook(
        settings(),
        engine,
        lambda *_: None,
        lambda *_: Decimal(0),
        lambda *_: None,
        SEED,
        SOVEREIGN_FUND,
    )

    assert resumed.state.measures == book.state.measures
    assert resumed.state.approvals == book.state.approvals
    assert resumed.state.satisfaction == book.state.satisfaction
    assert party_of(resumed, ALICE).term_support == party_of(book, ALICE).term_support
    assert resumed.policy(date(2022, 6, 1)).rates[LossPool.COMMON] == Decimal("0.20")


def test_measure_in_force_is_announced_on_its_day(
    book: GovernmentBook, engine, market, notices, monkeypatch
):
    govern(book, engine)
    propose(book)
    congress_says(monkeypatch, True)
    hold_vote_day(book)

    book.on_tick(USERS, date(2022, 4, 29), False)
    kinds = [n["kind"] for n in notices]
    assert GovernmentNoticeKind.MEASURE_IN_FORCE.value not in kinds
    book.on_tick(USERS, date(2022, 5, 2), False)

    kinds = [n["kind"] for n in notices]
    assert kinds.count(GovernmentNoticeKind.MEASURE_IN_FORCE.value) == 1


# Bandeiras, perfil e pesquisa


def test_party_needs_three_flags_without_both_extremes(book: GovernmentBook):
    with pytest.raises(UnprocessableEntityError, match="3 bandeiras"):
        found(book, ALICE, "AAA", RED, flags=FLAGS[:2])
    with pytest.raises(UnprocessableEntityError, match="não andam juntas"):
        found(
            book,
            ALICE,
            "AAA",
            RED,
            flags=[VoterValue.FREE_MARKET, VoterValue.SOCIAL_JUSTICE, FLAGS[0]],
        )


def test_approved_measure_moves_the_profile_of_the_governing_party(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    propose(book)
    congress_says(monkeypatch, True)

    hold_vote_day(book)

    # Subir o IR do ganho comum de 15% para 20% recua o mercado e avança a justiça social
    party = party_of(book, ALICE)
    assert party.radar[VoterValue.FREE_MARKET] == voters.RADAR_NEUTRAL - 6
    assert party.radar[VoterValue.SOCIAL_JUSTICE] == voters.RADAR_NEUTRAL + 6
    assert party.radar[VoterValue.DEVELOPMENT] == voters.RADAR_FLAG - 2
    assert [m.measure_id for m in party.moves] == [1]


def test_panel_publishes_the_poll_with_margin_and_the_exact_standing_to_members(
    book: GovernmentBook,
):
    found(book, ALICE, "AAA", RED)
    run_campaign(book)
    exact_rules = settings().model_copy(update={"poll_margin": False})

    def panel(user: PlayerDTO, rules: SimulationDTO):
        return build_panel(book, rules, USERS, user, date(2021, 9, 10), {})

    published = panel(ALICE, settings())
    exact = panel(ALICE, exact_rules)

    assert len(published.electorate) == len(VoterGroup)
    assert panel(CARLA, settings()).electorate == []
    poll, truth = published.polls[-1], exact.polls[-1]
    assert (poll.margin, truth.margin) == (voters.TOTAL_MARGIN, 0)
    for group, real in zip(poll.groups, truth.groups, strict=True):
        assert group.margin == voters.MARGINS[group.group]
        for shown, value in zip(group.entries, real.entries, strict=True):
            assert abs(shown.points - value.points) <= group.margin
    assert poll.entries != truth.entries
    assert published.runoff_race is None


def test_first_round_keeps_the_vote_of_each_group(book: GovernmentBook):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)

    first = book.state.results[-1]

    assert first.round == 1
    assert set(first.groups) == set(VoterGroup)


def test_map_publishes_the_poll_in_every_place_with_its_own_margin(
    book: GovernmentBook,
):
    found(book, ALICE, "AAA", RED)
    run_campaign(book)

    shown = build_map(book, settings(), ALICE, date(2021, 9, 10))

    assert shown.poll is not None
    assert shown.poll.runoff is False
    assert len(shown.places) == len(shown.poll.places) == 32
    margins = {p.code: p.margin for p in shown.places}
    assert (margins["SP"], margins["BA"], margins["AC"]) == (3, 5, 12)
    parties = {p.id for p in shown.parties}
    for local in shown.poll.places:
        assert {e.party_id for e in local.entries} == parties
    assert shown.viewer_party_id == party_of(book, ALICE).id
    assert shown.result is None


def test_map_without_poll_margin_is_exact_and_marks_no_margin(book: GovernmentBook):
    found(book, ALICE, "AAA", RED)
    run_campaign(book)
    exact_rules = settings().model_copy(update={"poll_margin": False})

    shown = build_map(book, exact_rules, ALICE, date(2021, 9, 10))

    assert {p.margin for p in shown.places} == {0}


def test_map_before_the_campaign_has_no_poll_but_keeps_the_rejection(
    book: GovernmentBook,
):
    found(book, ALICE, "AAA", RED)

    shown = build_map(book, settings(), ALICE, date(2020, 5, 1))

    assert shown.phase is ElectionPhase.BEFORE_CAMPAIGN
    assert shown.poll is None
    assert shown.result is None
    assert party_of(book, ALICE).id in {r.party_id for r in shown.rejection}
    assert all(len(r.places) == 32 for r in shown.rejection)


def test_map_between_the_rounds_has_only_the_finalists_and_the_result(
    book: GovernmentBook,
):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    finalists = set(book.state.results[-1].finalists)
    assert len(finalists) == 2

    shown = build_map(book, settings(), BOB, date(2021, 10, 10))

    assert shown.phase is ElectionPhase.BETWEEN_ROUNDS
    assert shown.result is not None
    assert shown.result.round == 1
    assert len(shown.result.places) == 32
    if shown.poll is not None:
        assert shown.poll.runoff is True
        for local in shown.poll.places:
            assert {e.party_id for e in local.entries} <= finalists


# Linha do tempo do mapa


def timeline_race(book: GovernmentBook) -> None:
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)


def test_timeline_in_the_campaign_has_the_polls_and_the_days_to_come(
    book: GovernmentBook,
):
    timeline_race(book)

    shown = build_timeline(book, settings(), date(2021, 9, 10), None)

    assert [(y.year, y.status) for y in shown.years] == [
        (2021, TimelineYearStatus.CURRENT)
    ]
    assert shown.year == 2021
    assert {p.id for p in shown.parties} >= {party_of(book, ALICE).id}
    kinds = [p.kind for p in shown.points]
    assert kinds.count(TimelinePointKind.FIRST_ROUND) == 1
    assert kinds.count(TimelinePointKind.RUNOFF) == 1
    assert kinds[-1] is TimelinePointKind.RUNOFF
    # As pesquisas mensais acontecidas trazem a pesquisa e um líder; as futuras, nada
    for point in shown.points:
        if point.happened:
            assert point.poll is not None
            assert point.poll.runoff is False
            assert 1 <= len(point.leaders) <= 2
        else:
            assert (point.poll, point.result, point.leaders) == (None, None, [])
    dates = [p.date for p in shown.points]
    assert dates == sorted(dates)
    assert not shown.points[-1].happened


def test_timeline_between_the_rounds_has_the_first_round_and_the_weekly_polls(
    book: GovernmentBook,
):
    timeline_race(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    finalists = set(book.state.results[-1].finalists)

    shown = build_timeline(book, settings(), date(2021, 10, 10), None)

    first = next(p for p in shown.points if p.kind is TimelinePointKind.FIRST_ROUND)
    assert first.happened
    assert first.result is not None and first.result.round == 1
    # A apuração traz a última pesquisa antes do turno para comparar
    assert first.result.previous_date is not None
    assert first.result.previous_date < FIRST_ROUND
    weekly = [p for p in shown.points if p.kind is TimelinePointKind.RUNOFF_POLL]
    assert weekly
    assert all(p.date > FIRST_ROUND for p in weekly)
    for point in weekly:
        if point.happened:
            assert point.poll is not None and point.poll.runoff
            assert set(point.leaders) <= finalists
    assert not shown.points[-1].happened


def test_timeline_keeps_the_calendar_order_when_a_weekly_poll_is_published_late(
    book: GovernmentBook,
):
    timeline_race(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    # A pesquisa do dia seguinte ao turno sai no tick de 3 dias depois, fora da grade semanal
    late = FIRST_ROUND + timedelta(days=3)
    book.on_tick(USERS, late, False)

    shown = build_timeline(book, settings(), late, None)

    keys = [(p.date, p.kind) for p in shown.points]
    assert [p.date for p in shown.points] == sorted(p.date for p in shown.points)
    assert any(p.date == late and p.happened for p in shown.points)
    assert len(keys) == len(set(keys))
    assert shown.points[-1].kind is TimelinePointKind.RUNOFF


def test_timeline_of_a_finished_year_is_all_history_with_the_winner(
    book: GovernmentBook,
):
    timeline_race(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    book.on_tick(USERS, RUNOFF, False)
    winner = book.state.results[-1].winner_id
    assert winner is not None

    shown = build_timeline(book, settings(), date(2021, 11, 10), 2021)

    done = next(y for y in shown.years if y.year == 2021)
    assert done.status is TimelineYearStatus.DONE
    assert done.winner is not None and done.winner.id == winner
    assert all(p.happened for p in shown.points)
    last = shown.points[-1]
    assert last.kind is TimelinePointKind.RUNOFF
    assert last.leaders == [winner]
    assert last.result is not None and last.result.round == 2
    # O ciclo que acabou não perde a série de pesquisas
    assert any(p.kind is TimelinePointKind.POLL for p in shown.points)


def test_timeline_unknown_year_falls_back_to_the_current_cycle(book: GovernmentBook):
    timeline_race(book)

    shown = build_timeline(book, settings(), date(2021, 9, 10), 1990)

    assert shown.year == 2021


def test_timeline_milestones_sit_between_the_two_polls_that_surround_them(
    book: GovernmentBook,
):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    for month in range(11, 13):
        book.on_tick(USERS, date(2020, month, 3), True)
    # No mesmo intervalo da promessa de um partido do computador
    action_day = date(2020, 11, 10)
    book.campaign_action(ALICE, action_day, CampaignActionKind.EVENT, RETIREES, None)
    for month in range(1, 10):
        book.on_tick(USERS, date(2021, month, 3), True)

    shown = build_timeline(book, settings(), date(2021, 9, 10), None)

    acted = [m for m in shown.milestones if m.kind is MilestoneKind.CAMPAIGN]
    assert len(acted) == 1
    same_slot = [m for m in shown.milestones if m.after == acted[0].after]
    assert {m.kind for m in same_slot} >= {
        MilestoneKind.CAMPAIGN,
        MilestoneKind.PROMISE,
    }
    assert acted[0].party_id == party_of(book, ALICE).id
    assert acted[0].after <= action_day < acted[0].before
    assert [i.group for i in acted[0].items] == [RETIREES]
    assert acted[0].region is not None


# Ações avulsas de campanha

ACTION_DAY = date(2020, 11, 10)
RETIREES = VoterGroup.RETIREES


@pytest.fixture
def dice(monkeypatch: pytest.MonkeyPatch):
    """Fixa o número que o dado vai dar; a TV rola dois dados com o mesmo número."""

    def fix(roll: int) -> None:
        monkeypatch.setattr(
            campaign,
            "roll_dice",
            lambda _seed, _id, kind: (
                (roll,) * (2 if kind is CampaignActionKind.TV else 1)
            ),
        )

    return fix


def two_parties(book: GovernmentBook) -> tuple[Party, Party]:
    found(book, ALICE, "AAA", RED)
    found(book, BOB, "BBB", BLUE)
    mine, rival = party_of(book, ALICE), party_of(book, BOB)
    # As ações saem do caixa do partido
    mine.cash = rival.cash = Decimal(100000)
    return mine, rival


def test_event_is_paid_on_click_and_lifts_the_group(
    book: GovernmentBook, engine: PoliticalEngine, notices
):
    mine, _ = two_parties(book)
    # O aviso da ação vai aos outros filiados do partido
    book.join_party(CARLA, CAMPAIGN_OPEN, mine.id, Decimal(0))
    book.on_tick(USERS, CAMPAIGN_OPEN, False)
    wallet = engine.get_cash(ALICE.client_id)
    cash = mine.cash
    spent = mine.spent
    support = mine.standing(RETIREES).support

    result = book.campaign_action(
        ALICE, ACTION_DAY, CampaignActionKind.EVENT, RETIREES, None
    )

    record = result.record
    price = campaign.PRICES[CampaignActionKind.EVENT]
    # A ação sai do caixa do partido e a carteira do filiado não muda
    assert mine.cash == cash - price
    assert engine.get_cash(ALICE.client_id) == wallet
    assert record.rolls == campaign.roll_dice(SEED, record.id, CampaignActionKind.EVENT)
    assert result.support_before == support
    assert mine.spent == spent + price
    assert mine.campaign[RETIREES] == pytest.approx(record.support)
    assert notices[-1]["kind"] == GovernmentNoticeKind.CAMPAIGN_ACTION.value
    assert notices[-1]["party_abbr"] == "AAA"


def test_any_member_acts_and_the_return_halves_for_the_whole_party(
    book: GovernmentBook, dice
):
    mine, _ = two_parties(book)
    book.join_party(CARLA, CAMPAIGN_OPEN, mine.id, Decimal(0))
    dice(10)

    first = book.campaign_action(
        ALICE, ACTION_DAY, CampaignActionKind.RALLY, RETIREES, None
    ).record
    second = book.campaign_action(
        CARLA, ACTION_DAY, CampaignActionKind.RALLY, RETIREES, None
    ).record
    other_group = book.campaign_action(
        ALICE, ACTION_DAY, CampaignActionKind.RALLY, WORKERS, None
    ).record
    next_month = book.campaign_action(
        ALICE, date(2020, 12, 2), CampaignActionKind.RALLY, RETIREES, None
    ).record

    assert (first.rate, second.rate) == (1, Decimal("0.5"))
    assert (other_group.rate, next_month.rate) == (1, 1)
    assert second.player_id == CARLA.id


def test_the_card_names_who_made_the_first_action_of_the_month(
    book: GovernmentBook, dice
):
    mine, _ = two_parties(book)
    book.join_party(CARLA, CAMPAIGN_OPEN, mine.id, Decimal(0))
    dice(10)
    book.campaign_action(ALICE, ACTION_DAY, CampaignActionKind.EVENT, RETIREES, None)
    book.campaign_action(
        CARLA, ACTION_DAY + timedelta(days=1), CampaignActionKind.EVENT, RETIREES, None
    )

    panel = build_campaign(book, [ALICE, CARLA], CARLA, ACTION_DAY + timedelta(days=2))

    event = next(a for a in panel.actions if a.action is CampaignActionKind.EVENT)
    by_group = {t.group: t for t in event.targets}
    assert by_group[RETIREES].uses_this_month == 2
    assert by_group[RETIREES].first_by == ALICE.nickname
    assert by_group[RETIREES].first_day == ACTION_DAY
    assert by_group[WORKERS].first_by is None
    assert by_group[WORKERS].first_day is None


def test_tv_reaches_every_group_with_the_higher_of_two_dice(
    book: GovernmentBook, monkeypatch: pytest.MonkeyPatch
):
    mine, _ = two_parties(book)
    monkeypatch.setattr(campaign, "roll_dice", lambda *_: (3, 16))

    record = book.campaign_action(
        ALICE, ACTION_DAY, CampaignActionKind.TV, None, None
    ).record

    assert record.roll == 16
    assert record.support > 0
    for group in VoterGroup:
        assert mine.campaign[group] == pytest.approx(record.support)


def test_attack_takes_support_from_the_rival_in_the_group(book: GovernmentBook, dice):
    mine, rival = two_parties(book)
    dice(10)

    record = book.campaign_action(
        ALICE, ACTION_DAY, CampaignActionKind.ATTACK, RETIREES, rival.id
    ).record

    assert rival.campaign[RETIREES] == pytest.approx(
        -campaign.NORMAL_GAIN[CampaignActionKind.ATTACK]
    )
    assert mine.campaign[RETIREES] == 0
    assert record.target_id == rival.id


def test_attack_disaster_backfires_as_rejection_for_the_attacker(
    book: GovernmentBook, dice
):
    mine, rival = two_parties(book)
    dice(1)

    book.campaign_action(
        ALICE, ACTION_DAY, CampaignActionKind.ATTACK, RETIREES, rival.id
    )

    assert mine.rejection[RETIREES] > 0
    assert rival.campaign[RETIREES] == 0


def test_event_repairs_rejection_up_to_the_campaign_limit(book: GovernmentBook, dice):
    mine, _ = two_parties(book)
    mine.rejection[RETIREES] = Decimal(10)
    dice(10)

    for day in range(2, 10):
        book.campaign_action(
            ALICE, date(2020, 11, day), CampaignActionKind.EVENT, RETIREES, None
        )

    assert mine.repaired[RETIREES] == campaign.EVENT_REPAIR_LIMIT
    assert mine.rejection[RETIREES] == 10 - campaign.EVENT_REPAIR_LIMIT


def test_failed_action_charges_nothing(book: GovernmentBook, engine: PoliticalEngine):
    mine, rival = two_parties(book)
    cash = mine.cash

    with pytest.raises(UnprocessableEntityError, match="grupo"):
        book.campaign_action(ALICE, ACTION_DAY, CampaignActionKind.EVENT, None, None)
    with pytest.raises(UnprocessableEntityError, match="todos os grupos"):
        book.campaign_action(ALICE, ACTION_DAY, CampaignActionKind.TV, RETIREES, None)
    with pytest.raises(NotFoundError, match="rival"):
        book.campaign_action(
            ALICE, ACTION_DAY, CampaignActionKind.ATTACK, RETIREES, None
        )
    with pytest.raises(ConflictError, match="rival"):
        book.campaign_action(
            ALICE, ACTION_DAY, CampaignActionKind.ATTACK, RETIREES, mine.id
        )
    with pytest.raises(UnprocessableEntityError, match="rival"):
        book.campaign_action(
            ALICE, ACTION_DAY, CampaignActionKind.EVENT, RETIREES, rival.id
        )
    assert mine.cash == cash

    mine.cash = Decimal(100)
    with pytest.raises(ConflictError, match="Caixa do partido insuficiente"):
        book.campaign_action(ALICE, ACTION_DAY, CampaignActionKind.TV, None, None)
    assert mine.cash == 100
    assert book.state.actions == []


def test_actions_are_for_members_during_the_campaign_until_the_eve(
    book: GovernmentBook,
):
    two_parties(book)

    with pytest.raises(ConflictError, match="partido"):
        book.campaign_action(CARLA, ACTION_DAY, CampaignActionKind.TV, None, None)
    with pytest.raises(ForbiddenError):
        book.campaign_action(BOT, ACTION_DAY, CampaignActionKind.TV, None, None)
    with pytest.raises(ConflictError, match="véspera"):
        book.campaign_action(ALICE, FIRST_ROUND, CampaignActionKind.TV, None, None)

    eve = FIRST_ROUND - timedelta(days=1)
    assert book.campaign_closed_reason(eve) is None
    book.campaign_action(ALICE, eve, CampaignActionKind.TV, None, None)


def test_between_the_rounds_only_the_finalists_act_until_the_eve(book: GovernmentBook):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    gap = date(2021, 10, 10)
    party_of(book, ALICE).cash = Decimal(100000)

    with pytest.raises(ConflictError, match="só os finalistas"):
        book.campaign_action(BOB, gap, CampaignActionKind.TV, None, None)
    with pytest.raises(ConflictError, match="véspera do 2º turno"):
        book.campaign_action(ALICE, RUNOFF, CampaignActionKind.TV, None, None)

    race = book.state.race
    assert race is not None
    before = race.groups[WORKERS].votes[party_of(book, ALICE).id]
    book.campaign_action(ALICE, gap, CampaignActionKind.EVENT, WORKERS, None)
    assert race.groups[WORKERS].votes[party_of(book, ALICE).id] >= before


def test_campaign_support_halves_every_three_months(book: GovernmentBook, dice):
    mine, _ = two_parties(book)
    dice(10)
    book.campaign_action(ALICE, ACTION_DAY, CampaignActionKind.RALLY, RETIREES, None)
    start = mine.campaign[RETIREES]

    book.on_tick(USERS, ACTION_DAY + timedelta(days=campaign.HALF_LIFE_DAYS), False)

    assert mine.campaign[RETIREES] == pytest.approx(start / 2)


def test_replay_restores_actions_decay_and_repairs(book: GovernmentBook, stored):
    _, rival = two_parties(book)
    book.campaign_action(ALICE, ACTION_DAY, CampaignActionKind.EVENT, RETIREES, None)
    book.campaign_action(ALICE, ACTION_DAY, CampaignActionKind.TV, None, None)
    book.campaign_action(
        ALICE, date(2020, 11, 12), CampaignActionKind.ATTACK, WORKERS, rival.id
    )
    book.on_tick(USERS, date(2020, 12, 20), False)
    book.state.advance(date(2020, 12, 20))

    rebuilt = replay(stored)
    rebuilt.advance(date(2020, 12, 20))

    assert rebuilt.actions == book.state.actions
    assert rebuilt.next_action_id == book.state.next_action_id
    for party_id, party in book.state.parties.items():
        again = rebuilt.parties[party_id]
        for group in VoterGroup:
            assert again.campaign[group] == pytest.approx(party.campaign[group])
        assert again.repaired == party.repaired


def test_computer_spends_part_of_its_monthly_budget_on_actions(
    book: GovernmentBook,
):
    # Dificuldade Normal: a fatia de ações da verba (60% de 8.000) cobre a TV
    book._factor = Decimal(1)
    found(book, ALICE, "AAA", RED, "8000")

    book.on_tick(USERS, date(2020, 11, 3), True)

    computers = {p.id for p in book.state.computer_parties()}
    actions = [a for a in book.state.actions if a.player_id is None]
    assert actions
    assert {a.party_id for a in actions} <= computers
    for computer in computers:
        paid = sum(a.price for a in actions if a.party_id == computer)
        assert paid <= book.state.parties[computer].spent


def test_actions_and_charges_reset_after_the_election(book: GovernmentBook):
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "2000", NICHE)
    run_campaign(book)
    book.campaign_action(ALICE, date(2021, 9, 10), CampaignActionKind.TV, None, None)

    book.on_tick(USERS, FIRST_ROUND, False)
    book.on_tick(USERS, RUNOFF, False)

    assert book.state.actions == []
    assert book.state.charges == []
    assert all(
        sum(p.repaired.values()) == 0 and p.spent == 0
        for p in book.state.parties.values()
    )


def test_campaign_panel_lists_prices_history_and_received_attacks(
    book: GovernmentBook, dice
):
    mine, _ = two_parties(book)
    dice(10)
    book.campaign_action(ALICE, ACTION_DAY, CampaignActionKind.EVENT, RETIREES, None)
    book.campaign_action(BOB, ACTION_DAY, CampaignActionKind.ATTACK, RETIREES, mine.id)

    panel = build_campaign(book, USERS, ALICE, ACTION_DAY)
    seen_by_rival = build_history(book, USERS, BOB, ACTION_DAY)

    assert panel.open is True
    assert panel.party_abbr == "AAA"
    assert [a.action for a in panel.actions] == list(CampaignActionKind)
    assert panel.rally_extremes.disaster == campaign.rally_times(DiceBand.DISASTER)
    assert panel.rally_extremes.viral == campaign.rally_times(DiceBand.VIRAL)
    event = next(a for a in panel.actions if a.action is CampaignActionKind.EVENT)
    retirees = next(t for t in event.targets if t.group is RETIREES)
    assert retirees.uses_this_month == 1
    assert retirees.rate == Decimal("0.5")
    assert retirees.repair_limit == campaign.EVENT_REPAIR_LIMIT
    assert {r.abbr for r in panel.rivals} == {"BBB"} | {
        p.abbr for p in book.state.computer_parties()
    }
    assert "AAA" not in {r.abbr for r in panel.rivals}
    kinds = [e.kind for e in panel.recent]
    assert CampaignEntryKind.ATTACK_RECEIVED in kinds
    received = next(
        e for e in panel.recent if e.kind is CampaignEntryKind.ATTACK_RECEIVED
    )
    assert received.rolls == [] and received.roll is None and received.price is None
    assert [e.kind for e in seen_by_rival.entries] == [CampaignEntryKind.ATTACK]
    assert seen_by_rival.entries[0].rolls == [10]


# Jornal da partida


def texts(headlines: list[tuple[date, Headline]], news_type: NewsType) -> list[str]:
    return [h.text for _, h in headlines if h.news_type is news_type]


def test_the_election_reaches_the_journal_from_the_campaign_to_the_inauguration(
    book: GovernmentBook, engine, headlines
):
    govern(book, engine)

    founded = texts(headlines, NewsType.PARTY_LIFE)[0]
    assert "Alice" in founded and "AAA" in founded
    [closed] = [
        t for t in texts(headlines, NewsType.ELECTION_CALENDAR) if "fechadas" in t
    ]
    assert "Alice pelo AAA" in closed
    results = texts(headlines, NewsType.ELECTION_RESULT)
    assert "Alice" in results[-1] and "2º turno" in results[-1]
    posse, house_seated = texts(headlines, NewsType.TERM_STARTED)
    assert "Alice" in posse and "2025" in posse
    assert "Congresso" in house_seated
    assert headlines[-1][0] == TERM_START


def test_the_proposal_and_the_withdrawal_reach_the_journal(
    book: GovernmentBook, engine, market, headlines
):
    govern(book, engine)
    headlines.clear()

    propose(book)
    [measure_id] = book.state.measures
    book.withdraw(ALICE, TERM_START, measure_id)

    proposed, withdrawn = texts(headlines, NewsType.MEASURE_PROPOSED)
    for text in (proposed, withdrawn):
        assert "Alice" in text
        assert "Ações: IR das vendas com lucro em 20%" in text
    assert proposed != withdrawn


def test_the_impeachment_names_the_president_who_falls(
    book: GovernmentBook, engine, market, bleak, headlines
):
    govern(book, engine)

    assert close_months(book, 19) == PauseReason.IMPEACHMENT

    last = texts(headlines, NewsType.ELECTION_RESULT)[-1]
    assert "Alice" in last and "AAA" in last


def test_the_engine_reads_the_risk_premium_from_the_budget(
    book: GovernmentBook, engine
):
    # A dívida de largada passa de 50% do PIB: o Tesouro já cobra prêmio no primeiro dia
    premium = engine.risk_premium_on(CAMPAIGN_OPEN)

    assert premium == book.budget().premium_on(CAMPAIGN_OPEN)


def test_preview_estimates_what_the_measure_does_to_the_budget(
    book: GovernmentBook, engine, market
):
    govern(book, engine)

    cut = book.preview(
        ALICE, TERM_START, MeasureKind.STOCK_PROFIT_RATE, Decimal("0.05"), None, None
    )
    raise_ = book.preview(
        ALICE, TERM_START, MeasureKind.DAY_TRADE_RATE, Decimal("0.30"), None, None
    )

    assert cut.budget.revenue_change < 0
    assert cut.budget.result_after < cut.budget.result_before
    assert cut.budget.debt_after > cut.budget.debt_before
    assert cut.budget.rate_before == Decimal("0.15")
    assert cut.budget.rate_after == Decimal("0.05")
    assert raise_.budget.revenue_change > 0
    assert raise_.budget.debt_after < raise_.budget.debt_before


def test_queue_budget_sums_the_queued_measures_on_the_current_policy(
    book: GovernmentBook, engine, market
):
    govern(book, engine)
    propose(book, "0.20")

    queue = budget_panel.queue_budget(
        book.budget(),
        book.latest_policy(),
        [m for m in book.state.measures.values() if m.status is MeasureStatus.QUEUED],
        TERM_START,
    )

    assert queue.total > 0
    assert queue.result_if_passes == queue.result_now + queue.total


def test_the_runoff_headline_calls_a_turnaround_when_the_first_round_leader_loses(
    book: GovernmentBook, engine, headlines
):
    govern(book, engine)
    first, second = book.state.results[0], book.state.results[1]
    finalists = second.finalists
    leader = max(finalists, key=lambda f: (first.points[f], -f))
    other = next(f for f in finalists if f != leader)

    assert book._turned_from(replace(second, winner_id=leader)) is None
    assert (
        book._turned_from(replace(second, winner_id=other))
        == second.tickets[leader].abbr
    )
    assert book._turned_from(replace(first, winner_id=other)) is None


@pytest.fixture
def legacy(book: GovernmentBook, office: list[int]) -> list[tuple[str, int, Decimal]]:
    """O que o livro entrega à partida ao pagar o legado, na ordem com a posse; cada salário vale R$ 1.000."""
    calls: list[tuple[str, int, Decimal]] = []

    def pay(user: PlayerDTO, salaries: Decimal) -> Decimal:
        calls.append(("legacy", user.id, salaries))
        return salaries * 1000

    book._on_legacy = pay
    book._on_office = lambda user, _day: calls.append(("office", user.id, Decimal(0)))
    return calls


def turn_over(book: GovernmentBook, *, president_id: int, consecutive: int) -> None:
    """Chega a posse seguinte: o mandato que acaba em 31 de dezembro dá lugar ao eleito."""
    incoming = Term(
        party_id=required(book.state.term).party_id,
        president_id=president_id,
        vice_id=None,
        start=date(2026, 1, 1),
        consecutive=consecutive,
    )
    book.state.pending_term = incoming
    book._start_term(date(2026, 1, 5), {user.id: user for user in USERS}, incoming)


def test_the_legacy_reaches_the_match_when_the_term_ends(
    book: GovernmentBook, engine, market, legacy, headlines
):
    govern(book, engine)
    legacy.clear()
    close_months(book, 3)
    earned = presidency.legacy_salaries(book.state.approvals)
    assert len(book.state.approvals) == 3
    assert earned > 0

    turn_over(book, president_id=BOB.id, consecutive=1)

    # O legado vai antes da posse do sucessor, pela aprovação do mandato que acabou
    assert legacy == [("legacy", ALICE.id, earned), ("office", BOB.id, Decimal(0))]
    [paid] = [t for t in texts(headlines, NewsType.TERM_STARTED) if "legado" in t]
    assert "Alice" in paid and format_money(earned * 1000) in paid
    assert book.state.approvals == []


def test_the_reelected_president_receives_the_first_term_legacy_at_the_turnover(
    book: GovernmentBook, engine, market, legacy
):
    govern(book, engine)
    legacy.clear()
    close_months(book, 3)
    earned = presidency.legacy_salaries(book.state.approvals)

    turn_over(book, president_id=ALICE.id, consecutive=2)

    assert legacy == [("legacy", ALICE.id, earned), ("office", ALICE.id, Decimal(0))]
    assert required(book.state.term).consecutive == 2


def test_a_term_without_closed_months_pays_no_legacy(
    book: GovernmentBook, engine, market, legacy
):
    govern(book, engine)
    legacy.clear()

    turn_over(book, president_id=BOB.id, consecutive=1)

    assert legacy == [("office", BOB.id, Decimal(0))]


def test_a_government_the_groups_reprove_leaves_no_legacy(
    book: GovernmentBook, engine, market, bleak, legacy, monkeypatch
):
    govern(book, engine, vice=True)
    legacy.clear()
    congress_says(monkeypatch, True)
    close_months(book, 2)
    assert presidency.legacy_salaries(book.state.approvals) == 0

    turn_over(book, president_id=BOB.id, consecutive=1)

    assert [call[0] for call in legacy] == ["office"]


def test_impeachment_pays_no_legacy(
    book: GovernmentBook, engine, market, bleak, legacy, monkeypatch
):
    govern(book, engine, vice=True)
    legacy.clear()
    propose(book)
    congress_says(monkeypatch, True)

    assert close_months(book, 12) is None
    assert close_months(book, 7, date(2023, 1, 31)) == PauseReason.IMPEACHMENT

    # Os pontos acumulados somem com o cargo e só a posse do sucessor chega ao jogo
    assert [call[0] for call in legacy] == ["office"]
    assert book.state.approvals == []


@pytest.fixture
def handovers(book: GovernmentBook) -> list[tuple[str, int]]:
    """A ordem em que o livro avisa a partida da saída de um presidente e da posse do outro."""
    calls: list[tuple[str, int]] = []
    book._on_leave_office = lambda user, _day: calls.append(("leave", user.id))
    book._on_office = lambda user, _day: calls.append(("office", user.id))
    return calls


def test_the_president_leaves_the_office_before_the_successor_takes_it(
    book: GovernmentBook, engine, market, handovers
):
    govern(book, engine)
    handovers.clear()

    turn_over(book, president_id=BOB.id, consecutive=1)

    assert handovers == [("leave", ALICE.id), ("office", BOB.id)]


def test_the_reelected_president_does_not_leave_the_office(
    book: GovernmentBook, engine, market, handovers
):
    govern(book, engine)
    handovers.clear()

    turn_over(book, president_id=ALICE.id, consecutive=2)

    assert handovers == [("office", ALICE.id)]


def test_impeachment_makes_the_president_leave_before_the_vice_takes_the_office(
    book: GovernmentBook, engine, market, bleak, handovers, monkeypatch
):
    govern(book, engine, vice=True)
    handovers.clear()
    propose(book)
    congress_says(monkeypatch, True)

    assert close_months(book, 12) is None
    assert close_months(book, 7, date(2023, 1, 31)) == PauseReason.IMPEACHMENT

    assert handovers == [("leave", ALICE.id), ("office", BOB.id)]


def test_each_month_close_records_the_public_accounts_once(
    book: GovernmentBook, engine, market, bleak, stored
):
    govern(book, engine)
    recorded_at_term_start = [
        e for e in stored if e.event_type is GovernmentEventType.BUDGET_MEASURED
    ]
    for day in (date(2022, 3, 1), date(2022, 3, 2), date(2022, 4, 1)):
        book.on_tick(USERS, day, True)

    measured = [
        e for e in stored if e.event_type is GovernmentEventType.BUDGET_MEASURED
    ][len(recorded_at_term_start) :]

    assert [e.payload["month"] for e in measured] == ["2022-02-28", "2022-03-31"]
    assert all(Decimal(e.payload["debt"]) > 0 for e in measured)
    assert replay(stored).last_budget_month == date(2022, 3, 31)


def test_the_first_record_is_the_starting_point_of_the_public_accounts(
    book: GovernmentBook, stored
):
    book.on_tick(USERS, date(2020, 1, 2), True)

    [first] = [e for e in stored if e.event_type is GovernmentEventType.BUDGET_MEASURED]

    assert first.payload["month"] == "2019-12-31"
    assert Decimal(first.payload["debt"]) > 0


@pytest.mark.parametrize(("first", "leaders"), [("36", [1, 2]), ("36.1", [1])])
def test_the_timeline_calls_a_technical_tie_up_to_two_margins(first, leaders):
    country = {1: Decimal(first), 2: Decimal(30)}

    assert _poll_leaders(country, 3) == leaders


def test_panel_map_and_timeline_name_the_same_leader_in_a_tight_race(
    book: GovernmentBook, monkeypatch: pytest.MonkeyPatch
):
    timeline_race(book)
    tight = voters.combine(
        {
            g: voters.GroupVote({1: Decimal("43.6"), 2: Decimal("43.4")}, Decimal(13))
            for g in VoterGroup
        }
    )
    monkeypatch.setattr(government_state.Poll, "vote", property(lambda _: tight))
    today = date(2021, 9, 10)

    panel = build_panel(book, settings(), USERS, ALICE, today, {})
    timeline = build_timeline(book, settings(), today, None)
    shown = build_map(book, settings(), ALICE, today)

    def of_regions(poll) -> int:
        totals = dict.fromkeys((1, 2), Decimal(0))
        for place in poll.places:
            if place.code in {r.value for r in Region}:
                for entry in place.entries:
                    share = places.share(Region(place.code))
                    totals[entry.party_id] += entry.points * share
        return max(totals, key=totals.__getitem__)

    country = {
        p.date: max(p.entries, key=lambda e: e.points).party_id for p in panel.polls
    }
    happened = [p for p in timeline.points if p.poll is not None]
    assert len(happened) == len(country)
    for point in happened:
        leader = country[point.date]
        assert (point.leaders[0], of_regions(point.poll)) == (leader, leader)
    assert shown.poll is not None
    assert of_regions(shown.poll) == country[shown.poll.date]


@pytest.fixture
def saved_rules(database: Engine) -> SimulationDTO:
    """Uma partida gravada no banco, com a Selic nas mãos do governo."""
    rules = settings().model_copy(update={"selic_control": SelicControl.GOVERNMENT})
    return rules.model_copy(
        update={"id": repository.simulation.create_simulation(rules)}
    )


@pytest.fixture
def open_saved_book(
    saved_rules,
    engine,
    notices,
    captured_events,
    indicators: SetIndicator,
    office,
    headlines,
) -> Callable[[], GovernmentBook]:
    """O livro sobre o repositório real: cada chamada abre a partida pelo que está no banco."""
    return lambda: new_book(engine, office, headlines, rules=saved_rules)


def state_facts(state: GovernmentState) -> dict[str, object]:
    """
    O estado como valores comparáveis, com as decisões do Copom no lugar do quadro delas.
    A cópia vai ao próprio dia, porque o partido recém-criado só ganha a data do apoio
    no avanço seguinte.
    """
    settled = deepcopy(state)
    settled.advance(required(settled.today))
    return {**vars(settled), "selic_board": settled.selic_board.decisions()}


def fail_after(monkeypatch: pytest.MonkeyPatch, handler: str, failing: str) -> None:
    """O `apply` do evento cujo payload tem `failing` estoura depois de mudar o estado."""
    original = getattr(government_state, handler)

    def broken(*args) -> None:
        original(*args)
        if failing in args[-1].values():
            raise RuntimeError("falha de propósito")

    monkeypatch.setattr(government_state, handler, broken)


def recorded(rules: SimulationDTO) -> list[GovernmentEventType]:
    return [e.event_type for e in repository.government.get_events(rules.id)]


def test_an_action_that_fails_while_applied_leaves_no_event_and_no_memory(
    open_saved_book, saved_rules, monkeypatch: pytest.MonkeyPatch
):
    book = open_saved_book()
    found(book, ALICE, "AAA", RED)
    events, state = recorded(saved_rules), state_facts(book.state)

    with monkeypatch.context() as patch:
        fail_after(patch, "_apply_party_founded", "BBB")
        with pytest.raises(RuntimeError):
            found(book, BOB, "BBB", BLUE)

    assert recorded(saved_rules) == events
    assert state_facts(book.state) == state
    assert state_facts(open_saved_book().state) == state

    found(book, BOB, "BBB", BLUE)

    assert party_of(book, BOB).abbr == "BBB"
    assert state_facts(open_saved_book().state) == state_facts(book.state)


def test_a_unit_that_falls_after_a_failed_savepoint_leaves_no_memory(
    open_saved_book, saved_rules, monkeypatch: pytest.MonkeyPatch
):
    book = open_saved_book()
    found(book, CARLA, "CCC", GREEN)
    events, state = recorded(saved_rules), state_facts(book.state)
    fail_after(monkeypatch, "_apply_party_founded", "BBB")
    second_day = CAMPAIGN_OPEN + timedelta(days=1)
    third_day = CAMPAIGN_OPEN + timedelta(days=2)

    with pytest.raises(RuntimeError, match="a unidade cai"), unit_of_work():
        found(book, ALICE, "AAA", RED, day=second_day)
        with pytest.raises(RuntimeError), savepoint():
            found(book, BOB, "BBB", BLUE, day=third_day)

        assert party_of(book, ALICE).abbr == "AAA"
        assert book.state.party_of(BOB.id) is None
        assert book.state.today == second_day
        raise RuntimeError("a unidade cai")

    assert recorded(saved_rules) == events
    assert state_facts(book.state) == state
    assert state_facts(open_saved_book().state) == state


def test_the_economy_reads_the_state_rebuilt_after_a_failed_decision(
    open_saved_book, saved_rules, monkeypatch: pytest.MonkeyPatch
):
    book = open_saved_book()
    tomorrow = CAMPAIGN_OPEN + timedelta(days=1)

    with monkeypatch.context() as patch:
        fail_after(patch, "_apply_selic_decided", "0.1375")
        with pytest.raises(RuntimeError):
            book.force_selic(CAMPAIGN_OPEN, Decimal("0.1375"))

    assert recorded(saved_rules) == []
    assert book.linked().layer.reacts(tomorrow)

    book.force_selic(CAMPAIGN_OPEN, Decimal("0.1400"))

    assert not book.linked().layer.reacts(tomorrow)


# Ministro do partido da base


def minister_in_office(
    book: GovernmentBook, engine, ministry: Ministry = Ministry.INFRASTRUCTURE
):
    """Bob entra na base com a pasta e passa a comandá-la."""
    found(book, BOB, "BBB", BLUE, "8000", NICHE)
    govern(book, engine)
    bloc = required(book.state.house_on(TERM_START).of_party(party_of(book, BOB).id))
    book.propose_deal(ALICE, TERM_START, bloc.key, ministry)
    book.answer_deal(BOB, TERM_START, True)


def propose_works_as(book: GovernmentBook, player: PlayerDTO) -> None:
    book.propose(
        player, TERM_START, MeasureKind.PUBLIC_WORKS, Decimal("0.012"), None, None
    )


def test_the_minister_proposes_in_the_ministry_and_the_president_is_left_out(
    book: GovernmentBook, engine, market
):
    minister_in_office(book, engine)

    with pytest.raises(ForbiddenError, match="só o ministro"):
        propose_works_as(book, ALICE)
    # Fora da pasta, o ministro segue sem poder de proposta
    with pytest.raises(ForbiddenError, match="presidente"):
        book.propose(
            BOB,
            TERM_START,
            MeasureKind.STOCK_PROFIT_RATE,
            Decimal("0.20"),
            None,
            None,
        )
    with pytest.raises(ForbiddenError, match="presidente"):
        book.propose(
            BOB, TERM_START, MeasureKind.SECTOR_EXEMPT, Decimal(1), "Bancos", None
        )
    with pytest.raises(ForbiddenError, match="presidente"):
        book.propose(
            BOB,
            TERM_START,
            MeasureKind.WELFARE_SPENDING,
            Decimal("0.02"),
            None,
            None,
        )
    assert book.state.measures == {}

    propose_works_as(book, BOB)

    [queued] = book.state.measures.values()
    assert queued.proposer_id == BOB.id


def test_the_minister_does_not_set_the_selic(
    engine, office, headlines, stored, notices, captured_events, market
):
    rules = settings().model_copy(update={"selic_control": SelicControl.GOVERNMENT})
    book = new_book(engine, office, headlines, rules=rules)
    minister_in_office(book, engine)

    with pytest.raises(ForbiddenError, match="presidente"):
        book.set_selic(BOB, TERM_START, None)


def test_the_measure_of_the_minister_goes_through_congress(
    book: GovernmentBook, engine, market, monkeypatch
):
    minister_in_office(book, engine)
    propose_works_as(book, BOB)
    congress_says(monkeypatch, True)

    hold_vote_day(book)

    [measure] = book.state.measures.values()
    assert measure.status is MeasureStatus.APPROVED
    assert measure.proposer_id == BOB.id
