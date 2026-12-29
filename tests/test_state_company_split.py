"""A estatal importada num desdobramento: as ações, o dinheiro e a tela na unidade do dia."""

# As fixtures da partida vêm dos módulos dos testes dela e entram como parâmetro
# ruff: noqa: F401, F811

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine

from backend.core import repository
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.dto.state_company import StateOwnedStockRequest
from backend.core.enum import (
    AssetClass,
    CorporateEventKind,
    DividendPolicy,
    StateCompanyStatus,
    StateControl,
    StateLever,
)
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.economy.layer import EconomyLayer
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.state_companies.book import StateCompanyBook
from backend.features.state_companies.orders import StateOrder
from backend.features.state_companies.panel import build_panel
from tests.fakes import client, open_players, simulation_settings
from tests.test_bots import person, room, rules, started

D = Decimal
TICKER = "PETR4"
SPLIT_DAY = date(2022, 6, 10)
EVE = date(2022, 6, 9)
# Hoje a empresa tem 1000 ações e o governo, metade
SHARES_TODAY = 1000
PRICE_BEFORE = D(20)
PRICE_AFTER = D(10)
# Proventos por ação na unidade de cada data: antes do desdobramento vale o dobro
# A oferta abre dois pregões antes do desdobramento e fecha dois depois
OPENED_ON = date(2022, 6, 8)
CLOSED_ON = date(2022, 6, 14)
MARCH = date(2022, 3, 10)
SEPTEMBER = date(2022, 9, 12)
DIVIDENDS = ((MARCH, 4.0), (SEPTEMBER, 2.0))

type History = dict[date, dict[str, StateOrder]]


def _book(
    splits: tuple[tuple[date, float], ...] = ((SPLIT_DAY, 2.0),),
    dividends: tuple[tuple[date, float], ...] = DIVIDENDS,
    history: History | None = None,
) -> StateCompanyBook:
    stock = repository.stock.add_stock(TICKER, "Petrobras", AssetClass.STOCK)
    repository.state_company.mark(
        TICKER,
        StateOwnedStockRequest(
            government_share=D("0.5"), shares=SHARES_TODAY, lever=StateLever.FUEL
        ),
    )
    repository.corporate_event.replace_real(
        stock.id,
        [
            CorporateEventDTO(stock_id=stock.id, ex_date=day, kind=kind, value=value)
            for kind, events in (
                (CorporateEventKind.SPLIT, splits),
                (CorporateEventKind.DIVIDEND, dividends),
            )
            for day, value in events
        ],
        date(2000, 1, 1),
    )
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    repository.state_company.copy_marks(simulation_id)
    orders = history if history is not None else {}
    return StateCompanyBook(
        simulation_id,
        7,
        lambda: orders,
        repository.state_company.of_simulation(simulation_id),
    )


def _panel(
    book: StateCompanyBook,
    today: date,
    price: Decimal,
    player_id: int | None = None,
):
    return build_panel(
        book,
        today=today,
        is_president=False,
        given={},
        privatizing={},
        name_of=str,
        market_price=lambda _ticker: price,
        player_id=player_id,
        cash_of=lambda _player: D(0),
        free_names={},
    )


def _offer_book(splits: tuple[tuple[date, float], ...]) -> StateCompanyBook:
    """A oferta aberta na estatal, cotada ao preço de depois do desdobramento."""
    marked = _book(splits)
    book = StateCompanyBook(
        marked._simulation_id,
        7,
        dict,
        marked.companies(),
        lambda _ticker: PRICE_AFTER,
    )
    book.open_privatization(TICKER, OPENED_ON)
    return book


def _players(book: StateCompanyBook, *names: str) -> list[int]:
    users = [repository.user.create_user(client(name), name).id for name in names]
    player_of_user = open_players(book._simulation_id, users)
    return [player_of_user[user] for user in users]


class Accounts:
    """Carteira sem limite de caixa, que anota o que recebeu."""

    def __init__(self) -> None:
        self.delivered: dict[int, int] = {}

    def cash(self, player_id: int) -> Decimal:
        return D(10) ** 9

    def deliver(self, player_id: int, ticker: str, shares: int, price: Decimal) -> None:
        self.delivered[player_id] = shares


