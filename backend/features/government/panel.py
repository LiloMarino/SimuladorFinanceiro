"""A página da eleição: o estado político traduzido para o que o jogador vê."""

from datetime import date
from decimal import Decimal

from backend.core.dto.government import (
    DonationDTO,
    ElectionDatesDTO,
    ElectionPanelDTO,
    ElectorateRowDTO,
    GroupScoreDTO,
    MyPartyDTO,
    MyViceDTO,
    PartyCandidateDTO,
    PartyDTO,
    PartyMemberDTO,
    PartyStandingDTO,
    PlayerStandingDTO,
    ProfileMoveDTO,
    RoundDonationDTO,
    RoundPartyDTO,
    RoundResultDTO,
    TermDTO,
    ValueMoveDTO,
    ValueScoreDTO,
    ViceOptionDTO,
    VoterGroupDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.simulation import SimulationDTO
from backend.core.enum import (
    ElectionPhase,
    GameType,
    PlayerKind,
    VicePhase,
    VoterGroup,
    VoterValue,
)
from backend.core.runtime.user_manager import UserManager
from backend.features.government import election, federations, voters
from backend.features.government import measures as rules
from backend.features.government.calendar import ElectionCycle
from backend.features.government.capital import party_capital
from backend.features.government.federation_panel import (
    options as federation_options,
)
from backend.features.government.federation_panel import (
    proposal_dto,
    standing_federations,
)
from backend.features.government.government_book import GovernmentBook
from backend.features.government.house_panel import guidance_rules
from backend.features.government.poll_panel import group_polls, poll_dto, publish
from backend.features.government.promise_panel import promise_dto, record_dto
from backend.features.government.runoff_panel import build_race, declaration_dto
from backend.features.government.state import (
    GovernmentState,
    Party,
    RoundResult,
    Term,
    Ticket,
)

DEFAULT_COLOR = "chart-1"


def build_panel(
    book: GovernmentBook,
    settings: SimulationDTO,
    players: list[PlayerDTO],
    viewer: PlayerDTO,
    today: date,
    networths: dict[int, Decimal],
) -> ElectionPanelDTO:
    state = book.state
    # Os números de campanha chegam a hoje com a queda do tempo aplicada
    state.advance(today)
    people = {player.id: player for player in players}
    phase = phase_of(state, book.cycle(), today)
    # Entre a apuração e a posse o ciclo já avançou: as datas são as da eleição que acabou
    cycle = book.cycle(
        state.cycle - 1 if phase is ElectionPhase.AWAITING_TERM else None
    )
    published = [
        publish(p.vote, p.day, book.seed, settings.poll_margin) for p in state.polls
    ]
    latest = published[-1] if published else None

    mine = state.party_of(viewer.id)
    is_founder = mine is not None and mine.founder_id == viewer.id

    return ElectionPanelDTO(
        today=today,
        phase=phase,
        election_year=cycle.first_round.year,
        dates=ElectionDatesDTO(
            campaign_start=cycle.campaign_start,
            affiliation_deadline=cycle.affiliation_deadline,
            ticket_deadline=cycle.ticket_deadline,
            first_round=cycle.first_round,
            runoff=cycle.runoff,
            donation_deadline=cycle.donation_deadline,
            inauguration=cycle.inauguration,
        ),
        groups=[_group(g) for g in VoterGroup],
        affinity_base=voters.AFFINITY_BASE,
        radar_neutral=voters.RADAR_NEUTRAL,
        radar_flag=voters.RADAR_FLAG,
        poll_margin=settings.poll_margin,
        parties=[
            _party(state, p, people, latest)
            for p in sorted(state.parties.values(), key=lambda p: p.id)
        ],
        undecided=latest.undecided if latest else voters.HUNDRED,
        polls=[
            poll_dto(poll.day, vote, settings.poll_margin)
            for poll, vote in zip(state.polls, published, strict=True)
        ],
        electorate=_electorate(state, mine) if mine is not None else [],
        runoff_race=(
            build_race(book, settings, viewer, people, today)
            if state.race is not None
            else None
        ),
        finalists=state.runoff or [],
        donations=[
            DonationDTO(
                date=d.day,
                nickname=_nickname(people, d.player_id),
                party_id=d.party_id,
                amount=d.amount,
            )
            for d in state.donations
        ],
        my_party=(
            MyPartyDTO(
                party_id=mine.id,
                is_founder=is_founder,
                is_candidate=election.effective_ticket(state, mine)[0] == viewer.id,
                contribution=mine.members[viewer.id],
                congress=mine.congress.get(viewer.id, Decimal(0)),
                cash=mine.cash,
                fund=book.fund_of(mine, today),
                guidance=guidance_rules(mine),
                seats=_seats(state, mine, today),
            )
            if mine is not None
            else None
        ),
        my_vices=_my_vices(state, viewer.id),
        vice_options=_vice_options(state, mine, players) if is_founder else [],
        can_found_or_join=(
            phase is not ElectionPhase.BETWEEN_ROUNDS
            and mine is None
            and viewer.kind != PlayerKind.BOT
        ),
        can_edit_ticket=(
            is_founder
            and not _follows_leader(state, mine)
            and phase is not ElectionPhase.BETWEEN_ROUNDS
            and cycle.campaign_start <= today <= cycle.ticket_deadline
        ),
        can_donate=(
            phase is ElectionPhase.BETWEEN_ROUNDS
            and mine is not None
            and mine.id not in (state.runoff or [])
            and today <= cycle.donation_deadline
        ),
        last_result=(
            _round(book, state.results[-1], people) if state.results else None
        ),
        results=[_round(book, r, people) for r in state.results],
        term=build_term(state.term, state, people),
        pending_term=build_term(state.pending_term, state, people),
        decides_match=settings.game_type is GameType.POLITICAL,
        player_standings=_players(state, players, networths),
        party_standings=_parties(state, people),
        computer_budget_factor=settings.computer_difficulty.budget_factor,
        federations=standing_federations(book, today),
        sent_proposal=(
            proposal_dto(book, sent, today)
            if (sent := _sent(book, mine, today))
            else None
        ),
        received_proposals=[
            proposal_dto(book, received, today)
            for received in _received(book, mine, today)
        ],
        federation_options=(
            federation_options(book, mine, today)
            if mine is not None and is_founder
            else []
        ),
        can_federate=is_founder and phase is not ElectionPhase.BETWEEN_ROUNDS,
        federation_block=(
            book.federation_ban(mine, state.cycle) if mine is not None else None
        ),
    )


def _sent(
    book: GovernmentBook, mine: Party | None, today: date
) -> federations.FederationProposal | None:
    return book.sent_federation(mine, today) if mine is not None else None


def _received(
    book: GovernmentBook, mine: Party | None, today: date
) -> list[federations.FederationProposal]:
    return book.received_federations(mine, today) if mine is not None else []


def _scores(scores: dict[VoterValue, Decimal]) -> list[ValueScoreDTO]:
    return [ValueScoreDTO(value=v, score=scores[v]) for v in VoterValue]


def _affinity(radar: dict[VoterValue, Decimal]) -> list[GroupScoreDTO]:
    return [GroupScoreDTO(group=g, score=voters.affinity(g, radar)) for g in VoterGroup]


def _group(group: VoterGroup) -> VoterGroupDTO:
    positions = voters.POSITIONS[group]
    return VoterGroupDTO(
        group=group,
        weight=voters.WEIGHTS[group],
        margin=voters.MARGINS[group],
        readings=list(voters.READINGS[group]),
        wants=_scores({v: (pos + 1) * 50 for v, pos in positions.items()}),
        flag_affinity=_scores(
            {v: voters.AFFINITY_PER_POSITION * pos for v, pos in positions.items()}
        ),
    )


def _electorate(state: GovernmentState, party: Party) -> list[ElectorateRowDTO]:
    """O apoio e a rejeição exatos do partido em cada grupo e a mudança entre as duas últimas pesquisas."""
    history = [p.standings[party.id] for p in state.polls if party.id in p.standings]
    before, after = (history[-2], history[-1]) if len(history) >= 2 else (None, None)
    rows = []
    for group in VoterGroup:
        now = party.standing(group)
        rows.append(
            ElectorateRowDTO(
                group=group,
                affinity=voters.affinity(group, party.radar),
                support=now.support,
                rejection=now.rejection,
                support_change=(
                    after[group].support - before[group].support
                    if before and after
                    else None
                ),
                rejection_change=(
                    after[group].rejection - before[group].rejection
                    if before and after
                    else None
                ),
            )
        )
    return rows


def _moves(state: GovernmentState, party: Party) -> list[ProfileMoveDTO]:
    return [
        ProfileMoveDTO(
            date=move.day,
            description=rules.title(state.measures[move.measure_id]),
            moves=[
                ValueMoveDTO(value=v, points=points)
                for v, points in move.changes.items()
            ],
        )
        for move in reversed(party.moves)
    ]


def phase_of(
    state: GovernmentState, cycle: ElectionCycle, today: date
) -> ElectionPhase:
    if state.runoff is not None:
        return ElectionPhase.BETWEEN_ROUNDS
    if state.pending_term is not None:
        return ElectionPhase.AWAITING_TERM
    if cycle.campaign_start <= today < cycle.first_round:
        return ElectionPhase.CAMPAIGN
    if state.term is not None:
        return ElectionPhase.TERM
    return ElectionPhase.BEFORE_CAMPAIGN


def _seats(state: GovernmentState, party: Party, today: date) -> int:
    bloc = state.house_on(today).of_party(party.id)
    return bloc.seats if bloc is not None else 0


def _nickname(people: dict[int, PlayerDTO], player_id: int | None) -> str:
    player = people.get(player_id) if player_id is not None else None
    return player.nickname if player else "?"


def _color(player_id: int) -> str:
    return UserManager.get_player_color(player_id) or DEFAULT_COLOR


def _vice_phase(party: Party, player_id: int) -> VicePhase:
    if party.vice_id != player_id:
        return VicePhase.NONE
    return VicePhase.ACCEPTED if party.vice_accepted else VicePhase.PENDING


def _follows_leader(state: GovernmentState, party: Party | None) -> bool:
    """O partido está numa federação desta eleição cuja chapa é do parceiro: candidato, vice e promessas vêm de lá."""
    if party is None:
        return False
    federation = state.federation_of(party.id, state.cycle)
    return federation is not None and federation.candidate_party_id != party.id


def _my_vices(state: GovernmentState, player_id: int) -> list[MyViceDTO]:
    """Os convites de vice de quem vê, um por chapa: vários aguardam resposta, no máximo um está aceito."""
    return [
        MyViceDTO(party_id=party.id, phase=_vice_phase(party, player_id))
        for party in state.player_parties()
        if party.vice_id == player_id
    ]


def _vice_options(
    state: GovernmentState, party: Party | None, players: list[PlayerDTO]
) -> list[ViceOptionDTO]:
    """Todo jogador da sala, com o partido dele e o motivo quando não pode ser convidado."""
    if party is None:
        return []
    options = []
    for player in players:
        if player.kind == PlayerKind.BOT:
            continue
        home = state.party_of(player.id)
        options.append(
            ViceOptionDTO(
                nickname=player.nickname,
                color=_color(player.id),
                party_abbr=home.abbr if home else None,
                blocked=election.vice_blocker(state, party, player.id),
            )
        )
    return options


def person_dto(
    people: dict[int, PlayerDTO], player_id: int | None
) -> PartyCandidateDTO | None:
    if player_id is None:
        return None
    player = people.get(player_id)
    return PartyCandidateDTO(
        nickname=player.nickname if player else "?",
        name=_nickname(people, player_id),
        color=_color(player_id),
    )


def _candidate(
    people: dict[int, PlayerDTO],
    candidate_id: int | None,
    computer_name: str | None,
) -> PartyCandidateDTO | None:
    if computer_name is not None:
        return PartyCandidateDTO(nickname=None, name=computer_name, color=None)
    return person_dto(people, candidate_id)


def _party(
    state: GovernmentState,
    party: Party,
    people: dict[int, PlayerDTO],
    latest: voters.Vote | None,
) -> PartyDTO:
    candidate_id, vice_id = election.effective_ticket(state, party)
    vice_phase = VicePhase.NONE
    shown_vice = party.vice_id
    if party.vice_id is not None and not party.is_computer:
        vice_phase = VicePhase.ACCEPTED if party.vice_accepted else VicePhase.PENDING
    elif party.vice_declined_id is not None and not party.is_computer:
        vice_phase = VicePhase.DECLINED
        shown_vice = party.vice_declined_id
    return PartyDTO(
        id=party.id,
        name=party.name,
        abbr=party.abbr,
        color=party.color,
        is_computer=party.is_computer,
        flags=list(party.flags),
        radar=_scores(party.radar),
        founding_radar=_scores(voters.initial_radar(party.flags)),
        affinity=_affinity(party.radar),
        founding_affinity=_affinity(voters.initial_radar(party.flags)),
        moves=_moves(state, party),
        founder=(
            _nickname(people, party.founder_id)
            if party.founder_id is not None
            else None
        ),
        founded=party.founded,
        members=[
            PartyMemberDTO(
                nickname=_nickname(people, player_id),
                color=_color(player_id),
                contribution=contribution,
                congress=party.congress.get(player_id, Decimal(0)),
                is_founder=player_id == party.founder_id,
                is_candidate=player_id == candidate_id,
                vice=_vice_phase(party, player_id),
            )
            for player_id, contribution in party.members.items()
        ],
        budget=party.budget,
        spent=party.spent,
        intention_points=latest.total.get(party.id, Decimal(0))
        if latest
        else Decimal(0),
        valid_share=(
            election.valid_shares(latest.total).get(party.id, Decimal(0))
            if latest
            else Decimal(0)
        ),
        candidate=_candidate(people, candidate_id, party.candidate_name),
        # O convidado aparece na chapa mesmo antes de aceitar
        vice=person_dto(people, shown_vice if shown_vice is not None else vice_id),
        vice_phase=vice_phase,
        ticket_chosen=party.candidate_id is not None,
        promises=[promise_dto(p) for p in party.promises],
        past_promises=[record_dto(r) for r in reversed(party.past_promises)],
    )


def _round(
    book: GovernmentBook, result: RoundResult, people: dict[int, PlayerDTO]
) -> RoundResultDTO:
    headline = book.round_headline(result, people)
    # Os apoios são declarados entre os turnos: é o resultado do 2º que os conta
    history = book.state.history_of(result.cycle) if result.round == 2 else None
    parties = [
        _round_party(pid, ticket, result, people)
        for pid, ticket in sorted(result.tickets.items())
    ]
    return RoundResultDTO(
        date=result.day,
        election_year=result.day.year,
        round=result.round,
        headline=headline.text if headline else None,
        dek=headline.dek if headline else None,
        parties=parties,
        finalists=result.finalists,
        winner=result.winner_id,
        groups=group_polls(
            voters.combine(result.groups),
            with_margin=False,
        ),
        not_voted=result.not_voted,
        declarations=[
            declaration_dto(d, people)
            for d in (history.declarations if history else [])
        ],
        donations=[
            RoundDonationDTO(party_id=pid, amount=amount)
            for pid, amount in sorted(result.donations.items())
        ],
    )


def _round_party(
    pid: int, ticket: Ticket, result: RoundResult, people: dict[int, PlayerDTO]
) -> RoundPartyDTO:
    return RoundPartyDTO(
        party_id=pid,
        abbr=ticket.abbr,
        name=ticket.name,
        color=ticket.color,
        is_computer=ticket.is_computer,
        candidate=_candidate(people, ticket.candidate_id, ticket.candidate_name),
        vice=person_dto(people, ticket.vice_id),
        points=result.points.get(pid, Decimal(0)),
        share=result.shares.get(pid, Decimal(0)),
        promises=[promise_dto(p) for p in ticket.promises],
    )


def build_term_president(
    term: Term, state: GovernmentState, people: dict[int, PlayerDTO]
) -> PartyCandidateDTO | None:
    """Quem governa: o jogador pelo apelido, ou o candidato do partido do computador."""
    party = state.parties.get(term.party_id) if term.party_id is not None else None
    return _candidate(
        people,
        term.president_id,
        party.candidate_name if party and party.is_computer else None,
    )


def build_term(
    term: Term | None, state: GovernmentState, people: dict[int, PlayerDTO]
) -> TermDTO | None:
    if term is None:
        return None
    return TermDTO(
        party_id=term.party_id,
        president=build_term_president(term, state, people),
        vice=person_dto(people, term.vice_id),
        start=term.start,
        consecutive=term.consecutive,
        succession=term.succession,
        promises=[promise_dto(p) for p in term.promises],
    )


def _players(
    state: GovernmentState, players: list[PlayerDTO], networths: dict[int, Decimal]
) -> list[PlayerStandingDTO]:
    standings = []
    for player in players:
        party = state.party_of(player.id)
        standings.append(
            PlayerStandingDTO(
                nickname=player.nickname,
                color=_color(player.id),
                party_id=party.id if party else None,
                total_networth=networths.get(player.id, Decimal(0)),
            )
        )
    return sorted(standings, key=lambda s: s.total_networth, reverse=True)


def _parties(
    state: GovernmentState, people: dict[int, PlayerDTO]
) -> list[PartyStandingDTO]:
    """Os partidos de jogador do maior capital político para o menor; o do computador fica fora."""
    return [
        PartyStandingDTO(
            party_id=p.id,
            abbr=p.abbr,
            name=p.name,
            color=p.color,
            members=[_nickname(people, u) for u in p.members],
            capital=capital,
        )
        for p, capital in party_capital(state)
    ]
