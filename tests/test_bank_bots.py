"""Os bots banqueiros na partida: quem funda e quando, as decisões da virada do mês e as
travas da compra de título de banco pelos bots."""

from __future__ import annotations

import random
from collections.abc import Sequence
from datetime import date
from decimal import Decimal

import pytest
from pydantic import BaseModel

from backend.core import repository
from backend.core.dto.bank import BankPayoutRequest
from backend.core.dto.fund import (
    FundAssemblyConveneRequest,
    FundIssuanceSubscriptionRequest,
)
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    BankProduct,
    OrderAction,
    PlayerKind,
    RateIndexType,
    StrategyAction,
)
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import required
from backend.features.banks import bots as bot_banks
from backend.features.banks.balance import BankBalance
from backend.features.banks.book import Bank, BankBook, default_plan
from backend.features.banks.rules import BANKER_STYLES, BOT_ISSUANCE_SHARE, FGC_LIMIT
from backend.features.debentures.bots import DebentureShelf
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.strategy.bot_desk import BotDesk
from backend.features.strategy.bots import resolve_bot
from backend.features.variable_income.entities.order import MarketOrder
from backend.features.ventures.issuance import LEFTOVER_SESSIONS, PREFERENCE_SESSIONS
from backend.features.ventures.offer import OFFER_SESSIONS
from tests.fakes import move_cash
from tests.test_bank_book import book, found
from tests.test_bank_estate import set_state
from tests.test_bank_shares import record_months
from tests.test_bots import person, room, rules  # noqa: F401
from tests.test_fund_simulation import empty_match
from tests.test_simulation_loader import started  # noqa: F401

# A sala começa com 10.000 por jogador: o capital mínimo é a metade
MINIMUM = Decimal(5000)
DAILY = BankProduct.DAILY_CDB
TERM = BankProduct.TERM_CDB


def bot_match(
    *bots: str, rule: int, host: str = "Ana"
) -> tuple[Simulation, PlayerDTO, list[PlayerDTO]]:
    sim, ana = empty_match(
        bots=bots,
        host=host,
        rules={"bank_enabled": True, "funds_enabled": False, "bot_banks": rule},
    )
    seats = [
        player
        for player in repository.player.participants(sim.settings.id)
        if player.kind == PlayerKind.BOT
    ]
    return sim, ana, seats


def run_to(sim: Simulation, month: int, day: int = 1) -> None:
    while sim._current_date < date(sim._current_date.year, month, day):
        sim.next_tick()


def bot_banks_of(sim: Simulation) -> list[Bank]:
    return list(book(sim).market.ventures.values())


def set_up_offer(sim: Simulation, bank: Bank, volume: Decimal) -> None:
    """Os dois CDBs à venda no teto da taxa, acima do que o mercado paga."""
    capture = {
        product: choice.model_copy(
            update={
                "enabled": product in (DAILY, TERM),
                "rate": {DAILY: Decimal("1.03"), TERM: Decimal("1.11")}.get(
                    product, choice.rate
                ),
                "monthly_volume": volume,
            }
        )
        for product, choice in default_plan().capture.items()
    }
    book(sim).change_capture(bank, capture)
    sim.next_tick()


def market_asset(sim: Simulation):
    """O CDB de 100% do CDI com liquidez diária, que está na vitrine todo mês."""
    return next(
        asset
        for asset in sim.get_fixed_assets()
        if asset.rate_index is RateIndexType.CDI
        and asset.daily_liquidity
        and asset.player_cap is None
    )


def desk_of(sim: Simulation) -> BotDesk:
    desk = sim._strategies.bot_desk
    assert desk is not None
    return desk


def trade(sim: Simulation, who: PlayerDTO, action: OrderAction, size: int) -> None:
    [bank] = bot_banks_of(sim)
    sim._engine.matching_engine.submit(
        MarketOrder(
            client_id=who.client_id,
            ticker=bank.ticker,
            size=Decimal(size),
            action=action,
            placed_on=sim._current_date,
        )
    )


def held(sim: Simulation, who: PlayerDTO, bank: Bank) -> Decimal:
    position = sim._engine.broker.get_positions(who.client_id).get(bank.ticker)
    return position.size if position else Decimal(0)


