from __future__ import annotations

import asyncio
import threading
import uuid
from collections import defaultdict
from datetime import date
from decimal import Decimal
from itertools import groupby
from types import SimpleNamespace
from typing import Any, cast

import pytest
from fastapi import FastAPI
from socketio import AsyncServer

from backend import config
from backend.core import repository
from backend.core.daily_stats import Balance, DailyPoint, DailyStats, MonthClose
from backend.core.dto.simulation import SimulationSettingsDTO
from backend.core.dto.snapshot import SnapshotDTO
from backend.core.dto.sovereign_fund import SovereignFundDTO
from backend.core.dto.stock import StockDTO
from backend.core.dto.user import UserDTO
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    GameType,
    PlayerGrouping,
    VictoryCriterion,
)
from backend.core.networth import networth
from backend.core.player_colors import PLAYER_COLORS
from backend.core.runtime.equity_event_log import EquityEventLog
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.utils import is_business_day, next_business_day
from backend.core.utils.lazy_dict import LazyDict
from backend.features.derivatives.desk import DerivativesDesk
from backend.features.economy.growth import MacroMonth, aim_from
from backend.features.fixed_income.fixed_broker import CoverSale
from backend.features.profession.profession_book import ProfessionBook
from backend.features.profession.real_estate_book import PropertyBook
from backend.features.realtime import ws_broker
from backend.features.realtime.ws_broker import SocketBroker
from backend.features.simulation.banks_feed import BanksFeed
from backend.features.simulation.cash_feed import CashFeed
from backend.features.simulation.companies_feed import CompaniesFeed
from backend.features.simulation.day_feed import DayFeed
from backend.features.simulation.debenture_feed import DebentureFeed
from backend.features.simulation.fixed_income_feed import FixedIncomeFeed
from backend.features.simulation.funds_feed import FundsFeed
from backend.features.simulation.my_ventures_feed import MyVenturesFeed
from backend.features.simulation.offers_feed import OffersFeed
from backend.features.simulation.preview_feed import PreviewFeed
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_engine import SimulationEngine
from backend.features.statistics.score import day_stats, market_on
from backend.features.variable_income.corporate_event_log import CorporateEventLog
from backend.features.variable_income.entities.position import Position
from backend.features.variable_income.leverage import LeverageDesk, LeveredBook
from backend.features.variable_income.price_catalog import PriceCatalog
from backend.features.ventures.mine import MyVentures
from backend.routes.dependencies.auth import get_current_user

USER_ID = 1
# O jogador que o resolvedor devolve para todo cliente dos testes sem banco
PLAYER_ID = 1


def bare_simulation() -> Simulation:
    """Uma partida sem o construtor: só os avisos de tela, que toda operação sincronizada usa."""
    simulation = object.__new__(Simulation)
    simulation._day_feed = DayFeed(simulation)
    simulation._cash_feed = CashFeed(simulation)
    simulation._funds_feed = FundsFeed(simulation)
    simulation._banks_feed = BanksFeed(simulation)
    simulation._debenture_feed = DebentureFeed(simulation)
    simulation._fixed_income_feed = FixedIncomeFeed(simulation)
    simulation._companies_feed = CompaniesFeed(simulation)
    simulation._offers_feed = OffersFeed(simulation)
    simulation._my_ventures = MyVentures()
    simulation._my_ventures_feed = MyVenturesFeed(simulation)
    simulation._preview_feed = PreviewFeed(simulation)
    simulation._profession_book = ProfessionBook(0)
    simulation._property_book = PropertyBook(0)
    # Sem as expansões: nenhuma conta é do Fundo Soberano, de banco nem de empresa
    simulation._government = None
    simulation._banks = None
    simulation._companies = None
    return simulation


def no_pay(*_) -> Decimal:
    """A conversão de salários em reais de uma partida sem salário: nada vale reais."""
    return Decimal(0)


def daily_series(start: date, end: date, value: str) -> dict[date, Decimal]:
    """Série diária constante (CDI/SELIC): um valor por dia útil de `start` a `end`."""
    day = start if is_business_day(start) else next_business_day(start)
    values = {}
    while day <= end:
        values[day] = Decimal(value)
        day = next_business_day(day)
    return values


