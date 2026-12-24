from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.simulation import SimulationDTO
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.enum import (
    AchievementCategory,
    AchievementCode,
    AchievementIcon,
    AchievementTerm,
    EquityEventType,
    GameType,
    GovernmentIntensity,
    IndicatorSeries,
    PlayerGrouping,
)
from backend.core.runtime.event_manager import EventManager
from backend.features.achievements import metrics, service
from backend.features.achievements.catalog import BY_CODE, CATALOG
from backend.features.achievements.evaluator import (
    AchievementEvaluator,
    unlocked_event,
)
from backend.features.achievements.metrics import (
    METRICS,
    Context,
    MatchResult,
    Sources,
    Trigger,
)
from backend.features.variable_income.income_tax import MonthlyTax
from tests.conftest import SetIndicator
from tests.fakes import simulation_settings

SETTINGS = SimulationDTO(id=1, **simulation_settings().model_dump())
START = date(2020, 1, 2)


def room_cash(_player_id: int) -> Decimal:
    """Todos os jogadores abriram com o caixa da sala."""
    return SETTINGS.starting_cash


ROOM_SOURCES = Sources(starting_cash=room_cash)


def snapshot(
    networth: str = "10000",
    *,
    cash: str | None = None,
    equity: str = "0",
    contribution: str = "0",
    day: date = START,
) -> SnapshotDTO:
    return SnapshotDTO(
        player_id=1,
        snapshot_date=day,
        total_equity=Decimal(equity),
        total_fixed=Decimal(0),
        total_debt=Decimal(0),
        total_locked=Decimal(0),
        total_cash=Decimal(cash if cash is not None else networth),
        total_contribution=Decimal(contribution),
        total_networth=Decimal(networth),
        equity_by_class={},
        short_value=Decimal(0),
        collateral_cash=Decimal(0),
        margin_loan=Decimal(0),
    )


def context(
    snap: SnapshotDTO,
    match: MatchResult = metrics.NO_MATCH,
    settings: SimulationDTO = SETTINGS,
    sources: Sources = ROOM_SOURCES,
) -> Context:
    return Context(1, settings, snap, match, sources)


def settings_with(**rules: object) -> SimulationDTO:
    return SimulationDTO(id=1, **{**simulation_settings().model_dump(), **rules})


# --------------------------------------------------
# O catálogo
# --------------------------------------------------


def test_codes_are_unique():
    assert len(BY_CODE) == len(CATALOG)


@pytest.mark.parametrize("achievement", CATALOG, ids=lambda a: a.code)
def test_every_achievement_points_to_a_registered_metric(achievement):
    assert achievement.metric in METRICS
    assert achievement.goal > 0
    assert isinstance(achievement.icon, AchievementIcon)
    assert isinstance(achievement.category, AchievementCategory)


@pytest.mark.parametrize("achievement", CATALOG, ids=lambda a: a.code)
def test_secret_achievements_belong_to_the_secret_category(achievement):
    assert achievement.secret == (achievement.category is AchievementCategory.SECRET)


@pytest.mark.parametrize("achievement", CATALOG, ids=lambda a: a.code)
def test_every_description_is_plain_text(achievement):
    assert not set("[]{}<>|*_`") & set(achievement.description)


@pytest.mark.parametrize(
    "achievement", [a for a in CATALOG if a.terms], ids=lambda a: a.code
)
def test_every_term_is_a_passage_that_appears_once_in_its_description(achievement):
    for mention in achievement.terms:
        assert achievement.description.count(mention.text) == 1


def test_every_explained_term_is_cited_by_some_achievement():
    cited = {mention.term for a in CATALOG for mention in a.terms}

    assert cited == set(AchievementTerm)


