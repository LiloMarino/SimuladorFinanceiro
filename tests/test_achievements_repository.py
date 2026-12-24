from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.sector import StockSegmentDTO
from backend.core.enum import (
    AchievementCode,
    AssetClass,
    CashflowEventType,
    CreditEventType,
    DataOrigin,
    EquityEventType,
    FixedIncomeEventType,
    OrderType,
    Profession,
    ProfessionAction,
)
from backend.core.models.models import (
    EventCredit,
    EventFixedIncome,
    FixedIncomeAsset,
    Loans,
    StockPriceHistory,
)
from backend.features.achievements import service
from tests.fakes import client, open_players, simulation_settings

DAY = date(2020, 1, 2)


@pytest.fixture
def match(database: object) -> tuple[int, int, int]:
    """Um jogador e uma partida no banco; devolve `(user_id, simulation_id, player_id)`."""
    user = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    player_id = open_players(simulation_id, [user.id])[user.id]
    return user.id, simulation_id, player_id


def order(
    player_id: int,
    simulation_id: int,
    ticker: str,
    kind: EquityEventType,
    day: date,
    order_type: OrderType | None = None,
) -> EquityEventDTO:
    return EquityEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=day,
        ticker=ticker,
        event_type=kind,
        quantity=Decimal(10),
        price=Decimal(20),
        impact_factor=Decimal(1),
        order_type=order_type,
    )


def cashflow(
    player_id: int,
    simulation_id: int,
    kind: CashflowEventType,
    amount: str,
    day: date = DAY,
    key: str | None = None,
    ticker: str | None = None,
) -> CashflowEventDTO:
    return CashflowEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=day,
        event_type=kind,
        amount=Decimal(amount),
        life_event_key=key,
        ticker=ticker,
    )


def test_unlock_is_idempotent_and_returns_only_the_new_ones(
    match: tuple[int, int, int],
):
    user_id, simulation_id, _ = match

    first = repository.achievements.unlock(
        user_id,
        [AchievementCode.FIRST_BUY, AchievementCode.FIRST_SALE],
        simulation_id,
        DAY,
    )
    again = repository.achievements.unlock(
        user_id,
        [AchievementCode.FIRST_BUY, AchievementCode.HANDS_ON],
        simulation_id,
        DAY,
    )

    assert first == [AchievementCode.FIRST_BUY, AchievementCode.FIRST_SALE]
    assert again == [AchievementCode.HANDS_ON]
    assert repository.achievements.unlocked_codes(user_id) == {
        AchievementCode.FIRST_BUY,
        AchievementCode.FIRST_SALE,
        AchievementCode.HANDS_ON,
    }


def test_progress_keeps_the_best_value(match: tuple[int, int, int]):
    user_id, _, _ = match

    repository.achievements.save_progress(
        user_id, {AchievementCode.NETWORTH_1M: Decimal(600)}
    )
    repository.achievements.save_progress(
        user_id, {AchievementCode.NETWORTH_1M: Decimal(200)}
    )
    repository.achievements.save_progress(
        user_id, {AchievementCode.NETWORTH_1M: Decimal(900)}
    )

    assert repository.achievements.best_progress(user_id) == {
        AchievementCode.NETWORTH_1M: Decimal(900)
    }


def test_new_flag_lasts_until_the_player_marks_them_seen(match: tuple[int, int, int]):
    user_id, simulation_id, _ = match
    repository.achievements.unlock(
        user_id, [AchievementCode.FIRST_BUY], simulation_id, DAY, "Partida"
    )

    before = {a.code: a for a in service.list_achievements(user_id)}
    service.mark_seen(user_id)
    after = {a.code: a for a in service.list_achievements(user_id)}

    unlock = before[AchievementCode.FIRST_BUY].unlock
    assert unlock is not None
    assert unlock.is_new
    assert (unlock.game_date, unlock.simulation_name) == (DAY, "Partida")
    seen = after[AchievementCode.FIRST_BUY].unlock
    assert seen is not None
    assert not seen.is_new
    assert after[AchievementCode.FIRST_SALE].unlock is None


def test_deleting_the_match_keeps_its_achievements(match: tuple[int, int, int]):
    user_id, simulation_id, _ = match
    repository.achievements.unlock(
        user_id, [AchievementCode.FIRST_BUY], simulation_id, DAY, "Partida"
    )

    repository.simulation.delete(simulation_id)

    unlock = {a.code: a for a in service.list_achievements(user_id)}[
        AchievementCode.FIRST_BUY
    ].unlock
    assert unlock is not None
    assert (unlock.simulation_id, unlock.simulation_name) == (None, "Partida")
    assert unlock.game_date == DAY


