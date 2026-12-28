"""Os contratos de fornecimento entre empresas na partida real: proposta, aceite, entrega,
multas, rompimento, quebra, retomada, pendências, rotas e avisos."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from backend.core import repository
from backend.core.dto.company import SupplyContractRequest
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    CashflowEventType,
    CompanySector,
    PendingType,
    SupplyContractStatus,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.realtime_broker_manager import RealtimeBrokerManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.features.companies import supply
from backend.features.companies.book import Company
from backend.features.companies.market import material_ratio
from backend.features.companies.rules import CONTRACT_MONTHS
from backend.features.simulation.simulation import Simulation
from tests.test_bank_routes import _Radio
from tests.test_companies import (
    ana_user,
    book,
    cash_of,
    client_of,
    last_session,
    months,
    next_month,
    open_room,
    resume,
    set_cash,
)
from tests.test_simulation_loader import started  # noqa: F401

SUPPLIER = "FABR3"
BUYER = "LOJA3"
# Nenhum cliente do mercado aberto paga isto: a indústria só vende pelo contrato
NO_MARKET = Decimal(10**6)
UNITS = 10

type Pair = tuple[Simulation, PlayerDTO, PlayerDTO, Company, Company]


def open_pair(host: str = "Ana", other: str = "Beto") -> Pair:
    """A indústria do anfitrião e a loja do outro jogador. A indústria não vende no mercado
    nem produz, e a loja não produz: o dinheiro de cada mês é o do contrato e o da folha."""
    sim, ana, beto = open_room(host, other)
    supplier = found(sim, ana, SUPPLIER, CompanySector.INDUSTRY)
    buyer = found(sim, beto, BUYER, CompanySector.RETAIL)
    set_plan(supplier, price=NO_MARKET, production=0)
    set_plan(buyer, production=0, quality_budget=Decimal(0))
    return sim, ana, beto, supplier, buyer


@pytest.fixture
def pair(started) -> Pair:  # noqa: F811
    return open_pair()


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


def set_plan(company: Company, **changes: object) -> None:
    """Troca o plano em vigor, sem esperar o mês seguinte."""
    company.terms = company.terms.model_copy(
        update={"plan": company.terms.plan.model_copy(update=changes)}
    )


def price_of(sim: Simulation) -> Decimal:
    return supply.market_price(book(sim).economy(sim._current_date))


def propose(
    sim: Simulation,
    who: PlayerDTO,
    company: Company,
    partner: Company,
    units: int = UNITS,
    price: Decimal | None = None,
) -> int:
    request = SupplyContractRequest(
        partner_id=partner.terms.id,
        price=price_of(sim) if price is None else price,
        units_per_month=units,
    )
    answer = sim.propose_supply_contract(who, company.terms.id, request)
    return answer.contracts[-1].contract_id


def sign(pair: Pair, units: int = UNITS) -> int:
    """A indústria propõe e a loja aceita."""
    sim, ana, beto, supplier, buyer = pair
    contract_id = propose(sim, ana, supplier, buyer, units)
    sim.accept_supply_contract(beto, buyer.terms.id, contract_id)
    return contract_id


def contract_of(sim: Simulation, company: Company, contract_id: int):
    return book(sim).contracts.find(company.terms.id, contract_id)


def flow(sim: Simulation, company: Company, kind: CashflowEventType) -> Decimal:
    """Quanto a conta da empresa somou em lançamentos de `kind`."""
    EventManager.flush()
    return sum(
        (
            event.amount
            for event in repository.event.get_cashflow_events(
                sim.settings.id, company.terms.player_id
            )
            if event.event_type == kind
        ),
        Decimal(0),
    )


def pending_of(sim: Simulation, who: PlayerDTO) -> list[PendingType]:
    return [item.type for item in sim.get_pending(who)]


# =========================
# Entrega e multa de entrega
# =========================


def test_the_contract_delivers_for_six_months_from_the_next_month(pair: Pair):
    sim, _, _, supplier, buyer = pair
    set_plan(supplier, production=UNITS)
    price = price_of(sim)
    contract_id = sign(pair)
    record = contract_of(sim, buyer, contract_id)
    assert record.status is SupplyContractStatus.ACTIVE
    assert record.starts_on is not None and record.starts_on.day == 1
    assert record.starts_on > sim._current_date

    next_month(sim)

    # O mês do aceite fecha sem entrega: o que a indústria produziu nele fica no estoque
    assert flow(sim, buyer, CashflowEventType.COMPANY_MATERIAL) == 0
    assert months(supplier)[-1].sold == 0

    for delivery in range(1, CONTRACT_MONTHS + 1):
        next_month(sim)
        [seen] = sim.get_company_contracts(
            ana_user(sim, "Beto"), buyer.terms.id
        ).contracts
        assert seen.months_left == CONTRACT_MONTHS - delivery
        paid = delivery * UNITS * price
        assert flow(sim, buyer, CashflowEventType.COMPANY_MATERIAL) == paid
        assert flow(sim, supplier, CashflowEventType.COMPANY_REVENUE) == paid
        month = months(supplier)[-1]
        assert (month.sold, month.revenue) == (UNITS, UNITS * price)
        # A fatia é só a do mercado aberto
        assert month.market_share == 0

    assert contract_of(sim, buyer, contract_id).status is SupplyContractStatus.FINISHED
    next_month(sim)
    assert flow(sim, buyer, CashflowEventType.COMPANY_MATERIAL) == (
        CONTRACT_MONTHS * UNITS * price
    )


def test_the_buyer_spends_the_material_of_the_month_and_keeps_the_rest(pair: Pair):
    sim, _, _, supplier, buyer = pair
    sign(pair, units=50)
    next_month(sim)
    set_plan(supplier, production=50)
    set_plan(buyer, production=10)
    ratio = material_ratio(CompanySector.RETAIL)

    next_month(sim)

    assert months(buyer)[-1].produced == 10
    left = book(sim).state(buyer).material_units
    assert left == pytest.approx(50 - 10 * ratio)

    paid = flow(sim, buyer, CashflowEventType.COMPANY_MATERIAL)
    set_plan(supplier, production=0)

    next_month(sim)

    # Sem entrega nova, a produção do mês sai da sobra
    assert flow(sim, buyer, CashflowEventType.COMPANY_MATERIAL) == paid
    assert book(sim).state(buyer).material_units == pytest.approx(left - 10 * ratio)


def test_what_is_not_delivered_pays_the_fine_to_the_buyer(pair: Pair):
    sim, _, _, supplier, buyer = pair
    price = price_of(sim)
    sign(pair)
    next_month(sim)

    next_month(sim)

    fine = UNITS * price * Decimal("0.2")
    assert flow(sim, supplier, CashflowEventType.COMPANY_FINE_PAID) == fine
    assert flow(sim, buyer, CashflowEventType.COMPANY_FINE_RECEIVED) == fine
    assert months(supplier)[-1].fines == fine
    assert months(buyer)[-1].fines == -fine
    assert flow(sim, buyer, CashflowEventType.COMPANY_MATERIAL) == 0


def test_the_oldest_contract_is_delivered_first(pair: Pair):
    sim, _, _, supplier, buyer = pair
    price = price_of(sim)
    sign(pair, units=8)
    sign(pair, units=8)
    next_month(sim)
    set_plan(supplier, production=10)

    next_month(sim)

    assert flow(sim, buyer, CashflowEventType.COMPANY_MATERIAL) == 10 * price
    # Só o mais novo ficou devendo: 6 das 8 unidades dele
    assert months(supplier)[-1].fines == 6 * price * Decimal("0.2")


def test_the_preview_counts_the_deliveries(pair: Pair):
    sim, ana, _, supplier, _ = pair
    set_plan(supplier, production=UNITS)
    price = price_of(sim)
    sign(pair)
    plan = supplier.terms.plan

    before = sim.preview_company_plan(ana, supplier.terms.id, plan)
    next_month(sim)
    after = sim.preview_company_plan(ana, supplier.terms.id, plan)

    assert before.revenue == 0
    assert (after.sold, after.revenue) == (UNITS, UNITS * price)


# =========================
# Rompimento e quebra
# =========================


@pytest.mark.parametrize("delivered", [0, 1])
def test_breaking_pays_the_fine_of_what_is_left_to_the_other_side(
    pair: Pair, delivered: int
):
    sim, _, beto, supplier, buyer = pair
    set_plan(supplier, production=UNITS)
    price = price_of(sim)
    contract_id = sign(pair)
    for _ in range(2 * delivered):
        next_month(sim)
    fine = (CONTRACT_MONTHS - delivered) * UNITS * price * Decimal("0.2")
    cash = cash_of(sim, supplier), cash_of(sim, buyer)

    [seen] = sim.break_supply_contract(beto, buyer.terms.id, contract_id).contracts

    assert seen.status is SupplyContractStatus.BROKEN
    assert cash_of(sim, buyer) == cash[1] - fine
    assert cash_of(sim, supplier) == cash[0] + fine
    assert flow(sim, buyer, CashflowEventType.COMPANY_FINE_PAID) == fine
    assert flow(sim, supplier, CashflowEventType.COMPANY_FINE_RECEIVED) == fine

    next_month(sim)

    # A multa entra no lucro dos dois lados e não se paga de novo no fechamento
    assert months(buyer)[-1].fines == fine
    assert months(supplier)[-1].fines == -fine
    assert flow(sim, buyer, CashflowEventType.COMPANY_FINE_PAID) == fine
    assert flow(sim, supplier, CashflowEventType.COMPANY_FINE_RECEIVED) == fine


def test_breaking_without_the_cash_for_the_fine_is_refused(pair: Pair):
    sim, _, beto, supplier, buyer = pair
    contract_id = sign(pair)
    fine = CONTRACT_MONTHS * UNITS * price_of(sim) * Decimal("0.2")
    set_cash(sim, buyer, fine - Decimal("0.01"))

    with pytest.raises(UnprocessableEntityError, match="não paga a multa, de R\\$"):
        sim.break_supply_contract(beto, buyer.terms.id, contract_id)

    assert contract_of(sim, buyer, contract_id).status is SupplyContractStatus.ACTIVE
    assert flow(sim, supplier, CashflowEventType.COMPANY_FINE_RECEIVED) == 0


def test_the_buyer_short_of_cash_takes_what_it_pays_and_the_fine_goes_to_the_supplier(
    pair: Pair,
):
    sim, _, _, supplier, buyer = pair
    set_plan(supplier, production=UNITS)
    price = price_of(sim)
    contract_id = sign(pair)
    next_month(sim)
    last_session(sim)
    set_cash(sim, buyer, 6 * price)

    next_month(sim)

    # Cinco unidades e os 20% das outras cinco gastam o caixa de seis
    fine = 5 * price * Decimal("0.2")
    assert flow(sim, buyer, CashflowEventType.COMPANY_MATERIAL) == 5 * price
    assert flow(sim, buyer, CashflowEventType.COMPANY_FINE_PAID) == fine
    assert flow(sim, supplier, CashflowEventType.COMPANY_REVENUE) == 5 * price
    assert flow(sim, supplier, CashflowEventType.COMPANY_FINE_RECEIVED) == fine
    assert (months(buyer)[-1].fines, months(supplier)[-1].fines) == (fine, -fine)
    # As cinco que ficaram e as dez do mês antes de o contrato começar
    assert book(sim).state(supplier).stock_units == 15
    assert contract_of(sim, supplier, contract_id) is not None


def test_the_buyer_without_cash_for_the_fine_breaks_and_pays_only_what_it_has(
    pair: Pair,
):
    sim, ana, _, supplier, buyer = pair
    set_plan(supplier, production=UNITS)
    price = price_of(sim)
    contract_id = sign(pair)
    waiting = propose(sim, ana, supplier, buyer)
    next_month(sim)
    again = propose(sim, ana, supplier, buyer)
    last_session(sim)
    # A multa das dez unidades vale duas, e o caixa tem uma
    set_cash(sim, buyer, price)

    next_month(sim)

    assert BUYER not in book(sim).market.ventures
    assert flow(sim, supplier, CashflowEventType.COMPANY_REVENUE) == 0
    assert flow(sim, buyer, CashflowEventType.COMPANY_MATERIAL) == 0
    assert flow(sim, buyer, CashflowEventType.COMPANY_FINE_PAID) == price
    assert flow(sim, supplier, CashflowEventType.COMPANY_FINE_RECEIVED) == price
    statuses = [contract_of(sim, supplier, i).status for i in (contract_id, again)]
    assert statuses == [SupplyContractStatus.BROKEN, SupplyContractStatus.REFUSED]
    assert contract_of(sim, supplier, waiting).status is SupplyContractStatus.REFUSED
    [closed, *_] = sim.get_company_contracts(ana, supplier.terms.id).contracts
    assert (closed.buyer.owner_nickname, closed.months_left) == ("Beto", 0)
    assert sim.get_company_contracts(ana, supplier.terms.id).partners == []


def test_the_supplier_that_breaks_pays_no_fine(pair: Pair):
    """A multa de entrega que o caixa não paga quebra o fornecedor, e o contrato acaba sem
    ela: a indústria vai à liquidação, e a loja paga o que chegou e não recebe multa."""
    sim, _, _, supplier, buyer = pair
    contract_id = sign(pair, units=100_000)
    next_month(sim)
    set_plan(supplier, production=UNITS)
    price = contract_of(sim, buyer, contract_id).price

    next_month(sim)

    assert flow(sim, supplier, CashflowEventType.COMPANY_REVENUE) == UNITS * price
    assert flow(sim, buyer, CashflowEventType.COMPANY_MATERIAL) == UNITS * price
    assert SUPPLIER not in book(sim).market.ventures
    assert months(supplier)[-1].fines == 0
    assert months(buyer)[-1].fines == 0
    assert flow(sim, supplier, CashflowEventType.COMPANY_FINE_PAID) == 0
    assert flow(sim, buyer, CashflowEventType.COMPANY_FINE_RECEIVED) == 0
    assert contract_of(sim, buyer, contract_id).status is SupplyContractStatus.BROKEN


# =========================
# Proposta
# =========================


def test_the_price_out_of_the_band_is_refused_on_the_proposal_and_on_the_accept(
    pair: Pair, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, supplier, buyer = pair
    low, high = supply.price_band(book(sim).economy(sim._current_date))
    for price in (low - Decimal("0.01"), high + Decimal("0.01")):
        with pytest.raises(UnprocessableEntityError, match="preço do contrato"):
            propose(sim, ana, supplier, buyer, price=price)
    contract_id = propose(sim, ana, supplier, buyer, price=high)

    monkeypatch.setattr(supply, "market_price", lambda _economy: high * 2)
    with pytest.raises(UnprocessableEntityError, match="preço do contrato"):
        sim.accept_supply_contract(beto, buyer.terms.id, contract_id)

    assert contract_of(sim, buyer, contract_id).status is SupplyContractStatus.PROPOSED


def test_only_the_industry_supplies_the_buyers(pair: Pair):
    sim, ana, _, supplier, buyer = pair

    with pytest.raises(UnprocessableEntityError, match="Só a indústria fornece"):
        propose(sim, ana, supplier, supplier)
    # Qualquer das pontas propõe
    contract_id = propose(sim, ana_user(sim, "Beto"), buyer, supplier)

    record = contract_of(sim, buyer, contract_id)
    assert (record.supplier_id, record.buyer_id, record.proposed_by_id) == (
        supplier.terms.id,
        buyer.terms.id,
        buyer.terms.id,
    )


def test_the_proposal_waits_in_the_pendings_until_the_answer(pair: Pair):
    sim, ana, beto, supplier, buyer = pair
    contract_id = propose(sim, ana, supplier, buyer)

    assert PendingType.SUPPLY_PROPOSAL not in pending_of(sim, ana)
    [item] = [i for i in sim.get_pending(beto) if i.type is PendingType.SUPPLY_PROPOSAL]
    assert item.key == f"SUPPLY_PROPOSAL:{buyer.terms.id}:{contract_id}"
    with pytest.raises(ConflictError, match="outra ponta"):
        sim.accept_supply_contract(ana, supplier.terms.id, contract_id)

    sim.refuse_supply_contract(beto, buyer.terms.id, contract_id)

    assert PendingType.SUPPLY_PROPOSAL not in pending_of(sim, beto)
    with pytest.raises(ConflictError, match="já foi respondida"):
        sim.accept_supply_contract(beto, buyer.terms.id, contract_id)


def test_the_proposal_without_answer_is_refused_on_the_turn_of_the_month(pair: Pair):
    sim, ana, beto, supplier, buyer = pair
    contract_id = propose(sim, ana, supplier, buyer)
    last_session(sim)
    assert contract_of(sim, buyer, contract_id).status is SupplyContractStatus.PROPOSED

    next_month(sim)

    record = contract_of(sim, buyer, contract_id)
    assert (record.status, record.closed_on) == (
        SupplyContractStatus.REFUSED,
        sim._current_date,
    )
    assert PendingType.SUPPLY_PROPOSAL not in pending_of(sim, beto)


# =========================
# Retomada
# =========================


def play_contract(host: str, other: str, *, reopen: bool) -> tuple[Any, ...]:
    """Um contrato entregue em parte, outro rompido e uma proposta à espera; com `reopen`,
    a partida fecha e abre no meio do prazo."""
    pair = open_pair(host, other)
    sim, ana, beto, supplier, buyer = pair
    set_plan(supplier, production=UNITS)
    set_plan(buyer, production=5)
    sign(pair)
    short = sign(pair)
    next_month(sim)
    next_month(sim)
    sim.break_supply_contract(beto, buyer.terms.id, short)
    propose(sim, ana, supplier, buyer)
    if reopen:
        sim = resume(sim)
        supplier = book(sim).market.ventures[SUPPLIER]
        buyer = book(sim).market.ventures[BUYER]
    for _ in range(CONTRACT_MONTHS):
        next_month(sim)
    result = (
        [
            (
                r.status,
                r.price,
                r.units_per_month,
                r.proposed_on,
                r.starts_on,
                r.ends_on,
                r.closed_on,
            )
            for r in book(sim).contracts.of_company(buyer.terms.id)
        ],
        *(
            (
                months(company),
                company.terms.state.model_dump(exclude={"book_values"}),
                book(sim).state(company).cash,
            )
            for company in (supplier, buyer)
        ),
    )
    SimulationManager.clear_simulation()
    return result


def test_resuming_in_the_middle_of_a_contract_gives_the_same_result(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    straight = play_contract("Ana", "Beto", reopen=False)
    # A sala esvazia para a segunda partida
    for room_state in (
        "_active_players",
        "_colors",
        "_saved_colors",
        "_professions",
        "_saved_professions",
    ):
        monkeypatch.setattr(UserManager, room_state, {})
    resumed = play_contract("Bia", "Caio", reopen=True)

    assert [c[0] for c in straight[0]] == [
        SupplyContractStatus.FINISHED,
        SupplyContractStatus.BROKEN,
        SupplyContractStatus.REFUSED,
    ]
    assert resumed == straight


# =========================
# Rotas e avisos
# =========================


def test_only_the_owner_sees_and_signs_the_contracts(pair: Pair):
    sim, ana, beto, supplier, buyer = pair
    api = client_of(sim)
    path = f"/api/companies/{supplier.terms.id}/contracts"
    body = {
        "partner_id": buyer.terms.id,
        "price": str(price_of(sim)),
        "units_per_month": UNITS,
    }

    proposed = api(ana).post(path, json=body)

    assert proposed.status_code == 201
    [contract] = proposed.json()["contracts"]
    assert contract["proposed_by_me"] is True
    assert contract["starts_on"] is None
    assert contract["months_left"] == CONTRACT_MONTHS
    assert Decimal(contract["break_fine"]) == 0
    seen = api(ana).get(path).json()
    assert [p["owner_nickname"] for p in seen["partners"]] == ["Beto"]
    assert Decimal(seen["min_price"]) < Decimal(seen["market_price"])
    assert Decimal(seen["max_price"]) > Decimal(seen["market_price"])
    # O fornecedor do computador cobra mais que o preço médio da indústria
    assert Decimal(seen["computer_price"]) > Decimal(seen["market_price"])
    one = f"{path}/{contract['contract_id']}"
    for response in (
        api(beto).get(path),
        api(beto).post(path, json=body),
        api(beto).post(f"{one}/accept"),
        api(beto).post(f"{one}/refuse"),
        api(beto).post(f"{one}/break"),
    ):
        assert response.status_code == 403
    assert api(ana).post(f"{path}/999999/refuse").status_code == 404
    assert api(ana).post(f"{one}/break").status_code == 409

    # Quem propôs retira pela rota de recusar
    withdrawn = api(ana).post(f"{one}/refuse")

    assert withdrawn.json()["contracts"][0]["status"] == "REFUSED"


def test_the_governing_owner_does_not_propose_accept_or_break(
    pair: Pair, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, supplier, buyer = pair
    signed = sign(pair)
    waiting = propose(sim, ana, supplier, buyer)
    monkeypatch.setattr(sim, "_manager_frozen_until", lambda _: date(2004, 12, 31))

    for attempt in (
        lambda: propose(sim, beto, buyer, supplier),
        lambda: sim.accept_supply_contract(beto, buyer.terms.id, waiting),
        lambda: sim.break_supply_contract(beto, buyer.terms.id, signed),
    ):
        with pytest.raises(ConflictError, match="automático"):
            attempt()


def test_the_contracts_notice_reaches_both_sides(
    pair: Pair, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, supplier, buyer = pair
    radio = _Radio()
    monkeypatch.setattr(RealtimeBrokerManager, "get_broker", lambda: radio)
    events = {
        ana.client_id: f"company_contracts_update:{supplier.terms.id}",
        beto.client_id: f"company_contracts_update:{buyer.terms.id}",
    }
    radio.listen(events[ana.client_id], ana, beto)
    radio.listen(events[beto.client_id], ana, beto)
    radio.listen("pending_update", beto)

    contract_id = propose(sim, ana, supplier, buyer)

    for client_id, event in events.items():
        [(payload, to)] = radio.received(event)
        assert to == client_id
        assert payload["contracts"][0]["contract_id"] == contract_id
    [(pending, _)] = radio.received("pending_update")
    assert [i["type"] for i in pending["items"]] == ["SUPPLY_PROPOSAL"]