class FakeAchievements:
    """O repositório em memória: só o que o avaliador e a listagem usam."""

    def __init__(self):
        self.unlocked: dict[AchievementCode, int] = {}
        self.progress: dict[AchievementCode, Decimal] = {}
        self.order_count = 0
        self.unlocked_in: dict[AchievementCode, str | None] = {}

    def unlocked_codes(self, user_id):
        return set(self.unlocked)

    def unlock(self, user_id, codes, simulation_id, game_date, simulation_name=None):
        new = [c for c in codes if c not in self.unlocked]
        self.unlocked.update({c: simulation_id for c in new})
        self.unlocked_in.update({c: simulation_name for c in new})
        return new

    def save_progress(self, user_id, values):
        for code, value in values.items():
            self.progress[code] = max(self.progress.get(code, Decimal(0)), value)

    def best_progress(self, user_id):
        return self.progress

    def unlocks(self, user_id):
        return []

    def equity_orders(self, simulation_id, user_id, event_type):
        return self.order_count

    def fixed_income_buys(self, simulation_id, user_id):
        return 0

    def held_assets(self, simulation_id, user_id):
        return 0

    def equity_order_dates(self, simulation_id, user_id, event_type):
        return []

    def held_sectors(self, simulation_id, user_id):
        return 0

    def day_traded_assets(self, simulation_id, user_id):
        return 0

    def equity_flows(self, simulation_id, user_id, since):
        return []

    def real_market_end(self, simulation_id):
        return None

    def equity_orders_executed_as(self, simulation_id, user_id, order_types):
        return 0

    def cashflow_total(self, simulation_id, user_id, event_type):
        return Decimal(0)

    def cashflow_count(self, simulation_id, user_id, event_types):
        return 0

    def life_log(self, simulation_id, user_id):
        return []

    def credit_payoffs(self, simulation_id, user_id):
        return 0

    def founded_funds(self, simulation_id, user_id):
        return 0

    def fund_holder_counts(self, simulation_id, user_id):
        return []

    def fund_net_assets(self, simulation_id, user_id):
        return Decimal(0)

    def sold_out_offers(self, simulation_id, user_id):
        return 0

    def approved_merger_votes(self, simulation_id, user_id):
        return 0

    def deposed_as_manager(self, simulation_id, user_id):
        return 0

    def cashflow_dates(self, simulation_id, user_id, event_types):
        return []

    def layoff_dates(self, simulation_id, user_id):
        return []

    def capped_commission_months(self, simulation_id, user_id):
        return 0

    def payroll_loans(self, simulation_id, user_id):
        return []

    def fixed_income_balance_of_issuer(self, simulation_id, user_id, issuer):
        return Decimal(0)


def test_unlocked_event_carries_the_category_and_the_goal_only_with_a_unit():
    with_unit = BY_CODE[AchievementCode.NETWORTH_1M]
    without_unit = BY_CODE[AchievementCode.FIRST_BUY]
    assert with_unit.unit is not None and without_unit.unit is None

    event = unlocked_event([with_unit, without_unit])

    metered, plain = event.achievements
    assert metered.category is AchievementCategory.WEALTH
    assert (metered.goal, metered.unit) == (with_unit.goal, with_unit.unit)
    assert plain.category is without_unit.category
    assert plain.goal is None and plain.unit is None


@pytest.fixture
def fake(monkeypatch: pytest.MonkeyPatch) -> FakeAchievements:
    fake = FakeAchievements()
    monkeypatch.setattr(repository, "achievements", fake)
    monkeypatch.setattr(
        repository.portfolio, "get_patrimonial_history", lambda *_args: []
    )
    monkeypatch.setattr(repository.candle_challenge, "total_hits", lambda _: 0)
    monkeypatch.setattr(repository.candle_challenge, "record", lambda _: (0, None))
    monkeypatch.setattr(repository.portfolio, "get_equity_events", lambda *_args: [])
    monkeypatch.setattr(repository.portfolio, "get_leverage_events", lambda *_args: [])
    monkeypatch.setattr(repository.real_estate, "of_simulation", lambda _: {})
    monkeypatch.setattr(repository.profession, "states", lambda _: {})
    monkeypatch.setattr(repository.profession, "periods", lambda _: {})
    monkeypatch.setattr(EventManager, "pop_touched_players", lambda: set())
    return fake


def test_secret_locked_achievement_hides_name_and_description(fake: FakeAchievements):
    listed = {a.code: a for a in service.list_achievements(1)}

    secret = listed[AchievementCode.MONK_PATIENCE]
    assert secret.name is None and secret.description is None
    assert secret.progress is None
    assert secret.icon is BY_CODE[AchievementCode.MONK_PATIENCE].icon
    assert listed[AchievementCode.FIRST_BUY].name == "Agora sou sócio"


