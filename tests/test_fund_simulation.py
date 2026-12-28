"""As gestoras dentro do tick da partida: vela, fechamento, catálogo, ranking e retomada."""

from __future__ import annotations

import math
import uuid
from collections.abc import Mapping
from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.dto.events.strategy import StrategyEventDTO
from backend.core.dto.fund import (
    FundDetailsDTO,
    FundDistributionDTO,
    FundIssuanceRequest,
)
from backend.core.dto.player import BotSeatDTO, PlayerDTO
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    CorporateEventKind,
    FundInvestorGroup,
    FundRiskType,
    OrderAction,
    PlayerKind,
    Profession,
    StrategyKey,
    StrategyLogKind,
    StrategyOrderStatus,
)
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.fund_reference import FundReference
from backend.core.player_colors import PLAYER_COLORS
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import next_business_day, required
from backend.features.funds.fund_book import FundBook
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.strategy import fund_quotas
from backend.features.strategy.fair_value_trading import OPINION_RANGE
from backend.features.strategy.intents import buy, sell
from backend.features.strategy.runner import StrategyAccount
from backend.features.variable_income.entities.order import LimitOrder, MarketOrder
from backend.features.variable_income.entities.position import Position
from backend.features.ventures.investor_pool import InvestorPool
from tests.fakes import move_cash, simulation_settings
from tests.test_simulation_loader import in_match, new_user, started  # noqa: F401
from tests.test_synthetic_series import build_history

START = date(2004, 3, 1)
CASH = Decimal(10000)
TICKER = "AURA11"


def empty_match(
    *others: str,
    bots: tuple[str, ...] = (),
    start: date = START,
    rules: Mapping[str, object] | None = None,
    host: str = "Ana",
) -> tuple[Simulation, PlayerDTO]:
    """Partida com a expansão das gestoras e a jogadora Ana (ou `host`), mais os jogadores de `others` e os bots de `bots`, ainda sem gestora."""
    ana = new_user(host)
    humans = [ana, *(new_user(nickname) for nickname in others)]
    for player in humans:
        UserManager.player_auth(player.client_id)
    simulation_id = repository.simulation.create_simulation(
        simulation_settings().model_copy(
            update={
                "start_date": start,
                "end_date": date(2004, 12, 31),
                "starting_cash": CASH,
                "funds_enabled": True,
                **(rules or {}),
            }
        )
    )
    seats = [
        BotSeatDTO(
            client_id=uuid.uuid4(),
            nickname=nickname,
            color=PLAYER_COLORS[len(humans) + i],
            starting_cash=CASH,
        )
        for i, nickname in enumerate(bots)
    ]
    opened = repository.player.open(
        simulation_id,
        {p.id: PLAYER_COLORS[i] for i, p in enumerate(humans)},
        start,
        CASH,
        bots=seats,
    )
    repository.profession.open(
        simulation_id,
        {
            player_id: Profession.CLT
            for player_id in [
                *opened.values(),
                *repository.player.bot_player_ids(simulation_id).values(),
            ]
        },
        start,
    )
    summary = repository.simulation.get_simulation(simulation_id)
    assert summary is not None
    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)
    sim = SimulationManager.get_active_simulation()
    assert (sim._funds is not None) == sim.settings.funds_enabled
    return sim, in_match(ana)


