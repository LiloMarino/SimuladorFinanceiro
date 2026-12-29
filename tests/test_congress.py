"""O Congresso no livro do governo: a casa eleita, a orientação do líder, a votação e o impeachment votado."""

# As fixtures do livro vêm do módulo dos testes dele e entram como parâmetro de cada teste
# ruff: noqa: F401, F811

from __future__ import annotations

from copy import deepcopy
from datetime import date, timedelta
from decimal import Decimal

import pytest

from backend.core.enum import (
    GovernmentEventType,
    MeasureStatus,
    PauseReason,
    PendingType,
    PlaceKind,
    VoterGroup,
    VoterValue,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    ForbiddenError,
    UnprocessableEntityError,
)
from backend.features.government import governance, house
from backend.features.government.federations import Federation
from backend.features.government.governance import build_governance
from backend.features.government.government_book import GovernmentBook
from backend.features.government.house_panel import build_congress
from backend.features.government.map_panel import build_map
from backend.features.government.state import replay
from tests.fakes import no_pay
from tests.test_government_book import (
    ALICE,
    BLUE,
    BOB,
    CAMPAIGN_OPEN,
    CARLA,
    FIRST_ROUND,
    FIRST_VOTE,
    RED,
    RUNOFF,
    SECTORS,
    TERM_START,
    USERS,
    bleak,
    book,
    close_months,
    engine,
    found,
    govern,
    headlines,
    hold_vote_day,
    market,
    notices,
    office,
    party_of,
    propose,
    run_campaign,
    settings,
    stored,
)

QUEUED_DAY = date(2022, 1, 20)


def votes_say(monkeypatch: pytest.MonkeyPatch, yes: int) -> None:
    """A casa conta `yes` votos Sim em toda votação, sem detalhar as bancadas."""
    monkeypatch.setattr(
        house,
        "count",
        lambda *_: house.Tally(yes, house.SEATS - yes, {}),
    )


def alice_bloc(book: GovernmentBook) -> house.Bloc:
    bloc = book.state.house_on(TERM_START).of_party(party_of(book, ALICE).id)
    assert bloc is not None
    return bloc


# A casa eleita


def test_the_first_round_elects_a_house_that_takes_office_with_the_president(
    book: GovernmentBook, engine, market
):
    govern(book, engine)

    elected = book.state.elected_house()
    assert elected is not None
    assert sum(b.seats for b in elected.house.blocs) == house.SEATS
    assert elected.takes_office <= TERM_START
    # Antes da posse vale a casa do computador; depois, a eleita
    assert all(b.is_computer for b in book.state.house_on(elected.day).blocs)
    assert book.state.house_on(TERM_START) == elected.house
    assert alice_bloc(book).seats > 0


def test_the_three_computer_parties_always_sit_in_the_house(
    book: GovernmentBook, engine, market
):
    govern(book, engine)

    keys = {b.key for b in book.state.house_on(TERM_START).blocs}
    assert set(house.COMPUTER_KEYS.values()) <= keys


def test_a_resumed_game_rebuilds_the_same_house_and_guidance(
    book: GovernmentBook, engine, market, stored
):
    govern(book, engine)
    propose(book)
    book.guide(ALICE, QUEUED_DAY, 1, False)

    rebuilt = replay(stored)

    assert rebuilt.houses == book.state.houses
    assert rebuilt.orientations == book.state.orientations


# Cadeiras por região