def test_the_listing_delivers_the_terms_beside_the_description(fake: FakeAchievements):
    listed = {a.code: a for a in service.list_achievements(1)}

    signed = listed[AchievementCode.SIGNED_CARD]
    assert signed.description == BY_CODE[AchievementCode.SIGNED_CARD].description
    assert [(t.text, t.term) for t in signed.terms] == [
        ("Auxílio", AchievementTerm.WELFARE),
        ("CLT", AchievementTerm.CLT),
    ]
    assert all(not a.terms for a in listed.values() if a.description is None)


def test_locked_goal_achievement_shows_best_progress_capped_at_the_goal(
    fake: FakeAchievements,
):
    fake.progress[AchievementCode.NETWORTH_1M] = Decimal(642_000)
    fake.progress[AchievementCode.HANDS_ON] = Decimal(500)

    listed = {a.code: a for a in service.list_achievements(1)}

    networth = listed[AchievementCode.NETWORTH_1M].progress
    hands_on = listed[AchievementCode.HANDS_ON].progress
    assert networth is not None and hands_on is not None
    assert networth.current == Decimal(642_000)
    assert hands_on.current == Decimal(100)
    # Sem meta numérica não há barra
    assert listed[AchievementCode.FIRST_BUY].progress is None


# --------------------------------------------------
# O avaliador
# --------------------------------------------------


def test_tick_unlocks_by_snapshot_metrics_and_only_once(fake: FakeAchievements):
    evaluator = AchievementEvaluator(SETTINGS, starting_cash=room_cash)
    rich = {1: snapshot("150000", contribution="0")}

    first = evaluator.on_tick(rich, month_changed=False)
    again = evaluator.on_tick(rich, month_changed=False)

    assert {a.code for a in first[1]} == {
        AchievementCode.NETWORTH_100K,
        AchievementCode.DOUBLED_CAPITAL,
    }
    assert again == {}


def test_the_unlock_records_the_name_of_the_match(fake: FakeAchievements):
    evaluator = AchievementEvaluator(SETTINGS, starting_cash=room_cash)

    evaluator.on_tick({1: snapshot("150000", contribution="0")}, month_changed=False)

    assert set(fake.unlocked_in.values()) == {SETTINGS.name}


def test_order_metrics_wait_for_the_player_to_have_new_events(
    monkeypatch: pytest.MonkeyPatch, fake: FakeAchievements
):
    fake.order_count = 1
    evaluator = AchievementEvaluator(SETTINGS, starting_cash=room_cash)

    quiet = evaluator.on_tick({1: snapshot()}, month_changed=False)
    monkeypatch.setattr(EventManager, "pop_touched_players", lambda: {1})
    busy = evaluator.on_tick({1: snapshot()}, month_changed=False)

    assert quiet == {}
    assert {a.code for a in busy[1]} == {
        AchievementCode.FIRST_BUY,
        AchievementCode.FIRST_SALE,
    }


def test_progress_is_saved_on_month_change_and_keeps_the_best(fake: FakeAchievements):
    evaluator = AchievementEvaluator(SETTINGS, starting_cash=room_cash)

    evaluator.on_tick({1: snapshot("60000", cash="60000")}, month_changed=True)
    evaluator.on_tick({1: snapshot("20000", cash="20000")}, month_changed=True)

    assert fake.progress[AchievementCode.NETWORTH_1M] == Decimal(60000)


def test_match_end_unlocks_the_ones_that_need_the_result(fake: FakeAchievements):
    evaluator = AchievementEvaluator(SETTINGS, starting_cash=room_cash)
    result = MatchResult(frozenset({1}), players_count=8, ended_by_goal=False)

    unlocked = evaluator.on_match_end({1: snapshot()}, result)

    assert {
        AchievementCode.FIRST_WIN,
        AchievementCode.FULL_ROOM,
        AchievementCode.FINISHED_MATCH,
    } <= {a.code for a in unlocked[1]}