def fund_match(*bots: str) -> tuple[Simulation, int]:
    """Partida com a expansão das gestoras, uma jogadora, os bots de `bots` e a gestora dela com 1.000 cotas ao PL de R$ 100."""
    sim, ana = empty_match(bots=bots)
    assert sim._funds is not None
    fund = sim._funds.found(
        ticker=TICKER,
        name="Aura",
        founder_player_id=ana.id,
        manager_player_id=ana.id,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    fund.account.quotas = Decimal(1000)
    move_cash(sim._engine, fund.account.client_id, Decimal(100000))
    sim._funds.open_offer(TICKER, Decimal(200))
    assert fund.nav == Decimal(100)  # a subscrição do formador não muda o PL por cota
    EventManager.flush()
    return sim, ana.id


@pytest.fixture
def match(started) -> tuple[Simulation, int]:  # noqa: F811
    return fund_match()


def test_tick_closes_the_quota_candle_and_the_fund_day(match):
    sim, _ = match
    assert sim._funds is not None
    fund = sim._funds.get(TICKER)

    sim.next_tick()

    candle = sim._engine.matching_engine.market_data.get_last(TICKER)
    assert candle is not None and candle.volume == 0
    simulation_id = sim.settings.id
    [stored] = repository.venture.days(fund.terms.id, date(2100, 1, 1), 10)
    assert stored.day == sim._current_date
    assert (
        repository.venture.last_close(simulation_id, fund.terms.stock_id, stored.day)
        == candle.close
    )


def test_the_strategy_history_of_the_quota_gains_one_candle_each_session(match):
    """A série da cota que os automáticos leem anda junto com a partida."""
    sim, _ = match
    sim.next_tick()
    history = sim._strategies._history
    sessions = len(history.window(TICKER, sim._current_date, 100))

    sim.next_tick()
    sim.next_tick()

    window = history.window(TICKER, sim._current_date, 100)
    assert len(window) == sessions + 2
    assert window.index[-1].date() == sim._current_date


def test_the_quota_income_of_the_day_enters_the_dividends_already_read(match):
    """O rendimento cai no meio do pregão: a leitura seguinte ao pagamento o inclui."""
    sim, _ = match
    assert sim._funds is not None
    fund = sim._funds.get(TICKER)
    sim.next_tick()
    today = sim._current_date
    stock_id = fund.terms.stock_id
    assert stock_id not in sim._engine.dividends_per_share(today)

    fund.distributions = [
        FundDistributionDTO(
            cum_date=today,
            realized_profit=Decimal(1000),
            rate=Decimal("0.95"),
            quotas=Decimal(1000),
            per_quota=Decimal("0.95"),
            paid_per_quota=Decimal("0.95"),
            paid=Decimal(950),
            paid_on=today,
        )
    ]

    assert sim._engine.dividends_per_share(today)[stock_id] == Decimal("0.95")


def test_quota_is_in_the_engine_catalog_but_not_in_the_imported_prices(match):
    sim, _ = match

    sim.next_tick()

    assert sim._engine.stocks[TICKER].asset_class is AssetClass.FUND
    assert TICKER not in {stock.ticker for stock in sim.get_stocks()}


def test_player_buying_the_quota_pays_the_ranking_price_in_the_snapshot(match):
    """O jogador compra no livro e o snapshot avalia a cota pelo preço de ranking, que o
    tick de fechamento já deixou pronto."""
    sim, user_id = match
    ana = next(
        u for u in repository.player.participants(sim.settings.id) if u.id == user_id
    )
    sim.next_tick()
    sim._engine.matching_engine.submit(
        MarketOrder(
            client_id=ana.client_id,
            ticker=TICKER,
            size=Decimal(10),
            action=OrderAction.BUY,
            placed_on=sim._current_date,
        )
    )

    sim.next_tick()

    held = sim._engine.broker.get_positions(ana.client_id)[TICKER]
    assert held.size == 10
    assert sim._engine.get_current_price(held) == sim._engine.ranking_prices[TICKER]


def test_fund_portfolio_stays_out_of_the_snapshots(match):
    sim, user_id = match

    sim.next_tick()

    players = repository.player.ids(sim.settings.id).values()
    assert set(players) == {user_id}


def test_resumed_match_rebuilds_the_fund_from_the_saved_rows(match, started):  # noqa: F811
    sim, _ = match
    assert sim._funds is not None
    sim.next_tick()
    sim.next_tick()
    before = sim._funds.get(TICKER)
    summary = repository.simulation.get_simulation(sim.settings.id)
    assert summary is not None

    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)

    resumed = SimulationManager.get_active_simulation()
    assert resumed._funds is not None
    after = resumed._funds.get(TICKER)
    assert after.account.quotas == before.account.quotas
    assert after.account.maker_quotas == before.account.maker_quotas
    assert after.terms.listed_on == before.terms.listed_on
    # A retomada já processa o primeiro pregão seguinte, que soma mais um dia à janela
    assert after.days[: len(before.days)] == before.days
    assert len(after.days) == len(before.days) + 1


