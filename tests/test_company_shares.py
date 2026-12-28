"""A ação da empresa na bolsa, na partida real: o preço com o prêmio, o dinheiro que entra, a
recompra, a troca de dono, os dividendos, a quebra, a retomada, o bolso dividido com o banco e
as rotas."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import Any

import pytest

from backend.core import repository
from backend.core.dto.company import CompanyMonthRecordDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    CompanySector,
    FundRiskType,
    OrderAction,
    PendingType,
)
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.money import CENT
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import required
from backend.features.companies.book import Company
from backend.features.simulation.simulation import Simulation
from backend.features.variable_income.entities.order import LimitOrder, MarketOrder
from backend.features.ventures import shares as venture_shares
from backend.features.ventures.payout import PER_QUOTA_STEP
from tests.fakes import move_cash
from tests.test_bank_book import book as bank_book
from tests.test_bank_book import found as found_bank
from tests.test_bank_estate import player, reload
from tests.test_bank_routes import _Radio
from tests.test_companies import (
    ana_user,
    book,
    cash_of,
    client_of,
    last_session,
    months,
    next_month,
    plan_of,
    set_cash,
)
from tests.test_company_contracts import propose
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

TICKER = "LOJA3"
OTHER_TICKER = "FABR3"

type Room = tuple[Simulation, PlayerDTO, PlayerDTO, PlayerDTO, Company]


def open_room(host: str = "Ana", other: str = "Beto", third: str = "Caio") -> Room:
    """A empresa da anfitriã, com 100 ações a 100 e ainda fora da bolsa; os outros dois com
    caixa."""
    rules = {
        "company_enabled": True,
        "funds_enabled": False,
        "name": f"Partida de {host}",
    }
    sim, ana = empty_match(other, third, rules=rules, host=host)
    beto, caio = player(sim, other), player(sim, third)
    move_cash(sim._engine, beto.client_id, Decimal(10**5))
    move_cash(sim._engine, caio.client_id, Decimal(10**5))
    company = found(sim, ana, TICKER, CompanySector.RETAIL)
    return sim, ana, beto, caio, company


@pytest.fixture
def room(started) -> Room:  # noqa: F811
    return open_room()


def found(
    sim: Simulation, owner: PlayerDTO, ticker: str, sector: CompanySector
) -> Company:
    return book(sim).found(
        ticker=ticker,
        name=f"Empresa {ticker[:4]}",
        sector=sector,
        founder=owner,
        capital=Decimal(10000),
    )


def cash(sim: Simulation, who: PlayerDTO) -> Decimal:
    engine = sim._engine
    return engine.get_cash(who.client_id) + engine.broker.reserved_cash_of(
        who.client_id
    )


def held(sim: Simulation, who: PlayerDTO, ticker: str = TICKER) -> Decimal:
    position = sim._engine.broker.get_positions(who.client_id).get(ticker)
    return position.size if position else Decimal(0)


def money(sim: Simulation, company: Company, *players: PlayerDTO) -> Decimal:
    """O caixa da sala, da empresa e do formador dela."""
    return (
        sum((cash(sim, who) for who in players), Decimal(0))
        + cash_of(sim, company)
        + company.account.maker_cash
    )


def trade(
    sim: Simulation,
    who: PlayerDTO,
    action: OrderAction,
    size: int,
    ticker: str = TICKER,
) -> None:
    sim._engine.matching_engine.submit(
        MarketOrder(
            client_id=who.client_id,
            ticker=ticker,
            size=Decimal(size),
            action=action,
            placed_on=sim._current_date,
        )
    )


def open_offer(sim: Simulation, company: Company, size: int = 100) -> None:
    book(sim).market.offer.open(company, Decimal(size))


def listed(sim: Simulation, company: Company, *buyers: tuple[PlayerDTO, int]) -> None:
    """A oferta de abertura encerrada com cada comprador servido, um pregão depois."""
    open_offer(sim, company, max(100, sum(size for _, size in buyers)))
    for who, size in buyers:
        trade(sim, who, OrderAction.BUY, size)
    book(sim).market.offer.end(company)
    sim.next_tick()


def record_months(sim: Simulation, company: Company, roe: str, count: int) -> None:
    """`count` meses fechados em que a empresa rendeu `roe` ao ano sobre o patrimônio."""
    for index in range(count):
        first = date(1999, index + 1, 1)
        record = CompanyMonthRecordDTO.model_validate(
            dict.fromkeys(CompanyMonthRecordDTO.model_fields, 0)
            | {
                "month": first,
                "closed_on": first,
                "equity": "120000",
                "profit": 10000 * Decimal(roe),
                "limit": "DEMAND",
            }
        )
        repository.company.add_month(company.terms.id, record)
        book(sim)._months.setdefault(company.terms.id, []).append(record)
    book(sim).shares.forget(company)


def pending(sim: Simulation, who: PlayerDTO) -> set[PendingType]:
    return {item.type for item in sim.get_pending(who)}


def replace_owner(sim: Simulation, company: Company, candidate: PlayerDTO) -> None:
    book(sim).market.assemblies.convene(company, candidate, None, sim._current_date)
    while company.assemblies:
        sim.next_tick()


# =========================
# O preço
# =========================


@pytest.mark.parametrize(
    ("roe", "count", "price"),
    [
        ("0.20", 12, "116"),
        ("0.06", 12, "88"),
        # Com menos de três meses fechados não há prêmio
        ("0.90", 2, "100"),
        ("0.90", 3, "120"),
    ],
)
def test_the_share_price_carries_the_premium_of_the_roe(
    room: Room, monkeypatch: pytest.MonkeyPatch, roe: str, count: int, price: str
):
    sim, _, beto, _, company = room
    listed(sim, company, (beto, 10))
    monkeypatch.setattr(venture_shares, "annual_index_rate", lambda *_: Decimal("0.12"))
    record_months(sim, company, roe, count)

    shares = sim.get_company_shares(beto, company.terms.id)

    nav = required(shares.nav)
    assert shares.roe_months == count
    assert shares.reference_price == (nav * Decimal(price) / 100).quantize(CENT)


def test_contributing_to_a_listed_company_pays_the_premium(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, _, company = room
    listed(sim, company, (beto, 100))
    monkeypatch.setattr(venture_shares, "annual_index_rate", lambda *_: Decimal("0.12"))
    record_months(sim, company, "0.90", 12)
    move_cash(sim._engine, ana.client_id, Decimal(5000))
    nav = required(book(sim).market.nav(company))

    bought = book(sim).contribute(company, ana.client_id, Decimal(5000))

    assert bought < int(5000 / nav)
    assert required(book(sim).market.nav(company)) > nav


# =========================
# O dinheiro que entra
# =========================


def test_offer_preference_and_leftover_money_enters_the_company_the_same_day(
    room: Room,
):
    sim, ana, beto, caio, company = room
    total = money(sim, company, ana, beto, caio)
    before = cash_of(sim, company)

    open_offer(sim, company)
    trade(sim, beto, OrderAction.BUY, 40)

    maker = company.account.maker_quotas
    nav = required(book(sim).market.nav(company))
    assert cash_of(sim, company) == before + (40 + maker) * nav
    assert money(sim, company, ana, beto, caio) == total
    book(sim).market.offer.end(company)
    sim.next_tick()

    issuance = book(sim).market.issuance.announce(company, Decimal(100))
    right = company.issuance_rights[beto.id].rights
    total = money(sim, company, ana, beto, caio)
    before = cash_of(sim, company)

    book(sim).market.issuance.subscribe(company, beto, right)

    assert cash_of(sim, company) == before + right * issuance.price
    assert money(sim, company, ana, beto, caio) == total
    while company.issuance_phase(sim._current_date) == "preference":
        sim.next_tick()
    total = money(sim, company, ana, beto, caio)
    before = cash_of(sim, company)

    trade(sim, caio, OrderAction.BUY, 5)

    assert cash_of(sim, company) == before + 5 * issuance.price
    assert money(sim, company, ana, beto, caio) == total


def test_bank_and_company_divide_the_money_of_the_investors(started):  # noqa: F811
    sim, ana = empty_match(
        "Beto",
        rules={"company_enabled": True, "bank_enabled": True, "funds_enabled": False},
    )
    beto = player(sim, "Beto")
    bank = found_bank(sim, ana, Decimal(10000))
    move_cash(sim._engine, beto.client_id, Decimal(10000))
    company = found(sim, beto, TICKER, CompanySector.RETAIL)
    pool = book(sim)._investor_pool
    assert pool is bank_book(sim)._investor_pool
    total = pool.total

    bank_book(sim).open_offer(bank.ticker, Decimal(10**5))
    open_offer(sim, company, 10**5)

    taken = -bank.account.maker_cash - company.account.maker_cash
    assert 0 < taken <= total
    assert pool.free(FundRiskType.MULTIMARKET) >= 0
    assert pool.listed_shares == 2
    assert book(sim).maker_budget(company) == pool.free(FundRiskType.MULTIMARKET) / 2
    sim.next_tick()
    assert pool.free(FundRiskType.MULTIMARKET) >= 0
    assert sim.get_company_shares(beto, company.terms.id).investor_money.company_shares


# =========================
# Recompra
# =========================


def test_the_buyback_room_is_what_is_left_of_the_bills_of_the_next_close(room: Room):
    sim, _, beto, _, company = room
    listed(sim, company, (beto, 100))
    # Sem venda no fechamento, o caixa que sai é só o das contas
    book(sim).change_plan(company, plan_of(company, price=Decimal(10**6)))
    next_month(sim)
    last_session(sim)
    reserved = book(sim).buyback_room(company)
    assert 0 < reserved < cash_of(sim, company)
    set_cash(sim, company, cash_of(sim, company) - reserved)

    assert book(sim).buyback_room(company) == 0
    next_month(sim)

    assert TICKER in book(sim).market.ventures
    month = months(company)[-1]
    assert month.produced == company.terms.plan.production
    assert 0 <= cash_of(sim, company) < CENT


def test_the_buyback_above_the_room_is_refused(room: Room):
    sim, _, beto, _, company = room
    listed(sim, company, (beto, 100))
    set_cash(sim, company, book(sim).buyback_room(company))
    limit = book(sim).buyback_room(company)
    set_cash(sim, company, cash_of(sim, company) - limit + 500)
    assert book(sim).buyback_room(company) == 500

    with pytest.raises(ConflictError, match="pode gastar até R\\$ 500,00"):
        book(sim).market.buyback.open(company, Decimal(6), Decimal(100))
    book(sim).market.buyback.open(company, Decimal(5), Decimal(100))
    assert company.buyback is not None


def test_the_bills_of_the_month_take_the_cash_the_buyback_was_holding(room: Room):
    sim, _, beto, _, company = room
    listed(sim, company, (beto, 100))
    # Sem venda no fechamento, o caixa que sai é só o das contas
    book(sim).change_plan(company, plan_of(company, price=Decimal(10**6)))
    next_month(sim)
    last_session(sim)
    room_left = book(sim).buyback_room(company)
    book(sim).market.buyback.open(company, Decimal(100), Decimal(10))
    # Depois das contas sobram 500, metade do que a recompra segura
    set_cash(sim, company, cash_of(sim, company) - room_left + 500)

    next_month(sim)

    assert TICKER in book(sim).market.ventures
    assert company.buyback is None
    client_id = company.account.client_id
    assert sim._engine.broker.reserved_cash_of(client_id) == 0
    assert sim._engine.get_cash(client_id) == pytest.approx(500, abs=CENT)


# =========================
# Troca de dono
# =========================


def test_after_the_assembly_only_the_new_owner_decides(room: Room):
    sim, ana, beto, caio, company = room
    supplier = found(sim, caio, OTHER_TICKER, CompanySector.INDUSTRY)
    listed(sim, company, (beto, 200))
    contract_id = propose(sim, caio, supplier, company)
    assert PendingType.SUPPLY_PROPOSAL in pending(sim, ana)

    replace_owner(sim, company, beto)

    assert company.terms.manager_player_id == beto.id
    assert PendingType.SUPPLY_PROPOSAL not in pending(sim, ana)
    assert PendingType.SUPPLY_PROPOSAL in pending(sim, beto)
    api = client_of(sim)
    path = f"/api/companies/{company.terms.id}"
    plan = {**company.terms.plan.model_dump(mode="json"), "price": "90.00"}
    assert api(ana).put(f"{path}/plan", json=plan).status_code == 403
    assert api(ana).post(f"{path}/contracts/{contract_id}/accept").status_code == 403
    assert api(beto).put(f"{path}/plan", json=plan).status_code == 200
    assert api(beto).post(f"{path}/contracts/{contract_id}/accept").status_code == 200
    # Quem perdeu o comando funda outra na hora
    move_cash(sim._engine, ana.client_id, Decimal(10000))
    found(sim, ana, "NOVA3", CompanySector.RETAIL)


def test_who_already_runs_a_company_does_not_take_another(room: Room):
    sim, _, beto, _, company = room
    found(sim, beto, OTHER_TICKER, CompanySector.INDUSTRY)
    listed(sim, company, (beto, 200))
    api = client_of(sim)(beto)

    response = api.post(f"/api/companies/{company.terms.id}/assembly", json={})

    assert response.status_code == 409
    assert "já tem uma empresa" in response.json()["detail"]


def test_the_invite_and_the_vote_of_the_assembly_appear_as_pending(room: Room):
    sim, ana, beto, caio, company = room
    listed(sim, company, (beto, 200))
    api = client_of(sim)
    path = f"/api/companies/{company.terms.id}/assembly"

    invite = api(beto).post(path, json={"candidate_nickname": "Caio"})

    assert invite.status_code == 204
    assert PendingType.COMPANY_ASSEMBLY_INVITE in pending(sim, caio)
    assert api(caio).post(f"{path}/acceptance").status_code == 204
    assert PendingType.COMPANY_ASSEMBLY_INVITE not in pending(sim, caio)
    assert PendingType.COMPANY_ASSEMBLY_VOTE not in pending(sim, ana)
    vote = {"agenda": "REPLACE_MANAGER", "in_favor": True}
    assert api(beto).put(f"{path}/vote", json=vote).status_code == 204


# =========================
# Dividendos e quebra
# =========================


def test_the_payout_reaches_the_minority_shareholder_and_the_maker(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, _, company = room
    listed(sim, company, (beto, 40))
    book(sim).change_plan(company, plan_of(company, payout=Decimal(1)))
    next_month(sim)
    paid: dict[Any, Decimal] = {}
    pay = sim._engine.pay_dividend

    def spy(client_id: Any, ticker: str, amount: Decimal) -> None:
        paid[client_id] = paid.get(client_id, Decimal(0)) + amount
        pay(client_id, ticker, amount)

    monkeypatch.setattr(sim._engine, "pay_dividend", spy)
    pool = book(sim)._investor_pool
    to_maker: list[Decimal] = []
    receive = pool.receive

    def spy_maker(amount: Decimal) -> None:
        to_maker.append(amount)
        receive(amount)

    monkeypatch.setattr(pool, "receive", spy_maker)
    maker_quotas = company.account.maker_quotas

    next_month(sim)

    month = months(company)[-1]
    assert month.profit > 0
    per_share = paid[beto.client_id] / held(sim, beto)
    assert per_share > 0
    assert paid[ana.client_id] / held(sim, ana) == pytest.approx(per_share, abs=CENT)
    # A parte do formador volta aos investidores de fora, e a conta fecha com a retirada
    [maker_part] = to_maker
    assert maker_part == pytest.approx(per_share * maker_quotas, abs=CENT)
    assert sum(paid.values()) + maker_part == month.payout


def test_the_broken_company_pays_the_holders_with_orders_and_buyback_open(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, _, company = room
    listed(sim, company, (beto, 100))
    book(sim).change_plan(company, plan_of(company, price=Decimal(10**6)))
    next_month(sim)
    last_session(sim)
    book(sim).market.buyback.open(company, Decimal(2), Decimal(1))
    sim._engine.matching_engine.submit(
        LimitOrder(
            client_id=beto.client_id,
            ticker=TICKER,
            size=Decimal(5),
            price=1,
            action=OrderAction.BUY,
            placed_on=sim._current_date,
        )
    )
    assert sim._engine.broker.reserved_cash_of(beto.client_id) > 0
    set_cash(sim, company, Decimal(0))
    shares, quotas = held(sim, beto), company.account.quotas
    maker_quotas = company.account.maker_quotas
    before = cash(sim, beto)
    to_maker: list[Decimal] = []
    monkeypatch.setattr(company.account, "receive_yield", to_maker.append)

    next_month(sim)

    assert book(sim).market.find(TICKER) is None
    assert sim._engine.broker.reserved_cash_of(beto.client_id) == 0
    assert held(sim, beto) == held(sim, ana) == 0
    # O que sobra da venda, depois das contas, se divide por ação, com as do formador
    month = months(company)[-1]
    received = cash(sim, beto) - before
    per_share = received / shares
    assert per_share == per_share.quantize(PER_QUOTA_STEP, ROUND_DOWN) > 0
    assert per_share * quotas <= (month.factories_value + month.stock_value) / 2
    assert maker_quotas > 0
    assert to_maker[-1] == per_share * maker_quotas


# =========================
# Retomada
# =========================


# Pregões depois da retomada: passam o fim da oferta, da preferência, da sobra e da votação
SESSIONS_AFTER = 15


def set_up_offer(sim: Simulation, company: Company, beto: PlayerDTO) -> None:
    open_offer(sim, company, 200)
    trade(sim, beto, OrderAction.BUY, 150)


def set_up_issuance(sim: Simulation, company: Company, beto: PlayerDTO) -> None:
    listed(sim, company, (beto, 100))
    book(sim).market.issuance.announce(company, Decimal(100))
    book(sim).market.issuance.subscribe(company, beto, Decimal(10))


def set_up_buyback(sim: Simulation, company: Company, beto: PlayerDTO) -> None:
    listed(sim, company, (beto, 100))
    book(sim).market.buyback.open(company, Decimal(10), Decimal(110))
    trade(sim, beto, OrderAction.SELL, 4)


def set_up_vote(sim: Simulation, company: Company, beto: PlayerDTO) -> None:
    listed(sim, company, (beto, 200))
    book(sim).market.assemblies.convene(company, beto, None, sim._current_date)


def play(setup, names: tuple[str, str, str], *, reopen: bool) -> tuple[Any, ...]:
    sim, _, beto, _, company = open_room(*names)
    setup(sim, company, beto)
    if reopen:
        # A partida fecha devolvendo a reserva das ordens abertas
        sim.cancel_open_orders()
        sim = reload(sim)
        company = book(sim).market.ventures[TICKER]
    else:
        # A retomada cancela a recompra em aberto, como na gestora e no banco: a partida que
        # segue direto a cancela no mesmo ponto
        if company.buyback is not None:
            book(sim).market.buyback.cancel(company)
        sim.next_tick()
    for _ in range(SESSIONS_AFTER):
        sim.next_tick()
    account = company.account
    return (
        account.quotas,
        account.maker_quotas,
        account.maker_cash,
        account.offer_remaining,
        company.buyback,
        [
            (stored.bought, stored.paid, stored.state)
            for stored in repository.venture.buybacks(company.terms.id)
        ],
        company.issuance is None,
        len(company.assemblies),
        company.terms.manager_player_id == ana_user(sim, names[1]).id,
        company.nav,
        cash_of(sim, company),
        cash(sim, ana_user(sim, names[0])),
        cash(sim, ana_user(sim, names[1])),
        held(sim, ana_user(sim, names[1])),
        book(sim)._investor_pool.free(FundRiskType.MULTIMARKET),
    )


@pytest.mark.parametrize(
    "setup", [set_up_offer, set_up_issuance, set_up_buyback, set_up_vote]
)
def test_resuming_in_the_middle_gives_the_same_result(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
    setup,
):
    straight = play(setup, ("Ana", "Beto", "Caio"), reopen=False)
    # A sala esvazia para a segunda partida
    for state in (
        "_active_players",
        "_colors",
        "_saved_colors",
        "_professions",
        "_saved_professions",
    ):
        monkeypatch.setattr(UserManager, state, {})

    resumed = play(setup, ("Bia", "Duda", "Edu"), reopen=True)

    assert resumed == straight


# =========================
# Rotas e avisos
# =========================


def test_anyone_sees_the_shares_and_only_the_owner_operates(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, _, company = room
    radio = _Radio()
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)
    event = f"company_shares_update:{company.terms.id}"
    radio.listen(event, ana, beto)
    api = client_of(sim)
    url = f"/api/companies/{company.terms.id}"

    for response in (
        api(beto).post(f"{url}/offer", json={"quotas": 100}),
        api(beto).get(f"{url}/offer/preview", params={"quotas": 100}),
        api(beto).post(f"{url}/issuance", json={"quotas": 10}),
        api(beto).get(f"{url}/issuance/preview", params={"quotas": 10}),
        api(beto).post(f"{url}/buyback", json={"quantity": 1, "max_price": "1"}),
        api(beto).delete(f"{url}/buyback"),
        api(beto).get(
            f"{url}/buyback/preview", params={"quantity": 1, "max_price": "1"}
        ),
    ):
        assert response.status_code == 403
    preview = api(ana).get(f"{url}/offer/preview", params={"quotas": 100})
    assert Decimal(preview.json()["price"]) == 100
    assert api(ana).post(f"{url}/offer", json={"quotas": 100}).status_code == 200
    assert api(beto).delete(f"{url}/offer").status_code == 403
    trade(sim, beto, OrderAction.BUY, 60)
    radio.sent.clear()

    assert api(ana).delete(f"{url}/offer").status_code == 204

    assert {to for _, to in radio.received(event)} == {ana.client_id, beto.client_id}
    seen = api(beto).get(f"{url}/shares")
    assert seen.status_code == 200
    assert Decimal(seen.json()["my_quotas"]) == 60
    assert {holder["nickname"] for holder in seen.json()["holders"]} >= {"Ana", "Beto"}
    sim.next_tick()

    estimate = api(ana).get(f"{url}/issuance/preview", params={"quotas": 100})
    assert estimate.status_code == 200
    assert api(ana).post(f"{url}/issuance", json={"quotas": 100}).status_code == 201
    subscription = f"{url}/issuance/subscription-preview"
    assert api(beto).get(subscription, params={"quotas": 1}).status_code == 200
    subscribed = api(beto).post(f"{url}/issuance/subscriptions", json={"quotas": 1})
    assert subscribed.status_code == 204
    while company.issuance is not None:
        sim.next_tick()

    order = {"quantity": 1, "max_price": "100.00"}
    quoted = api(ana).get(f"{url}/buyback/preview", params=order)
    assert quoted.json()["within_room"] is True
    assert api(ana).post(f"{url}/buyback", json=order).status_code == 201
    assert api(ana).delete(f"{url}/buyback").status_code == 204
    assert api(beto).post(f"{url}/assembly", json={}).status_code == 204
    vote = {"agenda": "REPLACE_MANAGER", "in_favor": True}
    assert api(beto).put(f"{url}/assembly/vote", json=vote).status_code == 204
    assert api(ana).get("/api/companies/999999/shares").status_code == 404
