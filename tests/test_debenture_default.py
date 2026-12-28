"""O calote de uma debênture na partida: quem dá, a oferta à vista, o acordo, a gestora
credora, a retomada e os bots na compra."""

from __future__ import annotations

import threading
from dataclasses import replace
from datetime import date, timedelta
from decimal import ROUND_DOWN, Decimal
from typing import Any
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.debenture import DebentureClaimDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    CashflowEventType,
    CreditGrade,
    NewsType,
    PlayerKind,
    StrategyAction,
)
from backend.core.exceptions.http_exceptions import ConflictError, NotFoundError
from backend.core.money import CENT
from backend.core.utils import required
from backend.features.debentures import book as debenture_book
from backend.features.debentures import default as debenture_default
from backend.features.debentures.claims import claim_value
from backend.features.debentures.default import recovery_share
from backend.features.debentures.issuance import company_of
from backend.features.debentures.rules import (
    BOT_ISSUANCE_SHARE,
    BOT_WALLET_SHARE,
    MIN_AMOUNT,
)
from backend.features.simulation.simulation import Simulation
from backend.routes.debentures import debentures_router
from backend.routes.dependencies import get_acting_client_id, get_current_player
from backend.routes.dependencies.simulation import get_active_simulation
from tests.fakes import move_cash
from tests.test_bank_bots import market_asset
from tests.test_debenture_market import (
    POWER,
    Room,
    cash_moves,
    first_offer,
    grades,  # noqa: F401
    market_inputs,  # noqa: F401
    next_month,
    reload,
)
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

D = Decimal
# A largada deixa o acordo, 12 meses depois do calote, dentro do histórico
START = date(2003, 3, 3)
DEFAULT_DAY = date(2003, 5, 1)
AMOUNT = D(10000)


@pytest.fixture(autouse=True)
def certain_default(monkeypatch: pytest.MonkeyPatch) -> None:
    """Toda empresa que entra no sorteio dá calote."""
    monkeypatch.setattr(debenture_default, "DEFAULT_MONTHLY_NORMAL", D(1))
    monkeypatch.setattr(debenture_default, "DEFAULT_MONTHLY_RECESSION", D(1))


def open_room() -> Room:
    """Ana e Beto com um milhão no caixa, depois do primeiro pregão da partida."""
    sim, ana = empty_match("Beto", start=START)
    beto = next(
        player
        for player in repository.player.participants(sim.settings.id)
        if player.nickname == "Beto"
    )
    for player in (ana, beto):
        move_cash(sim._engine, player.client_id, D(10**6))
    return sim, ana, beto


@pytest.fixture
def room(started, grades) -> Room:  # noqa: F811
    return open_room()


def default_now(sim: Simulation, grades: dict[str, CreditGrade]) -> None:  # noqa: F811
    """Dois meses em CCC, o que terminou e o que começa: o calote sai no segundo."""
    grades["all"] = CreditGrade.CCC
    next_month(sim)
    next_month(sim)


def owe(sim: Simulation, monkeypatch: pytest.MonkeyPatch, value: Decimal) -> None:
    """Todo título perdido no calote passa a valer `value`."""
    broker = sim._engine.fixed_broker
    real = broker.lose_titles
    monkeypatch.setattr(
        broker,
        "lose_titles",
        lambda client_id, uuids: [
            replace(title, value=value) for title in real(client_id, uuids)
        ],
    )


def claims_of(sim: Simulation, client_id: UUID) -> list[DebentureClaimDTO]:
    return sim.get_debentures(client_id).claims


def claims_value(sim: Simulation, client_id: UUID) -> Decimal:
    claims = sim.get_portfolio(client_id).debenture_claims
    return D(0) if claims is None else claims.value


def session_before(sim: Simulation, day: date) -> None:
    """Anda até o último pregão antes de `day`, uma segunda-feira."""
    while sim._current_date < day - timedelta(days=3):
        sim.next_tick()


def record_events(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, Any, Any]]:
    sent: list[tuple[str, Any, Any]] = []
    monkeypatch.setattr(
        debenture_book,
        "notify",
        lambda event, payload, to=None: sent.append((event, payload, to)),
    )
    return sent


def record_headlines(sim: Simulation) -> list[Any]:
    headlines: list[Any] = []
    required(sim._debentures)._publish = lambda _day, h: headlines.append(h)
    return headlines