def test_resumed_match_keeps_the_merged_quota_in_the_catalog(started):  # noqa: F811
    """A incorporada sai dos mapas vivos, mas a cota dela segue no catálogo do motor: o histórico
    de compras e vendas (e o IR sobre ele) a lê pela classe FUND, ao vivo e depois de recarregar."""
    sim, ana = empty_match()
    assert sim._funds is not None
    book = sim._funds
    for ticker, name, cash in ((TICKER, "Aura", 100000), ("BORE11", "Boreal", 50000)):
        fund = book.found(
            ticker=ticker,
            name=name,
            founder_player_id=ana.id,
            manager_player_id=ana.id,
            management_fee=Decimal("0.02"),
            performance_fee=Decimal("0.20"),
        )
        fund.account.quotas = Decimal(1000)
        move_cash(sim._engine, fund.account.client_id, Decimal(cash))
        book.open_offer(ticker, Decimal(200))
    # Ana compra e vende a cota da Boreal no mesmo dia: a venda entra no histórico do IR
    broker = sim._engine.broker
    broker.buy_from_fund(ana.client_id, "BORE11", Decimal(10), Decimal(50))
    broker.sell_to_fund(ana.client_id, "BORE11", Decimal(10), Decimal(55))
    mother, daughter = book.get(TICKER), book.get("BORE11")
    plan = book._merge_plan(mother, daughter)
    book._merge(mother, daughter, plan, sim._current_date)
    EventManager.flush()
    player_id = ana.id
    assert book.is_merged("BORE11")
    assert sim._engine.stocks["BORE11"].asset_class is AssetClass.FUND
    summary = repository.simulation.get_simulation(sim.settings.id)
    assert summary is not None

    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)

    resumed = SimulationManager.get_active_simulation()
    assert resumed._funds is not None
    assert resumed._funds.is_merged("BORE11")
    assert resumed._engine.stocks["BORE11"].asset_class is AssetClass.FUND
    assert resumed._engine.stocks["BORE11"].name == "Boreal"
    assert "BORE11" not in resumed._engine.broker.maker_accounts
    assert "BORE11" not in resumed._engine.ranking_prices
    assert resumed._engine.assess_income_tax(player_id)


def test_bot_buy_is_cut_to_twenty_percent_of_the_quotas(match):
    """O teto do bot é 20% das cotas (1.120 em circulação: 224), descontadas a posição e as
    compras abertas dele."""
    sim, user_id = match
    ana = next(
        u for u in repository.player.participants(sim.settings.id) if u.id == user_id
    )
    runner = sim._strategies
    assert runner._quantity_allowed(ana, buy(TICKER, 500, "teste")) == 224

    sim._engine.broker.get_positions(ana.client_id)[TICKER] = Position(
        TICKER, size=Decimal(100)
    )
    assert runner._quantity_allowed(ana, buy(TICKER, 500, "teste")) == 124

    resting = LimitOrder(
        client_id=ana.client_id,
        ticker=TICKER,
        size=Decimal(24),
        action=OrderAction.BUY,
        placed_on=sim._current_date,
        price=1.0,
    )
    sim._engine.matching_engine.order_book.add(resting)
    assert runner._quantity_allowed(ana, buy(TICKER, 500, "teste")) == 100
    assert runner._quantity_allowed(ana, buy(TICKER, 30, "teste")) == 30


