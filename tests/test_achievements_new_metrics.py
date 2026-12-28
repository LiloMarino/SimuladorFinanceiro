# ruff: noqa: F811
"""As métricas de alavancagem, de carreira, de contas públicas e de comissões, cada uma com o caso que desbloqueia e o que não."""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.events.government import GovernmentEventDTO
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.profession import ProfessionPeriodDTO
from backend.core.enum import (
    AchievementCode,
    AssetClass,
    CashflowEventType,
    EquityEventType,
    MeasureKind,
    Profession,
    ProfessionAction,
    PropertyStatus,
)
from backend.core.enum import GovernmentEventType as Event
from backend.core.repository.achievements import LifeLogRow, PayrollLoanRow
from backend.features.achievements import government_facts as facts_module
from backend.features.achievements import metrics
from backend.features.achievements.catalog import BY_CODE
from backend.features.achievements.government_facts import GovernmentFacts
from backend.features.achievements.metrics import Sources, margin_buy_gains
from backend.features.fixed_income import house_cdb
from backend.features.tax_policy import LossPool
from backend.features.variable_income.income_tax import assess
from tests.test_achievements import (  # noqa: F401
    START,
    FakeAchievements,
    fake,
    snapshot,
)
from tests.test_achievements_round import (
    ACTION,
    BUY,
    FOUNDER,
    LOST,
    RIVAL,
    SELL,
    SUCCESSOR,
    SWITCHED,
    WON,
    equity,
    event,
    life_of,
    party,
    patch,
    periods_of,
    rules,
    term,
    value,
)


def goal_of(code: AchievementCode) -> Decimal:
    return BY_CODE[code].goal


# --------------------------------------------------
# Arquimedes: o ganho de uma compra com margem fechada
# --------------------------------------------------


def leverage_loan(day: date, ticker: str = "AAA") -> CashflowEventDTO:
    return CashflowEventDTO(
        simulation_id=1,
        player_id=1,
        event_type=CashflowEventType.LEVERAGE_LOAN_PROCEEDS,
        amount=Decimal(50_000),
        event_date=day,
        ticker=ticker,
    )


def on(day: date, order):
    return order.model_copy(update={"event_date": day})


def margin_profit(
    monkeypatch: pytest.MonkeyPatch, events: list, loans: list[CashflowEventDTO]
) -> Decimal:
    patch(monkeypatch, repository.portfolio, "get_equity_events", events)
    patch(monkeypatch, repository.portfolio, "get_leverage_events", loans)
    return value("margin_buy_profit")