def amounts(parts: Sequence[tuple[object, Decimal]]) -> list[Decimal]:
    return [amount for _, amount in parts]


def test_without_the_rule_no_bot_founds_and_no_cash_is_held(started):  # noqa: F811
    sim, _, [bia] = bot_match("Bia", rule=0)

    run_to(sim, 5)

    assert not bot_banks_of(sim)
    assert sim._bot_bank_capital(bia.client_id) == 0
    assert sim._engine.get_cash(bia.client_id) == 10000


def test_the_room_with_one_bot_founds_one_bank_in_the_second_month(started):  # noqa: F811
    sim, _, [bia] = bot_match("Bia", rule=3)
    assert sim._bot_bank_capital(bia.client_id) == MINIMUM

    while sim._current_date.month == 3:
        assert not bot_banks_of(sim)
        sim.next_tick()

    [bank] = bot_banks_of(sim)
    assert bank.terms.founder_player_id == bia.id
    assert bank.terms.manager_player_id == bia.id
    assert (bank.terms.ticker, bank.terms.name) in bot_banks.BOT_BANK_NAMES
    assert sim._engine.get_cash(bia.client_id) == 10000 - MINIMUM
    assert sim._bot_bank_capital(bia.client_id) == 0
    assert bank.terms.plan.credit_adjustment == 0

    run_to(sim, 6)
    assert bot_banks_of(sim) == [bank]
    assert bank.terms.state.cells


@pytest.mark.parametrize("reopened", [False, True], ids=["direto", "reaberta no mês"])
def test_the_match_from_the_lobby_founds_in_its_second_month(room, reopened):  # noqa: F811
    person("Ana")
    UserManager.add_bot("Bia", resolve_bot("fixed_income", {"term": "daily"}))
    SimulationLoader.create(
        rules(starting_cash=Decimal(10000), bank_enabled=True, bot_banks=1)
    )
    sim = SimulationManager.get_active_simulation()
    first_month = sim._current_date.month
    if reopened:
        EventManager.flush()
        summary = required(repository.simulation.get_simulation(sim.settings.id))
        SimulationManager.clear_simulation()
        SimulationLoader.load(summary)
        sim = SimulationManager.get_active_simulation()
    [bia] = [
        player
        for player in repository.player.participants(sim.settings.id)
        if player.kind == PlayerKind.BOT
    ]

    while sim._current_date.month == first_month:
        assert not bot_banks_of(sim)
        assert sim._bot_bank_capital(bia.client_id) == MINIMUM
        assert sim._engine.get_cash(bia.client_id) >= MINIMUM
        sim.next_tick()

    [bank] = bot_banks_of(sim)
    assert bank.terms.founder_player_id == bia.id
    # A estratégia aplicou o que passa do capital guardado
    assert sim.get_fixed_positions(bia.client_id)


def test_the_bot_short_of_the_capital_waits_for_the_next_month(started):  # noqa: F811
    sim, _, [bia] = bot_match("Bia", rule=1)
    move_cash(sim._engine, bia.client_id, Decimal(-6000))

    run_to(sim, 4)
    assert not bot_banks_of(sim)

    move_cash(sim._engine, bia.client_id, Decimal(6000))
    sim.next_tick()
    assert not bot_banks_of(sim)
    run_to(sim, 5)
    assert len(bot_banks_of(sim)) == 1


def test_three_bots_found_three_banks_with_different_names(started):  # noqa: F811
    sim, _, seats = bot_match("Bia", "Caio", "Duda", "Edu", rule=3)

    run_to(sim, 4)

    banks = bot_banks_of(sim)
    assert len(banks) == 3
    assert len({bank.terms.name for bank in banks}) == 3
    assert {bank.terms.manager_player_id for bank in banks} <= {p.id for p in seats}


def test_the_broken_bot_bank_waits_before_the_next(started):  # noqa: F811
    sim, _, [bia] = bot_match("Bia", rule=1)
    run_to(sim, 4)
    [bank] = bot_banks_of(sim)
    # O caixa que o bot precisaria para fundar outro já está na mão dele
    move_cash(sim._engine, bia.client_id, Decimal(20000))

    move_cash(sim._engine, bank.account.client_id, Decimal(-5000))
    run_to(sim, 8)

    assert not bot_banks_of(sim)
    assert (
        book(sim).market.founding.blocked_until(bia.id, sim._current_date) is not None
    )