def test_leftover_demand_counts_what_the_bots_buy_at_the_fixed_price_with_the_photo(
    match,
):
    """Com a foto em R$ 110 o bot vê o preço fixo (R$ 100) abaixo do valor que a estratégia aceita;
    sem foto, com opinião pessimista, ele não compra."""
    sim, user_id = match
    ana = next(
        u for u in repository.player.participants(sim.settings.id) if u.id == user_id
    )
    sim.next_tick()
    sim.set_my_strategy(ana, "fund_quotas", {})
    runner = sim._strategies
    quotas = Decimal(1120)

    def demand(photo: float | None, bias: float) -> Decimal:
        reference = FundReference(100.0, 0.0, 100.0, True, book_price=photo)
        return runner.leftover_demand(
            [ana], sim._current_date, TICKER, reference, bias, quotas
        )

    assert demand(110.0, -0.05) > 0
    assert demand(None, -0.05) == 0
    assert demand(None, 0.05) > 0
    assert demand(110.0, 0.05) >= demand(110.0, -0.05)
    # Quem não liga a estratégia de cotas não entra na conta
    sim.set_my_strategy(ana, None, {})
    assert demand(110.0, 0.05) == 0


def test_the_estimate_ceiling_is_what_the_bot_and_the_maker_buy_and_the_fund_receives(
    started,  # noqa: F811
    monkeypatch,
):
    """Com a opinião do bot no extremo de cima no pregão da decisão, a estimativa lida antes do último
    pregão da sobra bate com as cotas vendidas na sobra e com o dinheiro que entra no caixa da gestora.

    Nos outros dias o bot opina no extremo de baixo e não compra pelo livro: o caixa dele chega
    inteiro ao pregão da decisão, que é o que a estimativa lê."""
    # Desempenho de 1 ponto sobre o CDI dá prêmio de 2%: o formador de mercado leva 10% do que sobra
    monkeypatch.setattr(
        FundBook, "_performance", lambda self, fund, nav, today: Decimal("0.01")
    )
    # A cota fecha 2% abaixo do PL por cota: menos que o preço da emissão, e mais que o valor
    # que o bot dá a ela no extremo de baixo
    monkeypatch.setattr(
        FundBook, "_deviation", lambda self, fund, today: math.log(0.98 / 1.02)
    )
    decision: dict[str, date] = {}
    monkeypatch.setattr(
        fund_quotas,
        "opinion",
        lambda seed, ticker, day: (
            OPINION_RANGE if day == decision.get("day") else -OPINION_RANGE
        ),
    )
    sim, ana_id = fund_match("Cotista")
    assert sim._funds is not None
    people = repository.player.participants(sim.settings.id)
    ana = next(u for u in people if u.id == ana_id)
    bot = next(u for u in people if u.kind is PlayerKind.BOT)
    fund = sim._funds.get(TICKER)
    sim._strategies.set_mode(
        StrategyAccount.of_player(bot),
        "fund_quotas",
        {"quota_pct": 100, "fund_pct": 100},
        sim._current_date,
    )
    # Um Banqueiro de ofertas: a comissão sai da compra do bot, não da do formador de mercado
    banker = new_user("Banqueiro")
    sim._engine.use_offer_bankers(lambda: [banker.client_id])
    while fund.account.offer_remaining is not None:
        sim.next_tick()

    sim.announce_fund_issuance(ana, fund.terms.id, FundIssuanceRequest(quotas=200))
    issuance = fund.issuance
    assert issuance is not None
    decision["day"] = issuance.ends_on
    while next_business_day(sim._current_date) < issuance.ends_on:
        sim.next_tick()
    assert next_business_day(sim._current_date) == issuance.ends_on

    page = sim.get_fund(ana, fund.terms.id)
    assert isinstance(page, FundDetailsDTO)
    details = page.issuance
    assert details is not None
    estimate = details.estimate
    assert estimate is not None
    # O bot só compra com a opinião de cima; o formador de mercado compra nos dois extremos
    assert 0 < estimate.quotas_min < estimate.quotas_max
    assert estimate.commission_min == 0 < estimate.commission_max
    quotas_before = fund.account.quotas
    maker_before = fund.account.maker_quotas
    cash_before = sim._engine.get_cash(fund.account.client_id)
    bot_before = sim._engine.broker.get_positions(bot.client_id).get(TICKER)

    sim.next_tick()
    EventManager.flush()

    assert fund.issuance is None
    bot_after = sim._engine.broker.get_positions(bot.client_id)[TICKER]
    bot_bought = bot_after.size - (bot_before.size if bot_before else 0)
    assert bot_bought > 0
    sold = fund.account.quotas - quotas_before
    assert sold == estimate.quotas_max
    assert fund.account.maker_quotas - maker_before == sold - bot_bought
    assert sim._engine.get_cash(fund.account.client_id) - cash_before == (
        estimate.raised_max
    )


