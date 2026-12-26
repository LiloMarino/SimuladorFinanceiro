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
from tests.fakes import bare_simulation, client, open_players, simulation_settings

Kind = CashflowEventType
MONDAY = date(2020, 1, 6)
TUESDAY = date(2020, 1, 7)
WEDNESDAY = date(2020, 1, 8)
THURSDAY = date(2020, 1, 9)

type Match = tuple[int, int, int]


def _entry(
    simulation_id: int,
    player_id: int,
    day: date,
    kind: CashflowEventType,
    amount: str,
    ticker: str | None = None,
    quantity: str | None = None,
    covered_type: CashflowEventType | None = None,
    derivative_code: str | None = None,
) -> CashflowEventDTO:
    return CashflowEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=day,
        event_type=kind,
        amount=Decimal(amount),
        ticker=ticker,
        quantity=Decimal(quantity) if quantity else None,
        covered_type=covered_type,
        derivative_code=derivative_code,
    )


@pytest.fixture
def match(database: object) -> Match:
    """
    Um jogador com sete lançamentos e outro jogador com um; devolve
    `(simulation_id, player_id, other_player_id)`.

    Em ordem de gravação: depósito inicial +1000, compra -100, provento +5, juro somado
    ao empréstimo (sem efeito no caixa), venda +50, movimentação +200, imposto -10.
    """
    ana = repository.user.create_user(client("Ana"), "Ana")
    bia = repository.user.create_user(client("Bia"), "Bia")
    repository.stock.add_stock("ABCD", "ABCD", AssetClass.STOCK)
    repository.stock.add_stock("WXYZ", "WXYZ", AssetClass.STOCK)
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    player_of_user = open_players(simulation_id, [ana.id, bia.id])
    mine, other = player_of_user[ana.id], player_of_user[bia.id]

    def add(*args: str | date | CashflowEventType | None) -> CashflowEventDTO:
        return _entry(simulation_id, mine, *args)  # type: ignore[arg-type]

    repository.event.insert_many(
        [
            add(MONDAY, Kind.INITIAL_DEPOSIT, "1000"),
            add(MONDAY, Kind.STOCK_BUY, "100", "ABCD", "10"),
            add(TUESDAY, Kind.DIVIDEND, "5", "ABCD"),
            add(TUESDAY, Kind.LEVERAGE_LOAN_CAPITALIZED, "30", "ABCD"),
            add(WEDNESDAY, Kind.STOCK_SELL, "50", "WXYZ", "4"),
            add(WEDNESDAY, Kind.CAPITAL_INCOME, "200"),
            add(THURSDAY, Kind.TAX, "10"),
            _entry(simulation_id, other, MONDAY, Kind.INITIAL_DEPOSIT, "999"),
        ]
    )
    return simulation_id, mine, other


@pytest.fixture
def rental(database: object) -> Match:
    """
    Um jogador com um mês de aluguel diário e os resgates que o cobriram.

    Em janeiro: aluguel de ABCD em três pregões (1,00 + 1,50 + 2,00), de WXYZ em um (3,00), dois
    resgates de renda fixa que cobriram aluguel (10 + 5), um que cobriu o imposto (20) e a compra
    de ABCD. Em fevereiro: um aluguel de ABCD (2,00).
    """
    ana = repository.user.create_user(client("Ana"), "Ana")
    repository.stock.add_stock("ABCD", "ABCD", AssetClass.STOCK)
    repository.stock.add_stock("WXYZ", "WXYZ", AssetClass.STOCK)
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    mine = open_players(simulation_id, [ana.id])[ana.id]
    redeem = Kind.FIXED_INCOME_AUTO_REDEEM

    def add(*args, **kwargs) -> CashflowEventDTO:
        return _entry(simulation_id, mine, *args, **kwargs)

    repository.event.insert_many(
        [
            add(MONDAY, Kind.INITIAL_DEPOSIT, "1000"),
            add(MONDAY, Kind.STOCK_BUY, "100", "ABCD", "10"),
            add(MONDAY, Kind.SHORT_RENTAL_PAID, "1.00", "ABCD"),
            add(TUESDAY, Kind.SHORT_RENTAL_PAID, "1.50", "ABCD"),
            add(TUESDAY, Kind.SHORT_RENTAL_PAID, "3.00", "WXYZ"),
            add(TUESDAY, redeem, "10", covered_type=Kind.SHORT_RENTAL_PAID),
            add(WEDNESDAY, Kind.SHORT_RENTAL_PAID, "2.00", "ABCD"),
            add(WEDNESDAY, redeem, "5", covered_type=Kind.SHORT_RENTAL_PAID),
            add(WEDNESDAY, redeem, "20", covered_type=Kind.TAX),
            add(date(2020, 2, 3), Kind.SHORT_RENTAL_PAID, "2.00", "ABCD"),
        ]
    )
    return simulation_id, mine, mine