def test_an_achievement_from_the_lobby_has_neither_match_nor_name(
    match: tuple[int, int, int],
):
    user_id, _, _ = match
    repository.achievements.unlock(user_id, [AchievementCode.FIRST_BUY], None, DAY)

    unlock = {a.code: a for a in service.list_achievements(user_id)}[
        AchievementCode.FIRST_BUY
    ].unlock
    assert unlock is not None
    assert (unlock.simulation_id, unlock.simulation_name) == (None, None)


def test_only_the_candle_challenge_achievements_are_marked_as_coming_from_it(
    match: tuple[int, int, int],
):
    user_id, _, _ = match

    marked = {
        a.code for a in service.list_achievements(user_id) if a.from_candle_challenge
    }

    assert marked == {
        AchievementCode.FIRST_CANDLE_READ,
        AchievementCode.CANDLE_READER,
        AchievementCode.CLAIRVOYANT,
    }


def test_other_players_do_not_see_each_others_achievements(match: tuple[int, int, int]):
    user_id, simulation_id, _ = match
    other = repository.user.create_user(client("Bia"), "Bia")
    repository.achievements.unlock(
        user_id, [AchievementCode.FIRST_BUY], simulation_id, DAY
    )

    listed = {a.code: a for a in service.list_achievements(other.id)}

    assert listed[AchievementCode.FIRST_BUY].unlock is None


def test_event_measures_follow_the_orders(match: tuple[int, int, int]):
    _, simulation_id, player_id = match
    for ticker in ("AAA", "BBB"):
        repository.stock.add_stock(ticker, ticker, AssetClass.STOCK)
    buy, sell = EquityEventType.BUY, EquityEventType.SELL
    repository.event.insert_many(
        [
            order(player_id, simulation_id, "AAA", buy, date(2020, 1, 2)),
            order(player_id, simulation_id, "BBB", buy, date(2020, 1, 3)),
            order(player_id, simulation_id, "AAA", sell, date(2020, 1, 6)),
            # Ligar e devolver o empréstimo das ações não são ordens
            order(
                player_id,
                simulation_id,
                "BBB",
                EquityEventType.LENDING_ON,
                date(2020, 1, 6),
            ),
            order(
                player_id,
                simulation_id,
                "BBB",
                EquityEventType.LENDING_RETURNED,
                date(2020, 1, 7),
            ),
        ]
    )
    stats = repository.achievements

    assert stats.equity_orders(simulation_id, player_id, None) == 3
    assert stats.equity_orders(simulation_id, player_id, EquityEventType.SELL) == 1
    assert stats.equity_order_dates(simulation_id, player_id, EquityEventType.BUY) == [
        date(2020, 1, 2),
        date(2020, 1, 3),
    ]
    # AAA foi vendida inteira, sobra BBB
    assert stats.held_assets(simulation_id, player_id) == 1
    assert stats.fixed_income_buys(simulation_id, player_id) == 0


def test_sector_day_trade_and_flow_measures(match: tuple[int, int, int]):
    _, simulation_id, player_id = match
    sectors = {"AAA": "Energia", "BBB": "Energia", "CCC": "Bancos"}
    for ticker, sector in sectors.items():
        repository.stock.add_stock(ticker, ticker, AssetClass.STOCK)
        repository.stock.classify(ticker, StockSegmentDTO(sector=sector, segment="X"))
    repository.stock.add_stock("DDD", "DDD", AssetClass.STOCK)
    buy, sell = EquityEventType.BUY, EquityEventType.SELL
    repository.event.insert_many(
        [
            order(player_id, simulation_id, "AAA", buy, date(2020, 1, 2)),
            order(player_id, simulation_id, "BBB", buy, date(2020, 1, 2)),
            order(player_id, simulation_id, "CCC", buy, date(2020, 1, 2)),
            # Sem setor, não conta
            order(player_id, simulation_id, "DDD", buy, date(2020, 1, 2)),
            # CCC comprada e vendida no mesmo dia: day trade, e sai da carteira
            order(player_id, simulation_id, "CCC", sell, date(2020, 1, 2)),
            order(player_id, simulation_id, "AAA", sell, date(2020, 1, 3)),
        ]
    )
    stats = repository.achievements

    # AAA foi vendida inteira: sobram BBB (Energia) e DDD (sem setor)
    assert stats.held_sectors(simulation_id, player_id) == 1
    assert stats.day_traded_assets(simulation_id, player_id) == 1
    assert stats.equity_flows(simulation_id, player_id, date(2020, 1, 3)) == [
        ("AAA", date(2020, 1, 3), Decimal(-10))
    ]


