"""A cópia da série de uma partida aponta para a partida: cascata, leitura, upsert e chave."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.enum import AssetClass, DataOrigin, IndicatorSeries
from backend.core.models.models import (
    EconomicIndicatorHistory,
    StockCorporateEvent,
    StockPriceHistory,
)
from tests.fakes import simulation_settings

DAY = date(2020, 1, 2)
MODELS = (EconomicIndicatorHistory, StockPriceHistory, StockCorporateEvent)


def _match(name: str) -> int:
    return repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": name})
    )


def _price(stock_id: int, close: float, simulation_id: int | None) -> StockPriceHistory:
    return StockPriceHistory(
        stock_id=stock_id,
        price_date=DAY,
        open=close,
        high=close,
        low=close,
        close=close,
        volume=10,
        origin=DataOrigin.GENERATED.value,
        simulation_id=simulation_id,
    )


def _indicator(value: int, simulation_id: int | None) -> EconomicIndicatorHistory:
    return EconomicIndicatorHistory(
        series=IndicatorSeries.SELIC.value,
        ref_date=DAY,
        value=Decimal(value),
        origin=DataOrigin.GENERATED.value,
        simulation_id=simulation_id,
    )


def _event(stock_id: int, simulation_id: int | None) -> StockCorporateEvent:
    return StockCorporateEvent(
        stock_id=stock_id,
        ex_date=DAY,
        kind="DIVIDEND",
        value=Decimal(1),
        origin=DataOrigin.GENERATED.value,
        simulation_id=simulation_id,
    )


def _count(engine: Engine, model: type, *conditions) -> int:
    with Session(engine) as session:
        return (
            session.scalar(select(func.count()).select_from(model).where(*conditions))
            or 0
        )


def _fill(engine: Engine, stock_id: int, first: int, second: int) -> None:
    with Session(engine) as session, session.begin():
        session.add_all(
            [
                _price(stock_id, 10, None),
                _price(stock_id, 11, first),
                _price(stock_id, 12, second),
                _indicator(1, None),
                _indicator(2, first),
                _indicator(3, second),
                _event(stock_id, None),
                _event(stock_id, first),
                _event(stock_id, second),
            ]
        )


def test_deleting_the_match_drops_its_copies_and_keeps_the_common_series(
    database: Engine,
) -> None:
    stock = repository.stock.add_stock("COPY3", "Cópia", AssetClass.STOCK)
    first, second = _match("Primeira"), _match("Segunda")
    _fill(database, stock.id, first, second)

    assert repository.simulation.delete(first) is True

    for model in MODELS:
        assert _count(database, model, model.simulation_id == first) == 0
        assert _count(database, model, model.simulation_id == second) == 1
        assert _count(database, model, model.simulation_id.is_(None)) == 1


def test_a_match_reads_its_copy_and_the_common_series_but_not_another_copy(
    database: Engine,
) -> None:
    stock = repository.stock.add_stock("READ3", "Leitura", AssetClass.STOCK)
    first, second = _match("Primeira"), _match("Segunda")
    with Session(database) as session, session.begin():
        session.add_all(
            [
                _price(stock.id, 10, None),
                _price(stock.id, 11, first),
                _price(stock.id, 12, second),
                _event(stock.id, None),
                _event(stock.id, first),
            ]
        )
    for simulation_id, close in ((None, 10), (first, 11), (second, 12)):
        [candle] = repository.stock.get_stocks_by_date(DAY, simulation_id=simulation_id)
        assert candle.close == close

    after, until = date(2019, 12, 31), date(2020, 1, 31)
    assert len(repository.corporate_event.get_between(after, until)) == 1
    assert len(repository.corporate_event.get_between(after, until, first)) == 1
    assert len(repository.corporate_event.get_between(after, until, second)) == 1


def test_a_match_without_a_copy_of_the_day_reads_the_common_row(
    database: Engine,
) -> None:
    stock = repository.stock.add_stock("COMM3", "Comum", AssetClass.STOCK)
    match = _match("Sem cópia")
    with Session(database) as session, session.begin():
        session.add(_price(stock.id, 10, None))

    [candle] = repository.stock.get_stocks_by_date(DAY, simulation_id=match)

    assert candle.close == 10


def test_saving_the_same_common_row_twice_does_not_duplicate_it(
    database: Engine,
) -> None:
    rows = [(DAY, Decimal(5))]
    repository.economic.save_history(IndicatorSeries.CDI, rows)
    repository.economic.save_history(IndicatorSeries.CDI, [(DAY, Decimal(6))])

    stored = _count(
        database,
        EconomicIndicatorHistory,
        EconomicIndicatorHistory.series == IndicatorSeries.CDI.value,
        EconomicIndicatorHistory.simulation_id.is_(None),
    )
    assert stored == 1
    with Session(database) as session:
        value = session.scalar(
            select(EconomicIndicatorHistory.value).where(
                EconomicIndicatorHistory.series == IndicatorSeries.CDI.value
            )
        )
    assert value == 6


def test_the_key_refuses_a_second_common_row_of_the_same_day(
    database: Engine,
) -> None:
    stock = repository.stock.add_stock("DUPL3", "Duplicada", AssetClass.STOCK)
    with Session(database) as session, session.begin():
        session.add(_price(stock.id, 10, None))
    with pytest.raises(IntegrityError), Session(database) as session, session.begin():
        session.add(_price(stock.id, 11, None))


def test_the_foreign_key_refuses_a_copy_of_a_match_that_does_not_exist(
    database: Engine,
) -> None:
    stock = repository.stock.add_stock("GHOST3", "Fantasma", AssetClass.STOCK)
    with pytest.raises(IntegrityError), Session(database) as session, session.begin():
        session.add(_price(stock.id, 10, 999_999))