@pytest.mark.parametrize(
    ("splits", "expected"),
    [
        pytest.param(((SPLIT_DAY, 2.0),), [500, 1000, 1000], id="split"),
        pytest.param(((SPLIT_DAY, 0.1),), [10_000, 1000, 1000], id="reverse_split"),
        pytest.param(
            ((SPLIT_DAY, 2.0), (date(2023, 1, 5), 4.0)),
            [125, 250, 1000],
            id="two_splits",
        ),
    ],
)
def test_the_shares_of_a_day_undo_the_later_splits(
    database: Engine, splits: tuple[tuple[date, float], ...], expected: list[int]
) -> None:
    book = _book(splits)
    [company] = book.companies()

    days = (EVE, SPLIT_DAY, date(2023, 1, 5))
    assert [book.shares_on(company, day) for day in days] == expected
    assert [book.government_shares(company, day) for day in days] == [
        shares // 2 for shares in expected
    ]


def test_the_government_slice_keeps_its_value_on_the_split_day(
    database: Engine,
) -> None:
    book = _book()

    [eve] = _panel(book, EVE, PRICE_BEFORE).companies
    [split_day] = _panel(book, SPLIT_DAY, PRICE_AFTER).companies

    assert (eve.shares, split_day.shares) == (500, 1000)
    assert eve.government_value == split_day.government_value == PRICE_BEFORE * 250


def test_each_dividend_is_paid_on_the_shares_of_its_ex_date(database: Engine) -> None:
    book = _book(history={date(2022, 1, 1): {TICKER: _squeeze()}})

    # O Tesouro recebe o mesmo em reais dos dois lados: metade das ações, o dobro por ação
    assert book.treasury_dividends(MARCH) == D("4.0") * 250 * D("1.6")
    assert book.treasury_dividends(SEPTEMBER) == D("2.0") * 500 * D("1.6")
    assert book.budget_dividends(MARCH) == D("4.0") * 250 * D("0.6")


def _squeeze() -> StateOrder:
    return StateOrder(StateControl.NONE, DividendPolicy.SQUEEZE)


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        # Sem provento no mês: a média dos 12 meses anteriores, na unidade do dia
        pytest.param(date(2022, 5, 15), D("4.0") / 12 * 250, id="average_before"),
        pytest.param(date(2022, 7, 15), D("2.0") / 12 * 500, id="average_after"),
    ],
)
def test_the_estimate_averages_in_the_unit_of_the_day(
    database: Engine, day: date, expected: Decimal
) -> None:
    book = _book()
    [company] = book.companies()

    estimate = book.expected_imported_dividend(company, day, StateOrder())

    assert estimate == pytest.approx(expected)


def test_the_estimate_of_the_month_dividend_is_the_same_on_both_sides_of_the_split(
    database: Engine,
) -> None:
    book = _book(dividends=((date(2022, 6, 20), 2.0),))
    [company] = book.companies()

    before = book.expected_imported_dividend(company, EVE, StateOrder())
    after = book.expected_imported_dividend(company, SPLIT_DAY, StateOrder())

    assert before == after == D("2.0") * 500