def test_real_market_end_ignores_generated_days(match: tuple[int, int, int]):
    _, simulation_id, _ = match
    stock = repository.stock.add_stock("AAA", "AAA", AssetClass.STOCK)
    assert repository.achievements.real_market_end(simulation_id) is None

    def row(day: date, origin: DataOrigin) -> StockPriceHistory:
        return StockPriceHistory(
            stock_id=stock.id,
            price_date=day,
            open=1,
            high=1,
            low=1,
            close=1,
            volume=1,
            origin=origin.value,
        )

    repository.stock.save_real_prices(
        stock.id,
        [
            row(date(2020, 1, 2), DataOrigin.REAL),
            row(date(2020, 1, 3), DataOrigin.REAL),
            row(date(2020, 1, 6), DataOrigin.GENERATED),
        ],
    )

    assert repository.achievements.real_market_end(simulation_id) == date(2020, 1, 3)


def test_executed_orders_are_counted_by_the_type_of_the_order_that_started_them(
    match: tuple[int, int, int],
):
    _, simulation_id, player_id = match
    repository.stock.add_stock("AAA", "AAA", AssetClass.STOCK)
    buy, sell = EquityEventType.BUY, EquityEventType.SELL
    repository.event.insert_many(
        [
            order(player_id, simulation_id, "AAA", buy, DAY, OrderType.LIMIT),
            order(player_id, simulation_id, "AAA", sell, DAY, OrderType.LIMIT),
            order(player_id, simulation_id, "AAA", sell, DAY, OrderType.STOP),
            order(player_id, simulation_id, "AAA", sell, DAY, OrderType.STOP_LIMIT),
            order(player_id, simulation_id, "AAA", buy, DAY, OrderType.MARKET),
            # Sem o tipo gravado, a compra antiga não entra em nenhuma conta
            order(player_id, simulation_id, "AAA", buy, DAY),
        ]
    )
    stats = repository.achievements

    limits = stats.equity_orders_executed_as(
        simulation_id, player_id, (OrderType.LIMIT,)
    )
    stops = stats.equity_orders_executed_as(
        simulation_id, player_id, (OrderType.STOP, OrderType.STOP_LIMIT)
    )
    assert (limits, stops) == (2, 2)


def test_cashflow_measures_ignore_the_zero_rows_and_the_other_types(
    match: tuple[int, int, int],
):
    _, simulation_id, player_id = match
    repository.stock.add_stock("AAA", "AAA", AssetClass.STOCK)
    interest, dividend = (
        CashflowEventType.OVERDRAFT_INTEREST,
        CashflowEventType.DIVIDEND,
    )
    stats = repository.achievements
    repository.event.insert_many(
        [
            cashflow(player_id, simulation_id, interest, "0"),
            cashflow(player_id, simulation_id, dividend, "40", ticker="AAA"),
            cashflow(player_id, simulation_id, dividend, "60", ticker="AAA"),
        ]
    )

    assert stats.cashflow_count(simulation_id, player_id, (interest,)) == 0
    assert stats.cashflow_total(simulation_id, player_id, dividend) == Decimal(100)

    repository.event.insert_many([cashflow(player_id, simulation_id, interest, "12")])

    assert stats.cashflow_count(simulation_id, player_id, (interest,)) == 1


def test_life_log_lists_the_actions_that_cost_and_the_ones_that_did_not(
    match: tuple[int, int, int],
):
    _, simulation_id, player_id = match
    repository.event.insert_many(
        [
            cashflow(
                player_id,
                simulation_id,
                CashflowEventType.PROFESSION_EXPENSE,
                "300",
                DAY,
                ProfessionAction.ENROLL_COURSE.value,
            ),
            cashflow(
                player_id,
                simulation_id,
                CashflowEventType.PROFESSION_SWITCHED,
                "0",
                date(2021, 1, 4),
                Profession.CLT.value,
            ),
        ]
    )

    log = repository.achievements.life_log(simulation_id, player_id)

    assert [(row.event_type, row.key) for row in log] == [
        (CashflowEventType.PROFESSION_EXPENSE, "enroll_course"),
        (CashflowEventType.PROFESSION_SWITCHED, "CLT"),
    ]


