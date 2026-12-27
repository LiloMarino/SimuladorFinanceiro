"""Os bots banqueiros na partida: quem funda e quando, as decisões da virada do mês e as
travas da compra de título de banco pelos bots."""

from __future__ import annotations

import random
from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from backend.core import repository
from backend.core.dto.player import PlayerDTO
from backend.core.enum import BankProduct, PlayerKind, RateIndexType, StrategyAction
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import required
from backend.features.banks import bots as bot_banks
from backend.features.banks.balance import BankBalance
from backend.features.banks.book import Bank, default_plan
from backend.features.banks.rules import BOT_ISSUANCE_SHARE, FGC_LIMIT
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from tests.fakes import move_cash
from tests.test_bank_book import book, found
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


def desk_of(sim: Simulation) -> bot_banks.BotDesk:
    desk = sim._strategies.bank_desk
    assert isinstance(desk, bot_banks.BotDesk)
    return desk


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
    assert not bank.terms.plan.lend_to_players

    run_to(sim, 6)
    assert bot_banks_of(sim) == [bank]
    assert bank.terms.state.cells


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
    assert book(sim).founding_blocked_until(bia.id) is not None


def test_the_bots_stop_at_the_insured_limit_and_at_their_share_of_the_issuance(
    started,  # noqa: F811
):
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


def play_with_bot_bank(host: str, *, resume: bool) -> tuple[object, ...]:
    """Um banco de bot seguido por duas viradas, com ou sem a partida ser fechada e reaberta
    no meio do mês."""
    sim, _, _ = bot_match("Bia", "Caio", rule=1, host=host)
    run_to(sim, 4, 15)
    sessions = 45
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
    )


def test_the_resumed_match_takes_the_same_decisions(started, monkeypatch):  # noqa: F811
    # A mesma semente nas duas partidas dá a mesma economia e os mesmos nomes
    monkeypatch.setattr(random.SystemRandom, "randrange", lambda self, stop: 7)
    straight = play_with_bot_bank("Ana", resume=False)
    finished = SimulationManager.get_active_simulation().settings.id
    SimulationManager.clear_simulation()
    repository.simulation.delete(finished)
    monkeypatch.setattr(UserManager, "_active_players", {})
    monkeypatch.setattr(UserManager, "_colors", {})
    monkeypatch.setattr(UserManager, "_bots", {})

    resumed = play_with_bot_bank("Duda", resume=True)

    assert resumed == straight