def test_bot_at_the_ceiling_is_refused_and_selling_is_untouched(match):
    sim, user_id = match
    ana = next(
        u for u in repository.player.participants(sim.settings.id) if u.id == user_id
    )
    runner = sim._strategies
    sim._engine.broker.get_positions(ana.client_id)[TICKER] = Position(
        TICKER, size=Decimal(224)
    )

    with pytest.raises(ConflictError):
        runner._quantity_allowed(ana, buy(TICKER, 1, "teste"))
    assert runner._quantity_allowed(ana, sell(TICKER, 50, "teste")) == 50
    assert runner._quantity_allowed(ana, buy("BANK_A", 5000, "teste")) == 5000


def test_offer_closes_by_itself_after_the_fifth_session(match):
    """Aberta no pregão 1 (o dia da abertura), a oferta segue até o fim do pregão 5 e some da gravação."""
    sim, _ = match
    assert sim._funds is not None
    fund = sim._funds.get(TICKER)
    summary = sim._funds.summary(fund)
    assert summary.offer_session == 1
    assert summary.offer_ends_on is not None

    # Quatro pregões depois da abertura chega-se ao quinto
    for session in (2, 3, 4):
        sim.next_tick()
        assert sim._funds.summary(fund).offer_session == session
        assert fund.account.offer_remaining is not None
    sim.next_tick()

    assert sim._current_date == summary.offer_ends_on
    assert fund.account.offer_remaining is None
    closed = sim._funds.summary(fund)
    assert (closed.offer_session, closed.offer_ends_on) == (None, None)
    [saved] = repository.fund.of_simulation(sim.settings.id)
    assert saved.offer_remaining is None
    assert sim._engine.matching_engine.order_book.get_orders(TICKER)


def test_resumed_offer_keeps_counting_its_sessions(match, started):  # noqa: F811
    sim, _ = match
    assert sim._funds is not None
    sim.next_tick()
    opened_on = sim._funds.get(TICKER).terms.listed_on
    summary = repository.simulation.get_simulation(sim.settings.id)
    assert summary is not None

    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)

    resumed = SimulationManager.get_active_simulation()
    assert resumed._funds is not None
    fund = resumed._funds.get(TICKER)
    assert fund.terms.listed_on == opened_on
    assert fund.account.offer_remaining is not None
    assert resumed._funds.summary(fund).offer_session == 3


def submit_bot_order(sim: Simulation, user_id: int, intent) -> list:
    """Passa a intenção pelo runner como se fosse da estratégia da Ana; devolve as ordens abertas dela."""
    ana = next(
        u for u in repository.player.participants(sim.settings.id) if u.id == user_id
    )
    row = StrategyEventDTO(
        simulation_id=sim.settings.id,
        player_id=ana.id,
        event_date=sim._current_date,
        kind=StrategyLogKind.ORDER,
        strategy_key=StrategyKey.FIXED_INCOME,
        action=intent.action,
        ticker=intent.ticker,
        quantity=intent.quantity,
        reason="teste",
        status=StrategyOrderStatus.REFUSED,
    )
    sim._strategies._submit(StrategyAccount.of_player(ana), intent, row)
    return sim._engine.matching_engine.order_book.orders_of(ana.client_id)


def test_automatic_market_buy_of_a_quota_stops_at_the_cap_over_the_nav(match):
    sim, user_id = match
    sim.next_tick()
    # PL por cota de R$ 50: o teto é R$ 60 e o livro só vende a R$ 100
    sim._engine.fund_references[TICKER] = FundReference(50.0, 0.0, None, False)

    with pytest.raises(ConflictError, match="Ninguém vende AURA11"):
        submit_bot_order(sim, user_id, buy(TICKER, 5, "teste"))