def test_the_page_dividend_per_share_is_the_one_of_the_portfolio(
    room, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A bolsa 20% abaixo da história, o setor 10% acima e a ordem de espremer
    monkeypatch.setattr(EconomyLayer, "level", lambda _self, _day: 0.8)
    monkeypatch.setattr(EconomyLayer, "_beta", lambda _self, _ticker: 1.0)
    monkeypatch.setattr(EconomyLayer, "_sector_factor", lambda *_: 1.1)
    monkeypatch.setattr(StateCompanyBook, "_order_of", lambda *_: _squeeze())
    stock = repository.stock.get_stocks()[0]
    repository.state_company.mark(
        stock.ticker,
        StateOwnedStockRequest(
            government_share=D("0.5"), shares=SHARES_TODAY, lever=StateLever.FUEL
        ),
    )
    repository.corporate_event.replace_real(
        stock.id,
        [
            CorporateEventDTO(
                stock_id=stock.id,
                ex_date=date(2004, 4, 1),
                kind=CorporateEventKind.DIVIDEND,
                value=4.0,
            )
        ],
        date(2000, 1, 1),
    )
    person("Ana")
    SimulationLoader.create(
        rules(
            government_enabled=True,
            end_date=date(2009, 12, 31),
            first_election=date(2006, 10, 1),
        )
    )
    sim = SimulationManager.get_active_simulation()
    for _ in range(10):
        sim.next_tick()
    today = sim.get_current_date()
    assert sim._government is not None

    detail = sim._government.state_detail(today, stock.ticker, None)

    portfolio = sim._engine.dividends_per_share(today)[stock.id]
    assert detail is not None
    # 4,00 x 0,8 da bolsa x 1,1 do setor x 1,6 da ordem
    assert detail.dividends == portfolio.quantize(D("0.0001")) == D("5.6320")


def test_a_reservation_follows_the_split_like_a_position(database: Engine) -> None:
    book = _offer_book(((SPLIT_DAY, 2.0),))
    ana, bia = _players(book, "Ana", "Bia")
    book.reserve(TICKER, ana, D(100), EVE)
    [before] = _panel(book, EVE, PRICE_BEFORE, ana).offers
    book.reserve(TICKER, bia, D(100), SPLIT_DAY)
    [after] = _panel(book, SPLIT_DAY, PRICE_AFTER, ana).offers
    accounts = Accounts()

    book.close_privatization(TICKER, CLOSED_ON, accounts)

    assert before.your_reservation == 100
    assert (after.your_reservation, after.reserved) == (200, 300)
    # Quem pediu no dia ex já digitou na unidade nova
    assert accounts.delivered == {ana: 200, bia: 100}
    assert accounts.delivered[ana] * PRICE_AFTER == 100 * PRICE_BEFORE


def test_a_reverse_split_drops_the_fraction_before_the_ration(
    database: Engine,
) -> None:
    book = _offer_book(((SPLIT_DAY, 0.1),))
    ana, bia, caio = _players(book, "Ana", "Bia", "Caio")
    book.reserve(TICKER, ana, D(4005), EVE)
    book.reserve(TICKER, caio, D(9), EVE)
    book.reserve(TICKER, bia, D(600), SPLIT_DAY)
    [offer] = _panel(book, SPLIT_DAY, PRICE_AFTER, caio).offers
    accounts = Accounts()

    result = book.close_privatization(TICKER, CLOSED_ON, accounts)

    # 400,5 vira 400 e 0,9 vira zero: 1.000 pedidas para 500 ações
    assert (offer.your_reservation, offer.reserved, offer.shares) == (0, 1000, 500)
    assert accounts.delivered == {ana: 200, bia: 300}
    assert result.leftover == 0


@pytest.mark.parametrize(
    ("opened_on", "closed_on", "price", "offered"),
    [
        pytest.param(
            date(2022, 5, 2), date(2022, 5, 6), PRICE_BEFORE, 250, id="before_split"
        ),
        # Aberta antes e fechada depois: a fatia é a do dia do fechamento, ao preço dele
        pytest.param(
            date(2022, 6, 8), date(2022, 6, 14), PRICE_AFTER, 500, id="across_split"
        ),
    ],
)
def test_the_offer_sells_the_government_shares_of_the_day(
    database: Engine,
    monkeypatch: pytest.MonkeyPatch,
    opened_on: date,
    closed_on: date,
    price: Decimal,
    offered: int,
) -> None:
    book = _book()
    book = StateCompanyBook(
        book._simulation_id, 7, dict, book.companies(), lambda _ticker: price
    )
    monkeypatch.setattr(
        repository.state_company, "reservations_of", lambda _company_id: {}
    )
    book.open_privatization(TICKER, opened_on)

    result = book.close_privatization(TICKER, closed_on, Accounts())

    assert result.leftover == offered
    assert result.proceeds == price * offered == D(5000)
    [company] = book.companies()
    assert company.status is StateCompanyStatus.PRIVATIZED