def test_the_panels_show_the_seats_of_each_region(book: GovernmentBook, engine, market):
    before = build_map(book, settings(), ALICE, CAMPAIGN_OPEN)
    govern(book, engine)
    panel = build_congress(book, ALICE, TERM_START).house
    shown = build_map(book, settings(), ALICE, TERM_START)

    assert [(r.region, r.seats) for r in panel.regions] == list(
        house.REGION_SEATS.items()
    )
    assert panel.next_region in house.REGION_SEATS
    for each in panel.blocs:
        assert sum(each.region_seats.values()) == each.seats
    assert before.house_elected is None
    assert shown.house_elected == FIRST_ROUND
    for chamber in (before, shown):
        regions = [p for p in chamber.places if p.kind is PlaceKind.REGION]
        assert sum(p.seats or 0 for p in regions) == house.SEATS
        for region in regions:
            assert sum(b.seats for b in region.blocs) == region.seats
        states = [p for p in chamber.places if p.kind is PlaceKind.STATE]
        assert all(p.seats is None and not p.blocs for p in states)


def test_a_house_counted_in_the_whole_country_keeps_its_recorded_seats(
    book: GovernmentBook, engine, market, stored
):
    govern(book, engine)
    # O evento de uma casa apurada no país inteiro: sem a divisão por região, e com
    # cadeiras que a conta por região não daria
    index, event = next(
        (i, e)
        for i, e in enumerate(stored)
        if e.event_type is GovernmentEventType.HOUSE_ELECTED
    )
    payload = deepcopy(event.payload)
    del payload["regions"]
    recorded = {}
    for n, bloc in enumerate(payload["blocs"]):
        del bloc["region_seats"]
        bloc["seats"] = house.SEATS if n == 0 else 0
        recorded[bloc["key"]] = bloc["seats"]
    stored[index] = event.model_copy(update={"payload": payload})

    rebuilt = replay(stored).houses[-1].house

    assert {b.key: b.seats for b in rebuilt.blocs} == recorded
    assert rebuilt.regions == ()
    assert rebuilt.closest is None


# Orientação do líder


def test_only_the_leader_guides_the_bloc_until_the_end_of_the_vote_day(
    book: GovernmentBook, engine, market
):
    govern(book, engine, vice=True)
    propose(book)

    with pytest.raises(ForbiddenError):
        book.guide(BOB, QUEUED_DAY, 1, True)
    book.guide(ALICE, QUEUED_DAY, 1, True)
    book.guide(ALICE, FIRST_VOTE, 1, False)
    # Depois da apuração a medida já saiu da fila
    hold_vote_day(book)
    with pytest.raises(ConflictError, match="já foi votada"):
        book.guide(ALICE, FIRST_VOTE + timedelta(days=1), 1, True)


def test_the_guidance_given_on_the_vote_day_decides_the_evening_count(
    book: GovernmentBook, engine, market
):
    govern(book, engine, vice=True)
    propose(book)
    key = alice_bloc(book).key

    # De manhã o mês fecha e a medida segue na fila, com a orientação ainda aberta
    book.on_tick(USERS, FIRST_VOTE, False)
    measure = book.state.measures[1]
    assert measure.status is MeasureStatus.QUEUED
    book.guide(ALICE, FIRST_VOTE, 1, False)

    book.on_tick(USERS, FIRST_VOTE + timedelta(days=1), False)

    assert measure.status is not MeasureStatus.QUEUED
    assert measure.decided == FIRST_VOTE
    assert measure.tally is not None
    assert measure.tally.blocs[key].orientation is False


