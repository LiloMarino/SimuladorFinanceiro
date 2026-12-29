"""A página Governo: impostos em vigor, aprovação, fila do Congresso e a carteira do presidente."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from backend.core.copom import SELIC_STEP
from backend.core.dates import short_date
from backend.core.dto.government import (
    ApprovalDTO,
    ApprovalFactorDTO,
    ApprovalPointDTO,
    ApprovalSummaryDTO,
    ClosingDTO,
    FrozenPortfolioDTO,
    FrozenSliceDTO,
    GovernmentPanelDTO,
    GovernmentStatusDTO,
    GroupApprovalDTO,
    ImpeachmentDTO,
    ImpeachmentHeirDTO,
    InterestDTO,
    MeasureDTO,
    MinisterDTO,
    MonetaryDTO,
    PartyCandidateDTO,
    PresidencyDTO,
    SectorMeasureDTO,
    SectorOptionDTO,
    SegmentOptionDTO,
    TaxRowDTO,
    UpcomingEffectDTO,
    VoteDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.portfolio import PortfolioDTO
from backend.core.enum import (
    GroupVerdict,
    IndicatorSeries,
    MeasureKind,
    MeasureStatus,
    Ministry,
    SelicControl,
    VoterGroup,
)
from backend.core.indicators import (
    annual_index_rate,
    inflation_target,
    inflation_tolerance,
    recent_focus_rate,
)
from backend.features.economy import monetary
from backend.features.economy.growth import NEUTRAL_REAL_RATE
from backend.features.government import approval as approval_rules
from backend.features.government import budget as budget_rules
from backend.features.government import (
    budget_panel,
    congress,
    house,
    house_panel,
    presidency,
    promises,
    spending,
    spending_panel,
    voters,
)
from backend.features.government import measures as rules
from backend.features.government.budget import TaxRow
from backend.features.government.government_book import (
    SECTOR_EXTRA_LIMIT,
    GovernmentBook,
)
from backend.features.government.panel import (
    build_term,
    build_term_president,
    person_dto,
)
from backend.features.government.promise_panel import build_term_promises
from backend.features.government.state import (
    NEUTRAL_SATISFACTION,
    VIGENCE_DAYS,
    ApprovalPoint,
    Measure,
    Term,
)
from backend.features.tax_policy import DEFAULT_TAX_POLICY, TaxPolicy

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine


def _tax_value(policy: TaxPolicy, kind: MeasureKind) -> tuple[Decimal, Decimal | None]:
    """O valor em vigor de um imposto geral e, na renda fixa, o topo da tabela."""
    if kind is MeasureKind.FIXED_INCOME_TABLE:
        return policy.fixed_income_floor, policy.fixed_income_top_rate
    return rules.general_value(policy, kind) or Decimal(0), None


def _tax_row(
    kind: MeasureKind,
    policy: TaxPolicy,
    pending: MeasureDTO | None,
    promise: promises.Promise | None,
    tax_rows: list[TaxRow],
) -> TaxRowDTO:
    """Uma linha de imposto: o valor de hoje e o padrão, a arrecadação e a medida na fila."""
    value, top_value = _tax_value(policy, kind)
    default_value, default_top_value = _tax_value(DEFAULT_TAX_POLICY, kind)
    # O teto da isenção divide a linha de receita com a alíquota das vendas com lucro
    row = (
        None
        if kind is MeasureKind.STOCK_EXEMPTION
        else next(
            (r for r in tax_rows if r.key == budget_panel.ROW_OF_KIND[kind]), None
        )
    )
    return TaxRowDTO(
        kind=kind,
        value=value,
        top_value=top_value,
        default_value=default_value,
        default_top_value=default_top_value,
        revenue=row.revenue if row else None,
        difference=row.difference if row else None,
        pending=pending,
        promised=promise is not None,
        promised_target=promise.target if promise else None,
        floor=spending.floor_of(kind),
        limit=promises.limit_of(kind),
    )


def build_governance(
    book: GovernmentBook,
    engine: SimulationEngine,
    players: list[PlayerDTO],
    viewer: PlayerDTO,
    today: date,
    pay_of: Callable[[PlayerDTO, Decimal, date], Decimal],
) -> GovernmentPanelDTO:
    """`pay_of` converte salários do host em reais líquidos de um jogador no dia."""
    state = book.state
    people = {player.id: player for player in players}
    term = state.term
    president = book.president()
    is_president = president is not None and president.id == viewer.id
    current = book.approval(today)
    measures = sorted(state.measures.values(), key=lambda m: m.id)
    proposable = [k for k in MeasureKind if book.can_propose(viewer, k, today)]

    # As medidas que a chapa que governa prometeu: ganham a marca de promessa
    promised_keys = {p.key for p in term.promises} if term is not None else set()
    # As gerais levam também o valor prometido, que o selo e o diálogo mostram
    promised = (
        {p.kind: p for p in term.promises if p.sector is None}
        if term is not None
        else {}
    )

    gdp = book.budget().latest(today).gdp

    def result_change(measure: Measure) -> Decimal:
        return budget_panel.result_change(book.policy_before(measure), measure)

    def dto(measure: Measure) -> MeasureDTO:
        return _measure(
            measure,
            _nickname(people, measure.proposer_id) or book.proposer_name(measure),
            today,
            house_panel.vote_dto(book, viewer, today, measure),
            measure.kind in proposable,
            measures,
            promised_keys,
            result_change(measure),
            gdp,
            spending_panel.peak_inflation(measure, book.economy().intensity),
        )

    pending = [
        m
        for m in measures
        if m.status is MeasureStatus.QUEUED
        or (m.status is MeasureStatus.APPROVED and _waiting(m, today))
    ]
    rejected = [
        m
        for m in reversed(measures)
        if m.status is MeasureStatus.REJECTED
        and book.is_current(m)
        and not _retried(m, measures)
    ]
    policy = book.policy(today)
    tax_rows = budget_rules.tax_rows(policy)
    end = book.term_end()
    return GovernmentPanelDTO(
        today=today,
        term=build_term(term, state, people),
        computer_until_inauguration=term is None,
        is_president=is_president,
        term_end=end,
        proposable=proposable,
        my_ministry=book.ministry_of(viewer, today),
        ministers=_ministers(engine, book, today),
        next_election=book.cycle().first_round,
        next_inauguration=book.cycle().inauguration,
        congress=house_panel.build_congress(book, viewer, today),
        approval=_approval(book, current, viewer, today),
        taxes=[
            _tax_row(
                kind,
                policy,
                next((dto(m) for m in reversed(pending) if m.kind is kind), None),
                promised.get(kind),
                tax_rows,
            )
            for kind in promises.TAX_KINDS
        ],
        spending=spending_panel.spending_card(
            book.spending_timeline(),
            book.economy(),
            gdp,
            today,
            {m.kind: dto(m) for m in pending if m.kind.is_spending},
            promised,
        ),
        sector_measures=[
            SectorMeasureDTO(measure=dto(m), assets=len(book.tickers(m)))
            for m in reversed(measures)
            if m.kind.is_sector and m.status is MeasureStatus.APPROVED
        ],
        queue=[dto(m) for m in [*pending, *rejected]],
        queue_budget=budget_panel.queue_budget(
            book.budget(),
            book.latest_policy(),
            [m for m in pending if m.status is MeasureStatus.QUEUED],
            today,
            sum(
                (
                    result_change(m)
                    for m in pending
                    if m.status is MeasureStatus.APPROVED
                ),
                Decimal(0),
            ),
        ),
        next_vote=congress.next_vote_date(today),
        portfolio=(
            _portfolio(engine, president, end, pending, today)
            if president is not None and end is not None
            else None
        ),
        presidency=(
            _presidency(book.state.approvals, president, today, pay_of)
            if president is not None
            else None
        ),
        sectors=sector_options(engine, policy),
        sector_extra_limit=SECTOR_EXTRA_LIMIT,
        last_impeachment=_last_impeachment(book, people),
        vigence_days=VIGENCE_DAYS,
        promises=build_term_promises(book, viewer, today),
        monetary=monetary_card(book, today),
    )


def _ministers(
    engine: SimulationEngine, book: GovernmentBook, today: date
) -> list[MinisterDTO]:
    ministers = []
    for ministry in Ministry:
        minister = book.minister(ministry, today)
        if minister is None:
            continue
        portfolio = engine.get_portfolio(minister.client_id)
        ministers.append(
            MinisterDTO(
                ministry=ministry,
                nickname=minister.nickname,
                total_networth=portfolio.total_networth,
                slices=_slices(engine, portfolio),
            )
        )
    return ministers


def _last_impeachment(
    book: GovernmentBook, people: dict[int, PlayerDTO]
) -> ImpeachmentDTO | None:
    if not book.state.impeachments:
        return None
    fact = book.state.impeachments[-1]
    headline = book.impeachment_headline(fact, people)
    tally = book.ousting_tally(fact)
    bloc = book.heir_bloc(fact)
    term_end, next_election = book.mandate_after(fact.day)
    return ImpeachmentDTO(
        date=fact.day,
        headline=headline.text if headline else None,
        dek=headline.dek if headline else None,
        president=_player(people, fact.president_id),
        party_abbr=fact.party_abbr,
        successor=_player(people, fact.successor_id),
        heir=(
            ImpeachmentHeirDTO(
                abbr=bloc.abbr,
                color=bloc.color,
                candidate=PartyCandidateDTO(
                    nickname=None,
                    name=fact.heir_candidate or bloc.abbr,
                    color=bloc.color,
                ),
                seats=bloc.seats,
            )
            if bloc
            else None
        ),
        term_end=term_end,
        next_election=next_election,
        months=approval_rules.IMPEACHMENT_MONTHS,
        floor=approval_rules.FLOOR,
        yes=tally.yes,
        no=tally.no,
        votes_needed=house.IMPEACHMENT_VOTES,
    )


def _player(
    people: dict[int, PlayerDTO], player_id: int | None
) -> PartyCandidateDTO | None:
    """Quem ainda é jogador da partida, com o nome e a cor."""
    if player_id is None or player_id not in people:
        return None
    return person_dto(people, player_id)


def build_government_status(
    book: GovernmentBook,
    today: date,
    viewer: PlayerDTO,
    pay_of: Callable[[PlayerDTO, Decimal, date], Decimal],
) -> GovernmentStatusDTO:
    """O resumo do governo que as telas de qualquer página leem: o selo do topo e o congelamento do presidente."""
    state = book.state
    term = state.term
    president = book.president()
    end = book.term_end()
    current = book.approval(today)
    return GovernmentStatusDTO(
        computer_until_inauguration=term is None,
        is_president=president is not None and president.id == viewer.id,
        president=(
            build_term_president(
                term, state, {president.id: president} if president else {}
            )
            if term is not None
            else None
        ),
        approval=(
            _approval_summary(current, _approval_series(term, state.approvals))
            if current is not None and term is not None
            else None
        ),
        queued_measures=sum(
            m.status is MeasureStatus.QUEUED for m in state.measures.values()
        ),
        next_vote=congress.next_vote_date(today),
        frozen_until=end if president is not None else None,
        monthly_salary=(
            _monthly_salary(president, today, pay_of) if president is not None else None
        ),
    )


def market_expected_selic(book: GovernmentBook, today: date) -> Decimal:
    """
    A SELIC que o mercado espera para a próxima reunião: a base mais o desvio que ele
    espera do presidente (a regra do Banco Central mais o afastamento da última reunião).
    A base é a mediana do Focus quando a última pesquisa tem até 30 dias; sem ela (antes
    de nov/2004 ou no futuro gerado), é a SELIC da história no dia.
    """
    base = recent_focus_rate(IndicatorSeries.FOCUS_SELIC, today)
    if base is None:
        base = annual_index_rate(IndicatorSeries.SELIC, today, stored=True)
    points = book.linked().layer.expected_selic_points(today)
    return base + Decimal(str(round(points / 100, 6)))


def monetary_card(book: GovernmentBook, today: date) -> MonetaryDTO | None:
    if book.selic_control() is not SelicControl.GOVERNMENT:
        return None
    selic = book.selic_now(today)
    ipca = annual_index_rate(IndicatorSeries.IPCA, today)
    credibility = book.state.selic_board.credibility_on(today + timedelta(days=1))
    return MonetaryDTO(
        by_government=book.selic_by_government(),
        selic=selic,
        ipca=ipca,
        real_rate=selic - ipca,
        focus=market_expected_selic(book, today),
        neutral_real_rate=NEUTRAL_REAL_RATE,
        target=inflation_target(today),
        tolerance=inflation_tolerance(today),
        next_meeting=book.next_selic_meeting(today),
        cap=monetary.PRESIDENT_CAP,
        history_selic=book.selic_history(today),
        step=SELIC_STEP,
        floor=book.selic_floor(today),
        plan=book.state.selic_plan,
        credibility=credibility,
        credibility_premium=monetary.credibility_premium(credibility),
    )


def _nickname(people: dict[int, PlayerDTO], player_id: int | None) -> str | None:
    player = people.get(player_id) if player_id is not None else None
    return player.nickname if player else None


def _waiting(measure: Measure, today: date) -> bool:
    return measure.effective is not None and measure.effective > today


def _retried(rejected: Measure, measures: list[Measure]) -> bool:
    """A medida rejeitada que já voltou à fila (ou passou) não pede outra tentativa."""
    return any(
        m.id > rejected.id
        and (m.kind, m.sector, m.segment)
        == (rejected.kind, rejected.sector, rejected.segment)
        and m.status in (MeasureStatus.QUEUED, MeasureStatus.APPROVED)
        for m in measures
    )


def _measure(
    measure: Measure,
    proposer: str | None,
    today: date,
    vote: VoteDTO | None,
    can_propose: bool,
    measures: list[Measure],
    promised: set[tuple[MeasureKind, str | None, str | None]],
    budget_effect: Decimal,
    gdp: Decimal,
    inflation_effect: Decimal,
) -> MeasureDTO:
    queued = measure.status is MeasureStatus.QUEUED
    waiting = measure.status is MeasureStatus.APPROVED and _waiting(measure, today)
    days_left = (
        (measure.effective - today).days if waiting and measure.effective else None
    )
    return MeasureDTO(
        id=measure.id,
        kind=measure.kind,
        title=rules.title(measure),
        sector=measure.sector,
        segment=measure.segment,
        stake=measure.stake,
        value=measure.value,
        proposer=proposer or "?",
        proposed=measure.proposed,
        status=measure.status,
        vote_date=congress.next_vote_date(today) if queued else measure.decided,
        vote=vote,
        effective=measure.effective,
        waiting_days=VIGENCE_DAYS - days_left if days_left is not None else None,
        days_left=days_left,
        impact=approval_rules.measure_impact(measure),
        budget_effect=budget_effect,
        budget_amount=budget_effect * gdp,
        inflation_effect=inflation_effect,
        fulfills_promise=(
            measure.status in (MeasureStatus.QUEUED, MeasureStatus.APPROVED)
            and (measure.kind, measure.sector, measure.segment) in promised
        ),
        can_withdraw=can_propose and queued,
        can_repropose=(
            can_propose
            and measure.status is MeasureStatus.REJECTED
            and not _retried(measure, measures)
        ),
    )


def _approval_series(
    term: Term, measured: list[ApprovalPoint]
) -> list[tuple[date, dict[VoterGroup, Decimal]]]:
    """A satisfação de cada grupo na posse e, depois, em cada fechamento de mês."""
    start = {g: term.satisfaction.get(g, NEUTRAL_SATISFACTION) for g in VoterGroup}
    return [(term.start, start), *((p.day, p.satisfaction) for p in measured)]


def _overall_history(
    series: list[tuple[date, dict[VoterGroup, Decimal]]],
) -> list[ApprovalPointDTO]:
    """A aprovação geral da posse ao último fechamento."""
    return [
        ApprovalPointDTO(
            date=day, value=approval_rules.rounded(approval_rules.overall(values))
        )
        for day, values in series
    ]


def _overall_previous(
    series: list[tuple[date, dict[VoterGroup, Decimal]]],
) -> int | None:
    """A aprovação geral do fechamento anterior ao último."""
    if len(series) < 2:
        return None
    return approval_rules.rounded(approval_rules.overall(series[-2][1]))


def _approval_summary(
    current: approval_rules.Approval,
    series: list[tuple[date, dict[VoterGroup, Decimal]]],
) -> ApprovalSummaryDTO:
    return ApprovalSummaryDTO(
        value=current.value,
        previous=_overall_previous(series),
        floor=approval_rules.FLOOR,
        history=_overall_history(series),
    )


def _approval(
    book: GovernmentBook,
    current: approval_rules.Approval | None,
    viewer: PlayerDTO,
    today: date,
) -> ApprovalDTO | None:
    term = book.state.term
    if current is None or term is None:
        return None
    series = _approval_series(term, book.state.approvals)
    return ApprovalDTO(
        value=current.value,
        previous=_overall_previous(series),
        target=current.target,
        history=_overall_history(series),
        groups=[
            _group_approval(group, current, series) for group in _groups_by_weight()
        ],
        upcoming=[
            UpcomingEffectDTO(
                measure_id=m.id,
                description=(
                    f"A caminho: {rules.title(m)}, aprovada em "
                    f"{short_date(m.decided or today)}, pesa quando valer"
                ),
                effective=m.effective or today,
                impact=approval_rules.measure_impact(m),
            )
            for m in current.upcoming
        ],
        closes_on=congress.next_vote_date(today),
        reproves_below=int(voters.REPROVES_BELOW),
        approves_above=int(voters.APPROVES_ABOVE),
        floor=approval_rules.FLOOR,
        floor_applies=term.president_id is not None,
        low_streak=book.state.low_streak,
        impeachment_months=approval_rules.IMPEACHMENT_MONTHS,
        grace_until=approval_rules.grace_end(term),
        in_grace=approval_rules.in_grace(term, today.replace(day=1)),
        closing=_closing(book, viewer),
    )


def _groups_by_weight() -> list[VoterGroup]:
    return sorted(VoterGroup, key=lambda g: voters.WEIGHTS[g], reverse=True)


def _group_approval(
    group: VoterGroup,
    current: approval_rules.Approval,
    series: list[tuple[date, dict[VoterGroup, Decimal]]],
) -> GroupApprovalDTO:
    target = current.targets[group]
    satisfaction = current.satisfaction[group]
    return GroupApprovalDTO(
        group=group,
        weight=voters.WEIGHTS[group],
        readings=list(voters.READINGS[group]),
        satisfaction=approval_rules.rounded(satisfaction),
        target=approval_rules.rounded(target.target),
        verdict=voters.month_verdict(satisfaction),
        previous=(
            approval_rules.rounded(series[-2][1][group]) if len(series) > 1 else None
        ),
        history=[
            ApprovalPointDTO(date=day, value=approval_rules.rounded(values[group]))
            for day, values in series
        ],
        factors=[
            ApprovalFactorDTO(
                kind=f.kind,
                points=f.points.quantize(Decimal("0.1")),
                description=f.description,
                measure_id=f.measure_id,
            )
            for f in target.factors
        ],
    )


def _closing(book: GovernmentBook, viewer: PlayerDTO) -> ClosingDTO | None:
    """O que o último fechamento fez com o partido do presidente, para os filiados dele."""
    state = book.state
    term = state.term
    party = state.parties.get(term.party_id) if term and term.party_id else None
    if party is None or viewer.id not in party.members or not state.approvals:
        return None
    last = state.approvals[-1]
    verdicts = {g: voters.month_verdict(v) for g, v in last.satisfaction.items()}

    def groups(wanted: GroupVerdict) -> list[VoterGroup]:
        return [g for g in _groups_by_weight() if verdicts[g] is wanted]

    return ClosingDTO(
        month=last.day,
        party_abbr=party.abbr,
        approved=groups(GroupVerdict.APPROVES),
        reproved=groups(GroupVerdict.REPROVES),
        neutral=groups(GroupVerdict.NEUTRAL),
    )


def _monthly_salary(
    president: PlayerDTO,
    today: date,
    pay_of: Callable[[PlayerDTO, Decimal, date], Decimal],
) -> Decimal:
    """O salário líquido de hoje do presidente, em reais."""
    return pay_of(president, presidency.SALARY_MULTIPLE, today)


def _presidency(
    approvals: list[ApprovalPoint],
    president: PlayerDTO,
    today: date,
    pay_of: Callable[[PlayerDTO, Decimal, date], Decimal],
) -> PresidencyDTO:
    salaries = presidency.legacy_salaries(approvals)
    return PresidencyDTO(
        monthly_salary=_monthly_salary(president, today, pay_of),
        salary_multiple=presidency.SALARY_MULTIPLE,
        legacy_salaries=salaries,
        legacy_amount=pay_of(president, salaries, today),
        legacy_floor=presidency.LEGACY_FLOOR,
        legacy_per_point=presidency.LEGACY_PER_POINT,
        last_month_salaries=(
            presidency.month_salaries(approvals[-1]) if approvals else Decimal(0)
        ),
    )


def _share(portfolio: PortfolioDTO, value: Decimal) -> Decimal:
    """A fatia do valor no patrimônio bruto (caixa, renda variável e renda fixa)."""
    total = (
        portfolio.cash + portfolio.variable_income_value + portfolio.fixed_income_value
    )
    return value / total if total > 0 else Decimal(0)


def _slices(engine: SimulationEngine, portfolio: PortfolioDTO) -> list[FrozenSliceDTO]:
    """A carteira em fatias: cada setor, cada título de renda fixa e o caixa, da maior para a menor."""
    held = {p.ticker for p in portfolio.variable_income}
    slices = []
    for sector in portfolio.sectors:
        tickers = sorted(
            t
            for t, located in engine.classification.items()
            if t in held and located.sector == sector.sector
        )
        slices.append(
            FrozenSliceDTO(
                label=sector.sector or "Sem setor",
                tickers=tickers,
                share=_share(portfolio, sector.value),
            )
        )
    slices += [
        FrozenSliceDTO(
            label=pos.asset.name,
            tickers=[],
            share=_share(portfolio, pos.market_value),
        )
        for pos in portfolio.fixed_income
    ]
    slices.append(
        FrozenSliceDTO(
            label="Caixa", tickers=[], share=_share(portfolio, portfolio.cash)
        )
    )
    return sorted(slices, key=lambda s: s.share, reverse=True)


def _portfolio(
    engine: SimulationEngine,
    president: PlayerDTO,
    end: date,
    pending: list[Measure],
    today: date,
) -> FrozenPortfolioDTO:
    portfolio = engine.get_portfolio(president.client_id)
    return FrozenPortfolioDTO(
        nickname=president.nickname,
        total_networth=portfolio.total_networth,
        frozen_until=end,
        slices=_slices(engine, portfolio),
        interests=_interests(portfolio, pending, today),
    )


def _interests(
    portfolio: PortfolioDTO,
    pending: list[Measure],
    today: date,
) -> list[InterestDTO]:
    """Os setores do presidente que têm medida na fila ou esperando a vigência."""
    interests = []
    for measure in pending:
        if not measure.kind.is_sector:
            continue
        value = Decimal(0)
        for sector in portfolio.sectors:
            if sector.sector != measure.sector:
                continue
            if measure.segment is None:
                value = sector.value
            else:
                value = sum(
                    (s.value for s in sector.segments if s.segment == measure.segment),
                    Decimal(0),
                )
        if value > 0:
            interests.append(
                InterestDTO(
                    sector=rules.target_name(measure),
                    share=_share(portfolio, value),
                    measure_id=measure.id,
                    vote_date=(
                        congress.next_vote_date(today)
                        if measure.status is MeasureStatus.QUEUED
                        else None
                    ),
                    effective=measure.effective,
                )
            )
    return interests


def sector_options(
    engine: SimulationEngine, policy: TaxPolicy
) -> list[SectorOptionDTO]:
    by_sector: dict[str, dict[str, list[str]]] = {}
    for ticker, located in engine.classification.items():
        by_sector.setdefault(located.sector, {}).setdefault(located.segment, []).append(
            ticker
        )
    return [
        SectorOptionDTO(
            name=name,
            assets=sum(len(t) for t in segments.values()),
            rate=policy.sector_rate(name, None),
            tickers=sorted(t for tickers in segments.values() for t in tickers),
            segments=[
                SegmentOptionDTO(
                    name=seg,
                    assets=len(tickers),
                    rate=policy.sector_rate(name, seg),
                )
                for seg, tickers in sorted(segments.items())
            ],
        )
        for name, segments in sorted(by_sector.items())
    ]
