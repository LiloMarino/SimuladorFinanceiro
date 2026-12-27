"""O contrato das entidades-jogador: cada tipo, pelo seu `VentureKit`, passa pelos mesmos testes."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, ClassVar

import pytest

from backend.core import repository
from backend.core.dto.player import PlayerDTO
from backend.core.enum import CompanySector, FundAssemblyStatus, OrderAction
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.utils import next_business_day, required
from backend.features.banks.book import BankBook
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.variable_income.entities.order import MarketOrder
from backend.features.ventures.market import VentureMarket
from backend.features.ventures.venture import Venture
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401
from tests.ventures.contract import VentureKit


class FundKit(VentureKit):
    name = "fund"
    match_rules: ClassVar = {"funds_enabled": True}
    deposed_waits_to_found = True
    ticker = "AURA11"

    def market(self, sim: Simulation) -> VentureMarket[Any]:
        return required(sim._funds).market

    def found(
        self, sim: Simulation, founder: PlayerDTO, capital: Decimal
    ) -> Venture[Any, Any]:
        book = required(sim._funds)
        fund = book.found(
            ticker=self.ticker,
            name="Aura",
            founder_player_id=founder.id,
            manager_player_id=founder.id,
            management_fee=Decimal("0.02"),
            performance_fee=Decimal("0.20"),
        )
        book.market.founding.contribute(fund, founder.client_id, capital, {})
        return fund


class BankKit(VentureKit):
    name = "bank"
    match_rules: ClassVar = {"bank_enabled": True}
    deposed_waits_to_found = False
    ticker = "AURA3"

    def market(self, sim: Simulation) -> VentureMarket[Any]:
        return required(sim._banks).market

    def stop_business(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(BankBook, "_run_day", lambda self, today: None)
        monkeypatch.setattr(BankBook, "_close_month", lambda self, bank, today: None)

    def found(
        self, sim: Simulation, founder: PlayerDTO, capital: Decimal
    ) -> Venture[Any, Any]:
        return required(sim._banks).found(
            ticker=self.ticker, name="Aura", founder=founder, capital=capital
        )


class CompanyKit(VentureKit):
    name = "company"
    match_rules: ClassVar = {"company_enabled": True}
    deposed_waits_to_found = False
    ticker = "AURA3"

    def market(self, sim: Simulation) -> VentureMarket[Any]:
        return required(sim._companies).market

    def found(
        self, sim: Simulation, founder: PlayerDTO, capital: Decimal
    ) -> Venture[Any, Any]:
        return required(sim._companies).found(
            ticker=self.ticker,
            name="Aura",
            sector=CompanySector.RETAIL,
            founder=founder,
            capital=capital,
        )

    def assets_bought_at_founding(self, venture: Venture[Any, Any]) -> Decimal:
        # A primeira fábrica
        factories = repository.company.factories(venture.terms.id)
        return sum((factory.cost for factory in factories), Decimal(0))


@dataclass
class Room:
    """Uma partida com a entidade de Ana, capitalizada e ainda fora da bolsa; Beto é o outro
    jogador da sala."""

    kit: VentureKit
    sim: Simulation
    ana: PlayerDTO
    beto: PlayerDTO

    @property
    def market(self) -> VentureMarket[Any]:
        return self.kit.market(self.sim)

    @property
    def venture(self) -> Venture[Any, Any]:
        return self.market.get(self.kit.ticker)

    def cash(self, player: PlayerDTO) -> Decimal:
        engine = self.sim._engine
        client_id = player.client_id
        return engine.get_cash(client_id) + engine.broker.reserved_cash_of(client_id)

    def venture_money(self) -> Decimal:
        """O caixa da entidade com o caixa sintético do formador nela: o que o formador põe na
        entidade sai do dele."""
        engine = self.sim._engine
        account = self.venture.account
        return (
            engine.get_cash(account.client_id)
            + engine.broker.reserved_cash_of(account.client_id)
            + account.maker_cash
        )

    def money(self) -> Decimal:
        """O dinheiro que circula entre a sala, a entidade e o formador."""
        return self.cash(self.ana) + self.cash(self.beto) + self.venture_money()

    def held(self, player: PlayerDTO) -> Decimal:
        position = self.sim._engine.broker.get_positions(player.client_id).get(
            self.kit.ticker
        )
        return position.size if position else Decimal(0)

    def trade(self, player: PlayerDTO, action: OrderAction, size: int) -> None:
        self.sim._engine.matching_engine.submit(
            MarketOrder(
                client_id=player.client_id,
                ticker=self.kit.ticker,
                size=Decimal(size),
                action=action,
                placed_on=self.sim._current_date,
            )
        )

    def open_offer(self, size: int) -> None:
        self.market.offer.open(self.venture, Decimal(size))

    def end_offer(self) -> None:
        self.market.offer.end(self.venture)

    def listed(self, *, beto_buys: int) -> None:
        """A oferta de abertura encerrada, com Beto dono de `beto_buys` cotas, um pregão depois."""
        self.open_offer(max(beto_buys, 100))
        self.trade(self.beto, OrderAction.BUY, beto_buys)
        self.end_offer()
        self.sim.next_tick()

    def resume(self) -> None:
        """Para a partida e a carrega de novo do banco."""
        EventManager.flush()
        summary = required(repository.simulation.get_simulation(self.sim.settings.id))
        SimulationManager.clear_simulation()
        SimulationLoader.load(summary)
        self.sim = SimulationManager.get_active_simulation()


def open_room(kit: VentureKit, monkeypatch: pytest.MonkeyPatch) -> Room:
    kit.stop_business(monkeypatch)
    sim, ana = empty_match("Beto", rules=kit.match_rules)
    beto = next(
        player
        for player in repository.player.participants(sim.settings.id)
        if player.nickname == "Beto"
    )
    room = Room(kit, sim, ana, beto)
    kit.found(sim, ana, Decimal(10000))
    kit.give_cash(sim, beto.client_id, Decimal(40000))
    return room


@pytest.fixture(params=[FundKit(), BankKit(), CompanyKit()], ids=lambda kit: kit.name)
def founded_room(
    request: pytest.FixtureRequest,
    monkeypatch: pytest.MonkeyPatch,
    started,  # noqa: F811
) -> Room:
    """A entidade recém-fundada de cada tipo."""
    return open_room(request.param, monkeypatch)


@pytest.fixture(params=[FundKit(), BankKit()], ids=lambda kit: kit.name)
def room(
    request: pytest.FixtureRequest,
    monkeypatch: pytest.MonkeyPatch,
    started,  # noqa: F811
) -> Room:
    """A entidade dos tipos que vendem cotas: oferta, emissão, recompra e assembleia."""
    return open_room(request.param, monkeypatch)


def test_founding_and_contributing_turn_the_cash_into_quotas(founded_room: Room):
    room = founded_room
    venture = room.venture

    assert venture.account.quotas == room.held(room.ana) == 100
    assert room.market.nav(venture) == 100
    assert room.cash(room.ana) == 0
    bought = room.kit.assets_bought_at_founding(venture)
    assert room.venture_money() + bought == 10000


def test_the_opening_offer_sells_and_closes(room: Room):
    money = room.money()

    room.open_offer(100)

    venture = room.venture
    maker = venture.account.maker_quotas
    assert venture.listed
    assert maker > 0
    assert room.market.nav(venture) == 100
    assert room.money() == money

    room.trade(room.beto, OrderAction.BUY, 60)

    assert room.held(room.beto) == 60
    assert venture.account.quotas == 100 + maker + 60
    assert room.money() == money

    room.end_offer()

    assert venture.account.offer_remaining is None
    assert venture.terms.offer_closed_on == room.sim._current_date
    assert venture.account.quotas == 100 + maker + 60
    assert room.money() == money


def test_the_issuance_gives_preference_and_then_opens_the_leftover(room: Room):
    room.listed(beto_buys=100)
    venture = room.venture
    quotas = venture.account.quotas

    issuance = room.market.issuance.announce(venture, Decimal(100))

    right = venture.issuance_rights[room.beto.id].rights
    assert 0 < right < 100
    assert set(venture.issuance_rights) == {room.ana.id, room.beto.id}
    money = room.money()

    room.market.issuance.subscribe(venture, room.beto, right)

    assert room.held(room.beto) == 100 + right
    assert venture.account.quotas == quotas + right
    assert room.money() == money

    while venture.issuance_phase(room.sim._current_date) == "preference":
        room.sim.next_tick()
    assert venture.account.offer_remaining == 100 - right
    room.trade(room.beto, OrderAction.BUY, 5)
    venture_money = room.venture_money()
    while venture.issuance is not None:
        room.sim.next_tick()

    closed = repository.venture.issuances(venture.terms.id)[-1]
    assert closed.id == issuance.id
    assert right < closed.sold <= 100
    # O que não vendeu não nasce
    assert venture.account.quotas == quotas + closed.sold
    assert venture.account.offer_remaining is None
    # O que o formador leva da sobra entra na entidade e sai do caixa dele
    assert room.venture_money() == venture_money


def test_the_buyback_burns_the_quotas_it_buys(room: Room):
    room.listed(beto_buys=100)
    venture = room.venture
    quotas = venture.account.quotas
    money = room.money()

    room.market.buyback.open(venture, Decimal(20), Decimal(105))
    room.trade(room.beto, OrderAction.SELL, 20)
    room.market.buyback.sync(venture)

    assert venture.account.quotas == quotas - 20
    assert room.held(room.beto) == 80
    assert venture.buyback is None
    assert room.money() == money


def test_the_assembly_hands_the_command_to_the_candidate(room: Room):
    room.listed(beto_buys=200)
    venture = room.venture
    money = room.money()

    room.market.assemblies.convene(venture, room.beto, None, room.sim._current_date)
    while venture.assemblies:
        room.sim.next_tick()

    assert venture.terms.manager_player_id == room.beto.id
    assert venture.assembly_history[-1].status is FundAssemblyStatus.REPLACED
    assert room.money() == money
    blocked = room.market.founding.blocked_until(room.ana.id, room.sim._current_date)
    assert (blocked is not None) is room.kit.deposed_waits_to_found


def test_the_broken_venture_zeroes_the_quotas_of_the_holders(room: Room):
    room.listed(beto_buys=60)
    venture = room.venture
    client_id = venture.account.client_id
    cash = room.cash(room.beto)
    room.kit.give_cash(room.sim, client_id, -room.market.net_worth(client_id))

    room.sim.next_tick()

    assert room.market.find(room.kit.ticker) is None
    assert room.market.closed[venture.terms.id].broken_on == room.sim._current_date
    assert room.held(room.ana) == room.held(room.beto) == 0
    # O cotista perde o que pôs na cota e nada além disso
    assert room.cash(room.beto) == cash


def test_resuming_in_the_middle_of_an_issuance_gives_the_same_state(room: Room):
    room.listed(beto_buys=100)
    issuance = room.market.issuance
    issuance.announce(room.venture, Decimal(100))
    issuance.subscribe(room.venture, room.beto, Decimal(10))
    room.sim.next_tick()

    def state() -> tuple[object, ...]:
        venture = room.venture
        account = venture.account
        return (
            venture.terms,
            account.quotas,
            account.maker_quotas,
            account.maker_cash,
            account.offer_remaining,
            venture.issuance,
            venture.issuance_rights,
            venture.nav,
            room.money(),
            room.held(room.beto),
        )

    before = state()
    closes = room.venture.closes
    today = room.sim._current_date

    room.resume()

    # A retomada já roda o pregão seguinte, sem negócio: ele soma um fechamento e o resto segue
    assert room.sim._current_date == next_business_day(today)
    assert room.venture.closes[:-1] == closes
    assert state() == before
