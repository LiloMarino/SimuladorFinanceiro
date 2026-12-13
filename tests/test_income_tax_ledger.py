"""A apuração do IR por mês fechado: a regra de um mês fechado não muda, e a cópia mais o mês corrente dão a série inteira."""

# As fixtures do livro vêm do módulo dos testes dele e entram como parâmetro de cada teste
# ruff: noqa: F401, F811

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.sector import StockSegmentDTO
from backend.core.dto.stock import StockDTO
from backend.core.enum import EquityEventType, MeasureKind, MeasureStatus
from backend.features.government.measures import PolicyTimeline
from backend.features.government.state import VIGENCE_DAYS
from backend.features.tax_policy import LossPool, PolicyOn, default_policy_on
from backend.features.variable_income.income_tax import (
    MonthlyTax,
    TaxLedger,
    assess,
    close_months,
)
from tests.fakes import FakeSimulationEngine
from tests.test_government_book import (
    ALICE,
    FIRST_VOTE,
    TERM_START,
    book,
    congress_says,
    engine,
    govern,
    headlines,
    hold_vote_day,
    market,
    notices,
    office,
    stored,
)
from tests.test_government_rules import measure
from tests.test_income_tax import CLASSES, _buy, _sell

SECTORS = {
    "ABCD3": StockSegmentDTO(sector="Energia", segment="Transmissão"),
    "WXYZ3": StockSegmentDTO(sector="Bancos", segment="Bancos"),
}


def _history() -> list[EquityEventDTO]:
    """Nove meses de uma carteira: prejuízo que atravessa meses, day trade, venda a descoberto, FII abaixo do DARF, cripto e desdobramento."""
    split = _buy("ABCD3", date(2023, 12, 1), 1, "0").model_copy(
        update={"event_type": EquityEventType.SPLIT, "quantity": Decimal(1000)}
    )
    return _ordered(
        [
            _buy("ABCD3", date(2023, 10, 10), 1000, "30"),
            _buy("EFGH11", date(2023, 10, 11), 100, "100"),
            _buy("BTC", date(2023, 10, 12), 2, "10000"),
            # Prejuízo comum de R$ 5.000 e day trade perdedor
            _sell("ABCD3", date(2023, 11, 6), 500, "20"),
            _buy("WXYZ3", date(2023, 11, 7), 100, "50"),
            _sell("WXYZ3", date(2023, 11, 7), 100, "40"),
            split,
            # Ganho comum acima do teto, compensado pelo prejuízo de novembro
            _sell("ABCD3", date(2023, 12, 4), 400, "60"),
            # FII com imposto abaixo do mínimo, carregado para o mês seguinte
            _sell("EFGH11", date(2024, 1, 8), 10, "101"),
            # Venda a descoberto recomprada em outro mês e day trade vencedor
            _sell("WXYZ3", date(2024, 1, 22), 50, "55"),
            _buy("WXYZ3", date(2024, 2, 5), 50, "45"),
            _buy("ABCD3", date(2024, 2, 6), 100, "58"),
            _sell("ABCD3", date(2024, 2, 6), 100, "64"),
            # Cripto acima do teto de R$ 35.000
            _sell("BTC", date(2024, 3, 11), 2, "22000"),
            _buy("ABCD3", date(2024, 4, 2), 300, "62"),
            _sell("ABCD3", date(2024, 5, 14), 300, "70"),
            _sell("EFGH11", date(2024, 5, 20), 40, "90"),
            # Operações de junho, depois de qualquer medida aprovada em fevereiro
            _buy("ABCD3", date(2024, 6, 3), 200, "50"),
            _sell("ABCD3", date(2024, 6, 17), 200, "80"),
            _buy("WXYZ3", date(2024, 6, 3), 100, "50"),
            _sell("WXYZ3", date(2024, 6, 17), 100, "90"),
            _buy("WXYZ3", date(2024, 6, 20), 100, "50"),
            _sell("WXYZ3", date(2024, 6, 20), 100, "60"),
        ]
    )


def _ordered(events: list[EquityEventDTO]) -> list[EquityEventDTO]:
    return sorted(events, key=lambda e: e.event_date)


def _month_start(day: date) -> date:
    return day.replace(day=1)


def _until(events: list[EquityEventDTO], day: date) -> list[EquityEventDTO]:
    return [e for e in events if e.event_date <= day]


def _incremental(
    events: list[EquityEventDTO],
    day: date,
    ledger: TaxLedger | None,
    policy_on: PolicyOn = default_policy_on,
) -> tuple[list[MonthlyTax], TaxLedger | None]:
    """O que o motor faz num dia: lê dos eventos o que falta, fecha os meses e apura o corrente sobre a cópia."""
    since = date(*ledger.next_month, 1) if ledger else date.min
    read = [e for e in _until(events, day) if e.event_date >= since]
    ledger = close_months(read, CLASSES, day, policy_on, SECTORS, ledger)
    current = [e for e in read if e.event_date >= _month_start(day)]
    return assess(current, CLASSES, day, policy_on, SECTORS, ledger), ledger


