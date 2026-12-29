"""A base do governo no Congresso para o painel: os aliados pagos com emenda, o hemiciclo e a prévia de uma proposta."""

from datetime import date
from decimal import Decimal

from backend.core.dto.government import (
    AmendmentSummaryDTO,
    BaseBlocDTO,
    BaseVoteDTO,
    CongressBaseDTO,
    DealDTO,
    DealPreviewDTO,
    MinistryDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.enum import DealStatus, Ministry
from backend.core.exceptions.http_exceptions import NotFoundError
from backend.core.utils import required
from backend.features.government import capital, house, sector_boost, voters
from backend.features.government import deals as deal_rules
from backend.features.government.deals import Deal
from backend.features.government.government_book import GovernmentBook
from backend.features.government.state import Party

# A verba de campanha por mês que renderia o apoio que um mês de acordo soma no grupo mais forte do aliado
CAMPAIGN_EQUIVALENT = voters.campaign_amount(deal_rules.MONTHLY_SUPPORT)


def build_base(
    book: GovernmentBook, players: list[PlayerDTO], viewer: PlayerDTO, today: date
) -> CongressBaseDTO:
    state = book.state
    people = {player.id: player for player in players}
    current = state.house_on(today)
    term = state.term
    president = book.president()
    governing = book.governing_bloc(today)
    governing_party = _party(book, term.party_id) if term else None
    mine = state.party_of(viewer.id)
    leading = mine is not None and mine.founder_id == viewer.id
    shown = [
        d
        for d in sorted(state.deals.values(), key=lambda d: d.id)
        if d.status is DealStatus.PENDING or d.in_force(today)
    ]
    proposal = book.incoming_deal(viewer)
    ratio = deal_rules.amendments(state.deals.values(), today)
    approval = book.approval(today)
    return CongressBaseDTO(
        governing_abbr=(governing_party.abbr if governing_party is not None else None),
        governing_seats=governing.seats if governing else 0,
        seats=book.base_seats(today),
        majority=house.MAJORITY,
        impeachment_votes=house.IMPEACHMENT_VOTES,
        president=president.nickname if president else None,
        is_president=president is not None and president.id == viewer.id,
        my_deal=next(
            (
                _deal(book, d, people, today)
                for d in shown
                if leading
                and mine is not None
                and d.party_id == mine.id
                and d.in_force(today)
            ),
            None,
        ),
        my_proposal=_deal(book, proposal, people, today) if proposal else None,
        deals=[_deal(book, d, people, today) for d in shown],
        blocs=[
            _bloc(book, bloc, people, today)
            for bloc in sorted(current.seated, key=lambda b: (-b.seats, b.key))
        ],
        ministries=[_ministry(book, m, people, today) for m in Ministry],
        ministry_share=capital.MINISTRY_SHARE,
        ministry_points=(
            approval.value * capital.MINISTRY_SHARE if approval else Decimal(0)
        ),
        amendments=AmendmentSummaryDTO(ratio=ratio, monthly=book.monthly(ratio, today)),
        last_vote=_last_vote(book, governing),
        blocker=(
            "O impeachment está em votação: nenhum acordo novo até o resultado."
            if state.request is not None
            else None
        ),
        answer_days=deal_rules.ANSWER_DAYS,
    )


def build_preview(
    book: GovernmentBook,
    players: list[PlayerDTO],
    today: date,
    bloc_key: int,
) -> DealPreviewDTO:
    """O que a proposta à bancada faz: preço, base, dívida no fim do mandato e se o computador deve aceitar."""
    people = {player.id: player for player in players}
    bloc = book.state.house_on(today).bloc(bloc_key)
    if bloc is None or bloc.seats == 0:
        raise NotFoundError("Esse partido não tem bancada na casa.")
    ratio = book.deal_price(bloc.abbr, bloc.seats, today)
    active = book.state.deal_of(bloc.key, today)
    base = book.base_seats(today)
    debt = book.deal_debt(ratio, today, active)
    likely, shared = book.deal_odds(bloc.abbr, bloc.party_id)
    blocker = book.deal_blocker(bloc, today)
    return DealPreviewDTO(
        bloc_key=bloc.key,
        abbr=bloc.abbr,
        name=bloc.name,
        color=bloc.color,
        seats=bloc.seats,
        leader=_leader(book, bloc, people),
        is_computer=likely is not None,
        centrao=bloc.abbr == deal_rules.CENTRAO,
        ratio=ratio,
        monthly=book.monthly(ratio, today),
        sector=book.computer_sector(bloc.abbr) if likely is not None else None,
        sector_boost=sector_boost.as_fraction(
            sector_boost.with_intensity(
                sector_boost.amendment_peak(ratio), book.economy().intensity
            )
        ),
        campaign_equivalent=CAMPAIGN_EQUIVALENT,
        start=today,
        end=required(book.term_end()),
        base_before=base,
        base_after=base if active is not None else base + bloc.seats,
        debt_before=debt[0] if debt else None,
        debt_after=debt[1] if debt else None,
        debt_end=debt[2] if debt else None,
        ally_groups=deal_rules.strongest_groups(bloc.mix),
        likely=likely,
        shared_flags=shared,
        blocker=blocker[0] if blocker else None,
    )


def _party(book: GovernmentBook, party_id: int | None) -> Party | None:
    return book.state.parties.get(party_id) if party_id is not None else None


def _leader(
    book: GovernmentBook, bloc: house.Bloc, people: dict[int, PlayerDTO]
) -> str | None:
    party = _party(book, bloc.party_id)
    if party is None or party.is_computer or party.founder_id is None:
        return None
    person = people.get(party.founder_id)
    return person.nickname if person else None


def _deal(
    book: GovernmentBook, deal: Deal, people: dict[int, PlayerDTO], today: date
) -> DealDTO:
    state = book.state
    current = state.house_on(today)
    bloc = current.bloc(deal.bloc_key)
    governing = book.governing_bloc(today)
    party = _party(book, deal.party_id)
    leader = people.get(party.founder_id) if party and party.founder_id else None
    votes = yes = 0
    for measure in state.measures.values():
        tally, decided = measure.tally, measure.decided
        if tally is None or decided is None or not deal.covers(decided):
            continue
        vote = tally.blocs.get(deal.bloc_key)
        if vote is not None:
            votes += 1
            yes += 1 if vote.orientation else 0
    seats = bloc.seats if bloc is not None else deal.seats
    base = book.base_seats(today)
    in_force = deal.in_force(today)
    days_left = (deal.end - today).days if in_force and deal.end else None
    return DealDTO(
        id=deal.id,
        bloc_key=deal.bloc_key,
        party_id=deal.party_id,
        abbr=deal.abbr,
        name=bloc.name if bloc else deal.abbr,
        color=bloc.color if bloc else None,
        seats=seats,
        status=deal.status,
        leader=(
            leader.nickname
            if leader is not None and party is not None and not party.is_computer
            else None
        ),
        is_computer=deal.is_computer,
        centrao=deal.abbr == deal_rules.CENTRAO,
        ratio=deal.ratio,
        monthly=book.monthly(deal.ratio, today),
        sector=(
            book.computer_sector(deal.abbr)
            if deal.sector is None
            and deal.is_computer
            and deal.status is DealStatus.PENDING
            else deal.sector
        ),
        segment=deal.segment,
        sector_boost=sector_boost.as_fraction(
            sector_boost.with_intensity(
                sector_boost.amendment_peak(deal.ratio), book.economy().intensity
            )
        ),
        campaign_equivalent=CAMPAIGN_EQUIVALENT,
        answer_by=deal.answer_by,
        start=deal.start,
        end=deal.end,
        days_left=days_left,
        demand_monthly=(
            book.monthly(deal.demand_ratio, today)
            if deal.demand_ratio is not None
            else None
        ),
        demand_by=deal.demand_by if in_force else None,
        demand_days_left=(
            (deal.demand_by - today).days
            if in_force and deal.demand_by is not None
            else None
        ),
        votes=votes,
        yes=yes,
        base_after=base - seats if in_force else base + seats,
        ally_groups=deal_rules.strongest_groups(bloc.mix if bloc else {}),
        government_groups=deal_rules.strongest_groups(
            governing.mix if governing else {}
        ),
        ministry=deal.ministry,
    )


def _ministry(
    book: GovernmentBook,
    ministry: Ministry,
    people: dict[int, PlayerDTO],
    today: date,
) -> MinistryDTO:
    deal = book.ministry_deal(ministry, today)
    minister = book.minister(ministry, today)
    if deal is None or minister is None:
        return MinistryDTO(
            ministry=ministry,
            minister=None,
            abbr=None,
            color=None,
            deal_id=None,
            blocker=book.ministry_blocker(ministry, today),
        )
    bloc = book.state.house_on(today).bloc(deal.bloc_key)
    return MinistryDTO(
        ministry=ministry,
        minister=minister.nickname,
        abbr=deal.abbr,
        color=bloc.color if bloc else None,
        deal_id=deal.id,
        blocker=book.ministry_blocker(ministry, today),
    )


def _bloc(
    book: GovernmentBook, bloc: house.Bloc, people: dict[int, PlayerDTO], today: date
) -> BaseBlocDTO:
    state = book.state
    term = state.term
    governing = term is not None and bloc.party_id == term.party_id
    ratio = book.deal_price(bloc.abbr, bloc.seats, today)
    blocker = None if governing else book.deal_blocker(bloc, today)
    return BaseBlocDTO(
        key=bloc.key,
        party_id=bloc.party_id,
        abbr=bloc.abbr,
        name=bloc.name,
        color=bloc.color,
        seats=bloc.seats,
        is_computer=bloc.is_computer,
        centrao=bloc.abbr == deal_rules.CENTRAO,
        leader=_leader(book, bloc, people),
        governing=governing,
        in_base=state.deal_of(bloc.key, today) is not None,
        pending=state.pending_deal_of(bloc.key) is not None,
        ratio=ratio,
        monthly=book.monthly(ratio, today),
        sector=book.computer_sector(bloc.abbr) if bloc.is_computer else None,
        sector_boost=sector_boost.as_fraction(
            sector_boost.with_intensity(
                sector_boost.amendment_peak(ratio), book.economy().intensity
            )
        ),
        blocker=blocker[0] if blocker else None,
        retry_from=blocker[1] if blocker else None,
        declined_on=state.last_refusal(bloc.key),
    )


def _last_vote(
    book: GovernmentBook, governing: house.Bloc | None
) -> BaseVoteDTO | None:
    """A votação de medida mais recente e quantos deputados da base votaram contra a orientação."""
    state = book.state
    decided = [m for m in state.measures.values() if m.tally is not None and m.decided]
    if not decided:
        return None
    last = max(decided, key=lambda m: (m.decided, m.id))
    tally, day = last.tally, last.decided
    if tally is None or day is None:
        return None
    base_keys = {d.bloc_key for d in state.deals.values() if d.covers(day)}
    if governing is not None:
        base_keys.add(governing.key)
    return BaseVoteDTO(
        day=day,
        defected=sum(v.defected for k, v in tally.blocs.items() if k in base_keys),
    )