def buy(sim: Simulation, client_id: UUID, amount: Decimal = AMOUNT) -> str:
    """Compra a primeira oferta e devolve o ticker do emissor."""
    offer = sim.get_debentures(client_id).offers[0]
    sim.buy_debenture(client_id, offer.asset_uuid, amount)
    return required(offer.issuer.ticker)


# ------------------------------------------------- quem dá calote


def test_two_months_in_ccc_turn_the_title_into_a_claim(room, grades, monkeypatch):  # noqa: F811
    sim, ana, beto = room
    ticker = buy(sim, ana.client_id)
    sent = record_events(monkeypatch)
    headlines = record_headlines(sim)

    default_now(sim, grades)

    assert sim._current_date == DEFAULT_DAY
    assert sim.get_debentures(ana.client_id).holdings == []
    [claim] = claims_of(sim, ana.client_id)
    assert claim.issuer.ticker == ticker
    assert claim.owed > 10000
    assert claim.cash_offer == claim_value(claim.owed)
    assert claim.cash_offer_until == add_months(DEFAULT_DAY, 1)
    # O dia do acordo cai num sábado: paga no pregão seguinte
    assert claim.settles_on == date(2004, 5, 3)
    # Antes do pagamento, do acordo só se vê a faixa
    assert claim.paid is None
    assert claim.min_recovery == (claim.owed * D("0.10")).quantize(CENT)
    assert claim.max_recovery == (claim.owed * D("0.70")).quantize(CENT)

    portfolio = sim.get_portfolio(ana.client_id)
    assert claims_value(sim, ana.client_id) == claim.cash_offer
    assert portfolio.fixed_income_value == 0
    assert portfolio.total_networth == portfolio.cash + claim.cash_offer

    assert claims_of(sim, beto.client_id) == []
    [(_, payload, to)] = [e for e in sent if e[0] == "debenture_default"]
    assert to == ana.client_id
    assert D(payload["owed"]) == claim.owed
    assert D(payload["cash_offer"]) == claim.cash_offer
    assert payload["account"] is None
    # A nota que caiu em abril já fez a manchete dela
    [_, headline] = headlines
    assert headline.news_type is NewsType.DEBENTURE_DEFAULT
    assert headline.tickers == (ticker,)


def test_a_default_nobody_held_makes_no_headline(room, grades):  # noqa: F811
    sim, _, _ = room
    headlines = record_headlines(sim)

    default_now(sim, grades)

    assert headlines == []
    issuances = repository.debenture.issuances(sim.settings.id)
    assert {issuance.defaulted_on for issuance in issuances} == {DEFAULT_DAY}


def test_one_month_in_ccc_is_not_enough(room, grades):  # noqa: F811
    sim, ana, _ = room
    buy(sim, ana.client_id)

    for grade in (CreditGrade.CCC, CreditGrade.A, CreditGrade.CCC):
        grades["all"] = grade
        next_month(sim)

        assert claims_of(sim, ana.client_id) == []
        assert len(sim.get_debentures(ana.client_id).holdings) == 1


@pytest.mark.parametrize("one_spared", [False, True], ids=["as duas", "uma só"])
def test_the_stocks_of_a_company_default_together(
    room,
    grades,  # noqa: F811
    monkeypatch,
    one_spared,
):
    sim, ana, _ = room
    offers = sim.get_debentures(ana.client_id).offers[:2]
    for offer in offers:
        sim.buy_debenture(ana.client_id, offer.asset_uuid, D(10000))
    tickers = [required(offer.issuer.ticker) for offer in offers]
    # As duas ações passam a ser da mesma empresa, como a PETR3 e a PETR4
    monkeypatch.setattr(
        debenture_book,
        "company_of",
        lambda ticker: "PETR" if ticker in tickers else company_of(ticker),
    )
    if one_spared:
        spared = sim._engine.stocks[tickers[1]].id
        real = debenture_book.DebentureBook._grade_stocks
        monkeypatch.setattr(
            debenture_book.DebentureBook,
            "_grade_stocks",
            lambda self, *args: [
                record.model_copy(update={"grade": CreditGrade.A})
                if record.stock_id == spared
                else record
                for record in real(self, *args)
            ],
        )

    default_now(sim, grades)

    claimed = {claim.issuer.ticker for claim in claims_of(sim, ana.client_id)}
    assert claimed == (set() if one_spared else set(tickers))


