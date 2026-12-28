# ruff: noqa: F811
"""As métricas e o catálogo da rodada de Carreira, Governo & Política e Gestoras."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest

from backend.core import repository
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.events.government import GovernmentEventDTO
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.profession import AdministratorState, ProfessionPeriodDTO
from backend.core.dto.simulation import SimulationDTO
from backend.core.enum import (
    AchievementCategory,
    AchievementCode,
    CashflowEventType,
    EquityEventType,
    GameType,
    MeasureKind,
    OrderType,
    Profession,
    ProfessionAction,
    VoterGroup,
)
from backend.core.enum import GovernmentEventType as Event
from backend.core.repository.achievements import LifeLogRow
from backend.features.achievements import government_facts as facts_module
from backend.features.achievements import metrics
from backend.features.achievements.catalog import BY_CODE, CATALOG
from backend.features.achievements.evaluator import unlock_from_lobby
from backend.features.achievements.metrics import (
    MatchResult,
    Sources,
    short_cycle_gains,
)
from tests.test_achievements import (  # noqa: F401
    SETTINGS,
    START,
    FakeAchievements,
    context,
    fake,
    settings_with,
    snapshot,
)

WON = MatchResult(frozenset({1}), players_count=3, ended_by_goal=False)
LOST = MatchResult(frozenset({2}), players_count=3, ended_by_goal=False)
ALONE = MatchResult(frozenset({1}), players_count=1, ended_by_goal=False)


def starting(amount: str) -> Sources:
    return Sources(starting_cash=lambda _player_id: Decimal(amount))


def rules(**rules: object) -> SimulationDTO:
    """As regras da sala com as combinações que o formulário validaria, postas direto."""
    return SETTINGS.model_copy(update=rules)


def value(
    name: str,
    *,
    snap=None,
    match: MatchResult = metrics.NO_MATCH,
    settings: SimulationDTO = SETTINGS,
    sources: Sources | None = None,
) -> Decimal:
    ctx = context(snap or snapshot(), match, settings, sources or Sources())
    return ctx.value(name)


def patch(monkeypatch: pytest.MonkeyPatch, target, name: str, result) -> None:
    monkeypatch.setattr(target, name, lambda *_args, **_kwargs: result)


# --------------------------------------------------
# O catálogo
# --------------------------------------------------


def test_catalog_has_96_achievements_in_every_category():
    assert len(CATALOG) == 96
    assert {a.category for a in CATALOG} == set(AchievementCategory)
    assert {
        AchievementCategory.GOVERNMENT,
        AchievementCategory.FUNDS,
        AchievementCategory.CAREER,
        AchievementCategory.BANK,
        AchievementCategory.COMPANIES,
    } <= {a.category for a in CATALOG}


def test_the_punctual_achievement_left_the_catalog():
    assert "PUNCTUAL" not in AchievementCode.__members__
    assert "bought_on_first_day" not in metrics.METRICS


def test_ring_the_bell_is_a_first_step_and_all_in_is_public():
    assert (
        BY_CODE[AchievementCode.FINISHED_MATCH].category
        is AchievementCategory.FIRST_STEPS
    )
    all_in = BY_CODE[AchievementCode.EMPTY_CASH]
    assert all_in.category is AchievementCategory.FIRST_STEPS
    assert not all_in.secret


def test_the_merger_achievement_has_ten_us_in_the_name():
    names = {a.name for a in CATALOG}

    assert "F" + "U" * 10 + "SÃO" in names


# --------------------------------------------------
# Ordens: Pescador, Cinto de segurança e A Grande Aposta
# --------------------------------------------------


def test_fisherman_and_seat_belt_ask_for_their_own_order_types(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    asked: list[tuple[OrderType, ...]] = []

    def counted(_sim, _player, order_types):
        asked.append(tuple(order_types))
        return 2

    monkeypatch.setattr(fake, "equity_orders_executed_as", counted)

    assert value("limit_orders_filled") == 2
    assert value("stop_orders_filled") == 2
    assert asked == [
        (OrderType.LIMIT,),
        (OrderType.STOP, OrderType.STOP_LIMIT),
    ]


def equity(kind: EquityEventType, price: str, quantity: str) -> EquityEventDTO:
    return EquityEventDTO(
        simulation_id=1,
        player_id=1,
        event_type=kind,
        ticker="AAA",
        quantity=Decimal(quantity),
        price=Decimal(price),
        event_date=START,
        impact_factor=Decimal(1),
    )


BUY, SELL = EquityEventType.BUY, EquityEventType.SELL


def test_a_short_cycle_gains_what_the_sale_was_above_the_cover():
    events = [equity(SELL, "100", "10"), equity(BUY, "70", "10")]

    assert short_cycle_gains(events) == [Decimal(300)]


def test_an_open_short_counts_what_it_already_covered():
    events = [equity(SELL, "100", "10"), equity(BUY, "80", "5")]

    assert short_cycle_gains(events) == [Decimal(100)]


def test_selling_what_you_own_is_not_a_short():
    events = [equity(BUY, "10", "10"), equity(SELL, "50", "10")]

    assert short_cycle_gains(events) == []


def test_selling_after_transferring_everything_is_a_short():
    events = [
        equity(BUY, "10", "10"),
        equity(EquityEventType.TRANSFER_OUT, "10", "10"),
        equity(SELL, "100", "10"),
        equity(BUY, "70", "10"),
    ]

    assert short_cycle_gains(events) == [Decimal(300)]


def test_each_short_cycle_is_counted_apart():
    events = [
        equity(SELL, "100", "10"),
        equity(BUY, "90", "10"),
        equity(SELL, "100", "10"),
        equity(BUY, "60", "10"),
    ]

    assert short_cycle_gains(events) == [Decimal(100), Decimal(400)]


def test_big_short_takes_the_best_cycle(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    events = [equity(SELL, "100000", "10"), equity(BUY, "89000", "10")]
    patch(monkeypatch, repository.portfolio, "get_equity_events", events)
    assert value("short_sale_profit") == Decimal(110_000)

    losing = [equity(SELL, "100", "10"), equity(BUY, "150", "10")]
    patch(monkeypatch, repository.portfolio, "get_equity_events", losing)
    assert value("short_sale_profit") == Decimal(0)


# --------------------------------------------------
# Patrimônio: Stonks, Lobo, Oráculo de Omaha, Do fundo do poço
# --------------------------------------------------


def point(day: int, networth: str, contribution: str = "0") -> PatrimonialHistoryDTO:
    return PatrimonialHistoryDTO(
        snapshot_date=START + timedelta(days=day),
        total_networth=Decimal(networth),
        total_equity=Decimal(0),
        total_fixed=Decimal(0),
        total_cash=Decimal(networth),
        total_contribution=Decimal(contribution),
    )


def test_profit_in_12_months_discounts_the_contributions(
    monkeypatch: pytest.MonkeyPatch,
):
    # O patrimônio subiu 600, e 500 deles vieram de aporte
    history = [point(0, "1000"), point(10, "1600", "500")]
    patch(monkeypatch, repository.portfolio, "get_patrimonial_history", history)

    assert value("profit_12_months") == Decimal(100)


def test_profit_in_12_months_never_goes_below_zero(monkeypatch: pytest.MonkeyPatch):
    history = [point(0, "1000"), point(1, "400")]
    patch(monkeypatch, repository.portfolio, "get_patrimonial_history", history)

    assert value("profit_12_months") == Decimal(0)


def test_profit_in_12_months_is_measured_inside_a_window_of_a_year(
    monkeypatch: pytest.MonkeyPatch,
):
    # 300 dias úteis depois o patrimônio dobrou de forma lenta: nenhum trecho de 252 dias tem lucro de 1000
    history = [point(n, str(1000 + n * 3)) for n in range(301)]
    patch(monkeypatch, repository.portfolio, "get_patrimonial_history", history)

    assert value("profit_12_months") == Decimal(252 * 3)


def test_oracle_counts_the_longest_run_of_years_over_the_ibovespa(
    monkeypatch: pytest.MonkeyPatch,
):
    results = iter([True, True, False, True, True, True, True, True])
    monkeypatch.setattr(metrics, "_beat_ibov", lambda _window: next(results))
    history = [point(n, "1000") for n in range(8 * 252 + 1)]
    patch(monkeypatch, repository.portfolio, "get_patrimonial_history", history)

    assert value("beat_ibov_years_in_a_row") == Decimal(5)


def test_oracle_ignores_the_year_that_did_not_finish(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(metrics, "_beat_ibov", lambda _window: True)
    history = [point(n, "1000") for n in range(2 * 252 + 100)]
    patch(monkeypatch, repository.portfolio, "get_patrimonial_history", history)

    assert value("beat_ibov_years_in_a_row") == Decimal(2)


def rock_bottom(
    monkeypatch: pytest.MonkeyPatch,
    networths: list[str],
    *,
    contribution: str = "0",
) -> Decimal:
    history = [point(n, worth) for n, worth in enumerate(networths)]
    patch(monkeypatch, repository.portfolio, "get_patrimonial_history", history)
    snap = snapshot(networths[-1], contribution=contribution)
    return value(
        "rock_bottom_comeback", snap=snap, match=WON, sources=starting("100000")
    )


def test_rock_bottom_needs_the_half_drop_and_to_end_above_the_capital(
    monkeypatch: pytest.MonkeyPatch,
):
    assert rock_bottom(monkeypatch, ["100000", "50000", "120000"]) == 1


def test_rock_bottom_does_not_unlock_with_a_shallower_fall(
    monkeypatch: pytest.MonkeyPatch,
):
    assert rock_bottom(monkeypatch, ["100000", "60000", "120000"]) == 0


def test_rock_bottom_does_not_unlock_ending_below_the_capital(
    monkeypatch: pytest.MonkeyPatch,
):
    assert rock_bottom(monkeypatch, ["100000", "40000", "90000"]) == 0


def test_rock_bottom_counts_the_contributions_as_capital(
    monkeypatch: pytest.MonkeyPatch,
):
    # Terminar com 110 mil depois de aportar 20 mil é ficar abaixo dos 120 mil postos
    assert (
        rock_bottom(monkeypatch, ["100000", "40000", "110000"], contribution="20000")
        == 0
    )


# --------------------------------------------------
# Partida: Devagar e sempre, Nepo baby e as vitórias de modo
# --------------------------------------------------


def test_slow_and_steady_is_a_win_against_others_without_a_single_buy(
    fake: FakeAchievements,
):
    assert value("won_without_buying", match=WON) == 1
    assert value("won_without_buying", match=LOST) == 0
    assert value("won_without_buying", match=ALONE) == 0

    fake.order_count = 1
    assert value("won_without_buying", match=WON) == 0


def periods_of(monkeypatch: pytest.MonkeyPatch, *professions: Profession) -> None:
    periods = {
        1: [
            ProfessionPeriodDTO(profession=p, start=START + timedelta(days=n))
            for n, p in enumerate(professions)
        ]
    }
    patch(monkeypatch, repository.profession, "periods", periods)


def test_nepo_baby_is_the_heir_who_ends_below_the_inheritance(
    monkeypatch: pytest.MonkeyPatch,
):
    periods_of(monkeypatch, Profession.HEIR)

    def nepo(networth: str) -> Decimal:
        return value("nepo_baby", snap=snapshot(networth), sources=starting("500000"))

    assert nepo("499999") == 1
    assert nepo("500001") == 0


def test_nepo_baby_is_only_for_who_started_as_heir(monkeypatch: pytest.MonkeyPatch):
    sources = starting("500000")
    periods_of(monkeypatch, Profession.CLT, Profession.HEIR)
    assert value("nepo_baby", snap=snapshot("1000"), sources=sources) == 0

    patch(monkeypatch, repository.profession, "periods", {})
    assert value("nepo_baby", snap=snapshot("1000"), sources=sources) == 0


def test_the_mode_wins_follow_the_game_type():
    political = rules(game_type=GameType.POLITICAL)
    takeover = rules(game_type=GameType.FUND_TAKEOVER)

    assert value("won_political_match", match=WON, settings=political) == 1
    assert value("won_political_match", match=LOST, settings=political) == 0
    assert value("won_political_match", match=WON, settings=takeover) == 0
    assert value("won_fund_takeover", match=WON, settings=takeover) == 1
    assert value("won_fund_takeover", match=LOST, settings=takeover) == 0
    assert value("won_fund_takeover", match=WON, settings=political) == 0


# --------------------------------------------------
# Carreira
# --------------------------------------------------


def administrator_with(*months: int) -> AdministratorState:
    sectors = [
        Profession.CLT,
        Profession.BROKER,
        Profession.BANKER,
        Profession.EXPORTER,
    ]
    return AdministratorState(experience=dict(zip(sectors, months, strict=False)))


@pytest.mark.parametrize(("months", "expected"), [((12, 12, 11), 2), ((12, 12, 12), 3)])
def test_chameleon_counts_the_sectors_with_senior_experience(
    monkeypatch: pytest.MonkeyPatch, months: tuple[int, ...], expected: int
):
    states = {1: administrator_with(*months)}
    patch(monkeypatch, repository.profession, "states", states)

    assert value("senior_sectors") == expected


def test_chameleon_is_zero_for_another_profession(monkeypatch: pytest.MonkeyPatch):
    patch(monkeypatch, repository.profession, "states", {})

    assert value("senior_sectors") == 0


def life_of(
    fake: FakeAchievements, *rows: tuple[CashflowEventType, date, str] | LifeLogRow
):
    fake.life_log = lambda *_args: [  # type: ignore[method-assign]
        row if isinstance(row, LifeLogRow) else LifeLogRow(*row) for row in rows
    ]


ACTION = CashflowEventType.PROFESSION_ACTION
EXPENSE = CashflowEventType.PROFESSION_EXPENSE
SWITCHED = CashflowEventType.PROFESSION_SWITCHED


def test_doctorate_unlocks_with_the_conclusion_in_the_life_log(
    fake: FakeAchievements,
):
    assert value("doctorate_concluded") == 0

    life_of(fake, (ACTION, START, ProfessionAction.CONCLUDE_DOCTORATE.value))
    assert value("doctorate_concluded") == 1


def test_technical_course_needs_the_twelve_months_before_becoming_clt(
    fake: FakeAchievements,
):
    enroll = (EXPENSE, START, ProfessionAction.ENROLL_COURSE.value)
    early = (SWITCHED, START + timedelta(days=60), Profession.CLT.value)
    done = (SWITCHED, START + timedelta(days=400), Profession.CLT.value)

    life_of(fake, enroll, early)
    assert value("technical_course_concluded") == 0
    life_of(fake, enroll, done)
    assert value("technical_course_concluded") == 1
    life_of(fake, (SWITCHED, START, Profession.CLT.value))
    assert value("technical_course_concluded") == 0


# --------------------------------------------------
# Expansões desligadas: o catálogo lista, a métrica não cresce
# --------------------------------------------------


@pytest.mark.parametrize(
    "name",
    [
        "founded_fund",
        "fund_holders",
        "performance_fee_from_popular_fund",
        "fund_net_assets",
        "offer_sold_out",
        "merger_approved",
        "deposed_manager",
    ],
)
def test_fund_metrics_stay_zero_without_the_expansion(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch, name: str
):
    for method in (
        "founded_funds",
        "sold_out_offers",
        "approved_merger_votes",
        "deposed_as_manager",
    ):
        patch(monkeypatch, fake, method, 5)
    patch(monkeypatch, fake, "fund_holder_counts", [9])
    patch(monkeypatch, fake, "fund_net_assets", Decimal(10**9))
    patch(monkeypatch, fake, "cashflow_total", Decimal(1000))

    assert value(name, settings=rules(funds_enabled=False)) == 0
    assert value(name, settings=rules(funds_enabled=True)) > 0


def test_popular_fund_fee_needs_three_holders_and_the_fee(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    funds = rules(funds_enabled=True)
    patch(monkeypatch, fake, "cashflow_total", Decimal(100))
    patch(monkeypatch, fake, "fund_holder_counts", [2])
    assert value("performance_fee_from_popular_fund", settings=funds) == 0

    patch(monkeypatch, fake, "fund_holder_counts", [3])
    assert value("performance_fee_from_popular_fund", settings=funds) == 1

    patch(monkeypatch, fake, "cashflow_total", Decimal(0))
    assert value("performance_fee_from_popular_fund", settings=funds) == 0


@pytest.mark.parametrize(
    "name",
    [
        "took_office",
        "re_elected",
        "founded_party",
        "house_majority",
        "promises_kept",
        "survived_impeachment",
        "was_impeached",
        "beloved_term",
        "debt_cut_term",
        "surplus_term",
        "state_company_doubled",
        "aligned_commissioned_months",
    ],
)
def test_government_metrics_stay_zero_without_the_expansion(
    name: str, monkeypatch: pytest.MonkeyPatch
):
    flags = dict.fromkeys(facts_module.GovernmentFacts.__dataclass_fields__, True)
    everything = facts_module.GovernmentFacts(
        **{
            **flags,
            "founded_state_tickers": ("AAA",),
            "aligned_commissioned_months": 48,
        }
    )
    state_company = SimpleNamespace(id=1, ticker="AAA", invested=Decimal(10))
    patch(monkeypatch, repository.state_company, "of_simulation", [state_company])
    patch(
        monkeypatch,
        repository.state_company,
        "months_of",
        [SimpleNamespace(fair_value=Decimal(30))],
    )
    sources = Sources(government_facts=lambda *_args: {1: everything})

    assert value(name, settings=rules(government_enabled=True), sources=sources) > 0
    assert value(name, settings=rules(government_enabled=False), sources=sources) == 0


# --------------------------------------------------
# O replay do governo: Rolo compressor, Amado pelo povo e os outros marcos
# --------------------------------------------------

FOUNDER, SUCCESSOR, RIVAL = 7, 8, 9


def event(kind: Event, day: date, **payload) -> GovernmentEventDTO:
    return GovernmentEventDTO(
        simulation_id=1, event_type=kind, payload=payload, event_date=day
    )


def party(party_id: int, founder: int) -> GovernmentEventDTO:
    return event(
        Event.PARTY_FOUNDED,
        START,
        party_id=party_id,
        name="Partido",
        abbr="PT",
        color="#000000",
        flags=[],
        founder_id=founder,
        contribution="0",
        congress="0",
    )


def house(seats: int, party_id: int = 1) -> GovernmentEventDTO:
    bloc = {
        "key": 1,
        "party_id": party_id,
        "abbr": "PT",
        "name": "Partido",
        "color": None,
        "is_computer": False,
        "votes": "1",
        "seats": seats,
        "mix": {},
    }
    return event(
        Event.HOUSE_ELECTED,
        START,
        cycle=1,
        takes_office="2020-02-01",
        slates=[],
        blocs=[bloc],
        below=[],
        last="0",
        upcoming="0",
    )


def term(president: int, day: date, consecutive: int = 1) -> GovernmentEventDTO:
    return event(
        Event.TERM_STARTED,
        day,
        party_id=1,
        president_id=president,
        vice_id=None,
        consecutive=consecutive,
    )


def approval(points: str, day: date) -> GovernmentEventDTO:
    return event(
        Event.APPROVAL_MEASURED,
        day,
        value=0,
        demand=False,
        satisfaction=dict.fromkeys((g.value for g in VoterGroup), points),
        low_streak=0,
        month=day.isoformat(),
    )


def replay(monkeypatch: pytest.MonkeyPatch, *events: GovernmentEventDTO):
    patch(monkeypatch, repository.government, "get_events", list(events))
    return facts_module.government_facts(1)


NEXT_TERM = date(2024, 1, 2)
MONTH = date(2020, 2, 3)


def test_steamroller_needs_51_seats_for_the_party_members(
    monkeypatch: pytest.MonkeyPatch,
):
    assert replay(monkeypatch, party(1, FOUNDER), house(51))[FOUNDER].house_majority
    assert not replay(monkeypatch, party(1, FOUNDER), house(50))[FOUNDER].house_majority


def test_beloved_by_the_people_needs_an_average_of_70(monkeypatch: pytest.MonkeyPatch):
    def beloved(points: str) -> bool:
        facts = replay(
            monkeypatch,
            party(1, FOUNDER),
            term(FOUNDER, START),
            approval(points, MONTH),
            term(SUCCESSOR, NEXT_TERM),
        )
        return facts[FOUNDER].beloved_term

    assert beloved("70")
    assert not beloved("69")


def test_an_impeached_president_is_not_beloved(monkeypatch: pytest.MonkeyPatch):
    facts = replay(
        monkeypatch,
        party(1, FOUNDER),
        term(FOUNDER, START),
        approval("90", MONTH),
        event(Event.IMPEACHED, date(2020, 6, 1), successor_id=SUCCESSOR, party_id=1),
        term(RIVAL, NEXT_TERM),
    )

    assert facts[FOUNDER].was_impeached
    assert not facts[FOUNDER].beloved_term
    assert not facts[SUCCESSOR].beloved_term
    assert facts[SUCCESSOR].took_office


def test_took_office_and_re_election(monkeypatch: pytest.MonkeyPatch):
    first = replay(monkeypatch, party(1, FOUNDER), term(FOUNDER, START))
    again = replay(
        monkeypatch,
        party(1, FOUNDER),
        term(FOUNDER, START),
        term(FOUNDER, NEXT_TERM, consecutive=2),
    )

    assert first[FOUNDER].took_office and not first[FOUNDER].re_elected
    assert again[FOUNDER].re_elected
    assert first[FOUNDER].founded_party


def test_surviving_the_impeachment_vote(monkeypatch: pytest.MonkeyPatch):
    def vote(approved: bool):
        return replay(
            monkeypatch,
            party(1, FOUNDER),
            term(FOUNDER, START),
            event(
                Event.IMPEACHMENT_VOTED,
                date(2020, 6, 1),
                approved=approved,
                yes=10,
                no=20,
                blocs={},
            ),
        )[FOUNDER]

    assert vote(False).survived_impeachment
    assert not vote(True).survived_impeachment


def test_promises_kept_needs_every_promise_done_and_no_impeachment(
    monkeypatch: pytest.MonkeyPatch,
):
    promise = {"kind": MeasureKind.STOCK_PROFIT_RATE.value, "announced": "2020-01-02"}

    def settled(done: list[str], impeached: bool = False):
        items = [{"promise": promise, "done": d, "effects": {}} for d in done]
        return replay(
            monkeypatch,
            party(1, FOUNDER),
            term(FOUNDER, START),
            event(
                Event.PROMISES_SETTLED,
                NEXT_TERM,
                party_id=1,
                items=items,
                impeached=impeached,
            ),
        )[FOUNDER].promises_kept

    assert settled(["1", "1"])
    assert not settled(["1", "0.5"])
    assert not settled([])
    assert not settled(["1"], impeached=True)


# --------------------------------------------------
# Vidente: a sequência guardada do desafio da vela
# --------------------------------------------------


def test_clairvoyant_reads_the_stored_best_streak(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    streak = {"best": 9}
    monkeypatch.setattr(
        repository.candle_challenge, "record", lambda _: (streak["best"], None)
    )

    assert unlock_from_lobby(1) == []
    streak["best"] = 10
    unlocked = unlock_from_lobby(1)

    assert [a.metric for a in unlocked] == ["candle_challenge_best_streak"]