def test_loser_does_not_win_anything_at_match_end(fake: FakeAchievements):
    evaluator = AchievementEvaluator(SETTINGS, starting_cash=room_cash)
    result = MatchResult(frozenset({2}), players_count=8, ended_by_goal=False)

    unlocked = evaluator.on_match_end({1: snapshot()}, result)

    codes = {a.code for a in unlocked.get(1, [])}
    assert (
        AchievementCode.FIRST_WIN not in codes
        and AchievementCode.FULL_ROOM not in codes
    )
    assert AchievementCode.FINISHED_MATCH in codes


@pytest.mark.parametrize(
    "intensity", [GovernmentIntensity.SOFT, GovernmentIntensity.EXAGGERATED]
)
def test_a_match_outside_the_real_intensity_unlocks_and_saves_nothing(
    fake: FakeAchievements, intensity: GovernmentIntensity
):
    settings = SETTINGS.model_copy(update={"government_intensity": intensity})
    evaluator = AchievementEvaluator(settings, starting_cash=room_cash)
    result = MatchResult(frozenset({1}), players_count=8, ended_by_goal=False)

    ticked = evaluator.on_tick({1: snapshot("150000")}, month_changed=True)
    ended = evaluator.on_match_end({1: snapshot("150000")}, result)

    assert ticked == {} and ended == {}
    assert fake.progress == {}


def test_a_match_in_the_real_intensity_unlocks_as_always(fake: FakeAchievements):
    settings = SETTINGS.model_copy(
        update={"government_intensity": GovernmentIntensity.REAL}
    )
    evaluator = AchievementEvaluator(settings, starting_cash=room_cash)

    ticked = evaluator.on_tick({1: snapshot("150000")}, month_changed=False)

    assert AchievementCode.NETWORTH_100K in {a.code for a in ticked[1]}


def test_the_debug_unlock_works_in_any_intensity(fake: FakeAchievements):
    settings = SETTINGS.model_copy(
        update={"government_intensity": GovernmentIntensity.EXAGGERATED}
    )
    evaluator = AchievementEvaluator(settings, starting_cash=room_cash)

    assert evaluator.unlock(1, BY_CODE[AchievementCode.FIRST_BUY], START) is True


# --------------------------------------------------
# As métricas
# --------------------------------------------------


def test_capital_multiple_counts_contributions_as_capital():
    snap = snapshot("30000", contribution="10000")

    assert context(snap).value("capital_multiple") == Decimal("1.5")


def test_capital_multiple_uses_the_starting_cash_of_each_portfolio():
    """Herdeiro e Recém-formado dividem o patrimônio pelo capital que cada um colocou."""
    snap = snapshot("30000", contribution="10000")
    heir = Sources(starting_cash=lambda _player_id: Decimal(50000))
    graduate = Sources(starting_cash=lambda _player_id: Decimal(0))

    assert context(snap, sources=heir).value("capital_multiple") == Decimal("0.5")
    assert context(snap, sources=graduate).value("capital_multiple") == Decimal(3)


def test_capital_multiple_is_zero_without_capital_provided():
    """Recém-formado antes do primeiro aporte: sem capital colocado o múltiplo é zero."""
    graduate = Sources(starting_cash=lambda _player_id: Decimal(0))

    assert context(snapshot("0"), sources=graduate).value("capital_multiple") == 0


def test_fully_invested_needs_almost_no_cash():
    assert context(snapshot("1000", cash="5", equity="995")).value(
        "fully_invested"
    ) == Decimal(1)
    assert context(snapshot("1000", cash="500", equity="500")).value(
        "fully_invested"
    ) == Decimal(0)
    assert context(snapshot("1000")).value("fully_invested") == Decimal(0)


def test_days_without_selling_counts_from_the_last_sale(
    monkeypatch: pytest.MonkeyPatch,
):
    dates = {
        EquityEventType.BUY: [date(2020, 1, 2)],
        EquityEventType.SELL: [date(2020, 2, 1)],
    }
    monkeypatch.setattr(
        repository.achievements,
        "equity_order_dates",
        lambda _sim, _user, kind: dates[kind],
    )
    snap = snapshot(day=date(2020, 3, 2))

    assert context(snap).value("days_without_selling") == Decimal(30)


