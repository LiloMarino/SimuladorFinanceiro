"""
Rolar o extrato enquanto um pregão grava lançamentos: a primeira página fixa o corte (`as_of_id`)
e as seguintes o repetem, então a lista lê sempre o extrato do momento em que foi aberta.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.statement import StatementPageDTO, StatementRowDTO
from backend.core.enum import AssetClass, CashflowEventType, StatementDirection
from backend.core.repository.statement import StatementFilter
from tests.fakes import client, open_players, simulation_settings

Kind = CashflowEventType
PAGE_SIZE = 3

type Player = tuple[int, int]


def _entry(
    player: Player,
    day: int,
    kind: CashflowEventType,
    amount: str,
    ticker: str | None = None,
) -> CashflowEventDTO:
    simulation_id, player_id = player
    return CashflowEventDTO(
        simulation_id=simulation_id,
        player_id=player_id,
        event_date=date(2020, 1, day),
        event_type=kind,
        amount=Decimal(amount),
        ticker=ticker,
    )


@pytest.fixture
def player(database: object) -> Player:
    """Seis lançamentos de janeiro: depósito, aluguel de WXYZ (dia 3), aluguel de ABCD (dia 7) e três salários."""
    ana = repository.user.create_user(client("Ana"), "Ana")
    repository.stock.add_stock("ABCD", "ABCD", AssetClass.STOCK)
    repository.stock.add_stock("WXYZ", "WXYZ", AssetClass.STOCK)
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    player_id = open_players(simulation_id, [ana.id])[ana.id]
    me = (simulation_id, player_id)
    repository.event.insert_many(
        [
            _entry(me, 2, Kind.INITIAL_DEPOSIT, "1000"),
            _entry(me, 3, Kind.SHORT_RENTAL_PAID, "1", "WXYZ"),
            _entry(me, 6, Kind.SALARY, "10"),
            _entry(me, 7, Kind.SHORT_RENTAL_PAID, "1", "ABCD"),
            _entry(me, 8, Kind.SALARY, "10"),
            _entry(me, 9, Kind.SALARY, "10"),
        ]
    )
    return me


def _first_and_second_page(
    player: Player,
    new_entry: CashflowEventDTO,
    chosen: StatementFilter | None = None,
) -> tuple[StatementPageDTO, StatementPageDTO]:
    """A primeira página, um pregão que grava, e a segunda página pedida com o corte da primeira."""
    simulation_id, player_id = player
    chosen = chosen or StatementFilter()
    first = repository.statement.page(simulation_id, player_id, chosen, 0, PAGE_SIZE)
    repository.event.insert_many([new_entry])
    second = repository.statement.page(
        simulation_id, player_id, chosen, len(first.items), PAGE_SIZE, first.as_of_id
    )
    return first, second


def _scroll_across_a_session(
    player: Player, new_entry: CashflowEventDTO
) -> list[StatementRowDTO]:
    """As linhas que a tela junta: a primeira página, um pregão que grava, e a segunda página."""
    first, second = _first_and_second_page(player, new_entry)
    return [*first.items, *second.items]


def _logical_rows(rows: list[StatementRowDTO]) -> list[tuple[str, str | None, int]]:
    return [(row.event_type.value, row.ticker, row.date.month) for row in rows]


def _max_id(player: Player) -> int:
    simulation_id, player_id = player
    page = repository.statement.page(simulation_id, player_id, StatementFilter(), 0, 50)
    return max(row.id for row in page.items)


def test_a_new_entry_between_two_pages_does_not_repeat_a_line(player: Player):
    """Um salário gravado entre a página 1 e a 2 não empurra as linhas: a segunda página segue onde a primeira parou."""
    loaded = _scroll_across_a_session(player, _entry(player, 10, Kind.SALARY, "10"))

    ids = [row.id for row in loaded]
    assert len(ids) == len(set(ids))
    assert len(ids) == 6


def test_a_monthly_row_that_rises_between_two_pages_is_not_lost(player: Player):
    """Mais um pregão de aluguel de WXYZ não sobe a linha do mês: ela segue na lista que a tela juntou, sem repetir a vizinha."""
    loaded = _scroll_across_a_session(
        player, _entry(player, 10, Kind.SHORT_RENTAL_PAID, "1", "WXYZ")
    )

    assert (Kind.SHORT_RENTAL_PAID.value, "WXYZ", 1) in _logical_rows(loaded)
    ids = [row.id for row in loaded]
    assert len(ids) == len(set(ids))


def test_the_first_page_returns_the_cut_as_the_highest_id_of_the_portfolio(
    player: Player,
):
    simulation_id, player_id = player
    first = repository.statement.page(
        simulation_id, player_id, StatementFilter(), 0, PAGE_SIZE
    )

    assert first.as_of_id == _max_id(player)


def test_the_cut_also_applies_to_the_first_page(player: Player):
    """O topo nem sempre é o maior id: a linha mensal usa a data mais nova, e um lançamento de data antiga entra no extrato por último."""
    simulation_id, player_id = player
    old_id = _max_id(player)
    repository.event.insert_many([_entry(player, 1, Kind.SALARY, "10")])

    page = repository.statement.page(
        simulation_id, player_id, StatementFilter(), 0, 50, old_id
    )

    assert page.total == 6
    assert page.as_of_id == old_id
    assert all(row.id <= old_id for row in page.items)


def test_a_wallet_without_entries_returns_a_null_cut(database: object):
    ana = repository.user.create_user(client("Ana"), "Ana")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    player_id = open_players(simulation_id, [ana.id])[ana.id]

    page = repository.statement.page(
        simulation_id, player_id, StatementFilter(), 0, PAGE_SIZE
    )

    assert page.items == []
    assert page.total == 0
    assert page.as_of_id is None


def test_the_second_page_total_and_balance_ignore_the_new_entry(player: Player):
    """O salário novo não entra no total nem no saldo corrido das linhas que a segunda página mostra."""
    first, second = _first_and_second_page(
        player, _entry(player, 10, Kind.SALARY, "10")
    )

    assert second.total == first.total == 6
    assert second.as_of_id == first.as_of_id
    # Caixa real do corte: depósito 1000, dois aluguéis de 1 pagos (-2) e três salários de 10
    assert first.items[0].balance_after == Decimal("1028")
    assert second.items[-1].balance_after == Decimal("1000")


def test_the_cut_and_the_filter_work_together(player: Player):
    """O filtro escolhe as linhas e o corte as limita: o salário novo fica fora das duas páginas filtradas."""
    chosen = StatementFilter(direction=StatementDirection.IN)
    first, second = _first_and_second_page(
        player, _entry(player, 10, Kind.SALARY, "10"), chosen
    )

    ids = [row.id for row in [*first.items, *second.items]]
    assert len(ids) == len(set(ids))
    assert second.total == first.total == 4
    assert len(ids) == 4
    assert all(
        row.event_type in (Kind.SALARY, Kind.INITIAL_DEPOSIT) for row in second.items
    )


def _every_page(player: Player, chosen: StatementFilter) -> list[StatementPageDTO]:
    """As páginas do filtro, da primeira até a que fecha a lista."""
    simulation_id, player_id = player
    pages: list[StatementPageDTO] = []
    shown = 0
    while True:
        page = repository.statement.page(
            simulation_id, player_id, chosen, shown, PAGE_SIZE
        )
        pages.append(page)
        shown += len(page.items)
        if not page.items or shown >= page.total:
            return pages


def test_a_filtered_page_after_the_first_keeps_the_balance_of_the_whole_statement(
    player: Player,
):
    """Cada linha da segunda página filtrada traz o saldo que a mesma linha tem no extrato sem filtro."""
    simulation_id, player_id = player
    everything = repository.statement.page(
        simulation_id, player_id, StatementFilter(), 0, 50
    )
    balance_by_id = {row.id: row.balance_after for row in everything.items}

    pages = _every_page(player, StatementFilter(direction=StatementDirection.IN))

    assert len(pages) >= 2
    assert pages[1].items
    for page in pages:
        for row in page.items:
            assert row.balance_after == balance_by_id[row.id]


def test_the_filtered_total_matches_the_rows_the_pages_return(player: Player):
    """O total do filtro é o número de linhas que a paginação devolve até o fim."""
    chosen = StatementFilter(direction=StatementDirection.IN)

    pages = _every_page(player, chosen)

    ids = [row.id for page in pages for row in page.items]
    assert len(ids) == len(set(ids))
    assert {page.total for page in pages} == {len(ids)} == {4}