def test_automatic_market_buy_under_the_cap_executes(match):
    sim, user_id = match
    sim.next_tick()
    sim._engine.fund_references[TICKER] = FundReference(100.0, 0.0, None, False)

    submit_bot_order(sim, user_id, buy(TICKER, 5, "teste"))
    EventManager.flush()

    ana = next(
        u for u in repository.player.participants(sim.settings.id) if u.id == user_id
    )
    assert sim._engine.broker.get_positions(ana.client_id)[TICKER].size == 5


def test_automatic_limit_buy_above_the_cap_is_lowered_to_the_cap(match):
    sim, user_id = match
    sim.next_tick()
    sim._engine.fund_references[TICKER] = FundReference(50.0, 0.0, None, False)

    [resting] = submit_bot_order(sim, user_id, buy(TICKER, 5, "teste", 500.0))

    assert resting.price == 60.0


def test_automatic_limit_buy_under_the_cap_keeps_its_price(match):
    sim, user_id = match
    sim.next_tick()
    sim._engine.fund_references[TICKER] = FundReference(50.0, 0.0, None, False)

    [resting] = submit_bot_order(sim, user_id, buy(TICKER, 5, "teste", 55.0))

    assert resting.price == 55.0


def test_automatic_buy_of_an_ordinary_stock_has_no_cap(match):
    sim, user_id = match
    sim.next_tick()
    sim._engine.fund_references[TICKER] = FundReference(1.0, 0.0, None, False)
    price = sim._engine.matching_engine.market_data.get_last("BANK_A")
    assert price is not None

    [resting] = submit_bot_order(sim, user_id, buy("BANK_A", 1, "teste", 0.01))

    assert resting.price == 0.01


def test_market_lists_the_listed_quota_with_the_fund_mark(match):
    sim, _ = match
    sim.next_tick()

    quotes = {q.ticker: q for q in sim.get_market()}

    assert quotes[TICKER].fund is True
    assert not any(q.fund for t, q in quotes.items() if t != TICKER)


def test_quota_is_on_the_market_and_in_the_details_as_soon_as_the_offer_opens(match):
    sim, _ = match

    quotes = {q.ticker: q for q in sim.get_market()}
    details = sim.get_stock_details(TICKER)

    assert quotes[TICKER].fund is True
    assert quotes[TICKER].close == 100
    assert details is not None and details.close == 100


class _GovernmentCut:
    """O efeito do governo na bolsa: todo ativo comum vale a metade do preço."""

    def stock_factor(self, ticker: str, day: date) -> float:
        return 0.5

    def founded(self, ticker: str) -> bool:
        return False


def test_quota_price_ignores_the_government_effect_on_the_market(
    match, monkeypatch: pytest.MonkeyPatch
):
    sim, _ = match
    monkeypatch.setattr(
        repository.economic,
        "_adjustments",
        {sim._price_impact.simulation_id: _GovernmentCut()},
    )

    quotes = {q.ticker: q for q in sim.get_market()}
    details = sim.get_stock_details(TICKER)
    ordinary = sim.get_stock_details("BANK_A")

    assert quotes[TICKER].close == 100
    assert details is not None and details.close == 100
    stored = repository.stock.get_stock_details("BANK_A", sim._current_date)
    assert ordinary is not None and stored is not None
    # O ativo comum segue o efeito do governo: o teste enxerga o efeito ligado
    assert ordinary.close == round(stored.close * 0.5, 2)


def test_quota_is_on_the_bots_market_in_the_first_session_after_resuming(match):
    sim, _ = match
    sim._engine.matching_engine.market_data = type(
        sim._engine.matching_engine.market_data
    )()
    assert sim._funds is not None

    sim._funds.on_open(sim._current_date)

    candle = sim._engine.matching_engine.market_data.get_last(TICKER)
    assert candle is not None and candle.close == 100