def _every_day(first: date, last: date):
    day = first
    while day <= last:
        yield day
        day += timedelta(days=1)


def test_a_closed_month_keeps_its_tax_and_loss_when_a_measure_is_approved_later(
    book, engine, market, stored, monkeypatch: pytest.MonkeyPatch
):
    """
    A medida aprovada vale 90 dias depois da votação: o imposto e o prejuízo
    dos meses fechados na votação saem iguais antes e depois dela.
    """
    govern(book, engine)
    two_years_before = [
        e.model_copy(
            update={"event_date": e.event_date.replace(year=e.event_date.year - 2)}
        )
        for e in _history()
    ]
    before = assess(
        _until(two_years_before, FIRST_VOTE), CLASSES, FIRST_VOTE, book.policy, SECTORS
    )
    book.propose(
        ALICE, TERM_START, MeasureKind.STOCK_PROFIT_RATE, Decimal("0.30"), None, None
    )
    congress_says(monkeypatch, True)

    hold_vote_day(book)

    approved = book.state.measures[1]
    assert approved.status is MeasureStatus.APPROVED
    assert approved.effective == FIRST_VOTE + timedelta(days=VIGENCE_DAYS)
    last_day = approved.effective - timedelta(days=1)
    after = assess(
        _until(two_years_before, last_day), CLASSES, last_day, book.policy, SECTORS
    )
    assert len(before) == 4
    assert after[: len(before)] == before


@pytest.mark.parametrize(
    ("kind", "value", "sector"),
    [
        (MeasureKind.STOCK_PROFIT_RATE, "0.30", None),
        (MeasureKind.DAY_TRADE_RATE, "0.30", None),
        (MeasureKind.STOCK_EXEMPTION, "100000", None),
        (MeasureKind.SECTOR_EXEMPT, None, "Energia"),
        (MeasureKind.SECTOR_TAX, "0.05", "Bancos"),
    ],
)
def test_a_measure_approved_after_the_closing_does_not_reach_the_closed_months(
    kind, value, sector
):
    """
    Com a cópia fechada na votação, o mês corrente apurado depois dela dá a série
    que a regra nova apura inteira, e os meses fechados seguem iguais.
    """
    vote = date(2024, 2, 29)
    approved = measure(kind, value, sector=sector, effective=vote + timedelta(days=90))
    old = PolicyTimeline([]).on
    new = PolicyTimeline([approved]).on
    events = _history()

    _, ledger = _incremental(events, vote, None, old)
    assert ledger is not None
    closed = ledger.months
    changed = 0
    for day in _every_day(vote, date(2024, 6, 30)):
        whole = assess(_until(events, day), CLASSES, day, new, SECTORS)
        assert tuple(whole[: len(closed)]) == closed
        months, ledger = _incremental(events, day, ledger, new)
        assert months == whole
        changed += whole != assess(_until(events, day), CLASSES, day, old, SECTORS)

    assert changed > 0


def test_ledger_plus_current_month_matches_the_whole_series_every_day():
    """Do primeiro ao último dia do histórico, a cópia fechada mês a mês e o mês corrente dão os mesmos meses que a série inteira."""
    events = _history()
    ledger = None
    compared = 0
    for day in _every_day(date(2023, 10, 10), date(2024, 6, 30)):
        months, ledger = _incremental(events, day, ledger)
        whole = assess(_until(events, day), CLASSES, day)
        assert months == whole
        compared += len(whole)

    assert compared > 1000


def test_the_ledger_carries_the_loss_and_the_fiscal_average_price_across_months():
    """Os prejuízos de novembro e o preço médio fiscal da compra de outubro seguem para dezembro."""
    months, ledger = _incremental(_history(), date(2023, 12, 20), None)

    assert ledger is not None
    assert ledger.next_month == (2023, 12)
    assert ledger.losses[LossPool.COMMON] == Decimal(5000)
    assert ledger.losses[LossPool.DAY_TRADE] == Decimal(1000)
    assert ledger.positions["ABCD3"].size == Decimal(500)
    assert ledger.positions["ABCD3"].avg_price == Decimal(30)
    assert [m.month for m in months] == [10, 11, 12]