def test_the_bots_stop_at_the_insured_limit_and_at_their_share_of_the_issuance(
    started,  # noqa: F811
    monkeypatch,
):
    # A conta aqui é das travas dos bancos: a mesa fica sem as debêntures
    monkeypatch.setattr(DebentureShelf, "titles", lambda _: [])
    sim, ana, [bia, caio] = bot_match("Bia", "Caio", rule=0)
    bank = found(sim, ana, Decimal(10000))
    volume = Decimal(2_000_000)
    set_up_offer(sim, bank, volume)
    desk = desk_of(sim)
    # Um título de prazo maior que o do banco, para o CDB com prazo entrar na escolha
    asset = market_asset(sim).model_copy(
        update={"daily_liquidity": False, "maturity_date": date(2010, 1, 4)}
    )
    shared = BOT_ISSUANCE_SHARE * volume
    # Com um CDB do mercado que paga mais que os do banco, o bot fica com o do mercado
    better = next(
        offer.model_copy(
            update={"interest_rate": Decimal("1.3"), "income_tax_rate_at_maturity": 0}
        )
        for offer in sim.get_fixed_offers(bia.client_id)
        if offer.asset_uuid == asset.asset_uuid
    )
    assert desk.split(bia.client_id, asset, Decimal(10**6), [better]) == []

    first = desk.split(bia.client_id, asset, Decimal(10**6), [])
    second = desk.split(caio.client_id, asset, Decimal(10**6), [])

    # O primeiro vai ao título que paga mais e para no limite do FGC no banco
    assert [(title.daily_liquidity, amount) for title, amount in first] == [
        (False, FGC_LIMIT)
    ]
    # O segundo leva o que sobrou da fatia dos bots naquela emissão, e completa o limite
    # dele no outro título do mesmo banco
    assert [(title.daily_liquidity, amount) for title, amount in second] == [
        (False, shared - FGC_LIMIT),
        (True, FGC_LIMIT - (shared - FGC_LIMIT)),
    ]


def test_the_bot_leaves_its_own_bank_and_the_weak_one(started, monkeypatch):  # noqa: F811
    sim, _, [bia, caio] = bot_match("Bia", "Caio", rule=0)
    bank = found(sim, bia, MINIMUM)
    set_up_offer(sim, bank, Decimal(1000))
    desk = desk_of(sim)
    asset = market_asset(sim)
    offers = [o for o in sim.get_fixed_offers(caio.client_id) if o.bank_id is None]

    assert desk.split(bia.client_id, asset, Decimal(100), offers) == []
    [(title, amount)] = desk.split(caio.client_id, asset, Decimal(100), offers)
    assert title.issuer == bank.terms.name
    assert title.daily_liquidity and amount == 100

    # No pregão seguinte o banco está fraco
    monkeypatch.setattr(BankBalance, "healthy", property(lambda _: False))
    sim.next_tick()
    assert desk.split(caio.client_id, asset, Decimal(100), offers) == []


def test_the_bot_invests_in_the_bank_and_leaves_it_when_it_weakens(
    started,  # noqa: F811
    monkeypatch,
):
    # A conta aqui é do banco: a mesa fica sem as debêntures
    monkeypatch.setattr(DebentureShelf, "titles", lambda _: [])
    sim, ana, [bia] = bot_match("Bia", rule=0)
    bank = found(sim, ana, Decimal(10000))
    set_up_offer(sim, bank, Decimal(10**6))
    sim.set_my_strategy(bia, "fixed_income", {"term": "daily"})

    sim.next_tick()

    positions = sim.get_fixed_positions(bia.client_id).values()
    assert [p.asset.issuer for p in positions] == [bank.terms.name]
    assert [p.total_applied for p in positions] == [Decimal(10000)]

    monkeypatch.setattr(BankBalance, "healthy", property(lambda _: False))
    sim.next_tick()

    held = sim.get_fixed_positions(bia.client_id).values()
    assert held and bank.terms.name not in {p.asset.issuer for p in held}
    log = sim.get_strategy_log(bia, "all", None, 10).items
    [exit_] = [row for row in log if row.action is StrategyAction.REDEEM]
    assert "Basileia mínima" in (exit_.reason or "")


