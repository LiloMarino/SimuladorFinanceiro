"""As debêntures na partida: emissão, nota do mês, compra, venda, vencimento e retomada."""

from __future__ import annotations

import threading
from datetime import date, timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.dto.debenture import DebentureOfferDTO
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.sector import StockSegmentDTO
from backend.core.enum import (
    AssetOrigin,
    CashflowEventType,
    CorporateEventKind,
    CreditGrade,
    DebentureKind,
    FixedIncomeType,
    NewsType,
    RateIndexType,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    NotFoundError,
    UnprocessableEntityError,
)
from backend.core.rates import compose
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import required
from backend.features.debentures import book as debenture_book
from backend.features.debentures.grade import StockRisk
from backend.features.debentures.rules import (
    GRADE_SPREAD,
    MAX_VOLUME_SHARE,
    MIN_AMOUNT,
    MIN_ISSUE_VOLUME,
    MIN_VOLUME_SHARE,
)
from backend.features.fixed_income import accrual
from backend.features.simulation.fixed_income_preview_kinds import DEBENTURE_SALE
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.routes.debentures import debentures_router
from backend.routes.dependencies import get_acting_client_id, get_current_player
from backend.routes.dependencies.simulation import get_active_simulation
from backend.routes.operation import operation_router
from tests.fakes import connect_tab, move_cash
from tests.test_backtest import events, run_to_the_end  # noqa: F401
from tests.test_fund_simulation import TICKER, empty_match, fund_match
from tests.test_simulation_loader import started  # noqa: F401

D = Decimal
CAPITAL = D(10**6)
BANKS = StockSegmentDTO(sector="Financeiro", segment="Bancos")
POWER = StockSegmentDTO(sector="Utilidade Pública", segment="Elétricas")

type Room = tuple[Simulation, PlayerDTO, PlayerDTO]


@pytest.fixture
def grades(monkeypatch: pytest.MonkeyPatch) -> dict[str, CreditGrade]:
    """A nota que toda ação recebe na próxima virada do mês."""
    now = {"all": CreditGrade.A}
    monkeypatch.setattr(
        debenture_book,
        "stock_risk",
        lambda _closes: StockRisk(D("0.30"), D("0.15"), now["all"]),
    )
    return now


