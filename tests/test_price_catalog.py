"""A memória de preços e de eventos da partida: carga única por partida, gravações que entram junto."""

from __future__ import annotations

from datetime import date, timedelta

import pytest
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.dto.candle import CandleDTO
from backend.core.enum import AssetClass, CorporateEventKind
from backend.core.models.models import StockPriceHistory
from backend.features.simulation.simulation_engine import SimulationEngine
from backend.features.strategy.runner import StrategyRunner
from backend.features.variable_income.corporate_event_log import CorporateEventLog
from backend.features.variable_income.price_catalog import (
    AVERAGE_VOLUME_WINDOW,
    PriceCatalog,
)
from backend.features.variable_income.price_impact import PriceImpact
from tests.fakes import simulation_settings

TODAY = date(2020, 1, 8)
TOMORROW = date(2020, 1, 9)


def _match() -> int:
    return repository.simulation.create_simulation(simulation_settings())


def _price(stock_id: int, day: date, close: float, volume: int = 1000):
    return StockPriceHistory(
        stock_id=stock_id,
        price_date=day,
        open=close,
        high=close,
        low=close,
        close=close,
        volume=volume,
    )


def _forbid_price_reads(patch: pytest.MonkeyPatch) -> None:
    def _fail(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("preço lido do banco depois da carga")

    patch.setattr(repository.stock, "get_price_bars", _fail)
    patch.setattr(repository.stock, "get_price_carry", _fail)


def test_the_candle_saved_today_is_the_price_of_the_next_day_without_reading_the_db(
    database: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A estatal fundada grava a vela no fechamento; o pregão seguinte parte dela, sem nova leitura."""
    stock = repository.stock.add_stock("STAT3", "Estatal", AssetClass.STOCK)
    match = _match()
    with Session(database) as session, session.begin():
        session.add(_price(stock.id, date(2020, 1, 6), 10))
    engine = SimulationEngine(TODAY, match, date(2030, 1, 1), random_seed=1)
    [before] = engine.prices.candles_on(TODAY)
    assert before.close == 10

    with monkeypatch.context() as patch:
        _forbid_price_reads(patch)
        engine.save_candle(
            before.model_copy(
                update={"price_date": TODAY, "open": 10, "close": 12, "volume": 50}
            )
        )
        [after] = engine.prices.candles_on(TOMORROW)

    assert (after.price_date, after.close, after.volume) == (TODAY, 12, 50)
    # O que o banco guarda é o que a memória mostra
    assert PriceCatalog(match).candles_on(TOMORROW) == [after]


def test_the_strategy_history_gains_the_candle_the_match_saves(
    database: Engine,
) -> None:
    """A estatal fundada grava uma vela por pregão depois de a série já ter sido lida."""
    stock = repository.stock.add_stock("STAT3", "Estatal", AssetClass.STOCK)
    match = _match()
    with Session(database) as session, session.begin():
        session.add(_price(stock.id, date(2020, 1, 6), 10))
    engine = SimulationEngine(TODAY, match, date(2030, 1, 1), random_seed=1)
    end = date(2030, 1, 1)
    impact = PriceImpact(match, False, 0.0, 1, prices=engine.prices)
    history = StrategyRunner(engine, impact, end, False, True)._history
    assert history.window("STAT3", TODAY, 5)["close"].tolist() == [10]
    [before] = engine.prices.candles_on(TODAY)

    for day, close in ((TODAY, 12), (TOMORROW, 13)):
        engine.save_candle(
            before.model_copy(
                update={"price_date": day, "open": 10, "close": close, "volume": 50}
            )
        )
    # A vela regravada no mesmo dia substitui a anterior
    engine.save_candle(
        before.model_copy(update={"price_date": TOMORROW, "close": 14, "volume": 60})
    )

    window = history.window("STAT3", TOMORROW, 5)
    assert window["close"].tolist() == [10, 12, 14]
    assert window["volume"].tolist() == [1000, 50, 60]


def test_a_candle_of_a_stock_created_mid_match_enters_the_catalog(
    database: Engine,
) -> None:
    match = _match()
    stock = repository.stock.add_stock("NEW3", "Nova", AssetClass.STOCK)
    catalog = PriceCatalog(match)
    assert catalog.candles_on(TODAY) == []

    candle = CandleDTO(
        id=stock.id,
        ticker=stock.ticker,
        name=stock.name,
        asset_class=AssetClass.STOCK,
        open=5,
        high=5,
        low=5,
        close=5,
        volume=10,
        price_date=TODAY,
        change=0,
        change_pct=0,
    )
    catalog.add(candle)

    assert [c.ticker for c in catalog.candles_on(TOMORROW)] == ["NEW3"]


def test_the_average_volume_of_the_catalog_matches_the_database(
    database: Engine,
) -> None:
    stock = repository.stock.add_stock("VOL3", "Volume", AssetClass.STOCK)
    match = _match()
    days = [date(2020, 1, 1) + timedelta(days=n) for n in range(40)]
    with Session(database) as session, session.begin():
        session.add_all(
            _price(stock.id, day, 10, volume=1000 + n * 37)
            for n, day in enumerate(days)
        )
    catalog = PriceCatalog(match)
    catalog.cover(days[-1])

    for day in days[AVERAGE_VOLUME_WINDOW - 1 :]:
        [expected] = repository.stock.get_average_volumes(
            "VOL3", [day], AVERAGE_VOLUME_WINDOW, simulation_id=match
        ).values()
        assert catalog.average_volume("VOL3", day) == expected
    # Sem os pregões da janela na memória, a régua vem do banco
    assert catalog.average_volume("VOL3", days[AVERAGE_VOLUME_WINDOW - 2]) is None


def test_the_dividend_saved_by_the_match_enters_the_event_log_without_reading_the_db(
    database: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    stock = repository.stock.add_stock("DIV3", "Dividendo", AssetClass.STOCK)
    match = _match()
    log = CorporateEventLog(match)
    assert log.between(date(2020, 1, 1), date(2020, 1, 31)) == []
    with monkeypatch.context() as patch:
        patch.setattr(
            repository.corporate_event,
            "get_all",
            lambda *_args: pytest.fail("evento lido do banco depois da carga"),
        )
        log.save_dividend(stock.id, TODAY, 0.5)
        log.save_dividend(stock.id, TODAY, 0.75)
        [event] = log.between(date(2020, 1, 1), date(2020, 1, 31))

    assert (event.kind, event.ex_date, event.value) == (
        CorporateEventKind.DIVIDEND,
        TODAY,
        0.75,
    )
    assert log.between(TODAY, TOMORROW) == []
    # O banco guarda o mesmo evento
    assert CorporateEventLog(match).between(date(2020, 1, 1), TODAY) == [event]
