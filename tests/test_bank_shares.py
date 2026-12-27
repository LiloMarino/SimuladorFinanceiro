"""A ação do banco na bolsa: o preço, quem compra de fora, a abertura, a emissão, o aporte, a
recompra e o lucro distribuído aos acionistas, na partida real."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_CEILING, Decimal

import pytest

from backend.core import repository
from backend.core.dto.bank import BankMonthDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import CashflowEventType, FundRiskType, OrderAction
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.money import CENT
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.utils import required
from backend.features.banks.book import Bank, BankBook
from backend.features.simulation.simulation import Simulation
from backend.features.variable_income.entities.order import LimitOrder, MarketOrder
from backend.features.ventures.shares import (
    annual_roe,
    contribution_price,
    share_premium,
    share_price,
)
from tests.fakes import move_cash
from tests.test_bank_book import book, found
from tests.test_bank_estate import at_basel, fail, player, reload, run_until, set_state
from tests.test_bank_routes import _Radio, client_of
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

TICKER = "AURA3"

type Room = tuple[Simulation, PlayerDTO, PlayerDTO, PlayerDTO, Bank]


@pytest.fixture
def room(started) -> Room:  # noqa: F811
    """O banco de Ana, com 100 ações a 100 e ainda fora da bolsa; Beto e Caio com caixa."""
    sim, ana = empty_match("Beto", "Caio", rules={"bank_enabled": True})
    beto, caio = player(sim, "Beto"), player(sim, "Caio")
    move_cash(sim._engine, beto.client_id, Decimal(10**5))
    move_cash(sim._engine, caio.client_id, Decimal(10**5))
    bank = found(sim, ana, Decimal(10000))
    return sim, ana, beto, caio, bank


def cash(sim: Simulation, who: PlayerDTO) -> Decimal:
    engine = sim._engine
    return engine.get_cash(who.client_id) + engine.broker.reserved_cash_of(
        who.client_id
    )


def held(sim: Simulation, who: PlayerDTO) -> Decimal:
    position = sim._engine.broker.get_positions(who.client_id).get(TICKER)
    return position.size if position else Decimal(0)


def trade(sim: Simulation, who: PlayerDTO, action: OrderAction, size: int) -> None:
    sim._engine.matching_engine.submit(
        MarketOrder(
            client_id=who.client_id,
            ticker=TICKER,
            size=Decimal(size),
            action=action,
            placed_on=sim._current_date,
        )
    )


def listed(sim: Simulation, *buyers: tuple[PlayerDTO, int]) -> None:
    """A oferta de abertura encerrada com cada comprador servido, um pregão depois."""
    book(sim).open_offer(TICKER, Decimal(max(100, sum(size for _, size in buyers))))
    for who, size in buyers:
        trade(sim, who, OrderAction.BUY, size)
    book(sim).close_offer(TICKER)
    sim.next_tick()


def keep_no_cash(bank: Bank) -> None:
    """O plano sem caixa guardado para saques: o limite da recompra fica no capital."""
    plan = bank.terms.plan.model_copy(update={"cash_reserve": Decimal(0)})
    bank.terms = bank.terms.model_copy(update={"plan": plan})


def month(first: date, equity: str, profit: Decimal | str) -> BankMonthDTO:
    """Um mês fechado só com o patrimônio e o lucro."""
    return BankMonthDTO.model_validate(
        dict.fromkeys(BankMonthDTO.model_fields, 0)
        | {
            "month": first,
            "closed_on": first,
            "equity": equity,
            "profit": profit,
            "basel": None,
        }
    )


def record_months(sim: Simulation, bank: Bank, roe: str, count: int = 12) -> None:
    """`count` meses fechados em que o banco rendeu `roe` ao ano sobre o patrimônio."""
    for index in range(count):
        closed = month(date(1999, index + 1, 1), "120000", 10000 * Decimal(roe))
        repository.bank.add_month(bank.terms.id, closed)
    book(sim).shares.forget(bank)


# =========================
# O preço
# =========================


@pytest.mark.parametrize(
    ("roe", "price"),
    [
        ("0.20", "116"),
        ("0.06", "88"),
        ("0.12", "100"),
        # Os dois limites do prêmio
        ("0.90", "120"),
        ("-0.40", "80"),
    ],
)
def test_the_price_is_the_nav_per_share_with_the_premium_of_the_roe(roe, price):
    premium = share_premium(Decimal(roe), Decimal("0.12"))

    assert share_price(Decimal(100), premium) == Decimal(price)


def test_the_roe_needs_three_months_and_is_taken_to_a_year():
    def months(*profits: str) -> list[BankMonthDTO]:
        return [month(date(2000, 1, 1), "100", profit) for profit in profits]

    assert annual_roe(months("5", "5")) is None
    assert share_premium(None, Decimal("0.12")) == 0
    assert annual_roe(months("5", "5", "5")) == Decimal("0.6")
    # Só os últimos doze meses contam
    assert annual_roe(months("50", *["1"] * 12)) == Decimal("0.12")


# =========================
# Quem compra de fora
# =========================


def test_banks_and_funds_share_the_money_of_the_investors(started):  # noqa: F811
    sim, ana = empty_match(
        "Beto", "Caio", rules={"bank_enabled": True, "funds_enabled": True}
    )
    beto = player(sim, "Beto")
    bank = found(sim, ana, Decimal(10000))
    funds = required(sim._funds)
    fund = funds.found(
        ticker="BETO11",
        name="Beto",
        founder_player_id=beto.id,
        manager_player_id=beto.id,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    funds.market.founding.contribute(fund, beto.client_id, Decimal(10000), {})
    pool = book(sim)._investor_pool
    assert pool is funds._investor_pool
    money = pool.total

    funds.market.offer.open(fund, Decimal(10**4))
    book(sim).open_offer(TICKER, Decimal(10**4))

    taken = -fund.account.maker_cash - bank.account.maker_cash
    assert 0 < taken <= money
    assert pool.free(FundRiskType.MULTIMARKET) < 100


def test_without_fund_managers_the_bank_still_uses_the_investors(room: Room):
    sim, *_, bank = room
    money = book(sim)._investor_pool.total

    book(sim).open_offer(TICKER, Decimal(10**5))

    # O formador quer quase metade do banco e leva o que o dinheiro paga
    assert -bank.account.maker_cash <= money
    assert bank.account.maker_quotas <= money / 100
    assert book(sim)._investor_pool.free(FundRiskType.MULTIMARKET) < 100


@pytest.mark.parametrize(
    ("roe", "outside"), [("-0.20", False), ("0", False), ("0.90", True)]
)
def test_the_public_only_buys_the_leftover_of_a_bank_that_beats_the_selic(
    room: Room, roe, outside
):
    sim, _, beto, _, bank = room
    listed(sim, (beto, 10))
    record_months(sim, bank, roe)

    demand = book(sim).public_demand(bank, Decimal(20), Decimal(100))

    assert (demand > 0) is outside
    assert demand <= 20


# =========================
# Emissão, aporte e recompra
# =========================


def test_the_issuance_raises_the_basel_on_the_same_day(room: Room):
    sim, ana, beto, _, bank = room
    listed(sim, (beto, 100))
    at_basel(sim, bank, "0.08")
    move_cash(sim._engine, ana.client_id, Decimal(10**5))
    equity = book(sim).balance(bank).equity

    issuance = book(sim).announce_issuance(TICKER, Decimal(20))
    right = bank.issuance_rights[ana.id].rights
    book(sim).subscribe_issuance(TICKER, ana, right)

    balance = book(sim).balance(bank)
    assert balance.equity == equity + right * issuance.price
    assert required(balance.basel) > Decimal("0.08")


def test_contributing_to_a_listed_bank_and_reselling_gives_no_profit(room: Room):
    sim, ana, beto, _, bank = room
    # Ações o bastante para o formador pôr compra no livro
    listed(sim, (beto, 900))
    record_months(sim, bank, "0.90")
    move_cash(sim._engine, ana.client_id, Decimal(5000))
    nav = required(book(sim).market.nav(bank))
    quotas = bank.account.quotas
    before = cash(sim, ana)
    shares = held(sim, ana)

    bought = book(sim).contribute(TICKER, ana.client_id, Decimal(5000))

    paid = before - cash(sim, ana)
    # As ações saem a 20% acima do patrimônio por ação, mais 20% do aporte dividido por elas
    price = (nav * Decimal("1.2") + Decimal(1000) / quotas).quantize(
        CENT, ROUND_CEILING
    )
    assert bought == int(5000 / price)
    # E quem já era acionista fica com mais patrimônio por ação
    assert required(book(sim).market.nav(bank)) > nav
    before = cash(sim, ana)
    trade(sim, ana, OrderAction.SELL, int(bought))
    assert cash(sim, ana) - before <= paid
    assert held(sim, ana) >= shares


@pytest.mark.parametrize("premium", ["0.03", "0.16", "0.20"])
@pytest.mark.parametrize("size", ["0.2", "1", "3"])
def test_the_contribution_costs_what_the_share_is_worth_after_it(
    size: str, premium: str
):
    nav, quotas, rate = Decimal(100), Decimal(10_000), Decimal(premium)
    value = nav * quotas * Decimal(size)

    price = contribution_price(nav, quotas, rate, value)

    issued = value / price
    after = share_price((nav * quotas + value) / (quotas + issued), rate)
    assert price - CENT <= after <= price


def test_without_a_premium_the_contribution_costs_the_nav():
    nav = Decimal(100)
    price = contribution_price(nav, Decimal(1000), Decimal("-0.20"), Decimal(20_000))

    assert price == nav


def test_before_the_stock_exchange_the_contribution_costs_the_nav(room: Room):
    sim, ana, _, _, bank = room
    record_months(sim, bank, "0.90")
    move_cash(sim._engine, ana.client_id, Decimal(5000))

    bought = book(sim).contribute(TICKER, ana.client_id, Decimal(5000))

    assert bought == 50


def test_the_buyback_stops_at_the_minimum_basel(room: Room):
    sim, _, beto, _, bank = room
    listed(sim, (beto, 100))
    at_basel(sim, bank, "0.11")
    keep_no_cash(bank)
    # 0,5 ponto acima do mínimo sobre os 75.000 de ativo de risco
    assert book(sim).buyback_room(bank) == 375

    with pytest.raises((ConflictError, UnprocessableEntityError), match="375"):
        book(sim).open_buyback(TICKER, Decimal(10), Decimal(100))
    book(sim).open_buyback(TICKER, Decimal(3), Decimal(100))
    trade(sim, beto, OrderAction.SELL, 3)

    assert required(book(sim).balance(bank).basel) >= Decimal("0.105")


def test_the_buyback_leaves_the_saved_cash(room: Room, monkeypatch):
    sim, _, beto, _, bank = room
    listed(sim, (beto, 100))
    at_basel(sim, bank, "0.50")
    free = book(sim).balance(bank).free_cash
    keep_no_cash(bank)
    plan = bank.terms.plan
    room_without_titles = book(sim).buyback_room(bank)
    monkeypatch.setattr(BankBook, "maturing", lambda self, bank: free - 100)

    assert room_without_titles > 100
    assert book(sim).buyback_room(bank) <= 100
    guarded = plan.model_copy(update={"cash_reserve": Decimal(1)})
    bank.terms = bank.terms.model_copy(update={"plan": guarded})
    assert book(sim).buyback_room(bank) == 0


def test_the_payout_reaches_each_shareholder_by_the_shares(room: Room):
    sim, ana, beto, caio, bank = room
    listed(sim, (beto, 60), (caio, 20))
    # Capital de sobra, para o lucro caber inteiro na distribuição
    at_basel(sim, bank, "1.00")
    plan = bank.terms.plan.model_copy(update={"payout": Decimal(1)})
    bank.terms = bank.terms.model_copy(update={"plan": plan})
    set_state(sim, bank, tax_loss=Decimal(0))
    shares = {who.id: held(sim, who) for who in (ana, beto, caio)}

    today = sim._current_date
    run_until(sim, date(today.year + today.month // 12, today.month % 12 + 1, 5))

    EventManager.flush()
    paid = {
        who.id: sum(
            event.amount
            for event in repository.event.get_cashflow_events(sim.settings.id, who.id)
            if event.event_type is CashflowEventType.DIVIDEND
        )
        for who in (ana, beto, caio)
    }
    per_share = {who: paid[who] / shares[who] for who in paid}
    assert min(per_share.values()) > 0
    assert max(per_share.values()) - min(per_share.values()) <= CENT


# =========================
# Quebra e retomada
# =========================


def test_the_break_with_an_issuance_open_returns_the_reserved_cash(room: Room):
    sim, _, beto, _, bank = room
    listed(sim, (beto, 100))
    book(sim).announce_issuance(TICKER, Decimal(20))
    before = cash(sim, beto)
    sim._engine.matching_engine.submit(
        LimitOrder(
            client_id=beto.client_id,
            ticker=TICKER,
            size=Decimal(5),
            price=50,
            action=OrderAction.BUY,
            placed_on=sim._current_date,
        )
    )
    assert sim._engine.broker.reserved_cash_of(beto.client_id) > 0

    fail(sim, bank)

    assert sim._engine.broker.reserved_cash_of(beto.client_id) == 0
    assert cash(sim, beto) == before
    assert held(sim, beto) == 0
    assert book(sim).market.find(TICKER) is None
    assert repository.venture.issuances(bank.terms.id)[-1].closed_on is not None


def test_a_saved_bank_without_shares_opens_the_same(room: Room):
    sim, ana, *_ = room

    sim = reload(sim)

    again = book(sim).market.get(TICKER)
    assert again.terms.listed_on is None
    assert again.account.quotas == 100
    assert again.account.maker_quotas == 0
    assert held(sim, ana) == 100


def test_the_money_of_the_investors_survives_stopping_and_resuming(room: Room):
    sim, _, beto, *_ = room
    listed(sim, (beto, 100))
    before = book(sim)._investor_pool._current()
    assert sum(before.used.values()) > 0

    sim = reload(sim)

    # A retomada roda um pregão, sem negócio do formador
    assert book(sim)._investor_pool._current() == before


# =========================
# Rotas
# =========================


def test_anyone_sees_the_shares_and_only_the_owner_operates(room: Room, monkeypatch):
    sim, ana, beto, _, bank = room
    radio = _Radio()
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)
    api = client_of(sim)
    url = f"/api/banks/{bank.terms.id}"

    for response in (
        api(beto).post(f"{url}/offer", json={"quotas": "100"}),
        api(beto).post(f"{url}/issuance", json={"quotas": "10"}),
        api(beto).post(f"{url}/buyback", json={"quantity": "1", "max_price": "1"}),
    ):
        assert response.status_code == 403
    preview = api(ana).get(f"{url}/offer/preview", params={"quotas": "100"})
    assert preview.status_code == 200
    assert Decimal(preview.json()["price"]) == 100
    opened = api(ana).post(f"{url}/offer", json={"quotas": "100"})
    assert opened.status_code == 200
    trade(sim, beto, OrderAction.BUY, 30)
    assert api(ana).delete(f"{url}/offer").status_code == 204

    seen = api(beto).get(f"{url}/shares")

    assert seen.status_code == 200
    shares = seen.json()
    assert Decimal(shares["my_quotas"]) == 30
    assert Decimal(shares["nav"]) == 100
    assert Decimal(shares["reference_price"]) == 100
    assert Decimal(shares["premium"]) == 0
    assert {holder["nickname"] for holder in shares["holders"]} >= {"Ana", "Beto"}