def test_archimedes_unlocks_with_the_profit_of_a_closed_margin_buy(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    day = START + timedelta(days=10)
    events = [
        on(START, equity(BUY, "100", "1000")),
        on(day, equity(SELL, "200", "1000")),
    ]

    profit = margin_profit(monkeypatch, events, [leverage_loan(START)])

    assert profit == Decimal(100_000)
    assert profit >= goal_of(AchievementCode.ARCHIMEDES)


def test_archimedes_ignores_a_buy_without_the_margin_loan(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    events = [
        on(START, equity(BUY, "100", "1000")),
        on(START + timedelta(days=10), equity(SELL, "200", "1000")),
    ]

    assert margin_profit(monkeypatch, events, []) == 0
    other_ticker = [leverage_loan(START, ticker="BBB")]
    assert margin_profit(monkeypatch, events, other_ticker) == 0


def test_archimedes_waits_for_the_position_to_close_and_ignores_losses(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    loans = [leverage_loan(START)]
    open_position = [
        on(START, equity(BUY, "100", "1000")),
        on(START + timedelta(days=10), equity(SELL, "200", "500")),
    ]
    assert margin_profit(monkeypatch, open_position, loans) == 0

    closed_at_a_loss = [
        on(START, equity(BUY, "100", "1000")),
        on(START + timedelta(days=10), equity(SELL, "60", "1000")),
    ]
    assert margin_profit(monkeypatch, closed_at_a_loss, loans) == 0


@pytest.mark.parametrize(
    ("out", "incoming"),
    [
        (EquityEventType.TRANSFER_OUT, EquityEventType.TRANSFER_IN),
        (EquityEventType.MERGE_OUT, EquityEventType.MERGE_IN),
    ],
)
def test_archimedes_gain_matches_the_tax_gain_after_moving_shares(
    out: EquityEventType, incoming: EquityEventType
):
    events = [
        on(START, equity(BUY, "100", "1000")),
        on(START + timedelta(days=1), equity(out, "100", "400")),
        on(START + timedelta(days=4), equity(incoming, "250", "200")),
        on(START + timedelta(days=5), equity(BUY, "300", "200")),
        on(START + timedelta(days=6), equity(SELL, "200", "1000")),
    ]
    months = assess(events, {"AAA": AssetClass.STOCK}, START + timedelta(days=6))
    taxed_gain = sum(month.pools[LossPool.COMMON].taxable for month in months)

    assert taxed_gain == Decimal(30_000)
    assert margin_buy_gains(events, [leverage_loan(START)]) == [taxed_gain]


def test_a_transfer_that_empties_the_position_closes_the_margin_buy():
    events = [
        on(START, equity(BUY, "100", "1000")),
        on(START + timedelta(days=1), equity(SELL, "200", "500")),
        on(
            START + timedelta(days=4),
            equity(EquityEventType.TRANSFER_OUT, "100", "500"),
        ),
    ]

    assert margin_buy_gains(events, [leverage_loan(START)]) == [Decimal(50_000)]


def test_shares_received_by_transfer_open_the_margin_cycle_with_their_cost():
    day = START + timedelta(days=1)
    events = [
        on(START, equity(EquityEventType.TRANSFER_IN, "100", "500")),
        on(day, equity(BUY, "120", "500")),
        on(START + timedelta(days=4), equity(SELL, "200", "1000")),
    ]

    assert margin_buy_gains(events, [leverage_loan(day)]) == [Decimal(90_000)]


def test_lending_the_shares_keeps_the_margin_gain():
    events = [
        on(START, equity(BUY, "100", "1000")),
        equity(EquityEventType.LENDING_ON, "0", "0"),
        equity(EquityEventType.LENDING_RETURN_REQUESTED, "0", "0"),
        equity(EquityEventType.LENDING_RETURNED, "0", "0"),
        on(START + timedelta(days=4), equity(SELL, "200", "1000")),
    ]

    assert margin_buy_gains(events, [leverage_loan(START)]) == [Decimal(100_000)]


# --------------------------------------------------
# Na corda bamba: meses seguidos com operação alavancada
# --------------------------------------------------


def month_days(year: int, month: int, *, leveraged: bool, short: bool = False):
    loan = Decimal(1) if leveraged and not short else Decimal(0)
    shorted = Decimal(-1) if leveraged and short else Decimal(0)
    return [
        PatrimonialHistoryDTO(
            snapshot_date=date(year, month, day),
            total_networth=Decimal(1000),
            total_equity=Decimal(0),
            total_fixed=Decimal(0),
            total_cash=Decimal(1000),
            total_contribution=Decimal(0),
            margin_loan=loan,
            short_value=shorted,
        )
        for day in (2, 15, 28)
    ]


def year_of(monkeypatch: pytest.MonkeyPatch, **months: bool) -> None:
    """Os 12 meses de 2020; `m3=False` tira a alavancagem de março."""
    history: list[PatrimonialHistoryDTO] = []
    for month in range(1, 13):
        history += month_days(2020, month, leveraged=months.get(f"m{month}", True))
    patch(monkeypatch, repository.portfolio, "get_patrimonial_history", history)


TODAY = date(2021, 1, 4)


def tightrope() -> Decimal:
    return value("leveraged_months_in_a_row", snap=snapshot(day=TODAY))


def test_tightrope_unlocks_with_twelve_closed_months_leveraged(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    year_of(monkeypatch)

    assert tightrope() == goal_of(AchievementCode.ON_THE_TIGHTROPE)


def test_tightrope_counts_the_short_sale_as_leverage(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    history = [
        point
        for month in range(1, 13)
        for point in month_days(2020, month, leveraged=True, short=True)
    ]
    patch(monkeypatch, repository.portfolio, "get_patrimonial_history", history)

    assert tightrope() == 12


def test_tightrope_breaks_on_a_month_without_leverage(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    year_of(monkeypatch, m3=False)

    assert tightrope() == 9


def test_tightrope_breaks_on_a_forced_cut(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    year_of(monkeypatch)
    asked: list[tuple] = []

    def cuts(_sim, _player, types):
        asked.append(tuple(types))
        return [date(2020, 6, 10)]

    monkeypatch.setattr(fake, "cashflow_dates", cuts)

    assert tightrope() == 6
    assert CashflowEventType.LEVERAGE_FORCED_SALE in asked[0]
    assert CashflowEventType.LEVERAGE_FORCED_BUYBACK in asked[0]


def test_tightrope_does_not_count_the_month_still_running(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    year_of(monkeypatch)

    assert (
        value("leveraged_months_in_a_row", snap=snapshot(day=date(2020, 12, 20))) == 11
    )


# --------------------------------------------------
# Devendo até as calças: a dívida passa do patrimônio
# --------------------------------------------------


def in_debt(networth: str, debt: str) -> Decimal:
    snap = snapshot(networth).model_copy(update={"total_debt": Decimal(debt)})
    return value("debt_above_networth", snap=snap)


def test_deep_in_debt_unlocks_when_the_loans_pass_the_networth():
    assert in_debt("100", "150") == 1
    assert in_debt("-20", "10") == 1


def test_deep_in_debt_does_not_unlock_while_the_networth_covers_the_debt():
    assert in_debt("100", "50") == 0
    assert in_debt("100", "100") == 0
    assert in_debt("-20", "0") == 0


# --------------------------------------------------
# Do lixo ao luxo e Vida longa e próspera: vencer com a profissão
# --------------------------------------------------


def test_rags_to_riches_is_a_win_on_welfare_from_start_to_end(
    monkeypatch: pytest.MonkeyPatch,
):
    periods_of(monkeypatch, Profession.WELFARE)

    assert value("won_on_welfare", match=WON) == 1


def test_rags_to_riches_does_not_unlock_after_leaving_welfare_or_losing(
    monkeypatch: pytest.MonkeyPatch,
):
    periods_of(monkeypatch, Profession.WELFARE, Profession.CLT)
    assert value("won_on_welfare", match=WON) == 0

    periods_of(monkeypatch, Profession.WELFARE)
    assert value("won_on_welfare", match=LOST) == 0

    periods_of(monkeypatch, Profession.CLT)
    assert value("won_on_welfare", match=WON) == 0


def test_long_and_prosperous_needs_the_conversion_and_the_win(
    fake: FakeAchievements,
):
    life_of(fake, (ACTION, START, ProfessionAction.CONVERT_PENSION.value))
    assert value("won_after_pension_conversion", match=WON) == 1
    assert value("won_after_pension_conversion", match=LOST) == 0

    life_of(fake)
    assert value("won_after_pension_conversion", match=WON) == 0


# --------------------------------------------------
# Trabalhe enquanto eles dormem: meses de hora extra
# --------------------------------------------------

OVERTIME_ON = (ACTION, START, ProfessionAction.OVERTIME_ON.value)


def overtime(fake: FakeAchievements, *rows, today: date) -> Decimal:
    life_of(fake, *rows)
    return value("overtime_months", snap=snapshot(day=today))


def test_overtime_unlocks_after_24_months_of_extra_hours(fake: FakeAchievements):
    off = (ACTION, START + timedelta(days=24 * 30), ProfessionAction.OVERTIME_OFF.value)

    assert overtime(fake, OVERTIME_ON, off, today=START + timedelta(days=900)) == 24
    assert overtime(
        fake, OVERTIME_ON, today=START + timedelta(days=24 * 30)
    ) == goal_of(AchievementCode.WORK_WHILE_THEY_SLEEP)


def test_overtime_stops_with_the_recession_and_the_profession_switch(
    fake: FakeAchievements,
):
    ended = (ACTION, START + timedelta(days=95), ProfessionAction.OVERTIME_ENDED.value)
    switched = (SWITCHED, START + timedelta(days=95), Profession.PUBLIC_SERVANT.value)
    far = START + timedelta(days=2000)

    assert overtime(fake, OVERTIME_ON, ended, today=far) == 3
    assert overtime(fake, OVERTIME_ON, switched, today=far) == 3
    assert overtime(fake, today=far) == 0


def test_overtime_sums_every_stretch(fake: FakeAchievements):
    again = START + timedelta(days=200)
    rows = (
        OVERTIME_ON,
        (ACTION, START + timedelta(days=60), ProfessionAction.OVERTIME_OFF.value),
        (ACTION, again, ProfessionAction.OVERTIME_ON.value),
    )

    assert overtime(fake, *rows, today=again + timedelta(days=90)) == 5


# --------------------------------------------------
# Ao som dos canhões: o consignado tomado no fundo e quitado na recuperação
# --------------------------------------------------

TAKEN, PAID = date(2020, 3, 2), date(2020, 9, 1)


def payroll(
    fake: FakeAchievements,
    monkeypatch: pytest.MonkeyPatch,
    drawdowns: dict[date, str],
    paid_off_on: date | None = PAID,
) -> Decimal:
    fake.payroll_loans = lambda *_args: [PayrollLoanRow(TAKEN, paid_off_on)]  # type: ignore[method-assign]
    monkeypatch.setattr(metrics, "stocks_drawdown", lambda day: Decimal(drawdowns[day]))
    return value("payroll_bought_the_dip")


def test_sound_of_cannons_unlocks_with_the_dip_taken_and_the_recovery_paid(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    assert payroll(fake, monkeypatch, {TAKEN: "0.30", PAID: "0.04"}) == 1


def test_sound_of_cannons_does_not_unlock_outside_the_two_thresholds(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    assert payroll(fake, monkeypatch, {TAKEN: "0.29", PAID: "0.01"}) == 0
    assert payroll(fake, monkeypatch, {TAKEN: "0.40", PAID: "0.05"}) == 0
    assert payroll(fake, monkeypatch, {TAKEN: "0.40", PAID: "0.01"}, None) == 0


# --------------------------------------------------
# Dono da rua e Prata da casa
# --------------------------------------------------


def holding(monkeypatch: pytest.MonkeyPatch, *statuses: PropertyStatus) -> Decimal:
    properties = [SimpleNamespace(status=status) for status in statuses]
    patch(monkeypatch, repository.real_estate, "of_simulation", {1: properties})
    return value("rented_properties")


def test_street_owner_counts_the_properties_that_pay_rent(
    monkeypatch: pytest.MonkeyPatch,
):
    rented = [PropertyStatus.RENTED] * 4

    assert holding(monkeypatch, *rented, PropertyStatus.SELLING) == goal_of(
        AchievementCode.STREET_OWNER
    )


def test_street_owner_does_not_count_the_vacant_ones(monkeypatch: pytest.MonkeyPatch):
    rented = [PropertyStatus.RENTED] * 4

    assert holding(monkeypatch, *rented, PropertyStatus.VACANT) == 4
    assert holding(monkeypatch) == 0


def test_house_silver_reads_the_balance_in_the_house_cdb(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    asked: list[str] = []

    def balance(_sim, _player, issuer):
        asked.append(issuer)
        return Decimal(500_000)

    monkeypatch.setattr(fake, "fixed_income_balance_of_issuer", balance)

    assert value("house_cdb_balance") >= goal_of(AchievementCode.HOUSE_SILVER)
    assert asked == [house_cdb.ISSUER]


def test_house_silver_does_not_unlock_with_less_than_the_goal(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    patch(monkeypatch, fake, "fixed_income_balance_of_issuer", Decimal(499_999))

    assert value("house_cdb_balance") < goal_of(AchievementCode.HOUSE_SILVER)
    assert value("house_cdb_balance", settings=rules(funds_enabled=True)) < 500_000


# --------------------------------------------------
# Tirando uma lasquinha: as comissões de oferta
# --------------------------------------------------


def test_taking_a_cut_unlocks_with_the_commissions_received(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    asked: list[CashflowEventType] = []

    def total(_sim, _player, kind):
        asked.append(kind)
        return Decimal(1_000_000)

    monkeypatch.setattr(fake, "cashflow_total", total)

    assert value("offer_commissions", settings=rules(funds_enabled=True)) >= goal_of(
        AchievementCode.TAKING_A_CUT
    )
    assert asked == [CashflowEventType.OFFER_COMMISSION]


def test_taking_a_cut_stays_zero_without_the_expansion_or_enough_commission(
    fake: FakeAchievements, monkeypatch: pytest.MonkeyPatch
):
    patch(monkeypatch, fake, "cashflow_total", Decimal(1_000_000))
    assert value("offer_commissions", settings=rules(funds_enabled=False)) == 0

    patch(monkeypatch, fake, "cashflow_total", Decimal(999_999))
    assert value("offer_commissions", settings=rules(funds_enabled=True)) < 1_000_000


# --------------------------------------------------
# Contas públicas: Herança bendita e Fez o dever de casa
# --------------------------------------------------

BEFORE_START = date(2019, 12, 31)


def month_end(index: int) -> date:
    """O fim do `index`-ésimo mês a partir de janeiro de 2020."""
    year, month = 2020 + index // 12, index % 12 + 1
    return date(year, month, calendar.monthrange(year, month)[1])


def budget(day: date, month: date, debt: str, primary: str = "0") -> GovernmentEventDTO:
    return event(
        Event.BUDGET_MEASURED, day, month=month.isoformat(), debt=debt, primary=primary
    )


def closings(
    months: int, last_debt: str, primary: dict[int, str]
) -> list[GovernmentEventDTO]:
    """Os fechamentos de mês do mandato: a dívida cai em linha reta até `last_debt`."""
    start, end = Decimal("0.75"), Decimal(last_debt)
    out = []
    for n in range(months):
        ending = month_end(n)
        debt = start + (end - start) * (n + 1) / months
        out.append(
            budget(ending + timedelta(days=1), ending, str(debt), primary[ending.year])
        )
    return out


SURPLUS = dict.fromkeys(range(2020, 2024), "0.01")


@pytest.fixture
def no_commissioned(monkeypatch: pytest.MonkeyPatch) -> None:
    patch(monkeypatch, repository.player, "player_parties", {})
    patch(monkeypatch, repository.profession, "periods", {})


def a_term(
    monkeypatch: pytest.MonkeyPatch,
    months: int = 48,
    last_debt: str = "0.55",
    primary: dict[int, str] = SURPLUS,
) -> GovernmentFacts:
    events = [
        party(1, FOUNDER),
        budget(START, BEFORE_START, "0.75"),
        term(FOUNDER, START),
        *closings(months, last_debt, primary),
    ]
    facts = facts_module.government_facts
    patch(monkeypatch, repository.government, "get_events", events)
    return facts(1)[FOUNDER]


def test_blessed_inheritance_needs_the_debt_20_points_lower_at_the_end_of_the_term(
    monkeypatch: pytest.MonkeyPatch, no_commissioned: None
):
    assert a_term(monkeypatch, last_debt="0.55").debt_cut_term
    assert a_term(monkeypatch, last_debt="0.40").debt_cut_term


def test_blessed_inheritance_does_not_unlock_with_a_smaller_cut_or_a_short_term(
    monkeypatch: pytest.MonkeyPatch, no_commissioned: None
):
    assert not a_term(monkeypatch, last_debt="0.56").debt_cut_term
    assert not a_term(monkeypatch, last_debt="0.80").debt_cut_term
    assert not a_term(monkeypatch, months=47, last_debt="0.50").debt_cut_term


def test_homework_needs_a_primary_surplus_in_every_year_of_the_term(
    monkeypatch: pytest.MonkeyPatch, no_commissioned: None
):
    assert a_term(monkeypatch).surplus_term


def test_homework_does_not_unlock_with_a_year_in_deficit_or_a_short_term(
    monkeypatch: pytest.MonkeyPatch, no_commissioned: None
):
    deficit = {**SURPLUS, 2022: "-0.01"}

    assert not a_term(monkeypatch, primary=deficit).surplus_term
    assert not a_term(monkeypatch, months=36).surplus_term


def test_a_term_that_ended_in_impeachment_is_not_the_owners(
    monkeypatch: pytest.MonkeyPatch, no_commissioned: None
):
    events = [
        party(1, FOUNDER),
        budget(START, BEFORE_START, "0.75"),
        term(FOUNDER, START),
        *closings(10, "0.70", SURPLUS),
        event(Event.IMPEACHED, date(2020, 11, 2), successor_id=SUCCESSOR, party_id=1),
        *closings(48, "0.40", SURPLUS)[10:],
    ]
    patch(monkeypatch, repository.government, "get_events", events)
    facts = facts_module.government_facts(1)

    assert not facts[FOUNDER].debt_cut_term
    assert not facts[SUCCESSOR].debt_cut_term
    assert not facts[SUCCESSOR].surplus_term
    assert RIVAL not in facts


# --------------------------------------------------
# Joia da coroa: a estatal que o jogador fundou chegou a valer o dobro
# --------------------------------------------------


def founded(*tickers: str) -> Sources:
    facts = GovernmentFacts(founded_state_tickers=tuple(tickers))
    return Sources(government_facts=lambda *_args: {1: facts})


def company(monkeypatch: pytest.MonkeyPatch, fair_value: str, ticker: str = "AAA"):
    state_company = SimpleNamespace(id=1, ticker=ticker, invested=Decimal(100))
    patch(monkeypatch, repository.state_company, "of_simulation", [state_company])
    month = SimpleNamespace(fair_value=Decimal(fair_value))
    patch(monkeypatch, repository.state_company, "months_of", [month])


def doubled(*tickers: str) -> Decimal:
    return value(
        "state_company_doubled",
        settings=rules(government_enabled=True),
        sources=founded(*tickers),
    )


def test_crown_jewel_unlocks_when_the_company_is_worth_twice_the_investment(
    monkeypatch: pytest.MonkeyPatch,
):
    company(monkeypatch, "200")

    assert doubled("AAA") == 1


def test_crown_jewel_does_not_unlock_below_the_double_or_for_someone_elses_company(
    monkeypatch: pytest.MonkeyPatch,
):
    company(monkeypatch, "199")
    assert doubled("AAA") == 0

    company(monkeypatch, "400")
    assert doubled("BBB") == 0
    assert doubled() == 0


def test_the_founded_company_is_the_one_the_player_proposed_and_congress_approved(
    monkeypatch: pytest.MonkeyPatch, no_commissioned: None
):
    def proposed(measure_id: int, proposer: int) -> GovernmentEventDTO:
        return GovernmentEventDTO(
            simulation_id=1,
            event_type=Event.MEASURE_PROPOSED,
            event_date=START,
            payload={
                "measure_id": measure_id,
                "kind": MeasureKind.FOUND_STATE_COMPANY.value,
                "value": None,
                "before": None,
                "sector": None,
                "segment": None,
                "proposer_id": proposer,
                "name": "Estatal",
                "ticker": f"EST{measure_id}",
                "stake": "0.51",
                "size": "SMALL",
                "lever": None,
            },
        )

    def voted(measure_id: int, approved: bool) -> GovernmentEventDTO:
        return event(
            Event.MEASURE_VOTED,
            START,
            measure_id=measure_id,
            approved=approved,
            yes=1,
            no=0,
            defected=0,
            blocs={},
        )

    events = [
        party(1, FOUNDER),
        term(FOUNDER, START),
        proposed(1, FOUNDER),
        voted(1, approved=True),
        proposed(2, FOUNDER),
        voted(2, approved=False),
        proposed(3, SUCCESSOR),
        voted(3, approved=True),
        event(Event.STATE_COMPANY_FOUNDING_FAILED, START, measure_id=3),
    ]
    patch(monkeypatch, repository.government, "get_events", events)
    facts = facts_module.government_facts(1)

    assert facts[FOUNDER].founded_state_tickers == ("EST1",)
    assert SUCCESSOR not in facts or not facts[SUCCESSOR].founded_state_tickers


# --------------------------------------------------
# Amigo do rei: meses seguidos de Comissionado com o partido no poder
# --------------------------------------------------

COMMISSIONED = 1


def commissioned_facts(
    monkeypatch: pytest.MonkeyPatch,
    *,
    abbr: str = "PT",
    profession: Profession = Profession.COMMISSIONED,
    months: int = 5,
) -> int:
    patch(monkeypatch, repository.player, "player_parties", {COMMISSIONED: abbr})
    patch(
        monkeypatch,
        repository.profession,
        "periods",
        {COMMISSIONED: [ProfessionPeriodDTO(profession=profession, start=START)]},
    )
    events = [
        party(1, FOUNDER),
        term(FOUNDER, START),
        *closings(months, "0.70", SURPLUS),
    ]
    patch(monkeypatch, repository.government, "get_events", events)
    facts = facts_module.government_facts(1)
    return (
        facts[COMMISSIONED].aligned_commissioned_months if COMMISSIONED in facts else 0
    )


def test_kings_friend_counts_the_months_as_commissioned_with_the_party_in_power(
    monkeypatch: pytest.MonkeyPatch,
):
    assert commissioned_facts(monkeypatch, months=5) == 5


def test_kings_friend_does_not_count_another_party_or_another_profession(
    monkeypatch: pytest.MonkeyPatch,
):
    assert commissioned_facts(monkeypatch, abbr="XX") == 0
    assert commissioned_facts(monkeypatch, profession=Profession.CLT) == 0


def test_the_metric_carries_the_longest_sequence_of_months(
    monkeypatch: pytest.MonkeyPatch,
):
    facts = GovernmentFacts(aligned_commissioned_months=48)
    sources = Sources(government_facts=lambda *_args: {1: facts})

    assert value(
        "aligned_commissioned_months",
        settings=rules(government_enabled=True),
        sources=sources,
    ) == goal_of(AchievementCode.KINGS_FRIEND)
    assert (
        value(
            "aligned_commissioned_months",
            settings=rules(government_enabled=False),
            sources=sources,
        )
        == 0
    )


# --------------------------------------------------
# Unicórnio: a venda de 100% da empresa que paga R$ 1 milhão
# --------------------------------------------------

SELL_CAPITAL = ProfessionAction.SELL_CAPITAL.value


def capital_sale(amount: str, share: str | None) -> LifeLogRow:
    return LifeLogRow(
        ACTION,
        START,
        SELL_CAPITAL,
        Decimal(amount),
        sold_share=None if share is None else Decimal(share),
    )


def test_unicorn_unlocks_with_the_full_sale_that_pays_a_million(
    fake: FakeAchievements,
):
    life_of(fake, capital_sale("1000000", "1"))

    assert value("full_sale_payout") == goal_of(AchievementCode.UNICORN)


def test_unicorn_does_not_unlock_with_a_partial_sale_or_a_sale_without_the_share(
    fake: FakeAchievements,
):
    life_of(fake, capital_sale("5000000", "0.5"), capital_sale("5000000", None))
    assert value("full_sale_payout") == 0

    life_of(fake, capital_sale("999999", "1"))
    assert value("full_sale_payout") < goal_of(AchievementCode.UNICORN)


# --------------------------------------------------
# Valorize o seu trabalho: 12 meses no preço máximo, sem mês sem clientes
# --------------------------------------------------

SET_PRICE = ProfessionAction.SET_PRICE.value
FULL_YEAR = add_months(date(START.year, START.month, 1), 13)


def price_set(day: date, deviation: str | None) -> LifeLogRow:
    return LifeLogRow(
        ACTION,
        day,
        SET_PRICE,
        price_deviation=None if deviation is None else Decimal(deviation),
    )


def max_price(fake: FakeAchievements, *rows: LifeLogRow, layoffs=()) -> Decimal:
    life_of(fake, *rows)
    fake.layoff_dates = lambda *_args: list(layoffs)  # type: ignore[method-assign]
    return value("max_price_months_in_a_row", snap=snapshot(day=FULL_YEAR))


def test_value_your_work_unlocks_after_twelve_months_at_the_maximum_price(
    fake: FakeAchievements,
):
    assert max_price(fake, price_set(START, "0.5")) == goal_of(
        AchievementCode.VALUE_YOUR_WORK
    )


def test_value_your_work_breaks_with_a_month_without_clients(fake: FakeAchievements):
    layoff = add_months(START, 6)

    assert max_price(fake, price_set(START, "0.5"), layoffs=[layoff]) == 6


def test_value_your_work_breaks_with_a_lower_price_or_a_switch_of_profession(
    fake: FakeAchievements,
):
    lowered = price_set(add_months(START, 7), "0.2")
    switched = LifeLogRow(SWITCHED, add_months(START, 7), Profession.CLT.value)

    assert max_price(fake, price_set(START, "0.5"), lowered) == 6
    assert max_price(fake, price_set(START, "0.5"), switched) == 6


def test_value_your_work_ignores_the_price_without_the_deviation_recorded(
    fake: FakeAchievements,
):
    assert max_price(fake, price_set(START, None)) == 0
    assert max_price(fake) == 0


# --------------------------------------------------
# Câmbio, desligo: o dólar cai 10% ou mais durante a trava
# --------------------------------------------------


def lock_ended(locked: str | None, spot: str | None) -> LifeLogRow:
    return LifeLogRow(
        ACTION,
        START,
        ProfessionAction.EXCHANGE_LOCK_ENDED.value,
        locked_dollar=None if locked is None else Decimal(locked),
        spot_dollar=None if spot is None else Decimal(spot),
    )


def test_over_and_out_unlocks_when_the_dollar_fell_ten_percent_or_more(
    fake: FakeAchievements,
):
    life_of(fake, lock_ended("5.00", "4.50"))
    assert value("exchange_lock_saved") == 1

    life_of(fake, lock_ended("5.00", "3.00"))
    assert value("exchange_lock_saved") == 1


def test_over_and_out_does_not_unlock_with_a_smaller_fall_or_without_the_dollars(
    fake: FakeAchievements,
):
    life_of(fake, lock_ended("5.00", "4.51"), lock_ended("5.00", "6.00"))
    assert value("exchange_lock_saved") == 0

    life_of(fake, lock_ended(None, None))
    assert value("exchange_lock_saved") == 0


# --------------------------------------------------
# Funcionário do mês: a comissão do Corretor bate o teto
# --------------------------------------------------


def test_employee_of_the_month_unlocks_with_a_salary_that_hit_the_cap(
    fake: FakeAchievements,
):
    fake.capped_commission_months = lambda *_args: 1  # type: ignore[method-assign]

    assert value("commission_capped_months") == 1


def test_employee_of_the_month_does_not_unlock_without_a_capped_salary(
    fake: FakeAchievements,
):
    fake.capped_commission_months = lambda *_args: 0  # type: ignore[method-assign]

    assert value("commission_capped_months") == 0