def test_market_leaves_out_the_fund_that_has_not_opened_its_offer(match):
    sim, user_id = match
    assert sim._funds is not None
    sim._funds.found(
        ticker="FECH11",
        name="Fechada",
        founder_player_id=user_id,
        manager_player_id=user_id,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    sim.next_tick()

    tickers = {q.ticker for q in sim.get_market()}

    assert TICKER in tickers
    assert "FECH11" not in tickers


def test_stock_details_carry_the_fund_id_and_the_closed_fund_has_none(match):
    sim, user_id = match
    assert sim._funds is not None
    sim._funds.found(
        ticker="FECH11",
        name="Fechada",
        founder_player_id=user_id,
        manager_player_id=user_id,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    sim.next_tick()

    details = sim.get_stock_details(TICKER)

    assert details is not None
    assert details.fund_id == sim._funds.get(TICKER).terms.id
    assert sim.get_stock_details("FECH11") is None
    ordinary = sim.get_stock_details("BANK_A")
    assert ordinary is not None and ordinary.fund_id is None


def test_resumed_match_reloads_the_nav_window(match, started):  # noqa: F811
    sim, _ = match
    assert sim._funds is not None
    for _ in range(3):
        sim.next_tick()
    before = sim._funds.get(TICKER).navs
    assert len(before) == 3
    summary = repository.simulation.get_simulation(sim.settings.id)
    assert summary is not None

    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)

    resumed = SimulationManager.get_active_simulation()
    assert resumed._funds is not None
    after = resumed._funds.get(TICKER).navs
    # A retomada já fecha o pregão seguinte: a janela recarregada guarda os mesmos pontos e mais um
    assert after[: len(before)] == before
    assert len(after) == len(before) + 1


# =========================
# Dinheiro dos investidores
# =========================


def _months(sim: Simulation, months: int) -> None:
    for _ in range(months):
        month = sim._current_date.month
        while sim._current_date.month == month:
            sim.next_tick()


def _invested(sim: Simulation) -> Decimal:
    return sum(sim._invested_by_player().values(), Decimal(0))


def _used(pool: InvestorPool) -> dict[FundInvestorGroup, Decimal]:
    """O aplicado de cada grupo com dinheiro livre."""
    return {group: money.total - money.free for group, money in pool.groups().items()}


def test_the_match_pool_follows_the_contributions_and_survives_the_resume(
    started,  # noqa: F811
):
    sim, _ = empty_match(bots=("Cotista",))
    assert sim._funds is not None
    pool = sim._funds._investor_pool
    assert pool is not None
    # Sem crescimento, o bolso é o dobro do aportado
    pool._economy = lambda day: Decimal(0)
    sim.settings = sim.settings.model_copy(
        update={"monthly_contribution": Decimal(500)}
    )
    _months(sim, 2)
    EventManager.flush()

    people = repository.player.participants(sim.settings.id)
    assert {player.kind for player in people} >= {PlayerKind.BOT, PlayerKind.HUMAN}
    assert all(sim._engine.contributed(player.client_id) != 0 for player in people)
    assert pool.total == 2 * _invested(sim)
    saved = repository.fund.investor_pool(sim.settings.id)
    assert saved is not None and set(saved.counted) == {p.id for p in people}
    # O aplicado de cada grupo volta do banco na coluna dele
    pool.spend(pool.draw(FundRiskType.STOCK, Decimal(10), Decimal(100)).paid)
    used = _used(pool)
    assert used[FundInvestorGroup.GROWTH] > 0

    summary = repository.simulation.get_simulation(sim.settings.id)
    assert summary is not None
    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)
    resumed = SimulationManager.get_active_simulation()
    assert resumed._funds is not None
    after = resumed._funds._investor_pool
    assert after is not None
    assert after.total == 2 * _invested(resumed)
    assert _used(after) == used


def test_with_the_rule_off_the_match_has_no_pool(started):  # noqa: F811
    sim, _ = empty_match()
    summary = repository.simulation.get_simulation(sim.settings.id)
    assert summary is not None
    off = summary.model_copy(update={"fund_investor_pool_enabled": False})
    SimulationManager.clear_simulation()
    SimulationLoader.load(off)

    resumed = SimulationManager.get_active_simulation()

    assert resumed._funds is not None
    assert resumed._funds._investor_pool is None


