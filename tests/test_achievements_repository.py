from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.sector import StockSegmentDTO
from backend.core.enum import (
    AchievementCode,
    AssetClass,
    DataOrigin,
    EquityEventType,
)
from backend.core.models.models import StockPriceHistory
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
    player_id: int, simulation_id: int, ticker: str, kind: EquityEventType, day: date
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
        user_id, [AchievementCode.FIRST_BUY], simulation_id, DAY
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
        user_id, [AchievementCode.FIRST_BUY], simulation_id, DAY
    )

    repository.simulation.delete(simulation_id)

    unlock = {a.code: a for a in service.list_achievements(user_id)}[
        AchievementCode.FIRST_BUY
    ].unlock
    assert unlock is not None
    assert (unlock.simulation_id, unlock.simulation_name) == (None, None)
    assert unlock.game_date == DAY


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