def test_a_resumed_match_rebuilds_the_ledger_from_the_events():
    """Quem retoma a partida lê todos os eventos de uma vez e chega à mesma cópia que fechar mês a mês."""
    events = _history()
    day = date(2024, 6, 14)
    month_by_month = None
    for step in _every_day(date(2023, 10, 10), day):
        _, month_by_month = _incremental(events, step, month_by_month)

    rebuilt_months, rebuilt = _incremental(events, day, None)

    assert rebuilt == month_by_month
    assert rebuilt_months == assess(_until(events, day), CLASSES, day)


def test_closing_without_a_month_to_close_keeps_the_ledger():
    _, ledger = _incremental(_history(), date(2024, 3, 5), None)

    assert ledger is not None
    assert (
        close_months([], CLASSES, date(2024, 3, 28), default_policy_on, SECTORS, ledger)
        is ledger
    )
    assert close_months([], CLASSES, date(2024, 3, 28)) is None


class _Reads:
    """Os eventos gravados até o dia do motor: o que o banco devolve a cada leitura, com o `since` de cada uma."""

    def __init__(self, engine: FakeSimulationEngine, events: list[EquityEventDTO]):
        self.engine = engine
        self.events = events
        self.since: list[date | None] = []
        self.sizes: list[int] = []

    def __call__(self, _simulation_id, _player_id, since=None):
        read = [
            e
            for e in _until(self.events, self.engine.current_date)
            if since is None or e.event_date >= since
        ]
        self.since.append(since)
        self.sizes.append(len(read))
        return read


@pytest.fixture
def tax_engine(monkeypatch: pytest.MonkeyPatch) -> FakeSimulationEngine:
    engine = FakeSimulationEngine(current_date=date(2023, 10, 10))
    engine.stocks = {
        ticker: StockDTO(id=index, ticker=ticker, name=ticker, asset_class=cls)
        for index, (ticker, cls) in enumerate(CLASSES.items(), start=1)
    }
    monkeypatch.setattr(repository.stock, "get_classification", lambda: SECTORS)
    return engine


def test_the_engine_assesses_the_same_months_as_the_whole_series_every_day(
    tax_engine: FakeSimulationEngine, monkeypatch: pytest.MonkeyPatch
):
    """O motor lê só do mês em aberto em diante e entrega os mesmos meses que a série inteira apura."""
    events = _history()
    reads = _Reads(tax_engine, events)
    monkeypatch.setattr(repository.portfolio, "get_equity_events", reads)

    for day in _every_day(date(2023, 10, 10), date(2024, 6, 30)):
        tax_engine.current_date = day
        assert tax_engine.assess_income_tax(1) == assess(
            _until(events, day), CLASSES, day, default_policy_on, SECTORS
        )

    # Fechados os meses, a leitura traz só os eventos do mês corrente em diante
    june = [e for e in events if e.event_date >= date(2024, 6, 1)]
    assert reads.since[-1] == date(2024, 6, 1)
    assert reads.sizes[-1] == len(june)


def test_a_resumed_engine_rebuilds_the_ledger_and_agrees_with_the_running_one(
    tax_engine: FakeSimulationEngine, monkeypatch: pytest.MonkeyPatch
):
    events = _history()
    monkeypatch.setattr(
        repository.portfolio, "get_equity_events", _Reads(tax_engine, events)
    )
    running: list[MonthlyTax] = []
    for day in _every_day(date(2023, 10, 10), date(2024, 6, 14)):
        tax_engine.current_date = day
        running = tax_engine.assess_income_tax(1)
    resumed = FakeSimulationEngine(current_date=date(2024, 6, 14))
    resumed.stocks = tax_engine.stocks
    monkeypatch.setattr(
        repository.portfolio, "get_equity_events", _Reads(resumed, events)
    )

    assert resumed.assess_income_tax(1) == running
    assert resumed._tax_ledgers[1] == tax_engine._tax_ledgers[1]


def test_a_date_that_goes_back_drops_the_ledger(
    tax_engine: FakeSimulationEngine, monkeypatch: pytest.MonkeyPatch
):
    events = _history()
    monkeypatch.setattr(
        repository.portfolio, "get_equity_events", _Reads(tax_engine, events)
    )
    tax_engine.current_date = date(2024, 6, 14)
    tax_engine.assess_income_tax(1)

    tax_engine.current_date = date(2024, 2, 20)

    assert tax_engine.assess_income_tax(1) == assess(
        _until(events, date(2024, 2, 20)),
        CLASSES,
        date(2024, 2, 20),
        default_policy_on,
        SECTORS,
    )


def test_a_new_tax_policy_drops_the_ledgers(
    tax_engine: FakeSimulationEngine, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(
        repository.portfolio, "get_equity_events", _Reads(tax_engine, _history())
    )
    tax_engine.current_date = date(2024, 6, 14)
    tax_engine.assess_income_tax(1)

    tax_engine.use_tax_policy(default_policy_on)

    assert tax_engine._tax_ledgers == {}
