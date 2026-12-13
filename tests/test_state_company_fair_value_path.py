"""O valor justo da fundada mês a mês: o mês fechado não muda depois, e o caminho guardado vale o mesmo que o refeito desde a fundação."""

# As fixtures do livro vêm do módulo dos testes dele e entram como parâmetro de cada teste
# ruff: noqa: F401, F811

from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.state_company import StateCompanyDTO
from backend.core.enum import (
    DividendPolicy,
    MeasureKind,
    SelicControl,
    StateCompanyOrigin,
    StateCompanySize,
    StateCompanyStatus,
    StateControl,
    StateLever,
)
from backend.core.utils import required
from backend.features.government import congress
from backend.features.government.government_book import GovernmentBook
from backend.features.state_companies import fair_value, gdp, price
from backend.features.state_companies.book import StateCompanyBook
from backend.features.state_companies.orders import StateOrder
from tests.fakes import simulation_settings
from tests.test_government_book import (
    ALICE,
    FIRST_VOTE,
    SEED,
    TERM_START,
    USERS,
    book,
    congress_says,
    engine,
    govern,
    headlines,
    hold_vote_day,
    market,
    notices,
    office,
    settings,
    stored,
)
from tests.test_sovereign_fund_measures import BILLION
from tests.test_state_company_measures import (
    approve_first,
    found_company,
    match,
    no_frozen_portfolio,
)

D = Decimal
TICKER = "PNOV3"
FOUNDED_ON = date(2022, 4, 15)
REAL_INTEREST = Decimal("0.05")

type History = dict[date, dict[str, StateOrder]]


def _month_start(day: date) -> date:
    return day.replace(day=1)


