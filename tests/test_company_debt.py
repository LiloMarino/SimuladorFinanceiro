"""A dívida das empresas dos jogadores na partida real: emissão, compra, juros, vencimento,
quebra com os credores, rotas e retomada."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

import pytest

from backend.core import repository
from backend.core.dto.debenture import DebentureOfferDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import AchievementCode, CashflowEventType, CreditGrade
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.money import CENT
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import next_business_day, required, subtract_business_days
from backend.features.companies import debt as company_debt
from backend.features.companies.book import Company
from backend.features.companies.month import liquidate
from backend.features.fixed_income.accrual import redemption_date
from backend.features.simulation.simulation import Simulation
from backend.features.ventures.rules import QuotaGrant
from tests.fakes import move_cash
from tests.test_companies import (
    TICKER,
    ana_user,
    book,
    client_of,
    found,
    last_session,
    months,
    next_month,
    resume,
    run_to,
    set_cash,
)
from tests.test_debenture_default import record_events
from tests.test_debenture_market import cash_moves
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

D = Decimal
# O capital da empresa é o patrimônio dela na fundação
CAPITAL = D(100_000)

type Room = tuple[Simulation, PlayerDTO, PlayerDTO, PlayerDTO]


def open_room(
    host: str = "Ana",
    other: str = "Beto",
    third: str = "Carla",
    *,
    funds: bool = False,
) -> Room:
    """Partida com a expansão Empresas: a futura dona com o capital no caixa e dois jogadores
    com dinheiro para emprestar."""
    rules = {
        "company_enabled": True,
        "funds_enabled": funds,
        "name": f"Partida de {host}",
    }
    sim, ana = empty_match(other, third, rules=rules, host=host)
    beto = ana_user(sim, other)
    carla = ana_user(sim, third)
    move_cash(sim._engine, ana.client_id, CAPITAL - cash(sim, ana))
    for lender in (beto, carla):
        move_cash(sim._engine, lender.client_id, D(200_000))
    return sim, ana, beto, carla


@pytest.fixture
def room(started) -> Room:  # noqa: F811
    return open_room()


def cash(sim: Simulation, player: PlayerDTO) -> Decimal:
    return sim._engine.get_cash(player.client_id)


def company_cash(sim: Simulation, company: Company) -> Decimal:
    return sim._engine.get_cash(company.account.client_id)


def debt_of(sim: Simulation, company: Company) -> Decimal:
    return book(sim).debt.debt(company.terms.id)


def issue(
    sim: Simulation, company: Company, volume: Decimal, term_months: int = 24
) -> None:
    """Emite direto no livro, que aceita o prazo curto que leva o teste ao vencimento."""
    with sim.lock:
        book(sim).debt.issue(company, volume, term_months)
        EventManager.flush()


def offer_of(sim: Simulation, player: PlayerDTO, company: Company) -> DebentureOfferDTO:
    [offer] = [
        offer
        for offer in sim.get_debentures(player.client_id).offers
        if offer.issuer.company_id == company.terms.id
    ]
    return offer


def buy(sim: Simulation, player: PlayerDTO, company: Company, amount: Decimal) -> UUID:
    offer = offer_of(sim, player, company)
    sim.buy_debenture(player.client_id, offer.asset_uuid, amount)
    return offer.asset_uuid


def resell(sim: Simulation, player: PlayerDTO, asset_uuid: UUID) -> None:
    """Vende o título inteiro no dia da compra, quando ele vale o que custou."""
    position = sim.get_fixed_positions(player.client_id)[asset_uuid]
    sim.sell_debenture(player.client_id, asset_uuid, position.current_value)


def maturity_of(sim: Simulation, player: PlayerDTO, asset_uuid: UUID) -> date:
    position = sim.get_fixed_positions(player.client_id)[asset_uuid]
    return redemption_date(position.asset.maturity_date)


def eve_of(sim: Simulation, day: date) -> None:
    """Anda até o último pregão antes de `day`."""
    while next_business_day(sim._current_date) < day:
        sim.next_tick()


def mid_month(sim: Simulation) -> None:
    """Anda até o meio do mês: o vencimento de um mês adiante cai longe da virada."""
    while sim._current_date.day < 10:
        sim.next_tick()


def break_now(sim: Simulation, company: Company) -> None:
    with sim.lock:
        book(sim).break_companies([company], sim._current_date)
        EventManager.flush()


def set_cash_after_liquidation(
    sim: Simulation, company: Company, amount: Decimal
) -> None:
    """Deixa no caixa o que, somado à venda das fábricas e do estoque, dá `amount`."""
    _, proceeds = liquidate(book(sim).state(company))
    set_cash(sim, company, amount - proceeds.factories - proceeds.stock)


# =========================
# Emissão e compra
# =========================


def test_each_sale_pays_the_company_and_adds_to_its_debt(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    view = book(sim).debt.view(company)
    assert (view.debt, view.limit, view.available) == (0, 2 * CAPITAL, 2 * CAPITAL)
    assert view.issue_block is None
    assert sim.get_companies(ana).companies[0].grade is None

    issue(sim, company, D(20_000))

    offer = offer_of(sim, beto, company)
    assert offer.grade is CreditGrade.A
    assert sim.get_companies(beto).companies[0].grade is CreditGrade.A
    assert debt_of(sim, company) == 0
    before = company_cash(sim, company), cash(sim, beto)

    buy(sim, beto, company, D(12_000))

    assert company_cash(sim, company) == before[0] + D(12_000)
    assert cash(sim, beto) == before[1] - D(12_000)
    assert debt_of(sim, company) == D(12_000)
    view = book(sim).debt.view(company)
    assert view.available == 2 * CAPITAL - D(20_000)
    assert [(i.volume, i.sold) for i in view.issuances] == [(D(20_000), D(12_000))]

    # A sobra da oferta se cancela na virada do mês, e o vendido segue devido
    next_month(sim)
    view = book(sim).debt.view(company)
    assert [i.sold_to_room for i in view.issuances] == [D(12_000)]
    assert abs(view.available - (view.limit - view.debt)) <= CENT
    assert sim.get_debentures(beto.client_id).offers == [] or all(
        offer.issuer.company_id is None
        for offer in sim.get_debentures(beto.client_id).offers
    )


def test_the_owner_and_the_fund_he_manages_do_not_buy(started):  # noqa: F811
    sim, ana, beto, _ = open_room(funds=True)
    company = found(sim, ana, CAPITAL)
    fund = required(sim._funds).found(
        ticker="AURA11",
        name="Aura",
        founder_player_id=ana.id,
        manager_player_id=ana.id,
        management_fee=D("0.02"),
        performance_fee=D("0.20"),
    )
    fund_client = fund.account.client_id
    move_cash(sim._engine, fund_client, D(50_000))
    move_cash(sim._engine, ana.client_id, D(50_000))
    issue(sim, company, D(20_000))
    uuid = offer_of(sim, beto, company).asset_uuid

    with pytest.raises(ConflictError, match="O dono não compra"):
        sim.buy_debenture(ana.client_id, uuid, D(1000))
    with pytest.raises(ConflictError, match="A gestora não compra"):
        sim.buy_debenture(fund_client, uuid, D(1000))

    assert debt_of(sim, company) == 0
    assert offer_of(sim, beto, company).asset_uuid == uuid
    assert cash(sim, ana) == D(50_000)
    assert sim._engine.get_cash(fund_client) == D(50_000)


def test_the_debt_goes_up_to_twice_the_equity(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)

    with pytest.raises(UnprocessableEntityError, match="emissão mínima"):
        issue(sim, company, D(999))
    with pytest.raises(UnprocessableEntityError, match=r"cabem mais R\$\s*200\.000"):
        issue(sim, company, 2 * CAPITAL + CENT)
    issue(sim, company, D(150_000))
    # O que está à venda já ocupa o limite
    assert book(sim).debt.view(company).available == D(50_000)
    block = book(sim).debt.view(company).issue_block
    assert "já tem debênture à venda" in required(block)
    with pytest.raises(ConflictError, match="já tem debênture à venda"):
        issue(sim, company, D(1000))

    buy(sim, beto, company, D(150_000))
    with pytest.raises(UnprocessableEntityError, match="cabem mais"):
        issue(sim, company, D(50_001))


def test_the_grade_ccc_refuses_the_issuance(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, _, _ = room
    company = found(sim, ana, CAPITAL)

    monkeypatch.setattr(
        company_debt,
        "company_grade",
        lambda *, new_debt=0, **_: CreditGrade.CCC if new_debt else CreditGrade.A,
    )
    with pytest.raises(UnprocessableEntityError, match="cairia para CCC"):
        issue(sim, company, D(10_000))
    monkeypatch.setattr(company_debt, "company_grade", lambda **_: CreditGrade.CCC)
    block = book(sim).debt.view(company).issue_block
    assert "está com nota CCC" in required(block)
    with pytest.raises(UnprocessableEntityError, match="está com nota CCC"):
        issue(sim, company, D(10_000))

    assert book(sim).debt.view(company).issuances == []


def test_the_grade_of_the_second_issuance_counts_the_first(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(20_000))
    assert offer_of(sim, beto, company).grade is CreditGrade.A
    buy(sim, beto, company, D(20_000))
    next_month(sim)

    preview = book(sim).debt.preview(company, D(20_000))
    issue(sim, company, D(20_000))

    assert preview.grade_after is CreditGrade.BBB
    second = offer_of(sim, beto, company)
    assert second.grade is CreditGrade.BBB
    assert second.spread == preview.spread


def test_buying_and_reselling_leaves_the_debt_and_gains_nothing(room: Room):
    sim, ana, beto, carla = room
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(30_000))
    buy(sim, carla, company, D(10_000))
    raised = company_cash(sim, company)
    before = cash(sim, beto)

    uuid = buy(sim, beto, company, D(10_000))
    resell(sim, beto, uuid)

    assert cash(sim, beto) == before
    assert uuid not in sim.get_fixed_positions(beto.client_id)
    assert debt_of(sim, company) == D(20_000)
    assert company_cash(sim, company) == raised + D(10_000)


# =========================
# Juros e vencimento
# =========================


def test_the_interest_lowers_the_profit_and_raises_the_debt(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(50_000))
    buy(sim, beto, company, D(50_000))

    next_month(sim)

    [first] = months(company)
    owed = debt_of(sim, company)
    assert first.interest > 0
    assert abs(first.interest - (owed - D(50_000))) < CENT
    assert abs(book(sim).state(company).equity - CAPITAL - first.profit) < CENT

    next_month(sim)

    second = months(company)[-1]
    assert abs(second.interest - (debt_of(sim, company) - owed)) < CENT


def test_the_maturity_pays_the_wallets_and_the_outside_market(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, carla = room
    company = found(sim, ana, CAPITAL)
    mid_month(sim)
    issue(sim, company, D(20_000), term_months=1)
    uuid = buy(sim, beto, company, D(10_000))
    resell(sim, carla, buy(sim, carla, company, D(10_000)))
    eve_of(sim, maturity_of(sim, beto, uuid))
    owed = debt_of(sim, company)
    before = company_cash(sim, company), cash(sim, beto)
    paid = cash_moves(sim, monkeypatch, CashflowEventType.COMPANY_DEBT_PAID)

    sim.next_tick()

    market, wallet = sorted(paid)
    assert abs(market - wallet) <= CENT
    assert -sum(paid) > owed
    assert company_cash(sim, company) == before[0] + sum(paid)
    assert D(10_000) < cash(sim, beto) - before[1] <= -wallet
    assert uuid not in sim.get_fixed_positions(beto.client_id)
    assert debt_of(sim, company) == 0


def test_a_maturity_without_cash_for_all_breaks_before_paying_anyone(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, carla = room
    company = found(sim, ana, CAPITAL)
    mid_month(sim)
    issue(sim, company, D(20_000), term_months=1)
    uuid = buy(sim, beto, company, D(10_000))
    buy(sim, carla, company, D(10_000))
    eve_of(sim, maturity_of(sim, beto, uuid))
    # O caixa paga um credor, e não os dois
    set_cash(sim, company, D(12_000))
    before = cash(sim, beto), cash(sim, carla)
    paid = cash_moves(sim, monkeypatch, CashflowEventType.COMPANY_DEBT_PAID)

    sim.next_tick()

    received = cash(sim, beto) - before[0]
    assert 0 < received < D(10_000)
    assert cash(sim, carla) - before[1] == received
    [claim] = sim.get_debentures(beto.client_id).claims
    assert (claim.paid, claim.cash_offer) == (received, None)
    assert claim.owed > D(10_000)
    assert -sum(paid) < 2 * claim.owed
    assert company.ticker not in book(sim).market.ventures
    assert company_cash(sim, company) == 0


# =========================
# Quebra
# =========================


def test_who_holds_ten_thousand_of_a_hundred_thousand_gets_four(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, carla = room
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(100_000))
    buy(sim, beto, company, D(10_000))
    resell(sim, carla, buy(sim, carla, company, D(90_000)))
    assert debt_of(sim, company) == D(100_000)
    set_cash_after_liquidation(sim, company, D(40_000))
    before = cash(sim, ana), cash(sim, beto), cash(sim, carla)
    sent = record_events(monkeypatch)
    paid = cash_moves(sim, monkeypatch, CashflowEventType.COMPANY_DEBT_PAID)

    break_now(sim, company)

    assert cash(sim, beto) - before[1] == D("4000.00")
    assert (cash(sim, ana), cash(sim, carla)) == (before[0], before[2])
    # O que o mercado de fora recebe sai da sala
    assert paid == [D(-40_000)]
    assert company_cash(sim, company) == 0
    [claim] = sim.get_debentures(beto.client_id).claims
    assert (claim.owed, claim.paid) == (D(10_000), D(4000))
    assert claim.settles_on == sim._current_date
    # A sala lê o acerto inteiro, e não só a parte de cada credor
    settled = required(sim.get_companies(carla).companies[0].liquidation)
    assert (settled.owed, settled.paid) == (D(100_000), D(40_000))
    assert settled.cash + settled.proceeds == D(40_000)
    [(_, payload, to)] = [e for e in sent if e[0] == "debenture_default"]
    assert to == beto.client_id
    assert (D(payload["owed"]), D(payload["received"])) == (D(10_000), D(4000))
    assert payload["cash_offer"] is None


def test_a_bankruptcy_with_money_left_pays_the_creditors_in_full(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(100_000))
    buy(sim, beto, company, D(10_000))
    set_cash_after_liquidation(sim, company, D(150_000))
    before = cash(sim, ana), cash(sim, beto)
    paid = cash_moves(sim, monkeypatch, CashflowEventType.COMPANY_DEBT_PAID)

    break_now(sim, company)

    assert cash(sim, beto) - before[1] == D(10_000)
    assert paid == [D(-10_000)]
    assert cash(sim, ana) > before[0]
    assert company_cash(sim, company) == 0


def test_a_company_below_zero_breaks_at_the_close_and_pays_the_creditors(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    mid_month(sim)
    issue(sim, company, D(100_000))
    buy(sim, beto, company, D(100_000))
    # A liquidação junta menos do que a empresa deve
    set_cash_after_liquidation(sim, company, D(40_000))
    book(sim).market.publish_balances(company)
    before = cash(sim, ana), cash(sim, beto)
    month = sim._current_date.month

    sim.next_tick()

    assert sim._current_date.month == month
    assert book(sim).of_client(ana.client_id) is None
    [claim] = sim.get_debentures(beto.client_id).claims
    assert claim.owed > D(100_000)
    assert claim.paid == D(40_000)
    assert cash(sim, beto) - before[1] == D(40_000)
    assert cash(sim, ana) == before[0]
    assert company_cash(sim, company) == 0


def test_the_creditor_paid_in_full_sees_the_tax_apart_from_what_was_received(
    room: Room,
):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(100_000))
    buy(sim, beto, company, D(100_000))
    for _session in range(10):
        sim.next_tick()
    set_cash_after_liquidation(sim, company, D(150_000))
    before = cash(sim, beto)

    break_now(sim, company)

    [claim] = sim.get_debentures(beto.client_id).claims
    paid, tax = required(claim.paid), required(claim.tax)
    # Tudo o que ela devia saiu, e o IR ficou com uma parte do rendimento
    assert claim.owed > D(100_000)
    assert 0 < tax < claim.owed - D(100_000)
    assert abs(paid + tax - claim.owed) <= 2 * CENT
    assert abs(cash(sim, beto) - before - paid) <= CENT


# =========================
# O vencimento à vista: o aviso, a recompra e a conquista
# =========================


def sold_one_month(sim: Simulation, company: Company, lender: PlayerDTO) -> UUID:
    """Uma emissão de um mês, vendida inteira no meio do mês."""
    mid_month(sim)
    issue(sim, company, D(20_000), term_months=1)
    return buy(sim, lender, company, D(20_000))


def test_the_debt_tab_shows_the_next_maturity_and_what_the_cash_misses(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    assert book(sim).debt.view(company).next_maturity is None

    uuid = sold_one_month(sim, company, beto)

    maturity = required(book(sim).debt.view(company).next_maturity)
    assert maturity.on == maturity_of(sim, beto, uuid)
    # O que captou e o juro de cerca de um mês
    assert D(20_000) < maturity.amount < D(20_400)
    assert maturity.shortfall == 0
    assert maturity.cash == company_cash(sim, company).quantize(CENT, "ROUND_DOWN")
    assert maturity.before_revenue is False

    set_cash(sim, company, D(5_000))
    maturity = required(book(sim).debt.view(company).next_maturity)
    assert maturity.shortfall == maturity.amount - D(5_000)

    # O valor do aviso é o que a empresa paga no dia, com o CDI parado
    set_cash(sim, company, D(50_000))
    eve_of(sim, maturity.on)
    before = company_cash(sim, company)
    sim.next_tick()
    assert abs(before - company_cash(sim, company) - maturity.amount) <= D(5)
    assert book(sim).debt.view(company).next_maturity is None


def test_the_maturity_on_the_first_session_of_the_month_comes_before_the_revenue(
    room: Room,
):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    last_session(sim)
    issue(sim, company, D(20_000), term_months=1)
    buy(sim, beto, company, D(20_000))
    # O vencimento cai no último dia de um mês sem pregão nele ou no primeiro pregão do outro
    maturity = required(book(sim).debt.view(company).next_maturity)

    assert maturity.before_revenue is (
        subtract_business_days(maturity.on, 1).month != maturity.on.month
    )


def test_the_buyback_keeps_the_cash_for_the_debenture_before_the_next_close(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    sold_one_month(sim, company, beto)
    # No mês seguinte, o vencimento cai antes do próximo fechamento
    next_month(sim)
    due = required(book(sim).debt.view(company).next_maturity).amount
    room_with = book(sim).buyback_room(company)
    with monkeypatch.context() as patch:
        patch.setattr(book(sim).debt, "due_by", lambda *_: D(0))
        room_without = book(sim).buyback_room(company)
    assert room_without - room_with == due

    # Com o caixa todo comprometido, a recompra não gasta nada, e o vencimento é pago
    set_cash(sim, company, company_cash(sim, company) - room_with)
    assert book(sim).buyback_room(company) == 0
    block = required(book(sim).buyback_cost_block(company, D(1)))
    assert block.endswith("e a debênture que vence até lá")
    eve_of(sim, required(book(sim).debt.view(company).next_maturity).on)
    sim.next_tick()

    assert TICKER in book(sim).market.ventures
    assert debt_of(sim, company) == 0


def test_paying_at_maturity_gives_the_good_payer_mark(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    uuid = sold_one_month(sim, company, beto)
    eve_of(sim, maturity_of(sim, beto, uuid))
    assert not sim._company_facts(ana.id).paid_debenture_at_maturity

    sim.next_tick()

    assert sim._company_facts(ana.id).paid_debenture_at_maturity
    assert not sim._company_facts(beto.id).paid_debenture_at_maturity
    next_month(sim)
    assert AchievementCode.GOOD_PAYER in unlocked(ana)


def test_breaking_at_maturity_gives_no_good_payer_mark(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    uuid = sold_one_month(sim, company, beto)
    eve_of(sim, maturity_of(sim, beto, uuid))
    set_cash(sim, company, D(1_000))

    sim.next_tick()

    assert company.ticker not in book(sim).market.ventures
    assert not sim._company_facts(ana.id).paid_debenture_at_maturity
    next_month(sim)
    assert AchievementCode.GOOD_PAYER not in unlocked(ana)


def test_an_issuance_that_sold_nothing_gives_no_mark(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, _, _ = room
    company = found(sim, ana, CAPITAL)
    # Os investidores de fora da sala também não compram
    monkeypatch.setattr(
        book(sim)._investor_pool,
        "lend",
        lambda _, wanted: [QuotaGrant(D(0))] * len(wanted),
    )
    mid_month(sim)
    issue(sim, company, D(20_000), term_months=1)
    run_to(sim, sim._current_date + timedelta(days=45))

    assert not sim._company_facts(ana.id).paid_debenture_at_maturity


def unlocked(player: PlayerDTO) -> set[AchievementCode]:
    EventManager.flush()
    return repository.achievements.unlocked_codes(required(player.user_id))


# =========================
# Retomada
# =========================


def play_debt(host: str, other: str, third: str, *, reopen: bool) -> tuple[Any, ...]:
    """Uma emissão com um título em carteira e outro no mercado, até depois do vencimento;
    com `reopen`, a partida fecha e abre no meio do caminho."""
    sim, ana, beto, _ = open_room(host, other, third)
    company = found(sim, ana, CAPITAL)
    mid_month(sim)
    issue(sim, company, D(30_000), term_months=3)
    buy(sim, beto, company, D(10_000))
    next_month(sim)
    if reopen:
        sim = resume(sim)
        company = book(sim).market.ventures[company.ticker]
    run_to(sim, date(2004, 5, 3))
    midway = (debt_of(sim, company), company.terms.state.grade)
    run_to(sim, date(2004, 8, 2))
    return (
        midway,
        debt_of(sim, company),
        months(company),
        book(sim).state(company).cash,
        company.nav,
        cash(sim, ana_user(sim, other)),
    )


def test_a_saved_match_reopens_with_the_same_debt(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    straight = play_debt("Ana", "Beto", "Carla", reopen=False)
    # A sala esvazia para a segunda partida
    for room_state in (
        "_active_players",
        "_colors",
        "_saved_colors",
        "_professions",
        "_saved_professions",
    ):
        monkeypatch.setattr(UserManager, room_state, {})
    resumed = play_debt("Bia", "Caio", "Duda", reopen=True)

    assert straight[0][0] > D(10_000)
    assert straight[1] == 0
    assert resumed == straight


def test_resuming_before_the_issuance_undoes_it(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    sim.next_tick()
    day = sim._current_date
    sim.next_tick()
    issue(sim, company, D(20_000))
    buy(sim, beto, company, D(10_000))

    again = Simulation(sim.settings, day, random_seed=sim._random_seed)

    assert debt_of(again, company) == 0
    assert all(
        i.company_id is None for i in repository.debenture.issuances(sim.settings.id)
    )


def test_resuming_before_the_bankruptcy_undoes_the_payment(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(20_000))
    buy(sim, beto, company, D(10_000))
    day = sim._current_date
    sim.next_tick()
    break_now(sim, company)
    assert sim.get_debentures(beto.client_id).claims

    Simulation(sim.settings, day, random_seed=sim._random_seed)

    assert repository.debenture.claims(sim.settings.id) == []
    [issuance] = [
        i
        for i in repository.debenture.issuances(sim.settings.id)
        if i.company_id is not None
    ]
    assert issuance.defaulted_on is None
    assert issuance.sales == {day: D(10_000)}


# =========================
# Rotas
# =========================


def test_only_the_owner_reads_previews_and_issues(room: Room):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    path = f"/api/companies/{company.terms.id}"
    api = client_of(sim)
    request = {"volume": "20000", "term_months": 24}

    preview = api(ana).get(f"{path}/debt/preview", params=request)
    created = api(ana).post(f"{path}/debentures", json=request)

    assert preview.status_code == 200
    assert preview.json()["grade_after"] == "A"
    assert created.status_code == 201
    [issuance] = created.json()["issuances"]
    assert (D(issuance["volume"]), D(issuance["sold"])) == (20_000, 0)
    assert api(ana).get(f"{path}/debt").json() == created.json()
    assert api(ana).post(f"{path}/debentures", json=request).status_code == 409
    for response in (
        api(beto).get(f"{path}/debt"),
        api(beto).get(f"{path}/debt/preview", params=request),
        api(beto).post(f"{path}/debentures", json=request),
    ):
        assert response.status_code in (403, 404)