def test_the_company_in_default_does_not_issue(room, grades):  # noqa: F811
    sim, ana, _ = room
    default_now(sim, grades)
    grades["all"] = CreditGrade.A

    next_month(sim)

    defaulted = {
        issuance.stock_id
        for issuance in repository.debenture.issuances(sim.settings.id)
        if issuance.defaulted_on is not None
    }
    offered = {
        sim._engine.stocks[required(offer.issuer.ticker)].id
        for offer in sim.get_debentures(ana.client_id).offers
    }
    assert defaulted.isdisjoint(offered)


# ------------------------------------------------- a escolha do credor


@pytest.mark.parametrize("late", [False, True], ids=["último dia", "dia seguinte"])
def test_the_cash_offer_pays_a_fifth_until_its_last_day(
    room,
    grades,  # noqa: F811
    monkeypatch,
    late,
):
    sim, ana, _ = room
    buy(sim, ana.client_id)
    owe(sim, monkeypatch, D(10000))
    # Um mês a mais: o calote sai em junho, e a oferta vence num dia de pregão
    next_month(sim)
    default_now(sim, grades)
    [claim] = claims_of(sim, ana.client_id)
    until = required(claim.cash_offer_until)
    assert until == date(2003, 7, 2)
    assert claim.owed == 10000
    assert claim.cash_offer == D("2000.00")
    while sim._current_date < until:
        sim.next_tick()
    assert sim._current_date == until
    if late:
        sim.next_tick()
    cash = sim.get_cash(ana.client_id)
    worth = sim.get_portfolio(ana.client_id).total_networth

    if late:
        [expired] = claims_of(sim, ana.client_id)
        assert expired.cash_offer is expired.cash_offer_until is None
        with pytest.raises(ConflictError, match="venceu"):
            sim.sell_debenture_claim(ana.client_id, claim.claim_id)
        assert sim.get_cash(ana.client_id) == cash
        assert claims_value(sim, ana.client_id) == 2000
    else:
        paid = cash_moves(sim, monkeypatch, CashflowEventType.DEBENTURE_CLAIM_PAYMENT)
        sim.sell_debenture_claim(ana.client_id, claim.claim_id)

        assert paid == [D("2000.00")]
        assert sim.get_cash(ana.client_id) == cash + 2000
        assert claims_of(sim, ana.client_id) == []
        assert sim.get_portfolio(ana.client_id).debenture_claims is None
        assert sim.get_portfolio(ana.client_id).total_networth == worth


@pytest.mark.parametrize(
    ("segment", "tax"),
    [(None, D("42750.00")), (POWER, D(0))],
    ids=["comum", "incentivada"],
)
def test_the_tax_falls_only_on_what_passes_the_applied(
    started,  # noqa: F811
    grades,  # noqa: F811
    market_inputs,  # noqa: F811
    monkeypatch,
    segment,
    tax,
):
    market_inputs.segment = segment or market_inputs.segment
    sim, ana, _ = open_room()
    buy(sim, ana.client_id)
    owe(sim, monkeypatch, D(10**6))
    default_now(sim, grades)
    [claim] = claims_of(sim, ana.client_id)
    cash = sim.get_cash(ana.client_id)

    sim.sell_debenture_claim(ana.client_id, claim.claim_id)

    # 200 mil recebidos sobre 10 mil aplicados há 60 dias: 22,5% sobre 190 mil
    assert sim.get_cash(ana.client_id) == cash + 200_000 - tax