def test_days_without_selling_is_zero_without_a_purchase(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(
        repository.achievements, "equity_order_dates", lambda *_args: []
    )

    assert context(snapshot()).value("days_without_selling") == Decimal(0)


def test_ibov_downturns_find_the_drop_from_each_peak(indicators: SetIndicator):
    days = [date(2020, 1, d) for d in (2, 3, 6, 7, 8, 9)]
    levels = ["100", "90", "70", "80", "100", "120"]
    indicators(
        IndicatorSeries.IBOV, {d: Decimal(v) for d, v in zip(days, levels, strict=True)}
    )

    [drop] = metrics.ibov_downturns(days, Decimal("0.20"))

    assert (drop.peak, drop.reached, drop.trough) == (days[0], days[2], days[2])
    assert drop.depth == Decimal("0.3")
    assert metrics.ibov_downturns(days, Decimal("0.50")) == []


def test_ibov_downturns_without_index_data_are_empty(indicators: SetIndicator):
    assert metrics.ibov_downturns([START], Decimal("0.20")) == []


def test_months_above_cdi_counts_the_streak_up_to_the_last_closed_month(
    monkeypatch: pytest.MonkeyPatch,
):
    months = [
        risk_month(date(2020, 1, 1), "0.02", "0.01"),
        risk_month(date(2020, 2, 1), "0.00", "0.01"),
        risk_month(date(2020, 3, 1), "0.02", "0.01"),
        risk_month(date(2020, 4, 1), "0.02", "0.01"),
        # O mês em curso não conta
        risk_month(date(2020, 5, 1), "0.02", "0.01"),
    ]
    monkeypatch.setattr(metrics.risk, "monthly_returns", lambda _days: months)
    ctx = context(snapshot(day=date(2020, 5, 4)))
    ctx.__dict__["days"] = []

    assert ctx.value("months_above_cdi") == Decimal(2)


def risk_month(month: date, value: str, cdi: str):
    return metrics.risk.MonthlyReturn(month, Decimal(value), Decimal(cdi))


def test_history_metrics_read_the_history_once(monkeypatch: pytest.MonkeyPatch):
    reads = []

    def history(*_args: int) -> list[PatrimonialHistoryDTO]:
        reads.append(1)
        return []

    monkeypatch.setattr(repository.portfolio, "get_patrimonial_history", history)
    monkeypatch.setattr(repository.achievements, "equity_order_dates", lambda *_a: [])
    ctx = context(snapshot())

    ctx.value("months_above_cdi")
    ctx.value("beat_ibov_year")

    assert len(reads) == 1


def test_metric_triggers_are_known():
    assert {m.when for m in METRICS.values()} <= set(Trigger)


# --------------------------------------------------
# As métricas da leva de conquistas sobre as features recentes
# --------------------------------------------------


def month_tax(year: int, month: int, *, exempt: str, tax: str = "0") -> MonthlyTax:
    return MonthlyTax(
        year=year,
        month=month,
        stock_sales=Decimal(0),
        crypto_sales=Decimal(0),
        exempt_profit=Decimal(exempt),
        stock_exempt_profit=Decimal(exempt),
        pools={},
        tax=Decimal(tax),
        darf_amount=None,
        due_date=None,
    )


def test_exempt_month_needs_a_closed_month_with_exempt_stock_profit_and_no_tax():
    today = snapshot(day=date(2020, 3, 2))
    cases = [
        ([month_tax(2020, 2, exempt="500")], 1),
        # O mês em curso ainda pode virar imposto
        ([month_tax(2020, 3, exempt="500")], 0),
        ([month_tax(2020, 2, exempt="0")], 0),
        ([month_tax(2020, 2, exempt="500", tax="30")], 0),
        ([], 0),
    ]
    for months, expected in cases:
        sources = Sources(income_tax=lambda _player_id, m=months: m)

        ctx = context(today, sources=sources)

        assert ctx.value("exempt_month") == Decimal(expected)


def test_beyond_horizon_starts_the_day_after_the_last_real_one():
    sources = Sources(market_real_end=lambda: date(2020, 1, 10))

    for day, expected in [(date(2020, 1, 10), 0), (date(2020, 1, 13), 1)]:
        ctx = context(snapshot(day=day), sources=sources)
        assert ctx.value("beyond_horizon") == Decimal(expected)
    # Sem mercado real não há horizonte
    assert context(snapshot()).value("beyond_horizon") == Decimal(0)


def test_overall_score_is_the_total_and_zero_before_there_is_one(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(
        repository.portfolio, "get_patrimonial_history", lambda *_args: []
    )
    assert context(snapshot()).value("overall_score") == Decimal(0)

    monkeypatch.setattr(
        metrics.score, "player_score", lambda _h: type("S", (), {"total": Decimal(212)})
    )
    assert context(snapshot()).value("overall_score") == Decimal(212)


def test_moved_market_needs_the_price_impact_and_an_order_big_enough(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(
        repository.stock, "get_average_volume", lambda *_a, **_k: 1000.0
    )
    on = settings_with(price_impact_enabled=True)

    # k = 0,02: 100 sobre 1.000 de volume médio desloca 0,63%; 10 desloca 0,2%
    for quantity, expected in [("100", 1), ("-100", 1), ("10", 0)]:
        monkeypatch.setattr(
            repository.achievements,
            "equity_flows",
            lambda *_a, q=quantity: [("AAA", START, Decimal(q))],
        )
        ctx = context(snapshot(), settings=on)
        assert ctx.value("moved_market") == Decimal(expected)

    monkeypatch.setattr(
        repository.achievements,
        "equity_flows",
        lambda *_a: [("AAA", START, Decimal(100))],
    )
    assert context(snapshot()).value("moved_market") == Decimal(0)


def test_expert_mode_is_every_assistance_hidden():
    hidden = {
        "show_equivalent_rate": False,
        "show_maturity_projection": False,
        "show_chart_hints": False,
    }

    assert settings_with(**hidden).expert_mode
    assert not settings_with(**{**hidden, "show_chart_hints": True}).expert_mode
    assert not SETTINGS.expert_mode


def test_match_end_metrics_for_expert_mode_and_teams():
    won = MatchResult(frozenset({1}), players_count=3, ended_by_goal=False)
    alone = MatchResult(frozenset({1}), players_count=1, ended_by_goal=False)
    lost = MatchResult(frozenset({2}), players_count=3, ended_by_goal=False)
    expert = settings_with(
        show_equivalent_rate=False,
        show_maturity_projection=False,
        show_chart_hints=False,
    )
    teams = settings_with(player_grouping=PlayerGrouping.TEAMS)

    def value(name: str, settings: SimulationDTO, match: MatchResult) -> Decimal:
        return context(snapshot(), match, settings).value(name)

    assert value("won_expert_mode", expert, won) == Decimal(1)
    assert value("won_expert_mode", SETTINGS, won) == Decimal(0)
    assert value("won_expert_mode", expert, lost) == Decimal(0)
    assert value("won_expert_mode", expert, alone) == Decimal(0)
    assert value("won_as_team", teams, won) == Decimal(1)
    assert value("won_as_team", SETTINGS, won) == Decimal(0)
    assert value("won_as_team", teams, lost) == Decimal(0)


def test_goal_race_win_requires_the_goal_to_end_the_match():
    by_goal = MatchResult(frozenset({1}), players_count=3, ended_by_goal=True)
    by_date = MatchResult(frozenset({1}), players_count=3, ended_by_goal=False)
    lost = MatchResult(frozenset({2}), players_count=3, ended_by_goal=True)
    race = settings_with(game_type=GameType.GOAL_RACE)
    classic = settings_with(game_type=GameType.CLASSIC)

    def value(name: str, settings: SimulationDTO, match: MatchResult) -> Decimal:
        return context(snapshot(), match, settings).value(name)

    assert value("won_goal_race", race, by_goal) == Decimal(1)
    assert value("won_goal_race", race, by_date) == Decimal(0)
    assert value("won_goal_race", race, lost) == Decimal(0)
    assert value("won_goal_race", classic, by_goal) == Decimal(0)
    assert value("finished_to_end", race, by_date) == Decimal(1)
    assert value("finished_to_end", race, by_goal) == Decimal(0)