def _rental_rows(rental: Match):
    return _page(rental).items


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
        Kind.LEVERAGE_LOAN_CAPITALIZED,
        Kind.DIVIDEND,
        Kind.STOCK_BUY,
    ]
    assert all(row.balance_after == everything[row.id] for row in filtered.items)
    assert [row.balance_after for row in filtered.items] == [
        Decimal("905"),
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
        Kind.CAPITAL_INCOME,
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
        Kind.CAPITAL_INCOME,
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
    assert _page(match, without).total == 3
    assert _page(match, both).total == 4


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
    assert {a.ticker: a.count for a in facets.assets} == {"ABCD": 3, "WXYZ": 1}
    assert facets.without_asset == 3
    assert (facets.first_date, facets.last_date) == (MONDAY, THURSDAY)


def test_cash_row_without_an_asset_has_no_ticker_or_quantity(match: Match):
    row = next(r for r in _page(match).items if r.event_type is Kind.CAPITAL_INCOME)

    assert (row.ticker, row.quantity, row.delta) == (None, None, Decimal("200"))


def test_the_option_answers_by_its_stock_and_by_its_code_and_the_future_by_its_code(
    match: Match,
):
    simulation_id, mine, _ = match
    repository.event.insert_many(
        [
            _entry(
                simulation_id,
                mine,
                THURSDAY,
                Kind.OPTION_BUY,
                "80",
                "ABCD",
                derivative_code="ABCDA275",
            ),
            _entry(
                simulation_id,
                mine,
                THURSDAY,
                Kind.FUTURE_GAIN,
                "40",
                derivative_code="WINZ26",
            ),
        ]
    )

    option = _page(match, StatementFilter(tickers=["ABCDA275"])).items
    future = _page(match, StatementFilter(tickers=["WINZ26"])).items
    facets = repository.statement.facets(simulation_id, mine)

    assert [(r.ticker, r.derivative_code) for r in option] == [("ABCD", "ABCDA275")]
    assert [(r.ticker, r.derivative_code) for r in future] == [(None, "WINZ26")]
    assert Kind.OPTION_BUY in _types(match, StatementFilter(tickers=["ABCD"]))
    assert _page(match, StatementFilter(without_asset=True)).total == 3
    assert [(a.ticker, a.count) for a in facets.assets] == [
        ("ABCD", 4),
        ("WXYZ", 1),
        ("ABCDA275", 1),
        ("WINZ26", 1),
    ]
    assert facets.without_asset == 3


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
    monkeypatch.setattr(SimulationManager, "get_player_id", lambda _user_id: mine)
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


def test_a_month_of_daily_rental_is_one_row_per_asset_with_the_sum_and_the_sessions(
    rental: Match,
):
    """O aluguel de ABCD em janeiro (3 pregões) vira uma linha de R$ 4,50, e o de WXYZ (1 pregão) outra de R$ 3,00."""
    rows = [r for r in _rental_rows(rental) if r.event_type is Kind.SHORT_RENTAL_PAID]

    by_key = {(r.ticker, r.date.month): r for r in rows}
    assert len(rows) == 3
    january = by_key["ABCD", 1]
    assert (january.amount, january.delta, january.sessions) == (
        Decimal("4.50"),
        Decimal("-4.50"),
        3,
    )
    assert by_key["WXYZ", 1].sessions == 1
    # O mês seguinte é outra linha, do pregão dele
    assert (by_key["ABCD", 2].amount, by_key["ABCD", 2].sessions) == (
        Decimal("2.00"),
        1,
    )


def test_the_grouped_row_sits_at_the_date_of_its_last_session(rental: Match):
    """A linha do mês fica no último pregão do grupo: a data é a dele."""
    january = next(
        r
        for r in _rental_rows(rental)
        if r.event_type is Kind.SHORT_RENTAL_PAID
        and r.ticker == "ABCD"
        and r.date.month == 1
    )

    assert january.date == WEDNESDAY


def test_each_balance_is_the_previous_one_plus_the_row_value(rental: Match):
    """Com um mês de aluguel entre lançamentos comuns, o saldo segue as linhas como aparecem."""
    oldest_first = list(reversed(_rental_rows(rental)))

    running = Decimal(0)
    for row in oldest_first:
        running += row.delta
        assert row.balance_after == running
    # Depósito 1000, compra -100, aluguel de WXYZ -3 (terça), de ABCD -4,50 e resgates +15 e +20 (quarta), fevereiro -2
    assert [row.balance_after for row in oldest_first] == [
        Decimal("1000"),
        Decimal("900"),
        Decimal("897"),
        Decimal("892.50"),
        Decimal("907.50"),
        Decimal("927.50"),
        Decimal("925.50"),
    ]


def test_the_top_row_and_the_end_of_the_month_match_the_real_cash(rental: Match):
    simulation_id, mine, _ = rental
    rows = _rental_rows(rental)

    last_of_january = next(r for r in rows if r.date.month == 1)

    assert rows[0].balance_after == repository.user.get_user_balance(
        simulation_id, mine
    )
    assert last_of_january.balance_after == Decimal("927.50")


def test_the_balance_with_a_filter_is_the_one_without_it(rental: Match):
    everything = {row.id: row.balance_after for row in _rental_rows(rental)}

    filtered = _page(rental, StatementFilter(tickers=["ABCD"])).items

    assert len(filtered) == 3
    assert all(row.balance_after == everything[row.id] for row in filtered)


def test_the_rental_redeem_groups_and_the_tax_redeem_does_not(rental: Match):
    """Os resgates que cobriram aluguel somam numa linha do mês (R$ 15, 2 pregões); o que cobriu imposto fica solto."""
    redeems = [
        r for r in _rental_rows(rental) if r.event_type is Kind.FIXED_INCOME_AUTO_REDEEM
    ]

    grouped = [r for r in redeems if r.sessions is not None]
    loose = [r for r in redeems if r.sessions is None]
    assert [(r.amount, r.sessions) for r in grouped] == [(Decimal("15"), 2)]
    assert [r.amount for r in loose] == [Decimal("20")]


def test_an_ordinary_entry_has_no_session_count(rental: Match):
    rows = _rental_rows(rental)

    buy = next(r for r in rows if r.event_type is Kind.STOCK_BUY)

    assert buy.sessions is None


def test_the_total_and_the_summary_count_the_grouped_rows(rental: Match):
    """Dez lançamentos viram 7 linhas: depósito, compra, 3 de aluguel, 1 resgate de aluguel e 1 de imposto."""
    simulation_id, mine, _ = rental

    page = _page(rental)
    summary = repository.statement.summary(simulation_id, mine, StatementFilter())

    assert page.total == 7
    assert len(page.items) == 7
    assert summary.count == 7
    assert summary.total_count == 7


def test_the_summary_sums_the_grouped_rows_to_the_same_cash_effect(rental: Match):
    simulation_id, mine, _ = rental

    summary = repository.statement.summary(simulation_id, mine, StatementFilter())

    # Entradas: depósito 1000 e os resgates 10 + 5 + 20; saídas: compra 100 e aluguéis 4,50 + 3,00 + 2,00
    assert summary.inflow == Decimal("1035")
    assert summary.outflow == Decimal("109.50")


def test_the_facets_count_the_grouped_rows(rental: Match):
    simulation_id, mine, _ = rental

    facets = repository.statement.facets(simulation_id, mine)

    counts = {f.event_type: f.count for f in facets.types}
    assert counts[Kind.SHORT_RENTAL_PAID] == 3
    assert counts[Kind.FIXED_INCOME_AUTO_REDEEM] == 2
    assert {a.ticker: a.count for a in facets.assets} == {"ABCD": 3, "WXYZ": 1}


def test_a_filter_groups_only_what_it_lets_through(rental: Match):
    """Filtrar o ativo ABCD e o mês de janeiro deixa a linha de R$ 4,50 com os 3 pregões."""
    chosen = StatementFilter(
        tickers=["ABCD"], types=[Kind.SHORT_RENTAL_PAID], end=date(2020, 1, 31)
    )

    (row,) = _page(rental, chosen).items

    assert (row.amount, row.sessions) == (Decimal("4.50"), 3)