def decide_again(sim: Simulation) -> Bank:
    """A virada do mês dos banqueiros bots, sem andar os pregões."""
    sim._run_bot_bankers(book(sim))
    [bank] = bot_banks_of(sim)
    return bank


def bot_listed(sim: Simulation) -> Bank:
    """O banco do bot com um ano de lucro e a oferta de abertura aberta."""
    run_to(sim, 4)
    [bank] = bot_banks_of(sim)
    record_months(sim, bank, "0.20")
    return decide_again(sim)


def issue_now(sim: Simulation, monkeypatch) -> None:
    """A virada do mês com o ano da última venda completo e o crédito preso no capital."""
    [bank] = bot_banks_of(sim)
    set_state(sim, bank, limit="basel")
    with monkeypatch.context() as patched:
        patched.setattr(BankBook, "_months_since_sale", lambda *_: 12)
        decide_again(sim)


def test_each_drawn_bot_banks_in_its_own_style(started):  # noqa: F811
    sim, _, _ = bot_match("Bia", "Caio", "Duda", rule=3)

    run_to(sim, 10)

    plans = [bank.terms.plan for bank in bot_banks_of(sim)]
    assert sorted(plan.target_basel for plan in plans) == sorted(
        style.target_basel for style in BANKER_STYLES
    )
    assert len({plan.cash_reserve for plan in plans}) == 2


@pytest.mark.parametrize(
    ("months", "roe", "listed_now"),
    [(11, "0.20", False), (12, "0.20", True), (12, "-0.20", False)],
    ids=["11 meses", "12 meses", "prejuízo somado"],
)
def test_the_bot_opens_the_capital_after_a_year_of_profit(
    started,  # noqa: F811
    months,
    roe,
    listed_now,
):
    sim, _, _ = bot_match("Bia", rule=1)
    run_to(sim, 4)
    [bank] = bot_banks_of(sim)
    record_months(sim, bank, roe, months)

    bank = decide_again(sim)

    assert bank.listed is listed_now
    if listed_now:
        # Do total com as ações novas, 40% vão à venda; o formador subscreve à parte
        founding = bank.account.quotas - bank.account.maker_quotas
        assert bank.account.offer_remaining == founding * 2 // 3


def test_the_bot_keeps_the_majority_and_issues_once_a_year(
    started,  # noqa: F811
    monkeypatch,
):
    sim, ana, [bia] = bot_match("Bia", rule=1)
    bank = bot_listed(sim)
    founding = held(sim, bia, bank)
    trade(sim, ana, OrderAction.BUY, int(required(bank.account.offer_remaining)))
    for _ in range(OFFER_SESSIONS):
        sim.next_tick()
    assert bank.account.offer_remaining is None
    assert held(sim, bia, bank) == founding > bank.account.quotas / 2

    set_state(sim, bank, limit="basel")
    decide_again(sim)
    assert bank.issuance is None

    quotas = bank.account.quotas
    issue_now(sim, monkeypatch)
    assert bank.issuance is not None
    assert bank.issuance.quotas == quotas // 4

    # A emissão do ano já saiu: encerrada ela, a seguinte espera
    for _ in range(PREFERENCE_SESSIONS + LEFTOVER_SESSIONS + 1):
        sim.next_tick()
    set_state(sim, bank, limit="basel")
    decide_again(sim)
    assert bank.issuance is None
    assert len(repository.venture.issuances(bank.terms.id)) == 1