def test_the_panel_offers_the_guide_until_the_vote_day_ends(
    book: GovernmentBook, engine, market, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(governance, "_portfolio", lambda *_: None)
    govern(book, engine, vice=True)
    propose(book)
    book.on_tick(USERS, FIRST_VOTE, False)

    leader = build_governance(book, engine, USERS, ALICE, FIRST_VOTE, no_pay)

    vote = leader.queue[0].vote
    assert vote is not None and vote.guide is not None
    assert vote.guide.deadline == FIRST_VOTE


@pytest.mark.parametrize("orientation", [True, False])
def test_the_scenario_of_a_federation_leader_matches_the_vote_after_the_guidance(
    book: GovernmentBook,
    engine,
    market,
    monkeypatch: pytest.MonkeyPatch,
    orientation: bool,
):
    monkeypatch.setattr(governance, "_portfolio", lambda *_: None)
    govern(book, engine)
    propose(book)
    mine = alice_bloc(book)
    partner = next(
        b
        for b in book.state.house_on(QUEUED_DAY).seated
        if b.party_id not in (None, mine.party_id)
    )
    assert mine.party_id is not None and partner.party_id is not None
    book.state.federations[1] = Federation(
        id=1,
        parties=(mine.party_id, partner.party_id),
        candidate_party_id=mine.party_id,
        candidate_id=ALICE.id,
        name="Federação",
        cycle=1,
        formed_on=CAMPAIGN_OPEN,
        in_force_from=CAMPAIGN_OPEN,
        ends_on=date(2026, 1, 1),
    )
    monkeypatch.setattr(
        "backend.features.government.federations.orientation_party",
        lambda *_: mine.party_id,
    )

    def vote():
        panel = build_governance(book, engine, USERS, ALICE, QUEUED_DAY, no_pay)
        assert panel.queue[0].vote is not None
        return panel.queue[0].vote

    guide = vote().guide
    assert guide is not None
    [scenario] = [s for s in guide.scenarios if s.orientation is orientation]
    book.guide(ALICE, QUEUED_DAY, 1, orientation)
    after = vote()

    assert [b.orientation for b in after.blocs if b.key == partner.key] == [orientation]
    assert (scenario.low, scenario.high) == (after.low, after.high)
    assert scenario.pass_chance == after.pass_chance


def test_proposing_already_counts_as_yes_until_the_leader_chooses_otherwise(
    book: GovernmentBook, engine, market
):
    govern(book, engine)
    propose(book)
    measure = book.state.measures[1]
    key = alice_bloc(book).key

    orientations, guided, _ = book.measure_orientations(measure, QUEUED_DAY)
    assert (orientations[key], guided[key]) == (True, True)
    assert PendingType.UNGUIDED_VOTE not in [
        p.type for p in book.pending(ALICE, QUEUED_DAY)
    ]

    book.guide(ALICE, QUEUED_DAY, 1, False)
    orientations, guided, _ = book.measure_orientations(measure, QUEUED_DAY)
    assert (orientations[key], guided[key]) == (False, True)
    book.guide(ALICE, QUEUED_DAY, 1, True)
    orientations, _, _ = book.measure_orientations(measure, QUEUED_DAY)
    assert orientations[key] is True


def test_the_partner_that_decides_for_the_federation_still_has_to_guide(
    book: GovernmentBook, engine, market, monkeypatch: pytest.MonkeyPatch
):
    engine.classification = SECTORS
    found(book, ALICE, "AAA", RED, "8000")
    found(book, BOB, "BBB", BLUE, "8000")
    run_campaign(book)
    for day in (FIRST_ROUND, RUNOFF, TERM_START):
        book.on_tick(USERS, day, False)
    proposer, partner = party_of(book, ALICE), party_of(book, BOB)
    assert book.state.term is not None and book.state.term.president_id == ALICE.id
    propose(book)
    book.state.federations[1] = Federation(
        id=1,
        parties=(proposer.id, partner.id),
        candidate_party_id=proposer.id,
        candidate_id=ALICE.id,
        name="Federação",
        cycle=1,
        formed_on=CAMPAIGN_OPEN,
        in_force_from=CAMPAIGN_OPEN,
        ends_on=date(2026, 1, 1),
    )
    monkeypatch.setattr(
        "backend.features.government.federations.orientation_party",
        lambda *_: partner.id,
    )

    _, guided, _ = book.measure_orientations(book.state.measures[1], QUEUED_DAY)

    house_now = book.state.house_on(QUEUED_DAY)
    blocs = [house_now.of_party(proposer.id), house_now.of_party(partner.id)]
    assert [guided[b.key] for b in blocs if b is not None] == [False, False]
    assert PendingType.UNGUIDED_VOTE in [p.type for p in book.pending(BOB, QUEUED_DAY)]


def test_the_member_reads_how_the_party_votes_and_who_decided(
    book: GovernmentBook, engine, market, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(governance, "_portfolio", lambda *_: None)
    govern(book, engine, vice=True)
    propose(book)

    def own():
        panel = build_governance(book, engine, USERS, BOB, QUEUED_DAY, no_pay)
        vote = panel.queue[0].vote
        assert vote is not None and vote.guide is None and vote.own_bloc is not None
        return vote.own_bloc

    before = own()
    assert (before.bloc_key, before.led_by) == (alice_bloc(book).key, None)
    assert (before.leader, before.guided_by) == (ALICE.nickname, None)

    book.guide(ALICE, QUEUED_DAY, 1, False)

    assert own().guided_by == ALICE.nickname


def test_the_queue_shows_the_yearly_effect_in_reais_with_what_was_approved(
    book: GovernmentBook, engine, market, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(governance, "_portfolio", lambda *_: None)
    votes_say(monkeypatch, 60)
    govern(book, engine)
    propose(book)
    hold_vote_day(book)
    day = FIRST_VOTE + timedelta(days=1)

    panel = build_governance(book, engine, USERS, ALICE, day, no_pay)

    [measure] = panel.queue
    assert measure.status is MeasureStatus.APPROVED
    gdp = book.budget().latest(day).gdp
    assert measure.budget_amount == measure.budget_effect * gdp
    assert panel.queue_budget.total == measure.budget_effect
    assert panel.queue_budget.total_amount == measure.budget_amount


def test_the_leader_overrides_the_default_on_a_computer_government_measure(
    book: GovernmentBook, engine, market, bleak
):
    govern(book, engine)
    close_months(book, 19)
    day = date(2023, 8, 1)
    book.on_tick(USERS, day, False)
    [measure] = book._queue()
    bloc = book.state.house_on(day).of_party(party_of(book, ALICE).id)
    if bloc is None or bloc.seats == 0:
        pytest.skip("o partido de teste não elegeu cadeiras")
    default, guided, _ = book.measure_orientations(measure, day)
    assert guided[bloc.key] is False

    # Orientar o contrário do padrão vale, seja o padrão Sim ou Não
    for yes in (not default[bloc.key], default[bloc.key]):
        book.guide(ALICE, day, measure.id, yes)
        orientations, guided, _ = book.measure_orientations(measure, day)
        assert (orientations[bloc.key], guided[bloc.key]) == (yes, True)


def test_the_computer_blocs_vote_by_their_own_flags_without_a_leader(
    book: GovernmentBook, engine, market
):
    govern(book, engine)
    propose(book)

    _, guided, _ = book.measure_orientations(book.state.measures[1], QUEUED_DAY)

    computers = [k for k in guided if k < 0]
    assert computers
    assert not any(guided[k] for k in computers)


def test_the_leader_changes_the_default_guidance_by_value(
    book: GovernmentBook, engine, market
):
    govern(book, engine)
    party = party_of(book, ALICE)
    assert party.rules[VoterValue.FREE_MARKET] is False

    book.set_guidance_rule(ALICE, TERM_START, VoterValue.FREE_MARKET, True)

    assert party.rules[VoterValue.FREE_MARKET] is True
    assert party.rules[VoterValue.STABILITY] is True


def test_a_member_who_is_not_the_leader_cannot_change_the_default_guidance(
    book: GovernmentBook, engine, market
):
    govern(book, engine, vice=True)

    with pytest.raises(ForbiddenError):
        book.set_guidance_rule(BOB, TERM_START, VoterValue.FREE_MARKET, True)


def test_the_unguided_vote_is_a_pending_for_the_leader_until_the_bloc_is_guided(
    book: GovernmentBook, engine, market, bleak
):
    govern(book, engine)
    close_months(book, 19)
    day = date(2023, 8, 1)
    book.on_tick(USERS, day, False)
    [measure] = book._queue()
    book.join_party(BOB, day, party_of(book, ALICE).id, Decimal(0))

    def types(user):
        return [p.type for p in book.pending(user, day)]

    assert PendingType.UNGUIDED_VOTE in types(ALICE)
    assert PendingType.UNGUIDED_VOTE not in types(BOB)

    book.guide(ALICE, day, measure.id, True)

    assert PendingType.UNGUIDED_VOTE not in types(ALICE)


# Votação


def test_the_house_votes_the_queue_by_seats_and_a_majority_of_51_passes(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    propose(book)
    votes_say(monkeypatch, house.MAJORITY)

    hold_vote_day(book)

    measure = book.state.measures[1]
    assert measure.tally is not None
    assert (measure.tally.yes, measure.tally.no) == (51, 50)
    assert measure.status.value == "APPROVED"


def test_fifty_votes_do_not_pass_the_measure(
    book: GovernmentBook, engine, market, monkeypatch
):
    govern(book, engine)
    propose(book)
    votes_say(monkeypatch, house.MAJORITY - 1)

    hold_vote_day(book)

    assert book.state.measures[1].status.value == "REJECTED"


def test_a_real_vote_is_the_same_after_a_resume(
    book: GovernmentBook, engine, market, stored
):
    govern(book, engine)
    propose(book)
    hold_vote_day(book)

    rebuilt = replay(stored)

    assert rebuilt.measures[1].tally == book.state.measures[1].tally
    assert rebuilt.measures[1].status == book.state.measures[1].status


# Impeachment votado


def test_the_sixth_closing_opens_the_request_and_the_house_votes_it_next_month(
    book: GovernmentBook, engine, market, bleak, monkeypatch
):
    govern(book, engine)
    votes_say(monkeypatch, house.IMPEACHMENT_VOTES)

    assert close_months(book, 12) is None
    assert close_months(book, 5, date(2023, 1, 31)) is None
    assert book.state.request is None

    assert close_months(book, 1, date(2023, 6, 30)) is None
    request = book.state.request
    assert request is not None
    assert request.vote_day == date(2023, 7, 31)

    assert close_months(book, 1, date(2023, 7, 31)) == PauseReason.IMPEACHMENT
    assert book.state.request is None
    assert book.state.impeachment_votes[-1].approved is True


def test_sixty_seven_votes_keep_the_president_and_restart_the_count(
    book: GovernmentBook, engine, market, bleak, monkeypatch
):
    govern(book, engine)
    votes_say(monkeypatch, house.IMPEACHMENT_VOTES - 1)

    close_months(book, 18)
    assert book.state.request is not None

    assert close_months(book, 1, date(2023, 7, 31)) is None

    assert book.state.request is None
    assert book.state.impeachment_votes[-1].approved is False
    assert book.state.low_streak < 6
    assert book.state.term is not None
    assert book.state.term.president_id == ALICE.id


def test_the_impeachment_request_waits_for_the_house_without_removing_anyone(
    book: GovernmentBook, engine, market, bleak, office
):
    govern(book, engine)

    close_months(book, 18)

    assert book.state.request is not None
    assert book.state.term is not None
    assert book.state.term.president_id == ALICE.id


# Contribuição dividida


def test_the_contribution_splits_between_the_presidency_and_the_congress(
    book: GovernmentBook, engine
):
    book.found_party(
        ALICE,
        CAMPAIGN_OPEN,
        name="Partido AAA",
        abbr="AAA",
        color=RED,
        flags=[VoterValue.STABILITY, VoterValue.DEVELOPMENT, VoterValue.FREE_MARKET],
        contribution=Decimal(8000),
        congress=Decimal(4000),
    )
    party = party_of(book, ALICE)

    book.on_tick(USERS, date(2020, 11, 3), True)

    # A parte do Congresso vai direto para a casa; o resto e o fundo ficam no caixa do partido
    assert party.spent == Decimal(4000)
    assert party.cash == Decimal(12000)
    assert sum(party.house_campaign.values()) > 0


def test_a_party_without_congress_money_has_no_house_campaign(
    book: GovernmentBook, engine
):
    found(book, ALICE, "AAA", RED, "8000")
    party = party_of(book, ALICE)

    book.on_tick(USERS, date(2020, 11, 3), True)

    assert sum(party.house_campaign.values()) == 0


def test_the_congress_share_cannot_exceed_the_contribution(book: GovernmentBook):
    found(book, ALICE, "AAA", RED, "8000")

    with pytest.raises(UnprocessableEntityError, match="Congresso"):
        book.set_contribution(ALICE, CAMPAIGN_OPEN, Decimal(1000), Decimal(2000))

    book.set_contribution(ALICE, CAMPAIGN_OPEN, Decimal(1000), Decimal(1000))
    assert party_of(book, ALICE).congress[ALICE.id] == Decimal(1000)


# Painel


def test_the_panel_shows_the_house_the_queue_vote_and_the_leaders_guide(
    book: GovernmentBook, engine, market, monkeypatch
):
    monkeypatch.setattr(governance, "_portfolio", lambda *_: None)
    govern(book, engine, vice=True)
    propose(book)

    leader = build_governance(book, engine, USERS, ALICE, QUEUED_DAY, no_pay)
    member = build_governance(book, engine, USERS, BOB, QUEUED_DAY, no_pay)

    assert sum(b.seats for b in leader.congress.house.blocs) == house.SEATS
    vote = leader.queue[0].vote
    assert vote is not None
    assert vote.low is not None and vote.low <= (vote.high or 0)
    assert vote.guide is not None
    assert {s.orientation for s in vote.guide.scenarios} == {True, False}
    # Quem não lidera vê a votação, sem poder orientar
    member_vote = member.queue[0].vote
    assert member_vote is not None and member_vote.guide is None

    hold_vote_day(book)
    voted = build_governance(book, engine, USERS, ALICE, FIRST_VOTE, no_pay)
    closed = voted.queue[0].vote if voted.queue else None
    assert closed is None or closed.yes is not None
    assert voted.congress.history[0].yes + voted.congress.history[0].no == house.SEATS


# Impeachment aberto por jogador

# O 13º mês do mandato: a carência dos 12 primeiros já acabou
AFTER_GRACE = date(2023, 1, 15)
SECOND_VOTE = date(2023, 1, 31)


def govern_against_bob(book: GovernmentBook, engine) -> None:
    """Alice governa e Bob lidera o BBB, que senta na casa."""
    engine.classification = SECTORS
    found(book, ALICE, "AAA", RED)
    found(book, BOB, "BBB", BLUE)
    run_campaign(book)
    book.on_tick(USERS, FIRST_ROUND, False)
    book.on_tick(USERS, RUNOFF, False)
    book.on_tick(USERS, TERM_START, False)
    assert book.state.term is not None and book.state.term.president_id == ALICE.id
    bob_bloc = book.state.house_on(TERM_START).of_party(party_of(book, BOB).id)
    assert bob_bloc is not None and bob_bloc.seats > 0


def test_a_leader_with_seats_opens_the_request_while_the_approval_is_below_the_floor(
    book: GovernmentBook, engine, market, bleak, notices, headlines
):
    govern_against_bob(book, engine)
    close_months(book, 12)
    bbb = party_of(book, BOB)

    assert book.impeachment_block(bbb, AFTER_GRACE) is None
    book.request_impeachment(BOB, AFTER_GRACE)

    request = book.state.request
    assert request is not None
    assert (request.party_id, request.vote_day) == (bbb.id, SECOND_VOTE)
    assert book.state.requesters == {bbb.id}
    asked = [n for n in notices if n["kind"] == "IMPEACHMENT_REQUESTED"]
    assert asked[-1]["requested_by"] == "BBB"
    assert "BBB" in headlines[-1][1].text


def test_the_request_is_refused_outside_the_rules(
    book: GovernmentBook, engine, market, bleak
):
    govern_against_bob(book, engine)
    bbb = party_of(book, BOB)
    book.join_party(CARLA, CAMPAIGN_OPEN, bbb.id, Decimal(0))

    # O governo ainda está na carência
    with pytest.raises(ConflictError, match="piso de aprovação só vale"):
        book.request_impeachment(BOB, date(2022, 6, 15))

    close_months(book, 12)
    with pytest.raises(ForbiddenError, match="líder"):
        book.request_impeachment(CARLA, AFTER_GRACE)
    with pytest.raises(ConflictError, match="próprio governo"):
        book.request_impeachment(ALICE, AFTER_GRACE)

    book.request_impeachment(BOB, AFTER_GRACE)
    with pytest.raises(ConflictError, match="Já há um pedido"):
        book.request_impeachment(BOB, AFTER_GRACE)


def test_the_request_is_refused_while_the_approval_is_above_the_floor(
    book: GovernmentBook, engine, market
):
    govern_against_bob(book, engine)
    close_months(book, 12)

    with pytest.raises(ConflictError, match="só abre abaixo de"):
        book.request_impeachment(BOB, AFTER_GRACE)


def test_a_rejected_request_wears_the_requester_where_voters_still_approve_and_blocks_a_second(
    book: GovernmentBook, engine, market, bleak, monkeypatch
):
    govern_against_bob(book, engine)
    votes_say(monkeypatch, house.IMPEACHMENT_VOTES - 1)
    close_months(book, 12)
    bbb = party_of(book, BOB)
    book.request_impeachment(BOB, AFTER_GRACE)
    before = dict(bbb.rejection)

    # Na véspera da apuração dois grupos ainda aprovam o presidente; os outros estão abaixo do piso
    book.on_tick(USERS, SECOND_VOTE, False)
    pleased = {VoterGroup.INVESTORS, VoterGroup.WELFARE}
    for group in VoterGroup:
        book.state.satisfaction[group] = Decimal(60 if group in pleased else 10)
    book.on_tick(USERS, SECOND_VOTE + timedelta(days=1), False)

    assert book.state.impeachment_votes[-1].approved is False
    for group in VoterGroup:
        delta = bbb.rejection[group] - before[group]
        assert delta == (5 if group in pleased else 0)
    # O partido já usou o pedido do mandato
    assert book.state.requesters == {bbb.id}
    with pytest.raises(ConflictError, match="já pediu"):
        book.request_impeachment(BOB, date(2023, 2, 15))


def test_an_approved_request_removes_the_president_without_wearing_the_requester(
    book: GovernmentBook, engine, market, bleak, monkeypatch
):
    govern_against_bob(book, engine)
    votes_say(monkeypatch, house.IMPEACHMENT_VOTES)
    close_months(book, 12)
    bbb = party_of(book, BOB)
    book.request_impeachment(BOB, AFTER_GRACE)
    before = dict(bbb.rejection)

    assert hold_vote_day(book, SECOND_VOTE) == PauseReason.IMPEACHMENT

    assert book.state.impeachments
    assert bbb.rejection == before
    # O governo novo começa com os pedidos livres
    assert book.state.requesters == set()


def test_the_floor_request_opens_without_a_requester(
    book: GovernmentBook, engine, market, bleak
):
    govern(book, engine)

    close_months(book, 18)

    request = book.state.request
    assert request is not None and request.party_id is None
    assert book.state.requesters == set()


def test_a_resumed_game_rebuilds_the_requesters_and_the_wear(
    book: GovernmentBook, engine, market, bleak, stored, monkeypatch
):
    govern_against_bob(book, engine)
    votes_say(monkeypatch, house.IMPEACHMENT_VOTES - 1)
    close_months(book, 12)
    book.request_impeachment(BOB, AFTER_GRACE)

    rebuilt = replay(stored)

    assert rebuilt.request == book.state.request
    assert rebuilt.requesters == book.state.requesters