def monthly_series(start: date, months: int, value: str) -> dict[date, Decimal]:
    """Série mensal constante (IPCA): `months` meses a partir do mês de `start`."""
    values = {}
    year, month = start.year, start.month
    for _ in range(months):
        values[date(year, month, 1)] = Decimal(value)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return values


def simulation_settings(
    grouping: PlayerGrouping = PlayerGrouping.INDIVIDUAL,
) -> SimulationSettingsDTO:
    """Regras de uma partida de teste, individual ou em equipes."""
    return SimulationSettingsDTO(
        name="Partida",
        start_date=date(2020, 1, 1),
        end_date=date(2020, 12, 31),
        starting_cash=Decimal(10000),
        monthly_contribution=Decimal(0),
        price_impact_enabled=False,
        price_impact_k=0.02,
        price_impact_decay_days=20,
        victory_criterion=VictoryCriterion.SCORE,
        game_type=GameType.CLASSIC,
        goal_net_worth=Decimal(100000),
        monthly_salary=Decimal(8000),
        monthly_expense=Decimal(5000),
        unexpected_per_year=3,
        withdrawal_rate=Decimal("0.04"),
        inflation_adjusted=False,
        player_grouping=grouping,
    )


def macro_month(growth: str = "0.03") -> MacroMonth:
    """Um mês da economia com o PIB de 12 meses dado, em fração, e o resto neutro."""
    aim = aim_from(Decimal("0.1"), Decimal("0.04"), None)
    return MacroMonth(
        month_end=date(2004, 3, 31),
        growth=Decimal(growth),
        unemployment=Decimal("0.1"),
        aim=aim,
        base_growth=Decimal(growth),
        base_unemployment=Decimal("0.1"),
        base_aim=aim,
    )


# O Fundo Soberano dos livros montados sem banco
SOVEREIGN_FUND = SovereignFundDTO(
    player_id=900, client_id=uuid.uuid5(uuid.NAMESPACE_DNS, "Fundo Soberano")
)


def open_players(simulation_id: int, user_ids: list[int]) -> dict[int, int]:
    """Abre o jogador de cada usuário na partida, uma cor da paleta para cada um e sem capital: user_id -> player_id."""
    return repository.player.create(
        simulation_id, {user_id: PLAYER_COLORS[i] for i, user_id in enumerate(user_ids)}
    )


def snapshot_row(
    player_id: int,
    day: date,
    *,
    equity: Decimal = Decimal(0),
    fixed: Decimal = Decimal(0),
    cash: Decimal = Decimal(0),
    contribution: Decimal = Decimal(0),
    debt: Decimal = Decimal(0),
    locked: Decimal = Decimal(0),
    equity_by_class: dict[AssetClass, Decimal] | None = None,
    short_value: Decimal = Decimal(0),
    collateral_cash: Decimal = Decimal(0),
    margin_loan: Decimal = Decimal(0),
) -> SnapshotDTO:
    """A linha do dia como o motor a monta, com o patrimônio somado das partes."""
    return SnapshotDTO(
        player_id=player_id,
        snapshot_date=day,
        total_equity=equity,
        total_fixed=fixed,
        total_cash=cash,
        total_contribution=contribution,
        total_debt=debt,
        total_networth=networth(
            cash=cash, equity=equity, fixed=fixed, locked=locked, debt=debt
        ),
        total_locked=locked,
        equity_by_class=equity_by_class or {},
        short_value=short_value,
        collateral_cash=collateral_cash,
        margin_loan=margin_loan,
    )


def stats_for(
    snapshots: list[SnapshotDTO], simulation_id: int | None = None
) -> list[DailyStats]:
    """O estado diário de cada snapshot, pelo passo do motor sobre o balanço gravado, na ordem da lista."""
    order = sorted(
        range(len(snapshots)),
        key=lambda i: (snapshots[i].player_id, snapshots[i].snapshot_date),
    )
    rows: dict[int, DailyStats] = {}
    base: dict[int, tuple[DailyStats, Balance]] = {}
    for i in order:
        snapshot = snapshots[i]
        today = snapshot.stored_balance()
        market = market_on(snapshot.snapshot_date, simulation_id)
        row = day_stats(base.get(snapshot.player_id), today, market)
        rows[i] = row
        base[snapshot.player_id] = (row, today)
    return [rows[i] for i in range(len(snapshots))]