def test_two_simultaneous_sales_pay_once(room, grades):  # noqa: F811
    sim, ana, beto = room
    buy(sim, ana.client_id)
    default_now(sim, grades)
    [claim] = claims_of(sim, ana.client_id)
    offer = required(claim.cash_offer)
    cash = sim.get_cash(ana.client_id)
    with pytest.raises(NotFoundError):
        sim.sell_debenture_claim(beto.client_id, claim.claim_id)
    results: list[str] = []

    def accept() -> None:
        try:
            sim.sell_debenture_claim(ana.client_id, claim.claim_id)
            results.append("paga")
        except ConflictError:
            results.append("recusada")

    threads = [threading.Thread(target=accept) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert sorted(results) == ["paga", "recusada"]
    assert sim.get_cash(ana.client_id) == cash + offer
    # O banco recusa o segundo pagamento mesmo sem o lock da partida
    assert not repository.debenture.pay_claim(
        claim.claim_id, paid_on=DEFAULT_DAY, received=offer, tax=D(0)
    )


def test_the_route_sells_the_claim(room, grades):  # noqa: F811
    sim, ana, _ = room
    buy(sim, ana.client_id)
    default_now(sim, grades)
    app = FastAPI()
    app.include_router(debentures_router)
    app.dependency_overrides[get_active_simulation] = lambda: sim
    app.dependency_overrides[get_current_player] = lambda: ana
    app.dependency_overrides[get_acting_client_id] = lambda: ana.client_id
    api = TestClient(app)
    [claim] = api.get("/api/debentures").json()["claims"]
    cash = sim.get_cash(ana.client_id)

    response = api.post(f"/api/debentures/claims/{claim['claim_id']}/sell")

    assert response.status_code == 204
    assert sim.get_cash(ana.client_id) == cash + D(claim["cash_offer"])
    assert api.get("/api/debentures").json()["claims"] == []


# ------------------------------------------------- o acordo


def test_the_agreement_pays_on_the_first_session_after_a_year(
    room,
    grades,  # noqa: F811
    monkeypatch,
):
    sim, ana, _ = room
    ticker = buy(sim, ana.client_id)
    default_now(sim, grades)
    [claim] = claims_of(sim, ana.client_id)
    share = recovery_share(sim._random_seed, company_of(ticker), DEFAULT_DAY)
    received = (claim.owed * share).quantize(CENT, ROUND_DOWN)
    assert D("0.10") <= share <= D("0.70")

    # A partida fecha e reabre no meio da espera
    sim.next_tick()
    sim = reload(sim)
    assert claims_of(sim, ana.client_id) == [claim]
    session_before(sim, claim.settles_on)
    assert sim._current_date == date(2004, 4, 30)
    assert claims_of(sim, ana.client_id)[0].paid is None
    sent = record_events(monkeypatch)
    paid = cash_moves(sim, monkeypatch, CashflowEventType.DEBENTURE_CLAIM_PAYMENT)

    sim.next_tick()

    assert sim._current_date == claim.settles_on
    [net] = paid
    # O acordo paga menos que o aplicado: sem ganho, sem IR
    assert net == received < 10000
    [settled] = claims_of(sim, ana.client_id)
    assert settled.paid == net
    assert sim.get_portfolio(ana.client_id).debenture_claims is None
    [(_, payload, to)] = [e for e in sent if e[0] == "debenture_claim_paid"]
    assert to == ana.client_id
    assert D(payload["received"]) == net
    assert D(payload["received"]) + D(payload["tax"]) == received
    with pytest.raises(ConflictError, match="já foi pago"):
        sim.sell_debenture_claim(ana.client_id, claim.claim_id)

    # A linha paga sai da tela um mês depois, e o pagamento é um só
    while sim._current_date <= add_months(claim.settles_on, 1):
        sim.next_tick()
    assert claims_of(sim, ana.client_id) == []
    assert paid == [net]


def test_resuming_before_the_default_undoes_it(room, grades):  # noqa: F811
    sim, ana, _ = room
    buy(sim, ana.client_id)
    default_now(sim, grades)
    assert repository.debenture.claims(sim.settings.id)

    Simulation(sim.settings, date(2003, 4, 28), random_seed=sim._random_seed)

    assert repository.debenture.claims(sim.settings.id) == []
    assert all(
        issuance.defaulted_on is None
        for issuance in repository.debenture.issuances(sim.settings.id)
    )


# ------------------------------------------------- a gestora credora


def test_the_fund_is_a_creditor_and_the_claim_follows_the_merge(
    room,
    grades,  # noqa: F811
    monkeypatch,
):
    sim, ana, _ = room
    fund = required(sim._funds).found(
        ticker="AURA11",
        name="Aura",
        founder_player_id=ana.id,
        manager_player_id=ana.id,
        management_fee=D("0.02"),
        performance_fee=D("0.20"),
    )
    client_id = fund.account.client_id
    move_cash(sim._engine, client_id, D(100_000))
    buy(sim, client_id)
    sent = record_events(monkeypatch)

    default_now(sim, grades)

    [claim] = claims_of(sim, client_id)
    value = claim_value(claim.owed)
    assert claims_of(sim, ana.client_id) == []
    assert claims_value(sim, client_id) == value
    assert sim._engine.receivables(client_id) == value
    [(_, payload, to)] = [e for e in sent if e[0] == "debenture_default"]
    assert (to, payload["account"]) == (ana.client_id, fund.terms.id)

    # A incorporação leva a renda fixa, e o crédito vai junto
    sim._engine.fixed_broker.transfer_all(client_id, ana.client_id)

    assert claims_of(sim, client_id) == []
    assert claims_of(sim, ana.client_id) == [claim]
    assert sim._engine.receivables(client_id) == 0
    assert sim._engine.receivables(ana.client_id) == value
    sim.next_tick()
    reopened = reload(sim)
    assert claims_of(reopened, ana.client_id) == [claim]


# ------------------------------------------------- os bots


def bot_match(*bots: str, bank: bool = False) -> tuple[Simulation, list[PlayerDTO]]:
    sim, _ = empty_match(
        bots=bots, rules={"bank_enabled": bank, "funds_enabled": False, "bot_banks": 0}
    )
    seats = [
        player
        for player in repository.player.participants(sim.settings.id)
        if player.kind == PlayerKind.BOT
    ]
    return sim, seats


def desk_split(sim: Simulation, bot: PlayerDTO) -> list:
    desk = required(sim._strategies.bot_desk)
    # O CDB de liquidez diária, onde quase toda estratégia deixa o caixa
    return desk.split(bot.client_id, market_asset(sim), D(10**9), [])


def test_the_bots_together_stop_at_a_fifth_of_each_issuance(
    started,  # noqa: F811
    grades,  # noqa: F811
):
    sim, [bia, caio] = bot_match("Bia", "Caio")
    for bot in (bia, caio):
        move_cash(sim._engine, bot.client_id, D(10**7))
    offers = sim.get_debentures(bia.client_id).offers
    shares = {
        offer.asset_uuid: (BOT_ISSUANCE_SHARE * offer.volume).quantize(CENT, ROUND_DOWN)
        for offer in offers
    }

    first = desk_split(sim, bia)
    second = desk_split(sim, caio)

    assert {title.asset_uuid: amount for title, amount in first} == shares
    assert second == []


def test_each_bot_keeps_a_tenth_of_the_wallet_in_debentures(
    started,  # noqa: F811
    grades,  # noqa: F811
):
    sim, [bia] = bot_match("Bia")
    wallet = sim.get_portfolio(bia.client_id).total_networth

    parts = desk_split(sim, bia)

    assert sum(amount for _, amount in parts) == BOT_WALLET_SHARE * wallet
    assert all(amount >= MIN_AMOUNT for _, amount in parts)
    assert desk_split(sim, bia) == []


@pytest.mark.parametrize(
    ("grade", "buys"),
    [(CreditGrade.BBB, True), (CreditGrade.BB, False)],
    ids=["BBB", "BB"],
)
def test_the_bot_buys_from_bbb_up(started, grades, grade, buys):  # noqa: F811
    grades["all"] = grade
    sim, [bia] = bot_match("Bia")

    assert bool(desk_split(sim, bia)) is buys


@pytest.mark.parametrize("bank", [False, True], ids=["sem banco", "com banco"])
def test_the_bot_buys_and_sells_on_the_downgrade(started, grades, bank):  # noqa: F811
    grades["all"] = CreditGrade.BBB
    sim, [bia] = bot_match("Bia", bank=bank)
    desk = required(sim._strategies.bot_desk)
    assert desk.serves(bia.client_id)
    offer = first_offer(sim, bia)
    sim.buy_debenture(bia.client_id, offer.asset_uuid, D(1000))
    sim.set_my_strategy(bia, "fixed_income", {"term": "daily"})
    sim.next_tick()
    assert offer.asset_uuid in sim.get_fixed_positions(bia.client_id)
    grades["all"] = CreditGrade.BB

    next_month(sim)

    assert offer.asset_uuid not in sim.get_fixed_positions(bia.client_id)
    log = sim.get_strategy_log(bia, "all", None, 50).items
    [exit_] = [row for row in log if row.action is StrategyAction.REDEEM]
    assert "abaixo de BBB" in (exit_.reason or "")
    assert "pelo preço do dia" in (exit_.reason or "")