def _stock_dividends(day: date, yield_: float) -> None:
    """Um provento real em `day` para cada ação do histórico, de `yield_` do preço."""
    history = build_history()
    for stock in repository.stock.get_stocks():
        bars = history.assets[stock.ticker].bars
        repository.corporate_event.replace_real(
            stock.id,
            [
                CorporateEventDTO(
                    stock_id=stock.id,
                    ex_date=day,
                    kind=CorporateEventKind.DIVIDEND,
                    value=float(bars.loc[day, "close"]) * yield_,
                )
            ],
            day,
        )


@pytest.mark.slow
def test_the_dividend_bot_buys_the_quota_that_pays_more_than_the_stocks(
    started,  # noqa: F811
):
    """Duas gestoras pagam mais do que as ações: o bot compra a que negocia, e a que quase não negocia fica de fora."""
    _stock_dividends(date(2003, 6, 16), 0.02)
    sim, ana = empty_match(bots=("Bia",), start=date(2003, 1, 2))
    book = sim._funds
    assert book is not None
    for ticker, name in ((TICKER, "Aura"), ("BORE11", "Boreal")):
        fund = book.found(
            ticker=ticker,
            name=name,
            founder_player_id=ana.id,
            manager_player_id=ana.id,
            management_fee=Decimal("0.02"),
            performance_fee=Decimal("0.20"),
        )
        fund.account.quotas = Decimal(1000)
        move_cash(sim._engine, fund.account.client_id, Decimal(100000))
        book.open_offer(ticker, Decimal(200))
    owner = next(
        u for u in repository.player.participants(sim.settings.id) if u.id == ana.id
    )
    [bot] = [
        u for u in repository.player.participants(sim.settings.id) if u.id != ana.id
    ]

    def tick() -> None:
        # O lucro que a gestora distribui no fim do mês: acima do CDI, sem o ágio que passaria do teto de compra
        for fund in book.funds():
            fund.terms = fund.terms.model_copy(update={"month_interest": Decimal(1000)})
        sim.next_tick()

    def trade(ticker: str, action: OrderAction, size: int) -> None:
        sim._engine.matching_engine.submit(
            MarketOrder(
                client_id=owner.client_id,
                ticker=ticker,
                size=Decimal(size),
                action=action,
                placed_on=sim._current_date,
            )
        )

    # A Aura negocia todo pregão; a Boreal, uma cota por mês
    action, month = OrderAction.BUY, 0
    while sim._current_date < date(2004, 2, 16):
        trade(TICKER, action, 10)
        action = OrderAction.SELL if action is OrderAction.BUY else OrderAction.BUY
        if sim._current_date.month != month:
            month = sim._current_date.month
            trade("BORE11", OrderAction.BUY, 1)
        tick()

    sim._strategies.set_mode(
        StrategyAccount.of_player(bot),
        StrategyKey.DIVIDENDS.value,
        {"count": 3, "review": "annual"},
        sim._current_date,
    )
    tick()
    tick()

    positions = sim._engine.broker.get_positions(bot.client_id)
    assert positions[TICKER].size > 0
    assert "BORE11" not in positions
    per_share = sim._engine.dividends_per_share(sim._current_date)
    stock_ids = {t: s.id for t, s in sim._engine.stocks.items()}
    yields = {
        ticker: float(per_share[stock_id])
        / required(sim._engine.matching_engine.market_data.get_last(ticker)).close
        for ticker, stock_id in stock_ids.items()
        if stock_id in per_share
    }
    assert min(yields[TICKER], yields["BORE11"]) > max(
        value for ticker, value in yields.items() if ticker.startswith("BANK")
    )

    # O rendimento seguinte entra no caixa do bot uma vez só
    _months(sim, 1)
    EventManager.flush()
    paid = [
        event
        for event in repository.event.get_cashflow_events(sim.settings.id, bot.id)
        if event.event_type is CashflowEventType.DIVIDEND and event.ticker == TICKER
    ]
    [payment] = paid
    assert payment.event_date in {d.paid_on for d in book.get(TICKER).distributions}
    assert payment.amount > 0
