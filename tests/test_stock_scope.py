"""A ação criada numa partida: o escopo das buscas, o nome da gestora e a cascata ao apagar a partida."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.core import repository
from backend.core.dto.stock import StockDTO
from backend.core.enum import AssetClass, DataOrigin, EquityEventType
from backend.core.models.models import (
    EventEquity,
    Funds,
    Stock,
    StockCorporateEvent,
    StockPriceHistory,
)
from tests.fakes import client, open_players, simulation_settings

DAY = date(2020, 1, 6)


def _match(name: str) -> int:
    return repository.simulation.create_simulation(
        simulation_settings().model_copy(update={"name": name, "funds_enabled": True})
    )


def _fund_in(match: int, player: int, ticker: str, name: str):
    stock = repository.venture.claim_stock(match, ticker, name, AssetClass.FUND)
    assert stock is not None
    fund = repository.fund.create(
        simulation_id=match,
        stock=stock,
        client_id=uuid.uuid4(),
        founder_player_id=player,
        manager_player_id=player,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    return stock, fund


def _trade_and_price(database: Engine, match: int, player: int, stock: StockDTO):
    """Uma negociação da cota, um preço e um evento corporativo dela."""
    with Session(database) as session, session.begin():
        session.add(
            EventEquity(
                simulation_id=match,
                player_id=player,
                stock_id=stock.id,
                event_type=EquityEventType.BUY.value,
                quantity=Decimal(10),
                price=Decimal(100),
                event_date=DAY,
                impact_factor=Decimal(1),
            )
        )
        session.add(
            StockPriceHistory(
                stock_id=stock.id,
                price_date=DAY,
                open=100,
                high=101,
                low=99,
                close=100,
                volume=10,
                origin=DataOrigin.GENERATED.value,
                simulation_id=None,
            )
        )
        session.add(
            StockCorporateEvent(
                stock_id=stock.id,
                ex_date=DAY,
                kind="DIVIDEND",
                value=Decimal(1),
                origin=DataOrigin.GENERATED.value,
                simulation_id=None,
            )
        )


def _count(engine: Engine, model: type) -> int:
    with Session(engine) as session:
        return session.execute(select(func.count()).select_from(model)).scalar_one()


@pytest.fixture
def two_matches(database: Engine) -> tuple[int, int, int, int]:
    """Duas partidas, um jogador em cada, e a ação PETR4 no catálogo."""
    ana_user = repository.user.create_user(client("Ana"), "Ana")
    bia_user = repository.user.create_user(client("Bia"), "Bia")
    match_a, match_b = _match("A"), _match("B")
    ana = open_players(match_a, [ana_user.id])[ana_user.id]
    bia = open_players(match_b, [bia_user.id])[bia_user.id]
    repository.stock.add_stock("PETR4", "Petrobras", AssetClass.STOCK)
    return match_a, match_b, ana, bia


def test_catalog_search_does_not_see_the_stock_of_a_match(two_matches) -> None:
    match_a, _, ana, _ = two_matches
    _fund_in(match_a, ana, "AURA11", "Aura")

    assert repository.stock.get_by_ticker("AURA11") is None
    assert repository.stock.get_by_ticker("PETR4") is not None
    assert [stock.ticker for stock in repository.stock.get_stocks()] == ["PETR4"]
    assert repository.stock.set_asset_class("AURA11", AssetClass.ETF) is None
    assert repository.stock.delete("AURA11") is False


def test_match_search_sees_the_catalog_and_its_own_stock_only(two_matches) -> None:
    match_a, match_b, ana, bia = two_matches
    _fund_in(match_a, ana, "AURA11", "Aura A")
    _fund_in(match_b, bia, "BETA11", "Beta B")

    in_a = repository.stock.get_asset_classes(match_a)

    assert set(in_a) == {"PETR4", "AURA11"}
    assert repository.stock.get_by_ticker("AURA11", match_a) is not None
    assert repository.stock.get_by_ticker("PETR4", match_a) is not None
    assert repository.stock.get_by_ticker("BETA11", match_a) is None
    closes = repository.stock.get_recent_closes(DAY, 5, match_a)
    assert set(closes) == {"PETR4", "AURA11"}


def test_the_ticker_of_another_match_is_free_and_the_catalog_one_is_not(
    two_matches, database: Engine
) -> None:
    match_a, match_b, ana, _ = two_matches
    _fund_in(match_a, ana, "AURA11", "Aura")

    assert (
        repository.venture.claim_stock(match_b, "AURA11", "Outra", AssetClass.FUND)
        is not None
    )
    assert (
        repository.venture.claim_stock(
            match_a, "PETR11", "Letras de ativo", AssetClass.FUND
        )
        is None
    )
    # Cada partida tem a sua linha, mesmo com o ticker repetido
    with Session(database) as session:
        rows = session.scalars(select(Stock).where(Stock.ticker == "AURA11")).all()
        assert {row.simulation_id for row in rows} == {match_a, match_b}
    # O ticker do catálogo é único no catálogo
    with pytest.raises(IntegrityError, match="stocks_ticker_key"):
        repository.stock.add_stock("PETR4", "Repetida", AssetClass.STOCK)


def test_the_name_of_the_fund_is_the_one_of_its_quota(two_matches) -> None:
    match_a, match_b, ana, bia = two_matches
    _, fund = _fund_in(match_a, ana, "AURA11", "Aura")
    _fund_in(match_b, bia, "AURA11", "Outra Aura")

    assert fund.name == "Aura"
    assert [f.name for f in repository.fund.of_simulation(match_a)] == ["Aura"]
    assert [f.name for f in repository.fund.of_simulation(match_b)] == ["Outra Aura"]
    teams = repository.fund.team_names(match_a)
    assert set(teams.values()) <= {"Aura"}


def test_deleting_a_match_takes_the_stock_it_created(
    two_matches, database: Engine
) -> None:
    match_a, match_b, ana, bia = two_matches
    stock_a, _ = _fund_in(match_a, ana, "AURA11", "Aura")
    stock_b, _ = _fund_in(match_b, bia, "BETA11", "Beta")
    _trade_and_price(database, match_a, ana, stock_a)
    _trade_and_price(database, match_b, bia, stock_b)

    assert repository.simulation.delete(match_a) is True

    with Session(database) as session:
        tickers = set(session.scalars(select(Stock.ticker)))
    assert tickers == {"PETR4", "BETA11"}
    # O que apontava para a ação apagada saiu junto, e o da outra partida ficou
    assert _count(database, EventEquity) == 1
    assert _count(database, StockPriceHistory) == 1
    assert _count(database, StockCorporateEvent) == 1
    assert _count(database, Funds) == 1


def test_the_catalog_stock_traded_in_a_match_is_not_deleted(
    two_matches, database: Engine
) -> None:
    match_a, _, ana, _ = two_matches
    petr = repository.stock.get_by_ticker("PETR4")
    assert petr is not None
    _trade_and_price(database, match_a, ana, petr)

    assert repository.stock.count_simulations_trading("PETR4") == 1
    # O banco recusa apagar a ação do catálogo que uma partida negociou
    with (
        database.begin() as connection,
        pytest.raises(IntegrityError, match="event_equity_stock_id_fkey"),
    ):
        connection.execute(text("DELETE FROM stocks WHERE id = :id"), {"id": petr.id})