def test_cashflow_dates_lists_the_days_of_the_asked_types_in_order(
    match: tuple[int, int, int],
):
    _, simulation_id, player_id = match
    cut, buyback = (
        CashflowEventType.LEVERAGE_FORCED_SALE,
        CashflowEventType.LEVERAGE_FORCED_BUYBACK,
    )
    later = date(2020, 3, 2)
    repository.stock.add_stock("AAA", "AAA", AssetClass.STOCK)
    repository.event.insert_many(
        [
            cashflow(player_id, simulation_id, buyback, "10", later, ticker="AAA"),
            cashflow(player_id, simulation_id, cut, "10", DAY, ticker="AAA"),
            cashflow(
                player_id,
                simulation_id,
                CashflowEventType.DIVIDEND,
                "10",
                ticker="AAA",
            ),
        ]
    )

    dates = repository.achievements.cashflow_dates(
        simulation_id, player_id, (cut, buyback)
    )

    assert dates == [DAY, later]
    assert repository.achievements.cashflow_dates(simulation_id, 0, (cut,)) == []


def test_payroll_loans_pair_each_contract_with_its_payoff(
    database: Engine, match: tuple[int, int, int]
):
    _, simulation_id, player_id = match
    paid, open_loan = uuid.uuid4(), uuid.uuid4()
    payoff_day = date(2020, 6, 1)

    def loan(loan_id: uuid.UUID, kind: str = "PAYROLL") -> Loans:
        return Loans(
            id=loan_id,
            simulation_id=simulation_id,
            player_id=player_id,
            kind=kind,
            annual_rate=Decimal("0.1"),
            term_months=12,
            contracted_on=DAY,
            principal=Decimal(1000),
        )

    def credit(loan_id: uuid.UUID, kind: CreditEventType, day: date) -> EventCredit:
        return EventCredit(
            simulation_id=simulation_id,
            player_id=player_id,
            loan_id=loan_id,
            event_type=kind.value,
            amount=Decimal(1000),
            event_date=day,
        )

    with Session(database) as session:
        session.add_all([loan(paid), loan(open_loan)])
        session.flush()
        session.add_all(
            [
                credit(paid, CreditEventType.PAYROLL_CONTRACT, DAY),
                credit(open_loan, CreditEventType.PAYROLL_CONTRACT, date(2020, 2, 3)),
                credit(paid, CreditEventType.PAYOFF, payoff_day),
            ]
        )
        session.commit()

    rows = repository.achievements.payroll_loans(simulation_id, player_id)

    assert [(r.contracted_on, r.paid_off_on) for r in rows] == [
        (DAY, payoff_day),
        (date(2020, 2, 3), None),
    ]


def test_fixed_income_balance_of_issuer_sums_what_is_still_invested(
    database: Engine, match: tuple[int, int, int]
):
    _, simulation_id, player_id = match

    def asset(issuer: str) -> FixedIncomeAsset:
        return FixedIncomeAsset(
            simulation_id=simulation_id,
            asset_uuid=uuid.uuid4(),
            name="CDB",
            issuer=issuer,
            investment_type="CDB",
            rate_type="CDI",
            maturity_date=date(2030, 1, 1),
            interest_rate=Decimal("1.0"),
        )

    def move(
        asset: FixedIncomeAsset, kind: FixedIncomeEventType, amount: str
    ) -> EventFixedIncome:
        return EventFixedIncome(
            simulation_id=simulation_id,
            player_id=player_id,
            asset_id=asset.id,
            event_type=kind.value,
            amount=Decimal(amount),
            tax_withheld=Decimal(0),
            event_date=DAY,
        )

    with Session(database) as session:
        house, bank, other = (
            asset("Banco da casa"),
            asset("Banco da casa"),
            asset("Outro"),
        )
        session.add_all([house, bank, other])
        session.flush()
        session.add_all(
            [
                move(house, FixedIncomeEventType.BUY, "300000"),
                move(house, FixedIncomeEventType.REDEEM, "100000"),
                move(bank, FixedIncomeEventType.BUY, "250000"),
                move(bank, FixedIncomeEventType.REDEEM, "250000"),
                move(other, FixedIncomeEventType.BUY, "900000"),
            ]
        )
        session.commit()

    balance = repository.achievements.fixed_income_balance_of_issuer

    assert balance(simulation_id, player_id, "Banco da casa") == Decimal(200_000)
    assert balance(simulation_id, player_id, "Outro") == Decimal(900_000)
    assert balance(simulation_id, player_id, "Ninguém") == Decimal(0)