def points_of(rows: list[DailyStats]) -> list[DailyPoint]:
    """A série diária das curvas, como a leitura do banco a entrega."""
    return [
        DailyPoint(*(getattr(row, name) for name in DailyPoint._fields)) for row in rows
    ]


def closes_of(rows: list[DailyStats]) -> list[MonthClose]:
    """A última linha de cada mês civil, como a leitura do banco a entrega."""
    return [
        MonthClose(*(getattr(last, name) for name in MonthClose._fields))
        for _, month in groupby(rows, key=lambda row: row.day.replace(day=1))
        for last in [list(month)[-1]]
    ]


def client(name: str) -> uuid.UUID:
    """client_id estável a partir de um apelido legível."""
    return uuid.uuid5(uuid.NAMESPACE_DNS, name)


def as_host(app: FastAPI) -> None:
    """Quem pede é o host: o apelido do config.toml, sem conta no banco."""
    nickname = config.toml.host.nickname
    user = UserDTO(id=0, client_id=client(nickname), nickname=nickname)
    app.dependency_overrides[get_current_user] = lambda: user


class NoFixedIncome:
    """Corretora de renda fixa sem posições: a cobertura automática não tem o que vender."""

    def sell_for_cash(
        self,
        client_id: uuid.UUID,
        shortfall: Decimal,
        include_marked: bool,
        covered_type: CashflowEventType,
    ) -> list[CoverSale]:
        return []

    def cover_capacity(self, client_id: uuid.UUID, include_marked: bool) -> Decimal:
        return Decimal(0)

    def transfer_all(self, source: uuid.UUID, target: uuid.UUID) -> None:
        """Sem posições de renda fixa a passar à incorporadora."""

    def daily_total(self, client_id: uuid.UUID) -> Decimal:
        return self.daily

    # A renda fixa de liquidez diária que a garantia pode bloquear; zero é a carteira sem renda fixa
    daily: Decimal = Decimal(0)


