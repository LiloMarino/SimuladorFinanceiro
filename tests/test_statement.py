"""O extrato de caixa: saldo depois, filtros, contagens, resumo, paginação e o buffer do pregão."""

from __future__ import annotations

import threading
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.enum import AssetClass, CashflowEventType, StatementDirection
from backend.core.repository.statement import StatementFilter
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_engine import SimulationEngine
from tests.fakes import bare_simulation, client, simulation_settings

Kind = CashflowEventType
MONDAY = date(2020, 1, 6)
TUESDAY = date(2020, 1, 7)
WEDNESDAY = date(2020, 1, 8)
THURSDAY = date(2020, 1, 9)

type Match = tuple[int, int, int]


def _entry(
    simulation_id: int,
    portfolio_id: int,
    day: date,
    kind: CashflowEventType,
    amount: str,
    ticker: str | None = None,
    quantity: str | None = None,
) -> CashflowEventDTO:
    return CashflowEventDTO(
        simulation_id=simulation_id,
        portfolio_id=portfolio_id,
        event_date=day,
        event_type=kind,
        amount=Decimal(amount),
        ticker=ticker,
        quantity=Decimal(quantity) if quantity else None,
    )


@pytest.fixture
def match(database: object) -> Match:
    """
    Um jogador com sete lançamentos e outro jogador com um; devolve
    `(simulation_id, portfolio_id, other_portfolio_id)`.

    Em ordem de gravação: depósito inicial +1000, compra -100, provento +5, juro somado
    ao empréstimo (sem efeito no caixa), venda +50, movimentação +200, imposto -10.
    """
    ana = repository.user.create_user(client("Ana"), "Ana")
    bia = repository.user.create_user(client("Bia"), "Bia")
    repository.stock.add_stock("ABCD", "ABCD", AssetClass.STOCK)
    repository.stock.add_stock("WXYZ", "WXYZ", AssetClass.STOCK)
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    portfolios = repository.portfolio.create(simulation_id, [ana.id, bia.id])
    mine, other = portfolios[ana.id], portfolios[bia.id]

    def add(*args: str | date | CashflowEventType | None) -> CashflowEventDTO:
        return _entry(simulation_id, mine, *args)  # type: ignore[arg-type]

    repository.event.insert_many(
        [
            add(MONDAY, Kind.INITIAL_DEPOSIT, "1000"),
            add(MONDAY, Kind.STOCK_BUY, "100", "ABCD", "10"),
            add(TUESDAY, Kind.DIVIDEND, "5", "ABCD"),
            add(TUESDAY, Kind.LEVERAGE_LOAN_CAPITALIZED, "30"),
            add(WEDNESDAY, Kind.STOCK_SELL, "50", "WXYZ", "4"),
            add(WEDNESDAY, Kind.DEPOSIT, "200"),
            add(THURSDAY, Kind.TAX, "10"),
            _entry(simulation_id, other, MONDAY, Kind.INITIAL_DEPOSIT, "999"),
        ]
    )
    return simulation_id, mine, other


def _page(match: Match, chosen: StatementFilter | None = None, offset=0, limit=50):
    simulation_id, mine, _ = match
    return repository.statement.page(
        simulation_id, mine, chosen or StatementFilter(), offset, limit
    )


def _types(match: Match, chosen: StatementFilter) -> list[CashflowEventType]:
    return [row.event_type for row in _page(match, chosen).items]


def test_balance_after_matches_the_player_balance(match: Match):
    simulation_id, mine, _ = match

    newest = _page(match).items[0]

    assert newest.balance_after == repository.user.get_user_balance(simulation_id, mine)
    assert newest.balance_after == Decimal("1145")


def test_balance_after_does_not_change_with_the_filter(match: Match):
    everything = {row.id: row.balance_after for row in _page(match).items}

    filtered = _page(match, StatementFilter(tickers=["ABCD"]))

    assert [row.event_type for row in filtered.items] == [
        Kind.DIVIDEND,
        Kind.STOCK_BUY,
    ]
    assert all(row.balance_after == everything[row.id] for row in filtered.items)
    assert [row.balance_after for row in filtered.items] == [
        Decimal("905"),
        Decimal("900"),
    ]


def test_only_the_player_portfolio_appears(match: Match):
    _, _, other = match

    page = _page(match)

    assert page.total == 7
    assert all(row.amount != Decimal("999") for row in page.items)
    simulation_id, _, _ = match
    assert repository.statement.facets(simulation_id, other).without_asset == 1


def test_rows_come_newest_first_with_the_id_breaking_ties(match: Match):
    page = _page(match)

    assert [row.event_type for row in page.items] == [
        Kind.TAX,
        Kind.DEPOSIT,
        Kind.STOCK_SELL,
        Kind.LEVERAGE_LOAN_CAPITALIZED,
        Kind.DIVIDEND,
        Kind.STOCK_BUY,
        Kind.INITIAL_DEPOSIT,
    ]


def test_no_effect_row_keeps_the_previous_balance(match: Match):
    items = _page(match).items
    by_type = {row.event_type: row for row in items}

    capitalized = by_type[Kind.LEVERAGE_LOAN_CAPITALIZED]

    assert capitalized.delta == 0
    assert capitalized.amount == Decimal("30")
    assert capitalized.balance_after == by_type[Kind.DIVIDEND].balance_after