class Market:
    """O que o primeiro pregão lê da sala: o aportado e o setor de cada ação."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.segment = BANKS
        self.capital = 2 * CAPITAL
        self.room_capital: list[Decimal] = []
        # Quem podia emitir no último mês sorteado
        self.candidates: set[str] = set()
        issuances = debenture_book.monthly_issuances

        def issue(**inputs: Any):
            self.room_capital.append(inputs["room_capital"])
            self.candidates = {c.ticker for c in inputs["candidates"]}
            return issuances(**{**inputs, "room_capital": self.capital})

        monkeypatch.setattr(debenture_book, "monthly_issuances", issue)
        monkeypatch.setattr(
            repository.stock,
            "get_classification",
            lambda: dict.fromkeys(
                ["BANK_A", "BANK_B", "BANK_C", "POWER"], self.segment
            ),
        )


@pytest.fixture(autouse=True)
def market_inputs(monkeypatch: pytest.MonkeyPatch) -> Market:
    return Market(monkeypatch)


def open_room() -> Room:
    """Ana e Beto com um milhão no caixa, depois do primeiro pregão da partida."""
    sim, ana = empty_match("Beto")
    beto = next(
        player
        for player in repository.player.participants(sim.settings.id)
        if player.nickname == "Beto"
    )
    for player in (ana, beto):
        move_cash(sim._engine, player.client_id, CAPITAL)
    # O primeiro pregão, o das emissões, já rodou ao abrir a partida
    assert sim._debentures is not None
    return sim, ana, beto


@pytest.fixture
def room(started, grades) -> Room:  # noqa: F811
    return open_room()


def first_offer(sim: Simulation, player: PlayerDTO) -> DebentureOfferDTO:
    return sim.get_debentures(player.client_id).offers[0]


def next_month(sim: Simulation) -> None:
    month = sim._current_date.month
    while sim._current_date.month == month:
        sim.next_tick()


def cash_moves(
    sim: Simulation, monkeypatch: pytest.MonkeyPatch, kind: CashflowEventType
) -> list[Decimal]:
    """Os lançamentos de caixa do tipo `kind` daqui em diante."""
    moves: list[Decimal] = []
    real = sim._engine.add_cash

    def record(client_id, value, event_type, *args, **kwargs):
        if event_type is kind:
            moves.append(value)
        return real(client_id, value, event_type, *args, **kwargs)

    monkeypatch.setattr(sim._engine, "add_cash", record)
    return moves


# ------------------------------------------------- emissão e nota


def test_the_first_session_grades_the_stocks_and_issues_three(room, market_inputs):
    sim, ana, _ = room
    # O volume sai do que a sala aportou: o capital inicial de cada um
    assert market_inputs.room_capital == [sum(sim._invested_by_player().values())]
    market = sim.get_debentures(ana.client_id)

    assert len(market.offers) == 3
    assert market.holdings == market.claims == []
    total = sum(offer.volume for offer in market.offers)
    assert total >= MIN_VOLUME_SHARE * 2 * CAPITAL - 1
    assert total <= MAX_VOLUME_SHARE * 2 * CAPITAL
    today = sim._current_date
    month_end = add_months(today.replace(day=1), 1) - timedelta(days=1)
    for offer in market.offers:
        assert offer.available == offer.volume
        assert offer.min_amount == MIN_AMOUNT
        assert offer.offered_until == month_end
        assert 2 <= offer.maturity_date.year - today.year <= 5
        assert offer.grade is CreditGrade.A
        assert offer.kind is DebentureKind.COMMON
        assert offer.rate_index is RateIndexType.CDI
        assert offer.spread == GRADE_SPREAD[CreditGrade.A]
        assert offer.income_tax_rate_at_start == D("0.225")
        assert offer.income_tax_rate_at_maturity == D("0.15")
        assert offer.issuer.company_id is None
    grade = sim.get_stock_grade(required(market.offers[0].issuer.ticker))
    assert (grade.grade, grade.volatility, grade.drawdown) == (
        CreditGrade.A,
        D("0.30"),
        D("0.15"),
    )
    assert [month.month for month in grade.history] == [today.replace(day=1)]


def test_infrastructure_stocks_issue_incentivized_titles(started, market_inputs):  # noqa: F811
    market_inputs.segment = POWER
    sim, ana, _ = open_room()
    offer = first_offer(sim, ana)

    assert offer.kind is DebentureKind.INCENTIVIZED
    assert offer.rate_index is RateIndexType.IPCA
    assert offer.income_tax_rate_at_start == 0
    assert offer.income_tax_rate_at_maturity == 0
    # Sobre o IPCA: o juro real do Tesouro de prazo parecido mais 60% do adicional da nota
    assert offer.spread > D("0.6") * GRADE_SPREAD[CreditGrade.A]


def test_grade_ccc_issues_nothing(started, grades):  # noqa: F811
    grades["all"] = CreditGrade.CCC
    sim, ana, _ = open_room()

    assert sim.get_debentures(ana.client_id).offers == []


def test_a_small_room_has_offers_to_buy(started, grades, market_inputs):  # noqa: F811
    market_inputs.capital = D(20000)
    sim, ana, _ = open_room()

    offers = sim.get_debentures(ana.client_id).offers

    assert [offer.volume for offer in offers] == [MIN_ISSUE_VOLUME] * 3
    assert [offer.available for offer in offers] == [MIN_ISSUE_VOLUME] * 3


def test_the_month_turn_replaces_the_offers_and_respects_the_cooldown(room):
    sim, ana, _ = room
    before = sim.get_debentures(ana.client_id).offers

    next_month(sim)

    after = sim.get_debentures(ana.client_id).offers
    tickers = {offer.issuer.ticker for offer in before}
    assert {offer.asset_uuid for offer in after}.isdisjoint(
        offer.asset_uuid for offer in before
    )
    assert tickers.isdisjoint(offer.issuer.ticker for offer in after)
    # Sobra uma ação sem título nos últimos 12 meses
    assert len(after) == 1
    with pytest.raises(ConflictError, match="saiu do catálogo"):
        sim.buy_debenture(ana.client_id, before[0].asset_uuid, MIN_AMOUNT)


def test_a_split_in_the_window_is_not_a_fall(room, monkeypatch):
    sim, _, _ = room
    seen: list[list[Decimal]] = []
    monkeypatch.setattr(debenture_book, "stock_risk", lambda c: seen.append(c))
    book = required(sim._debentures)
    today = sim._current_date
    stock = sim._engine.stocks["BANK_A"]
    stocks = {"BANK_A": stock}
    book._grade_stocks(stocks, today, today.replace(day=1))
    ex_date = today - timedelta(days=30)
    split = CorporateEventDTO(
        stock_id=stock.id, ex_date=ex_date, kind=CorporateEventKind.SPLIT, value=2
    )
    monkeypatch.setattr(sim._engine.event_log, "between", lambda *_: [split])

    book._grade_stocks(stocks, today, today.replace(day=1))

    plain, adjusted = seen
    closes = repository.stock.get_closes_between(
        ["BANK_A"], today - timedelta(days=400), today, sim.settings.id
    )["BANK_A"]
    days = sorted(closes)
    assert len(plain) == len(days) and days[-1] == today
    for day, was, now in zip(days, plain, adjusted, strict=True):
        expected = was / 2 if day < ex_date else was
        assert now == pytest.approx(expected)


def test_a_stock_without_trades_gets_no_grade(room):
    sim, _, _ = room
    book = required(sim._debentures)
    # A elétrica do histórico sintético parou de negociar em junho de 2004
    later = date(2004, 8, 2)
    records = book._grade_stocks(dict(sim._engine.stocks), later, later)

    graded = {record.stock_id for record in records}
    assert sim._engine.stocks["POWER"].id not in graded
    assert sim.get_stock_grade("POWER").grade is not None


def test_a_backtest_runs_without_debentures(events):  # noqa: F811
    simulation_id = run_to_the_end(events)

    assert repository.debenture.issuances(simulation_id) == []
    assert repository.debenture.grades(simulation_id) == []


# ------------------------------------------------- compra


def test_buying_takes_cash_and_volume(room):
    sim, ana, _ = room
    offer = first_offer(sim, ana)
    cash = sim._engine.get_cash(ana.client_id)

    sim.buy_debenture(ana.client_id, offer.asset_uuid, D(5000))

    assert sim._engine.get_cash(ana.client_id) == cash - 5000
    market = sim.get_debentures(ana.client_id)
    assert first_offer(sim, ana).available == offer.available - 5000
    [holding] = market.holdings
    assert holding.invested == holding.curve_value == 5000
    assert holding.grade_at_purchase is holding.grade is CreditGrade.A


def test_purchase_limits(room):
    sim, ana, _ = room
    offer = first_offer(sim, ana)

    with pytest.raises(UnprocessableEntityError, match="compra mínima"):
        sim.buy_debenture(ana.client_id, offer.asset_uuid, MIN_AMOUNT - D("0.01"))
    with pytest.raises(UnprocessableEntityError, match="Restam"):
        sim.buy_debenture(ana.client_id, offer.asset_uuid, offer.available + D("0.01"))
    with pytest.raises(NotFoundError):
        sim.buy_debenture(ana.client_id, sim.get_fixed_assets()[0].asset_uuid, D(5000))

    assert first_offer(sim, ana).available == offer.available


def test_a_leftover_below_the_minimum_closes_the_offer(room):
    sim, ana, beto = room
    offer = first_offer(sim, ana)

    sim.buy_debenture(ana.client_id, offer.asset_uuid, offer.available - 999)

    assert offer.asset_uuid not in {
        o.asset_uuid for o in sim.get_debentures(beto.client_id).offers
    }
    with pytest.raises(UnprocessableEntityError, match="esgotou"):
        sim.buy_debenture(beto.client_id, offer.asset_uuid, MIN_AMOUNT)


def test_two_simultaneous_purchases_never_pass_the_volume(room):
    sim, ana, beto = room
    offer = first_offer(sim, ana)
    cash = {p.id: sim._engine.get_cash(p.client_id) for p in (ana, beto)}
    errors: list[Exception] = []
    gate = threading.Barrier(2)

    def buy(player: PlayerDTO) -> None:
        gate.wait()
        try:
            sim.buy_debenture(player.client_id, offer.asset_uuid, offer.available)
        except UnprocessableEntityError as error:
            errors.append(error)

    threads = [threading.Thread(target=buy, args=(p,)) for p in (ana, beto)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)

    assert len(errors) == 1
    spent = sum(cash[p.id] - sim._engine.get_cash(p.client_id) for p in (ana, beto))
    assert spent == offer.available


def test_the_database_reserves_the_volume_atomically(room):
    sim, ana, _ = room
    offer = first_offer(sim, ana)
    issuance = required(required(sim._debentures).find(offer.asset_uuid))
    reserved: list[bool] = []
    gate = threading.Barrier(2)

    def reserve() -> None:
        gate.wait()
        reserved.append(
            repository.debenture.sell(
                issuance.id,
                issuance.volume,
                day=sim._current_date,
                min_amount=MIN_AMOUNT,
            )
        )

    threads = [threading.Thread(target=reserve) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)

    assert sorted(reserved) == [False, True]


def test_the_fund_buys_with_its_own_cash(started):  # noqa: F811
    sim, _ = fund_match()
    fund = required(sim._funds).funds()[0]
    ana = next(iter(repository.player.participants(sim.settings.id)))
    offer = first_offer(sim, ana)
    client_id = fund.account.client_id
    cash, personal = sim._engine.get_cash(client_id), sim.get_cash(ana.client_id)

    sim.buy_debenture(client_id, offer.asset_uuid, D(5000))

    assert sim._engine.get_cash(client_id) == cash - 5000
    assert sim.get_cash(ana.client_id) == personal
    assert len(sim.get_debentures(client_id).holdings) == 1
    assert sim.get_debentures(ana.client_id).holdings == []


# ------------------------------------------------- preço, venda e vencimento


def test_a_worse_grade_drops_the_price_in_the_same_month(room, grades):
    sim, ana, _ = room
    offer = first_offer(sim, ana)
    sim.buy_debenture(ana.client_id, offer.asset_uuid, D(10000))
    headlines: list[Any] = []
    required(sim._debentures)._publish = lambda _day, h: headlines.append(h)
    grades["all"] = CreditGrade.CCC

    next_month(sim)

    [holding] = sim.get_debentures(ana.client_id).holdings
    assert holding.grade_at_purchase is CreditGrade.A
    assert holding.grade is CreditGrade.CCC
    assert holding.spread == GRADE_SPREAD[CreditGrade.A]
    assert holding.market_value < holding.curve_value
    # A manchete é só de quem tem título na carteira da sala
    [headline] = headlines
    assert headline.news_type is NewsType.DEBENTURE_GRADE
    assert headline.tickers == (offer.issuer.ticker,)


def test_the_same_grade_keeps_the_curve_price_and_makes_no_headline(room, grades):
    sim, ana, _ = room
    sim.buy_debenture(ana.client_id, first_offer(sim, ana).asset_uuid, D(10000))
    headlines: list[Any] = []
    required(sim._debentures)._publish = lambda _day, h: headlines.append(h)

    next_month(sim)

    [holding] = sim.get_debentures(ana.client_id).holdings
    assert holding.market_value == holding.curve_value > 10000
    assert headlines == []


def test_selling_pays_the_day_price_less_the_tax(room, grades):
    sim, ana, _ = room
    offer = first_offer(sim, ana)
    sim.buy_debenture(ana.client_id, offer.asset_uuid, D(10000))
    grades["all"] = CreditGrade.BB
    next_month(sim)
    [holding] = sim.get_debentures(ana.client_id).holdings
    half = (holding.market_value / 2).quantize(D("0.01"))

    preview = sim.preview_debenture_sale(ana.client_id, offer.asset_uuid, half)

    assert preview.market_value == half < preview.curve_value
    assert preview.net == preview.market_value - preview.income_tax
    cash = sim._engine.get_cash(ana.client_id)
    sim.sell_debenture(ana.client_id, offer.asset_uuid, half)
    assert sim._engine.get_cash(ana.client_id) == cash + preview.net
    [left] = sim.get_debentures(ana.client_id).holdings
    assert left.curve_value == pytest.approx(
        holding.curve_value - preview.curve_value, abs=D("0.01")
    )

    with pytest.raises(UnprocessableEntityError, match="vender até"):
        sim.sell_debenture(
            ana.client_id, offer.asset_uuid, left.market_value + D("0.02")
        )
    sim.sell_debenture(ana.client_id, offer.asset_uuid, left.market_value)

    assert sim.get_debentures(ana.client_id).holdings == []
    # A venda devolve o título à carteira de ninguém: o volume vendido segue vendido
    with pytest.raises(NotFoundError):
        sim.sell_debenture(ana.client_id, offer.asset_uuid, D(1))


def test_selling_without_a_value_takes_the_whole_title_at_the_price_of_the_day(
    room, grades
):
    sim, ana, _ = room
    offer = first_offer(sim, ana)
    sim.buy_debenture(ana.client_id, offer.asset_uuid, D(10000))
    opened = sim.preview_debenture_sale(ana.client_id, offer.asset_uuid, None)
    grades["all"] = CreditGrade.BB
    next_month(sim)

    preview = sim.preview_debenture_sale(ana.client_id, offer.asset_uuid, None)
    assert preview.amount == preview.market_value != opened.amount
    cash = sim._engine.get_cash(ana.client_id)
    sim.sell_debenture(ana.client_id, offer.asset_uuid, None)

    assert sim.get_debentures(ana.client_id).holdings == []
    assert sim._engine.get_cash(ana.client_id) == cash + preview.net


@pytest.mark.parametrize(
    ("segment", "taxed"), [(BANKS, True), (POWER, False)], ids=["common", "exempt"]
)
def test_maturity_repays_with_tax_only_on_the_common_title(
    started,  # noqa: F811
    market_inputs,
    monkeypatch,
    segment: StockSegmentDTO,
    taxed: bool,
):
    market_inputs.segment = segment
    # O prazo de anos vira 40 dias, para o teste alcançar o vencimento
    monkeypatch.setattr(
        debenture_book,
        "add_months",
        lambda day, months: (
            day + timedelta(days=40) if months >= 24 else add_months(day, months)
        ),
    )
    sim, ana, _ = open_room()
    offer = first_offer(sim, ana)
    sim.buy_debenture(ana.client_id, offer.asset_uuid, D(30000))
    paid = cash_moves(sim, monkeypatch, CashflowEventType.FIXED_INCOME_MATURITY)
    interest: list[Decimal] = []
    real = sim._engine.record_realized
    monkeypatch.setattr(
        sim._engine,
        "record_realized",
        lambda client_id, kind, value: (
            interest.append(value) if kind == "interest" else None,
            real(client_id, kind, value),
        ),
    )
    curve = D(0)

    while sim.get_debentures(ana.client_id).holdings:
        [holding] = sim.get_debentures(ana.client_id).holdings
        curve = holding.curve_value
        sim.next_tick()

    [net] = paid
    [earned] = interest
    assert net == pytest.approx(30000 + earned, abs=D("0.01"))
    assert earned > 0
    gross_yield = curve - 30000
    # 22,5% de imposto até 180 dias na comum; nada na incentivada
    share = D("0.775") if taxed else D(1)
    assert earned == pytest.approx(gross_yield * share, rel=D("0.1"))


@pytest.mark.parametrize(
    ("segment", "rate"),
    [(BANKS, D("0.225")), (POWER, D(0))],
    ids=["common", "exempt"],
)
def test_selling_within_thirty_days_pays_only_the_income_tax(
    started,  # noqa: F811
    market_inputs,
    segment: StockSegmentDTO,
    rate: Decimal,
):
    market_inputs.segment = segment
    sim, ana, _ = open_room()
    offer = first_offer(sim, ana)
    sim.buy_debenture(ana.client_id, offer.asset_uuid, D(30000))
    bought_on = sim._current_date
    for _ in range(10):
        sim.next_tick()
    assert (sim._current_date - bought_on).days < 30
    [holding] = sim.get_debentures(ana.client_id).holdings
    profit = holding.market_value - 30000
    assert profit > 0

    preview = sim.preview_debenture_sale(
        ana.client_id, offer.asset_uuid, holding.market_value
    )

    assert preview.income_tax == pytest.approx(profit * rate, abs=D("0.01"))
    assert preview.net == holding.net_sale_value
    cash = sim._engine.get_cash(ana.client_id)
    sim.sell_debenture(ana.client_id, offer.asset_uuid, holding.market_value)
    assert sim._engine.get_cash(ana.client_id) == cash + preview.net


def test_a_price_read_before_the_month_turn_follows_the_new_grade(
    room, grades, monkeypatch
):
    sim, ana, _ = room
    offer = first_offer(sim, ana)
    sim.buy_debenture(ana.client_id, offer.asset_uuid, D(10000))
    asset = required(required(sim._debentures).find(offer.asset_uuid)).asset
    leverage = sim._engine.leverage
    charge_day = leverage.charge_day
    read: list[Decimal] = []

    def read_then_charge(accounts) -> None:
        # O encargo do dia marca a carteira antes da virada do mês
        read.append(sim._engine.fixed_quotes().mark_factor(asset, sim._current_date))
        charge_day(accounts)

    monkeypatch.setattr(leverage, "charge_day", read_then_charge)
    grades["all"] = CreditGrade.CCC

    next_month(sim)

    assert read[-1] == 1
    after = sim._engine.fixed_quotes().mark_factor(asset, sim._current_date)
    assert after < 1
    [holding] = sim.get_debentures(ana.client_id).holdings
    assert holding.market_value < holding.curve_value


def test_debenture_compounds_the_spread_with_the_index():
    asset = FixedIncomeAssetDTO(
        asset_uuid=UUID(int=1),
        name="Debênture",
        issuer="Aura",
        investment_type=FixedIncomeType.DEBENTURE,
        rate_index=RateIndexType.CDI,
        maturity_date=date(2030, 1, 1),
        interest_rate=D("0.02"),
        daily_liquidity=False,
    )
    day_rate = D("0.0004")

    assert accrual.daily_factor(asset, day_rate) == (
        1 + day_rate
    ) * accrual.annual_to_daily_factor(D("0.02"))
    assert accrual.effective_annual_rate(asset, D("0.10")) == compose(
        D("0.10"), D("0.02")
    )


def test_the_projection_shows_the_tax_and_follows_the_help_setting(room, grades):
    sim, ana, _ = room
    offer = first_offer(sim, ana)

    quote = sim.quote_debenture(offer.asset_uuid, D(10000))

    assert quote.net == quote.gross - quote.income_tax
    assert quote.income_tax > 0
    sim.settings = sim.settings.model_copy(
        update={"show_maturity_projection": False, "show_equivalent_rate": False}
    )
    assert first_offer(sim, ana).effective_annual_rate is None
    with pytest.raises(ConflictError, match="desligada"):
        sim.quote_debenture(offer.asset_uuid, D(10000))


# ------------------------------------------------- partida salva e telas


def reload(sim: Simulation) -> Simulation:
    EventManager.flush()
    summary = required(repository.simulation.get_simulation(sim.settings.id))
    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)
    return SimulationManager.get_active_simulation()


def test_a_saved_match_reopens_with_the_titles_and_the_grades(room, grades):
    sim, ana, _ = room
    offer = first_offer(sim, ana)
    sim.buy_debenture(ana.client_id, offer.asset_uuid, D(10000))
    grades["all"] = CreditGrade.BBB
    next_month(sim)
    sim.next_tick()
    market = sim.get_debentures(ana.client_id)
    ticker = required(offer.issuer.ticker)
    history = sim.get_stock_grade(ticker).history

    reopened = reload(sim)

    assert reopened.get_stock_grade(ticker).history == history
    again = reopened.get_debentures(ana.client_id)
    # A taxa com o índice acompanha o CDI do dia, e a retomada roda um pregão
    dated = {"effective_annual_rate"}
    assert [offer.model_dump(exclude=dated) for offer in again.offers] == [
        offer.model_dump(exclude=dated) for offer in market.offers
    ]
    [before], [after] = market.holdings, again.holdings
    kept = {"invested", "grade", "grade_at_purchase", "spread", "maturity_date"}
    assert after.model_dump(include=kept) == before.model_dump(include=kept)
    assert after.curve_value >= before.curve_value
    assert after.market_value < after.curve_value
    # A retomada no meio do mês mantém as emissões dele
    issued = repository.debenture.issuances(sim.settings.id)
    reopened.next_tick()
    assert repository.debenture.issuances(sim.settings.id) == issued


class _Radio:
    """O broker com um assinante do aviso das debêntures e o que chegou a ele."""

    def __init__(self, listener: PlayerDTO) -> None:
        self.listener = listener.client_id
        self.sent: list[tuple[Any, object]] = []

    def subscribed_clients(self, event: str) -> set:
        return {self.listener} if event == "debentures_update" else set()

    def requests(self, event: str) -> dict:
        return {}

    def remember_request(self, event: str, client_id: object, request: object) -> None:
        pass

    def notify(self, event: str, payload: Any, to: object | None = None) -> None:
        if event == "debentures_update":
            self.sent.append((payload, to))


def test_the_foreign_company_has_no_grade_and_does_not_issue(
    room, market_inputs, monkeypatch
):
    sim, _, _ = room
    ticker = "BANK_A"
    before = len(sim.get_stock_grade(ticker).history)
    assert ticker in market_inputs.candidates
    stock = sim._engine.stocks[ticker]
    monkeypatch.setitem(
        sim._engine.stocks,
        ticker,
        stock.model_copy(update={"origin": AssetOrigin.FOREIGN}),
    )

    next_month(sim)

    assert "BANK_B" in market_inputs.candidates
    assert ticker not in market_inputs.candidates
    grade = sim.get_stock_grade(ticker)
    assert grade.can_issue is False
    assert len(grade.history) == before
    assert sim.get_stock_grade("BANK_B").can_issue


def test_the_fixed_income_list_puts_bank_titles_and_debentures_together(room):
    sim, ana, beto = room
    app = FastAPI()
    app.include_router(operation_router)
    app.dependency_overrides[get_active_simulation] = lambda: sim
    app.dependency_overrides[get_acting_client_id] = lambda: ana.client_id
    api = TestClient(app)

    def listing() -> dict[str, dict[str, Any]]:
        return {o["asset_uuid"]: o for o in api.get("/api/fixed-income").json()}

    offers = listing()
    on_sale = sim.get_debentures(ana.client_id).offers
    for debenture in on_sale:
        entry = offers[str(debenture.asset_uuid)]
        assert entry["ticker"] == debenture.issuer.ticker
        assert entry["credit_grade"] == CreditGrade.A.value
        assert entry["fgc_covered"] is False
        assert entry["in_catalog"] is True
        assert D(entry["available"]) == debenture.available
        assert D(entry["min_amount"]) == MIN_AMOUNT
        assert entry["held_value"] is None
        # A taxa equivalente sai da mesma conta: o índice do dia composto com o spread
        assert D(entry["effective_annual_rate"]) == compose(
            D(entry["index_rate"]), D(entry["interest_rate"])
        )
    cdb = next(
        o
        for o in offers.values()
        if o["investment_type"] == FixedIncomeType.CDB.value
        and not o["daily_liquidity"]
    )
    assert cdb["fgc_covered"] is True
    assert cdb["credit_grade"] is None

    title = on_sale[0].asset_uuid
    asset = required(sim.get_fixed_asset(ana.client_id, cdb["asset_uuid"]))
    sim.buy_fixed_income(ana.client_id, asset, D(1000))
    sim.buy_debenture(ana.client_id, title, D(5000))

    offers = listing()
    assert D(offers[cdb["asset_uuid"]]["held_value"]) == 1000
    assert D(offers[str(title)]["held_value"]) == 5000

    next_month(sim)

    # A oferta do mês saiu: a debênture continua na lista de quem a tem, e só dele
    held = listing()[str(title)]
    assert held["in_catalog"] is False
    assert D(held["held_value"]) > 0
    assert str(title) not in {
        str(o.asset_uuid) for o in sim.get_fixed_offers(beto.client_id)
    }


def test_routes_and_the_realtime_notice(room, monkeypatch):
    sim, ana, beto = room
    radio = _Radio(beto)
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)
    app = FastAPI()
    app.include_router(debentures_router)
    app.dependency_overrides[get_active_simulation] = lambda: sim
    app.dependency_overrides[get_current_player] = lambda: ana
    app.dependency_overrides[get_acting_client_id] = lambda: ana.client_id
    api = TestClient(app)

    [offer, *_] = api.get("/api/debentures").json()["offers"]
    url = f"/api/debentures/{offer['asset_uuid']}"
    assert api.get(f"{url}/projection?amount=5000").status_code == 200
    assert api.post(f"{url}/buy", json={"amount": "5000"}).status_code == 204

    payload, to = radio.sent[-1]
    assert to == beto.client_id
    assert payload["account"] is None
    market = payload["market"]
    assert market["holdings"] == []
    [bought] = [o for o in market["offers"] if o["asset_uuid"] == offer["asset_uuid"]]
    assert D(bought["available"]) == D(offer["available"]) - 5000

    assert api.get(f"{url}/sale-preview?amount=1000").status_code == 200
    sent = len(radio.sent)
    assert api.post(f"{url}/sell", json={"amount": "1000"}).status_code == 204
    assert len(radio.sent) == sent + 1
    sim.next_tick()
    assert len(radio.sent) == sent + 2

    grade = api.get(f"/api/debentures/grades/{offer['issuer']['ticker']}")
    assert grade.json()["grade"] is not None
    assert api.get("/api/debentures/grades/NADA3").status_code == 404
    assert api.post("/api/debentures/claims/1/sell").status_code == 404


def test_the_notice_brings_each_account_the_player_operates(
    started,  # noqa: F811
    monkeypatch,
):
    sim, _ = fund_match()
    fund = required(sim._funds).get(TICKER)
    ana = next(iter(repository.player.participants(sim.settings.id)))
    offer = first_offer(sim, ana)
    sim.buy_debenture(ana.client_id, offer.asset_uuid, D(2000))
    radio = _Radio(ana)
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)

    sim.buy_debenture(fund.account.client_id, offer.asset_uuid, D(3000))
    sim.next_tick()

    held = {
        payload["account"]: [D(h["invested"]) for h in payload["market"]["holdings"]]
        for payload, _ in radio.sent[-2:]
    }
    assert held == {None: [D(2000)], fund.terms.id: [D(3000)]}


def test_the_open_sale_preview_follows_the_day(room, monkeypatch):
    sim, ana, _ = room
    offer = first_offer(sim, ana)
    sim.buy_debenture(ana.client_id, offer.asset_uuid, D(5000))
    event = f"debenture_sale_preview:{offer.asset_uuid}"
    monkeypatch.setattr(UserManager, "get_player", lambda _client_id: ana)
    sent = connect_tab(monkeypatch, ana.client_id, [event])
    asked = sim.watch_preview(
        DEBENTURE_SALE,
        ana,
        str(offer.asset_uuid),
        (offer.asset_uuid, D(1000)),
    )

    sim.next_tick()

    [notice] = [payload for name, payload in sent if name == event]
    assert D(notice["amount"]) == 1000
    assert notice["refused"] is None
    assert notice["preview"] != asked.to_json()