def test_the_bot_bank_taken_over_by_a_player_stays_with_the_player(
    started,  # noqa: F811
    monkeypatch,
):
    sim, ana, [bia] = bot_match("Bia", rule=1)
    move_cash(sim._engine, ana.client_id, Decimal(10**5))
    bank = bot_listed(sim)
    trade(sim, ana, OrderAction.BUY, int(required(bank.account.offer_remaining)))
    for _ in range(OFFER_SESSIONS):
        sim.next_tick()
    # A emissão dilui o bot, e Ana passa a ter mais ações que ele
    issue_now(sim, monkeypatch)
    issuance = required(bank.issuance)
    sim.subscribe_bank_issuance(
        ana,
        bank.terms.id,
        FundIssuanceSubscriptionRequest(
            quotas=int(bank.issuance_rights[ana.id].rights)
        ),
    )
    while bank.issuance_phase(sim._current_date) == "preference":
        sim.next_tick()
    trade(sim, ana, OrderAction.BUY, int(issuance.quotas))
    while bank.issuance is not None:
        sim.next_tick()
    assert held(sim, ana, bank) > held(sim, bia, bank)

    sim.convene_bank_assembly(
        ana, bank.terms.id, FundAssemblyConveneRequest(candidate_nickname=None)
    )
    while bank.assemblies:
        sim.next_tick()
    assert bank.terms.manager_player_id == ana.id

    sim.change_bank_payout(
        ana, bank.terms.id, BankPayoutRequest(payout=Decimal("0.77"))
    )
    move_cash(sim._engine, bia.client_id, Decimal(20000))
    month = sim._current_date.month
    while sim._current_date.month == month:
        sim.next_tick()

    # O banco segue com o plano de Ana, e o bot sem banco funda outro
    assert bank.terms.plan.payout == Decimal("0.77")
    [other] = [b for b in bot_banks_of(sim) if b is not bank]
    assert other.terms.manager_player_id == bia.id


def differences(one: object, other: object, path: str = "") -> list[str]:
    """Onde dois estados diferem. O dinheiro vale até o décimo de centavo: o banco de
    dados guarda seis casas, e o crédito do mês as soma."""
    match one, other:
        case Decimal(), Decimal():
            return [] if abs(one - other) < Decimal("0.001") else [path]
        case BaseModel(), BaseModel():
            return differences(one.model_dump(), other.model_dump(), path)
        case dict(), dict() if one.keys() == other.keys():
            pairs = [(f"{path}.{key}", one[key], other[key]) for key in one]
        case (list(), list()) | (tuple(), tuple()) if len(one) == len(other):
            pairs = [
                (f"{path}[{i}]", x, y)
                for i, (x, y) in enumerate(zip(one, other, strict=True))
            ]
        case _:
            return [] if one == other else [path]
    return [found for where, x, y in pairs for found in differences(x, y, where)]


def play_with_bot_bank(host: str, *, resume: bool, listed: bool) -> tuple[object, ...]:
    """Um banco de bot seguido por duas viradas, com ou sem a partida ser fechada e reaberta
    no meio do mês."""
    sim, _, _ = bot_match("Bia", "Caio", rule=1, host=host)
    run_to(sim, 4)
    if listed:
        record_months(sim, bot_banks_of(sim)[0], "0.20")
    run_to(sim, 5, 3)
    sessions = 55
    if resume:
        EventManager.flush()
        summary = required(repository.simulation.get_simulation(sim.settings.id))
        SimulationManager.clear_simulation()
        SimulationLoader.load(summary)
        sim = SimulationManager.get_active_simulation()
        # A retomada já roda o pregão seguinte
        sessions -= 1
    for _ in range(sessions):
        sim.next_tick()

    [bank] = bot_banks_of(sim)
    return (
        sim._current_date,
        bank.terms.ticker,
        bank.terms.plan,
        bank.terms.state,
        sim._engine.get_cash(bank.account.client_id),
        bank.account.quotas,
        bank.account.offer_remaining,
        bank.terms.listed_on,
    )


@pytest.mark.parametrize("listed", [False, True], ids=["fechado", "na bolsa"])
def test_the_resumed_match_takes_the_same_decisions(
    started,  # noqa: F811
    monkeypatch,
    listed,
):
    # A mesma semente nas duas partidas dá a mesma economia e os mesmos nomes
    monkeypatch.setattr(random.SystemRandom, "randrange", lambda self, stop: 7)
    straight = play_with_bot_bank("Ana", resume=False, listed=listed)
    finished = SimulationManager.get_active_simulation().settings.id
    SimulationManager.clear_simulation()
    repository.simulation.delete(finished)
    monkeypatch.setattr(UserManager, "_active_players", {})
    monkeypatch.setattr(UserManager, "_colors", {})
    monkeypatch.setattr(UserManager, "_bots", {})

    resumed = play_with_bot_bank("Duda", resume=True, listed=listed)

    assert (resumed[-1] is not None) is listed
    assert differences(resumed, straight) == []