class FakeSimulationEngine(SimulationEngine):
    """
    Motor em memória para Broker e FixedBroker: só caixa, data e preço.

    O `__init__` do motor real fica de fora, porque ele monta os brokers e o caixa
    carregado do banco; aqui o caixa começa no dict informado.
    """

    def __init__(
        self,
        *,
        cash: dict[uuid.UUID, Decimal] | None = None,
        current_date: date = date(2020, 1, 6),
    ):
        self.simulation_id = 1
        self.current_date = current_date
        self.cash: defaultdict[uuid.UUID, Decimal] = defaultdict(Decimal, cash or {})
        self.stocks = {}
        self.created_stocks = {}
        self._tax_ledgers = {}
        self.prices = PriceCatalog(self.simulation_id)
        self.event_log = CorporateEventLog(self.simulation_id)
        self.equity_log = EquityEventLog(self.simulation_id)
        self.venture_payables: dict[uuid.UUID, Decimal] = {}
        self.venture_receivables: dict[uuid.UUID, Decimal] = {}
        # Sem empréstimos: o livro de crédito em memória não deve dívida a ninguém
        self.credit_book: Any = SimpleNamespace(
            loan_debt=lambda *_args: Decimal(0), transfer_loans=lambda *_args: []
        )
        self.broker = SimpleNamespace(
            maker_accounts={},
            publish_position=lambda *_: None,
            get_positions=lambda _client: {},
        )
        self.fixed_broker = NoFixedIncome()
        self._lock = threading.RLock()
        # O livro alavancado em memória: nada vem do banco
        self.leverage = LeverageDesk(self, self._lock)
        self.leverage._books = LazyDict(lambda _client: LeveredBook())
        # A regra das opções e futuros fica desligada: a mesa não lê o banco
        self.derivatives = DerivativesDesk(self, self._lock)
        self.leverage_events: list[tuple[uuid.UUID, str, Decimal, str | None]] = []
        self.dividends: list[tuple[uuid.UUID, str, Decimal]] = []
        self.per_share: dict[int, Decimal] = {}
        self.on_realized = None
        self.on_settled = None

    def get_cash(self, client_id: uuid.UUID) -> Decimal:
        return self.cash[client_id]

    def dividends_per_share(self, today: date) -> dict[int, Decimal]:
        """Sem eventos corporativos: o provento por ação que o teste põe, por id do ativo."""
        return self.per_share

    def move_leverage_cash(self, client_id, delta, event_type, ticker=None) -> None:
        self.cash[client_id] += delta
        self.leverage_events.append((client_id, event_type.value, delta, ticker))

    def record_leverage(self, client_id, event_type, amount, ticker=None) -> None:
        self.leverage_events.append((client_id, event_type.value, amount, ticker))

    def add_created_stock(self, stock: StockDTO) -> None:
        self.created_stocks[stock.ticker] = stock

    def add_cash(
        self,
        client_id: uuid.UUID,
        cash: Decimal,
        event_type: CashflowEventType | None = None,
        *,
        ticker: str | None = None,
        quantity: Decimal | None = None,
        covered_type: CashflowEventType | None = None,
    ) -> None:
        self.cash[client_id] += cash

    def transfer_cash(
        self,
        source: uuid.UUID,
        target: uuid.UUID,
        amount: Decimal,
        events: object,
    ) -> None:
        self.cash[source] -= amount
        self.cash[target] += amount

    def charge_fund_merge_exit(self, client_id: uuid.UUID, amount: Decimal) -> None:
        self.cash[client_id] -= amount

    def merge_cash(self, source: uuid.UUID, target: uuid.UUID, amount: Decimal) -> None:
        self.cash[source] -= amount
        self.cash[target] += amount

    def credit_fund_offer(
        self, client_id: uuid.UUID, amount: Decimal, event: object = None
    ) -> None:
        self.cash[client_id] += amount

    def credit_fund_subscription(
        self, client_id: uuid.UUID, amount: Decimal, event: object = None
    ) -> None:
        self.cash[client_id] += amount

    def charge_fund_fee(
        self, client_id: uuid.UUID, amount: Decimal, performance: bool
    ) -> None:
        self.cash[client_id] -= amount

    def receive_fund_fee(
        self, client_id: uuid.UUID, amount: Decimal, performance: bool
    ) -> None:
        self.cash[client_id] += amount

    def charge_fund_distribution(self, client_id: uuid.UUID, amount: Decimal) -> None:
        self.cash[client_id] -= amount

    def pay_dividend(self, client_id: uuid.UUID, ticker: str, amount: Decimal) -> None:
        self.cash[client_id] += amount
        self.dividends.append((client_id, ticker, amount))
        self.record_realized(client_id, "dividends", amount)

    def get_current_price(self, position: Position) -> Decimal:
        return position.avg_price


def move_cash(engine: SimulationEngine, client_id: uuid.UUID, delta: Decimal) -> None:
    """Soma `delta` ao caixa do jogador num motor real, com o tipo de ajuste que tem o sinal dele."""
    kind = (
        CashflowEventType.DEBUG_DEPOSIT
        if delta >= 0
        else CashflowEventType.DEBUG_WITHDRAW
    )
    engine.add_cash(client_id, delta, kind)


def connect_tab(
    monkeypatch: pytest.MonkeyPatch, client_id: uuid.UUID, events: list[str]
) -> list[tuple[str, Any]]:
    """Liga uma aba do jogador ao broker de verdade e devolve a lista do que chegar a ela."""
    sent: list[tuple[str, Any]] = []

    async def emit(event: str, payload: Any, to: str) -> None:
        sent.append((event, payload))

    broker = SocketBroker(cast(AsyncServer, SimpleNamespace(emit=emit)))
    broker.bind_event_loop(cast(asyncio.AbstractEventLoop, object()))
    monkeypatch.setattr(
        ws_broker.asyncio,
        "run_coroutine_threadsafe",
        lambda coro, _loop: asyncio.run(coro),
    )
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: broker)
    broker.register_client(client_id, "tab")
    broker.update_subscription("tab", events)
    return sent