def _months_after(day: date, months: int) -> date:
    index = day.year * 12 + day.month - 1 + months
    return date(index // 12, index % 12 + 1, 1)


def redone_from_the_founding(
    book: StateCompanyBook,
    company: StateCompanyDTO,
    months: int,
    through: date | None = None,
) -> Decimal:
    """O valor justo depois de `months` meses, refeito do zero pela fórmula pura, sem guardar nada."""
    founded_month = _month_start(required(company.founded_on))
    first = _months_after(founded_month, 1)
    policies = book._policies(
        company.ticker, first, _months_after(first, months - 1), through
    )
    growth = [
        book._growth_gap(_months_after(founded_month, month) - timedelta(days=1))
        for month in range(months)
    ]
    return fair_value.fair_value(
        company.invested,
        required(company.seed),
        required(company.mean_return),
        months,
        gdp.size_path(policies),
        growth,
    )


# Mês fechado do governo inteiro


def advance_to_month_end(book: GovernmentBook, year: int, month: int) -> date:
    """Roda o dia de votação do mês, que fecha o mês das estatais; devolve o dia."""
    day = congress.last_business_day(year, month)
    hold_vote_day(book, day, True)
    return day


def closed_values(book: GovernmentBook, ticker: str, day: date) -> list[Decimal]:
    """O valor justo depois de cada mês já fechado em `day`, da fundação até o mês dele."""
    state_book = book.state_companies()
    company = required(state_book.company(ticker))
    founded = _month_start(required(company.founded_on))
    closed = (day.year - founded.year) * 12 + day.month - founded.month
    return [state_book.fair_value_after(company, k) for k in range(closed + 1)]


@pytest.fixture
def founded(book: GovernmentBook, engine, market, match, monkeypatch):
    """O governo com a Petro Nova fundada e dois anos de meses fechados depois dela."""
    govern(book, engine)
    found_company(book)
    effective = approve_first(book, monkeypatch)
    book.on_tick(USERS, effective, False)
    assert book.state_companies().company(TICKER) is not None
    year, month = effective.year, effective.month
    day = effective
    for _ in range(24):
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
        day = advance_to_month_end(book, year, month)
    return book, day, monkeypatch


def test_a_closed_month_keeps_its_fair_value_after_each_event(founded) -> None:
    book, day, monkeypatch = founded
    before = closed_values(book, TICKER, day)

    def unchanged() -> None:
        assert closed_values(book, TICKER, day)[: len(before)] == before

    # Ordem nova, que só vale do mês seguinte
    book.set_state_order(ALICE, day, TICKER, StateControl.P10, DividendPolicy.REINVEST)
    unchanged()

    # SELIC decidida pelo Copom
    book._settings = book._settings.model_copy(
        update={"selic_control": SelicControl.GOVERNMENT}
    )
    book.force_selic(day, book.selic_now(day) + D("0.0025"))
    unchanged()

    # Medida aprovada pela casa
    book.propose(ALICE, day, MeasureKind.CONSUMPTION_TAX_RATE, D("0.30"), None, None)
    congress_says(monkeypatch, True)
    unchanged()

    # Aporte no Fundo Soberano
    book.propose(
        ALICE, day, MeasureKind.CONTRIBUTE_SOVEREIGN_FUND, 25 * BILLION, None, None
    )
    unchanged()

    # Outra estatal fundada
    book.propose(
        ALICE,
        day,
        MeasureKind.FOUND_STATE_COMPANY,
        None,
        None,
        None,
        "Outra Estatal",
        "OUTR3",
        StateCompanySize.SMALL,
        StateLever.ENERGY,
    )
    unchanged()

    # Viradas de mês seguintes: o PIB gira, as ordens passam a valer e o histórico cresce
    year, month = day.year, day.month
    for _ in range(6):
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
        advance_to_month_end(book, year, month)
        unchanged()

    # A ordem entrou no histórico, e a outra estatal e o aporte já valem
    history = book.state.state_order_history
    assert history[max(history)][TICKER].dividend_policy is DividendPolicy.REINVEST
    assert book.state_companies().company("OUTR3") is not None
    assert len(before) > 24


# O livro sozinho, com um histórico de ordens que os testes mudam

IMPORTED = "PETR4"
REINVEST = StateOrder(StateControl.NONE, DividendPolicy.REINVEST)
SQUEEZE = StateOrder(StateControl.NONE, DividendPolicy.SQUEEZE)
NORMAL = StateOrder(StateControl.NONE, DividendPolicy.NORMAL)


def growth_gap(day: date) -> Decimal:
    """Um crescimento do PIB que oscila de um mês para o outro, igual a cada leitura."""
    return D((day.year * 7 + day.month * 3) % 9 - 4) / 100


def company_of(ticker: str, origin: StateCompanyOrigin) -> StateCompanyDTO:
    founded = origin is StateCompanyOrigin.FOUNDED
    return StateCompanyDTO(
        id=1 if founded else 2,
        stock_id=1 if founded else 2,
        ticker=ticker,
        origin=origin,
        government_share=D("0.51"),
        shares=1000,
        lever=StateLever.ENERGY,
        size=StateCompanySize.SMALL if founded else None,
        invested=D(40) * BILLION if founded else D(0),
        mean_return=D("0.08") if founded else None,
        seed=123 if founded else None,
        status=StateCompanyStatus.ACTIVE,
        founded_on=FOUNDED_ON if founded else None,
        offer_opened_on=None,
        privatized_on=None,
        proceeds=None,
    )


def order_history() -> History:
    return {
        date(2023, 1, 1): {TICKER: REINVEST, IMPORTED: REINVEST},
        date(2024, 6, 1): {TICKER: SQUEEZE, IMPORTED: SQUEEZE},
        date(2025, 2, 1): {TICKER: NORMAL, IMPORTED: NORMAL},
    }


def standalone(history: History) -> tuple[StateCompanyBook, StateCompanyDTO]:
    founded = company_of(TICKER, StateCompanyOrigin.FOUNDED)
    imported = company_of(IMPORTED, StateCompanyOrigin.IMPORTED)
    book = StateCompanyBook(
        1, 7, lambda: history, [founded, imported], growth_gap=growth_gap
    )
    return book, founded


def test_the_stored_path_equals_the_one_redone_from_the_founding() -> None:
    book, company = standalone(order_history())
    compared = 0

    # Pedidos fora de ordem: o caminho cresce, e o que já está guardado responde igual
    for months in (60, 3, 24, 90, 0, 41, 90, 1, 61):
        assert book.fair_value_after(company, months) == redone_from_the_founding(
            book, company, months
        )
        compared += 1
    # O dia que separa o mês fechado do que segue a ordem em vigor nele
    for through in (date(2022, 4, 20), date(2023, 1, 5), date(2024, 8, 31)):
        for months in (0, 5, 20, 50, 80):
            assert book.fair_value_after(
                company, months, through
            ) == redone_from_the_founding(book, company, months, through)
            compared += 1
    assert compared == 24


def test_the_stored_path_is_redone_when_the_order_history_changes() -> None:
    history = order_history()
    book, company = standalone(history)
    months = (6, 20, 40, 70)
    original = [book.fair_value_after(company, count) for count in months]

    # Uma ordem nova dentro dos meses já guardados muda o valor, igual ao refeito do zero
    history[date(2023, 5, 1)] = {TICKER: SQUEEZE}
    changed = [book.fair_value_after(company, count) for count in months]
    assert changed == [redone_from_the_founding(book, company, c) for c in months]
    assert changed[1:] != original[1:]

    # Voltando ao histórico de antes, voltam os valores de antes
    del history[date(2023, 5, 1)]
    assert [book.fair_value_after(company, count) for count in months] == original

    # Uma ordem de um mês que ainda não chegou deixa os meses fechados como estavam
    history[date(2031, 1, 1)] = {TICKER: REINVEST}
    assert [book.fair_value_after(company, count) for count in months] == original


def test_a_resumed_game_rebuilds_the_path_to_the_same_value() -> None:
    history = order_history()
    book, company = standalone(history)
    values = [book.fair_value_after(company, count) for count in (12, 48, 100)]

    resumed, same_company = standalone(history)

    assert [
        resumed.fair_value_after(same_company, count) for count in (100, 48, 12)
    ] == values[::-1]


def test_the_policy_price_factor_equals_the_one_redone_from_the_first_order() -> None:
    history = order_history()
    book, _company = standalone(history)

    def redone(day: date) -> float:
        this_month = _month_start(day)
        path = gdp.size_path(book._policies(IMPORTED, min(history), this_month))
        closed = price.policy_price_factor(path[:-1])
        current = price.policy_price_factor(path[-1:])
        return closed * current ** (
            (day.day - 1) / calendar.monthrange(day.year, day.month)[1]
        )

    days = [date(2023, 1, 20), date(2025, 9, 3), date(2023, 7, 31), date(2028, 2, 14)]
    for day in days:
        assert book._policy_price_factor(IMPORTED, day) == redone(day)
    # Antes da primeira ordem não há efeito
    assert book._policy_price_factor(IMPORTED, date(2022, 6, 1)) == 1.0

    history[date(2023, 4, 1)] = {IMPORTED: REINVEST}
    for day in days:
        assert book._policy_price_factor(IMPORTED, day) == redone(day)