def test_no_effect_row_is_in_all_but_not_in_inflow_or_outflow(match: Match):
    everything = _types(match, StatementFilter())
    inflow = _types(match, StatementFilter(direction=StatementDirection.IN))
    outflow = _types(match, StatementFilter(direction=StatementDirection.OUT))

    assert Kind.LEVERAGE_LOAN_CAPITALIZED in everything
    assert Kind.LEVERAGE_LOAN_CAPITALIZED not in inflow + outflow
    assert inflow == [
        Kind.DEPOSIT,
        Kind.STOCK_SELL,
        Kind.DIVIDEND,
        Kind.INITIAL_DEPOSIT,
    ]
    assert outflow == [Kind.TAX, Kind.STOCK_BUY]


def test_period_keeps_the_days_inside_it(match: Match):
    chosen = StatementFilter(start=TUESDAY, end=WEDNESDAY)

    page = _page(match, chosen)
    assert page.total == 4
    assert {row.date for row in page.items} == {TUESDAY, WEDNESDAY}


def test_types_filter_picks_only_the_chosen_ones(match: Match):
    chosen = StatementFilter(types=[Kind.STOCK_BUY, Kind.STOCK_SELL])

    assert _types(match, chosen) == [Kind.STOCK_SELL, Kind.STOCK_BUY]


def test_asset_filter_and_without_asset_add_up(match: Match):
    only_wxyz = StatementFilter(tickers=["WXYZ"])
    without = StatementFilter(without_asset=True)
    both = StatementFilter(tickers=["WXYZ"], without_asset=True)

    assert _types(match, only_wxyz) == [Kind.STOCK_SELL]
    assert _page(match, without).total == 4
    assert _page(match, both).total == 5


def test_pages_split_the_rows_and_keep_the_total(match: Match):
    first = _page(match, offset=0, limit=3)
    second = _page(match, offset=3, limit=3)
    last = _page(match, offset=6, limit=3)

    assert [len(p.items) for p in (first, second, last)] == [3, 3, 1]
    assert {p.total for p in (first, second, last)} == {7}
    ids = [row.id for p in (first, second, last) for row in p.items]
    assert ids == [row.id for row in _page(match).items]


def test_summary_follows_the_filter_and_counts_the_whole_portfolio(match: Match):
    simulation_id, mine, _ = match

    summary = repository.statement.summary(
        simulation_id, mine, StatementFilter(start=WEDNESDAY)
    )

    assert (summary.inflow, summary.outflow) == (Decimal("250"), Decimal("10"))
    assert summary.variation == Decimal("240")
    assert (summary.count, summary.total_count) == (3, 7)


def test_summary_without_filter_matches_the_balance(match: Match):
    simulation_id, mine, _ = match

    summary = repository.statement.summary(simulation_id, mine, StatementFilter())

    assert summary.variation == repository.user.get_user_balance(simulation_id, mine)
    assert summary.count == summary.total_count == 7


def test_facets_count_each_type_and_asset(match: Match):
    simulation_id, mine, _ = match

    facets = repository.statement.facets(simulation_id, mine)

    assert {f.event_type: f.count for f in facets.types}[Kind.STOCK_BUY] == 1
    assert {a.ticker: a.count for a in facets.assets} == {"ABCD": 2, "WXYZ": 1}
    assert facets.without_asset == 4
    assert (facets.first_date, facets.last_date) == (MONDAY, THURSDAY)


def test_old_deposit_and_withdraw_stay_readable_without_an_asset(match: Match):
    row = next(r for r in _page(match).items if r.event_type is Kind.DEPOSIT)

    assert (row.ticker, row.quantity, row.delta) == (None, None, Decimal("200"))
    assert Kind.WITHDRAW.sign < 0


def test_trade_keeps_its_quantity(match: Match):
    bought = next(r for r in _page(match).items if r.event_type is Kind.STOCK_BUY)

    assert (bought.ticker, bought.quantity) == ("ABCD", Decimal("10"))


def _simulation_of(match: Match, monkeypatch: pytest.MonkeyPatch) -> Simulation:
    """Uma partida mínima sobre o banco: o extrato lê só as configurações, o lock e a carteira."""
    simulation_id, mine, _ = match
    simulation = bare_simulation()
    cast(SimpleNamespace, simulation).settings = SimpleNamespace(
        id=simulation_id, life_events=[], uses_professions=False
    )
    simulation._engine = cast(
        "SimulationEngine",
        SimpleNamespace(_lock=threading.RLock(), clear_statement_news=lambda _c: None),
    )
    monkeypatch.setattr(UserManager, "get_user_id", lambda _client: 1)
    monkeypatch.setattr(SimulationManager, "get_portfolio_id", lambda _user_id: mine)
    monkeypatch.setattr(EventManager, "_events", [])
    return simulation


def test_entries_waiting_in_the_buffer_appear_in_the_statement(
    match: Match, monkeypatch: pytest.MonkeyPatch
):
    simulation_id, mine, _ = match
    simulation = _simulation_of(match, monkeypatch)
    EventManager.push_event(
        _entry(simulation_id, mine, THURSDAY, Kind.STOCK_BUY, "20", "ABCD", "2")
    )

    page = simulation.get_statement_page(client("Ana"), StatementFilter(), 0, 50)

    assert page.total == 8
    assert page.items[0].event_type is Kind.STOCK_BUY
    assert page.items[0].balance_after == Decimal("1125")
    assert EventManager._events == []


def test_reading_from_the_start_clears_the_new_entries_count(
    match: Match, monkeypatch: pytest.MonkeyPatch
):
    simulation = _simulation_of(match, monkeypatch)
    cleared: list[object] = []
    cast(SimpleNamespace, simulation._engine).clear_statement_news = cleared.append

    simulation.get_statement_page(client("Ana"), StatementFilter(), 50, 50)
    assert cleared == []
    simulation.get_statement_page(client("Ana"), StatementFilter(), 0, 50)
    assert cleared == [client("Ana")]
