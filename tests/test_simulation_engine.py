from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from backend.core import repository
from backend.core.dto.corporate_event import CorporateEventDTO
from backend.core.dto.events.base_event import BaseEventDTO
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.events.credit import CreditHistoryDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.events.fixed_income import FixedIncomeEventDTO
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.sector import StockSegmentDTO
from backend.core.dto.simulation import SimulationDTO
from backend.core.dto.stock import StockDTO
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    CorporateEventKind,
    EquityEventType,
    FixedIncomeEventType,
    FixedIncomeType,
    MeasureKind,
    OrderAction,
    RateIndexType,
)
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.repository.portfolio import DividendTotal
from backend.core.runtime.event_manager import EventManager
from backend.features.government.measures import PolicyTimeline
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_engine import SimulationEngine
from backend.features.statistics.cache import ReportCache
from backend.features.variable_income import leverage as leverage_module
from backend.features.variable_income.entities.candle import Candle
from backend.features.variable_income.entities.position import Position
from backend.features.variable_income.leverage import LeveredState
from tests.fakes import PLAYER_ID, USER_ID, bare_simulation, client
from tests.test_government_rules import measure

PLAYER = client("player")
TODAY = date(2020, 1, 6)
STARTING_CASH = Decimal("1000")
FIXED_ASSET = FixedIncomeAssetDTO(
    name="CDB Teste",
    issuer="Banco Teste",
    investment_type=FixedIncomeType.CDB,
    rate_index=RateIndexType.PREFIXADO,
    maturity_date=date(2021, 1, 6),
    interest_rate=Decimal("0.12"),
)


@pytest.fixture
def player_book(monkeypatch: pytest.MonkeyPatch, captured_events: list[BaseEventDTO]):
    """
    Carteira persistida do jogador: R$ 880 em caixa, R$ 600 de aportes,
    10 ações compradas a R$ 10 e R$ 1.000 num CDB aplicado hoje.
    """
    monkeypatch.setattr(
        repository.user,
        "get_user_balance",
        lambda _simulation_id, _player_id: Decimal("880"),
    )
    monkeypatch.setattr(
        repository.user,
        "get_total_contribution",
        lambda _simulation_id, _player_id: Decimal("600"),
    )
    monkeypatch.setattr(
        repository.player,
        "starting_cash",
        lambda player_ids: dict.fromkeys(player_ids, STARTING_CASH),
    )
    monkeypatch.setattr(
        repository.user,
        "get_total_cashflow",
        lambda _simulation_id, _player_id, event_type: {
            CashflowEventType.TAX: Decimal("0")
        }[event_type],
    )
    monkeypatch.setattr(
        repository.credit,
        "get_history",
        lambda _simulation_id, _player_id: CreditHistoryDTO(loans={}, events=[]),
    )
    monkeypatch.setattr(
        repository.portfolio, "get_patrimonial_history", lambda *_args: []
    )
    monkeypatch.setattr(repository.portfolio, "get_dividend_totals", lambda *_args: {})
    monkeypatch.setattr(repository.portfolio, "get_leverage_events", lambda *_args: [])
    monkeypatch.setattr(repository.corporate_event, "get_all", lambda *_args: [])
    monkeypatch.setattr(
        repository.stock,
        "get_stocks",
        lambda: [
            StockDTO(id=1, ticker="ABCD", name="Abcd", asset_class=AssetClass.STOCK)
        ],
    )
    monkeypatch.setattr(
        repository.stock,
        "get_classification",
        lambda: {"ABCD": StockSegmentDTO(sector="Financeiro", segment="Bancos")},
    )
    monkeypatch.setattr(
        repository.portfolio,
        "get_equity_events",
        lambda _simulation_id, _user_id, _since=None: [
            EquityEventDTO(
                simulation_id=1,
                player_id=PLAYER_ID,
                event_date=TODAY,
                ticker="ABCD",
                event_type=EquityEventType.BUY,
                quantity=Decimal(10),
                price=Decimal("10"),
                impact_factor=Decimal(1),
            )
        ],
    )
    monkeypatch.setattr(
        repository.fixed_income,
        "get_events",
        lambda _simulation_id, _user_id, _since=None: [
            (
                FIXED_ASSET,
                FixedIncomeEventDTO(
                    simulation_id=1,
                    player_id=PLAYER_ID,
                    asset_id=1,
                    event_type=FixedIncomeEventType.BUY,
                    amount=Decimal("1000"),
                    event_date=TODAY,
                ),
            )
        ],
    )


def _engine() -> SimulationEngine:
    return SimulationEngine(
        TODAY, simulation_id=1, end_date=date(2030, 1, 1), random_seed=1
    )


def _cashflows(events: list[BaseEventDTO]) -> list[tuple[CashflowEventType, Decimal]]:
    return [(e.event_type, e.amount) for e in events if isinstance(e, CashflowEventDTO)]


def test_portfolio_values_and_shares(player_book):
    """Patrimônio soma caixa, ações a preço de mercado e renda fixa; frações saem dele."""
    engine = _engine()
    engine.matching_engine.market_data.add_candle(
        Candle("ABCD", TODAY, open=11, high=12.5, low=10.5, close=12, volume=100)
    )

    portfolio = engine.get_portfolio(PLAYER)

    # 880 em caixa + 10 x R$ 12 + R$ 1.000 em CDB
    assert portfolio.cash == Decimal("880")
    assert portfolio.variable_income_value == Decimal("120")
    assert portfolio.fixed_income_value == Decimal("1000")
    assert portfolio.invested_value == Decimal("1120")
    assert portfolio.total_networth == Decimal("2000")
    assert portfolio.invested_pct == Decimal("0.56")
    assert portfolio.variable_income_pct == Decimal(120) / Decimal(1120)
    assert portfolio.fixed_income_pct == Decimal(1000) / Decimal(1120)
    # Aportes não contam como retorno: (2000 - (1000 + 600)) / 1600
    assert portfolio.total_return_pct == Decimal("0.25")
    assert portfolio.variable_income[0].return_value == Decimal("20")
    assert portfolio.fixed_income[0].return_value == 0
    assert [(s.sector, s.value, s.fraction) for s in portfolio.sectors] == [
        ("Financeiro", Decimal("120"), Decimal("1"))
    ]


def test_portfolio_shows_dividends_received_and_yields(
    player_book, monkeypatch: pytest.MonkeyPatch
):
    """Duas parcelas de R$ 0,60 em 12 meses: 10% sobre o preço de hoje (R$ 12) e 12% sobre o médio (R$ 10)."""
    monkeypatch.setattr(
        repository.corporate_event,
        "get_all",
        lambda *_args: [
            CorporateEventDTO(
                stock_id=1,
                ex_date=date(2019, month, 2),
                kind=CorporateEventKind.DIVIDEND,
                value=0.6,
            )
            for month in (10, 12)
        ],
    )
    # 10 ações recebendo R$ 0,60 duas vezes: R$ 12 no caixa
    monkeypatch.setattr(
        repository.portfolio,
        "get_dividend_totals",
        lambda *_args: {
            "ABCD": DividendTotal(total=Decimal("12"), recent=Decimal("12"))
        },
    )
    engine = _engine()
    engine.matching_engine.market_data.add_candle(
        Candle("ABCD", TODAY, open=11, high=12.5, low=10.5, close=12, volume=100)
    )

    portfolio = engine.get_portfolio(PLAYER)

    position = portfolio.variable_income[0]
    assert position.asset_class is AssetClass.STOCK
    assert position.dividend_yield_12m == Decimal("0.1")
    assert position.yield_on_cost == Decimal("0.12")
    assert position.dividends_received == Decimal("12")
    assert portfolio.dividends_total == Decimal("12")
    assert portfolio.dividends_12m == Decimal("12")


def test_balance_sheet_splits_equity_by_asset_class(
    player_book, monkeypatch: pytest.MonkeyPatch
):
    """A renda variável do snapshot sai aberta por tipo, e só com os tipos em carteira."""
    monkeypatch.setattr(
        repository.stock,
        "get_stocks",
        lambda: [
            StockDTO(id=1, ticker="ABCD", name="Abcd", asset_class=AssetClass.STOCK),
            StockDTO(id=2, ticker="FIIX11", name="Fiix", asset_class=AssetClass.FII),
            StockDTO(id=3, ticker="BTC", name="Bitcoin", asset_class=AssetClass.CRYPTO),
        ],
    )
    monkeypatch.setattr(
        repository.portfolio,
        "get_equity_events",
        lambda _simulation_id, _user_id, _since=None: [
            EquityEventDTO(
                simulation_id=1,
                player_id=PLAYER_ID,
                event_date=TODAY,
                ticker=ticker,
                event_type=EquityEventType.BUY,
                quantity=Decimal(quantity),
                price=Decimal(price),
                impact_factor=Decimal(1),
            )
            for ticker, quantity, price in [("ABCD", 10, 10), ("FIIX11", 2, 100)]
        ],
    )
    engine = _engine()
    for ticker, close in [("ABCD", 12), ("FIIX11", 95)]:
        engine.matching_engine.market_data.add_candle(
            Candle(
                ticker,
                TODAY,
                open=close,
                high=close,
                low=close,
                close=close,
                volume=100,
            )
        )

    balance = engine.balance_sheet(PLAYER)

    # 10 x R$ 12 em ações e 2 x R$ 95 em FII; a cripto nunca comprada fica de fora
    assert balance.equity_by_class == {
        AssetClass.STOCK: Decimal("120"),
        AssetClass.FII: Decimal("190"),
    }
    assert balance.total_equity == Decimal("310")


def test_current_price_without_candle_is_average_price(player_book):
    """Sem candle no buffer, o preço atual da posição é o preço médio."""
    position = Position("WXYZ")
    position.update_buy(Decimal("7.5"), Decimal(2))

    assert _engine().get_current_price(position) == Decimal("7.5")


def test_stock_catalog_is_reused_and_reloaded_for_a_new_simulation(
    player_book, monkeypatch: pytest.MonkeyPatch
):
    get_stocks = repository.stock.get_stocks
    calls = []

    def load():
        calls.append(True)
        return get_stocks()

    monkeypatch.setattr(repository.stock, "get_stocks", load)
    engine = _engine()
    first = engine.get_portfolio(PLAYER)
    assert engine.get_portfolio(PLAYER) == first
    engine.assess_income_tax(PLAYER_ID)
    engine.preview_order(PLAYER, "ABCD", OrderAction.SELL, Decimal(1), 12)
    assert calls == [True]

    # O catálogo não é global: uma nova partida vê o que a Central alterou.
    _engine().assess_income_tax(PLAYER_ID)
    assert calls == [True, True]


def test_add_cash_records_the_type_it_is_given(player_book, captured_events):
    """Cada movimento grava o tipo que o chamador passa, com o valor absoluto."""
    engine = _engine()

    engine.add_cash(PLAYER, Decimal("120"), CashflowEventType.DEBUG_DEPOSIT)
    engine.add_cash(
        PLAYER,
        Decimal("-50"),
        CashflowEventType.STOCK_BUY,
        ticker="BANK_A",
        quantity=Decimal("5"),
    )

    assert engine.get_cash(PLAYER) == Decimal("950")
    assert _cashflows(captured_events) == [
        (CashflowEventType.DEBUG_DEPOSIT, Decimal("120")),
        (CashflowEventType.STOCK_BUY, Decimal("50")),
    ]
    bought = captured_events[-1]
    assert isinstance(bought, CashflowEventDTO)
    assert (bought.ticker, bought.quantity) == ("BANK_A", Decimal("5"))


def test_add_cash_rejects_a_type_with_the_other_sign(player_book, captured_events):
    engine = _engine()

    with pytest.raises(ValueError, match="não move o caixa"):
        engine.add_cash(PLAYER, Decimal("-10"), CashflowEventType.STOCK_SELL)


def test_fund_offer_proceeds_have_their_own_event_type(player_book, captured_events):
    """O dinheiro da oferta pública entra no caixa como FUND_OFFER_PROCEEDS, e não como aporte."""
    engine = _engine()

    engine.credit_fund_offer(PLAYER, Decimal("300"))

    assert engine.get_cash(PLAYER) == Decimal("1180")
    assert _cashflows(captured_events) == [
        (CashflowEventType.FUND_OFFER_PROCEEDS, Decimal("300"))
    ]
    assert not CashflowEventType.FUND_OFFER_PROCEEDS.is_contribution


BANKER_A = client("banker-a")
BANKER_B = client("banker-b")


def test_offer_commission_is_one_percent_taken_from_the_raised_amount(
    player_book, captured_events
):
    """Uma oferta de R$ 100 mil paga R$ 1 mil ao Banqueiro e deixa R$ 99 mil na gestora."""
    engine = _engine()
    engine.use_offer_bankers(lambda: [BANKER_A])

    engine.credit_fund_offer(PLAYER, Decimal("100000"))

    assert engine.get_cash(PLAYER) == Decimal("99880")
    assert engine.get_cash(BANKER_A) == Decimal("1880")
    assert _cashflows(captured_events) == [
        (CashflowEventType.FUND_OFFER_PROCEEDS, Decimal("99000")),
        (CashflowEventType.OFFER_COMMISSION, Decimal("1000")),
    ]


def test_several_bankers_split_the_one_percent(player_book, captured_events):
    """A gestora perde sempre 1%: com dois Banqueiros, cada um recebe metade."""
    engine = _engine()
    engine.use_offer_bankers(lambda: [BANKER_A, BANKER_B])

    engine.credit_fund_offer(PLAYER, Decimal("100000"))

    assert _cashflows(captured_events) == [
        (CashflowEventType.FUND_OFFER_PROCEEDS, Decimal("99000")),
        (CashflowEventType.OFFER_COMMISSION, Decimal("500")),
        (CashflowEventType.OFFER_COMMISSION, Decimal("500")),
    ]
    assert engine.offer_commission_on(Decimal("100000")) == Decimal("1000")


def test_without_bankers_the_fund_keeps_the_whole_offer(player_book, captured_events):
    engine = _engine()
    engine.use_offer_bankers(lambda: [])

    engine.credit_fund_offer(PLAYER, Decimal("100000"))

    assert _cashflows(captured_events) == [
        (CashflowEventType.FUND_OFFER_PROCEEDS, Decimal("100000"))
    ]
    assert engine.offer_commission_on(Decimal("100000")) == Decimal(0)


def test_contribution_is_recorded_apart_from_deposit(player_book, captured_events):
    """Aporte mensal entra no caixa como CONTRIBUTION, separado de depósito."""
    engine = _engine()

    engine.add_contribution(PLAYER, Decimal("300"))

    assert engine.get_cash(PLAYER) == Decimal("1180")
    assert _cashflows(captured_events) == [
        (CashflowEventType.CONTRIBUTION, Decimal("300"))
    ]


def test_income_tax_payment_is_recorded_as_tax(player_book, captured_events):
    """O DARF sai do caixa como TAX, separado de um saque comum."""
    engine = _engine()

    engine.pay_income_tax(PLAYER, Decimal("750"))

    assert engine.get_cash(PLAYER) == Decimal("130")
    assert _cashflows(captured_events) == [(CashflowEventType.TAX, Decimal("750"))]


def test_preview_buy_uses_limit_price_and_cash(player_book):
    """Compra limitada: total pelo limite, caixa depois e o máximo que o caixa paga."""
    preview = _engine().preview_order(
        PLAYER, "ABCD", OrderAction.BUY, Decimal(10), 12.0
    )

    assert preview.price == Decimal("12.0")
    assert preview.total == Decimal("120.0")
    assert preview.cash_after == Decimal("760.0")
    assert preview.max_quantity == 73  # 880 // 12
    assert preview.tax is None


def test_preview_buy_shows_the_position_and_networth_share_after(player_book):
    """Comprar 10 a mercado de R$ 12: 20 cotas e R$ 240 de R$ 2.000 em ativos, 12% do patrimônio."""
    engine = _engine()
    engine.matching_engine.market_data.add_candle(
        Candle("ABCD", TODAY, open=11, high=12.5, low=10.5, close=12, volume=100)
    )

    preview = engine.preview_order(PLAYER, "ABCD", OrderAction.BUY, Decimal(10), 12.0)

    assert preview.held_after == 20
    assert preview.networth_share_after == Decimal("0.12")


def test_preview_sell_shows_the_position_and_networth_share_after(player_book):
    """Vender 4 de 10 a R$ 15: sobram 6 (R$ 72 a R$ 12) e o caixa sobe R$ 60, no lugar de R$ 48 da posição."""
    engine = _next_day_engine()
    engine.matching_engine.market_data.add_candle(
        Candle("ABCD", TODAY, open=11, high=12.5, low=10.5, close=12, volume=100)
    )

    assets_before = engine.get_portfolio(PLAYER).assets_value

    preview = engine.preview_order(PLAYER, "ABCD", OrderAction.SELL, Decimal(4), 15.0)

    assert preview.held_after == 6
    assert preview.networth_share_after == Decimal(72) / (assets_before + 60 - 48)


def _engine_with_short() -> SimulationEngine:
    """O jogador vendido em 10 ações a R$ 10, com R$ 150 de garantia, e a ação fechando a R$ 12."""
    engine = _engine()
    engine.matching_engine.market_data.add_candle(
        Candle("ABCD", TODAY, open=11, high=12.5, low=10.5, close=12, volume=100)
    )
    engine.broker.get_positions(PLAYER)["ABCD"] = Position(
        "ABCD", Decimal(-10), Decimal(0), Decimal(-100), Decimal(10)
    )
    engine.leverage.book(PLAYER)["ABCD"] = LeveredState(collateral=Decimal(150))
    return engine


def test_preview_market_buy_with_a_short_counts_the_guarantee_released(player_book):
    """Vendido em 10 com R$ 150 de garantia: o Máx passa de R$ 880 a R$ 12 (73) e vai a 85, e recomprar as 10 deixa o caixa em R$ 910."""
    engine = _engine_with_short()

    maximum = engine.preview_order(
        PLAYER, "ABCD", OrderAction.BUY, None, None, max_size=True
    )
    covering = engine.preview_order(PLAYER, "ABCD", OrderAction.BUY, Decimal(10), None)

    assert maximum.max_quantity == 85
    assert maximum.total == Decimal(85) * 12
    assert covering.max_quantity == 85
    assert covering.cash_after == Decimal("910")


def test_preview_limit_buy_with_a_short_counts_the_guarantee_the_buyback_releases(
    player_book,
):
    """A limitada de quem está vendido tem o mesmo teto da compra a mercado (85), e recomprar as 10 a R$ 12 (R$ 120) sai da garantia: o caixa fica em R$ 880."""
    engine = _engine_with_short()

    preview = engine.preview_order(PLAYER, "ABCD", OrderAction.BUY, Decimal(10), 12.0)

    assert preview.max_quantity == 85
    assert preview.cash_after == Decimal("880")


def test_preview_limit_buy_above_the_guarantee_reserves_only_what_it_does_not_pay(
    player_book,
):
    """Recomprar as 10 a R$ 20 (R$ 200) com R$ 150 de garantia reserva os R$ 50 que faltam."""
    engine = _engine_with_short()

    preview = engine.preview_order(PLAYER, "ABCD", OrderAction.BUY, Decimal(10), 20.0)

    assert preview.cash_after == Decimal("830")


def test_preview_short_sale_keeps_the_networth_as_the_base_of_the_share(player_book):
    """Vender 20 a R$ 12 tendo 10: 10 saem da carteira e 10 abrem vendidas (R$ 120). A garantia presa segue no patrimônio."""
    engine = _next_day_engine()
    engine.matching_engine.market_data.add_candle(
        Candle("ABCD", TODAY, open=11, high=12.5, low=10.5, close=12, volume=100)
    )
    assets_before = engine.assets_value(PLAYER)

    preview = engine.preview_order(
        PLAYER, "ABCD", OrderAction.SELL, Decimal(20), 12.0, leveraged=True
    )

    assert preview.held_after == -10
    assert preview.networth_share_after == Decimal(-120) / assets_before


def test_preview_margin_buy_keeps_the_networth_as_the_base_of_the_share(
    player_book, monkeypatch: pytest.MonkeyPatch
):
    """Comprar 100 a R$ 12 com margem: 110 ações (R$ 1.320) sobre o patrimônio de antes, sem contar o empréstimo como riqueza."""
    monkeypatch.setattr(
        leverage_module, "annual_index_rate", lambda *_args: Decimal("0.12")
    )
    engine = _next_day_engine()
    engine.matching_engine.market_data.add_candle(
        Candle("ABCD", TODAY, open=11, high=12.5, low=10.5, close=12, volume=100)
    )
    assets_before = engine.assets_value(PLAYER)

    preview = engine.preview_order(
        PLAYER, "ABCD", OrderAction.BUY, Decimal(100), 12.0, leveraged=True
    )

    assert preview.held_after == 110
    assert preview.networth_share_after == Decimal(1320) / assets_before


def test_preview_partial_buyback_counts_the_released_guarantee_once(player_book):
    """Recomprar 4 das 10 vendidas a R$ 12: ficam 6 vendidas (R$ 72), e a garantia que volta ao caixa já era do patrimônio."""
    engine = _engine_with_short()
    assets_before = engine.assets_value(PLAYER)

    preview = engine.preview_order(PLAYER, "ABCD", OrderAction.BUY, Decimal(4), 12.0)

    assert preview.held_after == -6
    assert preview.networth_share_after == Decimal(-72) / assets_before


def test_preview_margin_limit_buy_with_a_short_is_refused(player_book):
    """A limitada com margem de quem está vendido é recusada: o Máx é 0 e a prévia traz o motivo."""
    engine = _engine_with_short()

    preview = engine.preview_order(
        PLAYER, "ABCD", OrderAction.BUY, Decimal(10), 12.0, leveraged=True
    )

    assert preview.max_quantity == 0
    assert preview.leverage is not None
    assert (
        preview.leverage.refusal
        == "Recompre a venda a descoberto antes de comprar com margem"
    )


def test_preview_sell_shows_how_many_shares_can_be_sold_short(player_book):
    """Vendidas as 10 livres, o caixa vai de R$ 880 a R$ 1.000 e sustenta 50% de cada venda: 1.000 / 0,5 / R$ 12 = 166 ações. O Máx de venda segue nas 10 livres."""
    engine = _next_day_engine()
    engine.matching_engine.market_data.add_candle(
        Candle("ABCD", TODAY, open=11, high=12.5, low=10.5, close=12, volume=100)
    )

    preview = engine.preview_order(PLAYER, "ABCD", OrderAction.SELL, Decimal(4), None)

    assert preview.max_quantity == 10
    assert preview.max_short_quantity == 166


def test_preview_max_short_quantity_is_absent_for_an_asset_that_cannot_be_sold_short(
    player_book,
):
    engine = _engine()
    engine.stocks["ABCD"] = StockDTO(
        id=1, ticker="ABCD", name="Abcd", asset_class=AssetClass.CRYPTO
    )
    engine.matching_engine.market_data.add_candle(
        Candle("ABCD", TODAY, open=11, high=12.5, low=10.5, close=12, volume=100)
    )

    preview = engine.preview_order(PLAYER, "ABCD", OrderAction.SELL, Decimal(4), None)

    assert preview.max_short_quantity is None


def _equity_event(
    event_type: EquityEventType, day: date, quantity: int, price: str
) -> EquityEventDTO:
    return EquityEventDTO(
        simulation_id=1,
        player_id=PLAYER_ID,
        event_date=day,
        ticker="ABCD",
        event_type=event_type,
        quantity=Decimal(quantity),
        price=Decimal(price),
        impact_factor=Decimal(1),
    )


def _next_day_engine() -> SimulationEngine:
    """Um pregão depois da compra: a venda não é day trade."""
    return SimulationEngine(
        date(2020, 1, 7), simulation_id=1, end_date=date(2030, 1, 1), random_seed=1
    )


def test_preview_sell_within_exemption_has_no_tax(player_book):
    """Venda que deixa o mês abaixo de R$ 20 mil em ações: lucro sem IR."""
    preview = _next_day_engine().preview_order(
        PLAYER, "ABCD", OrderAction.SELL, Decimal(10), 15.0
    )

    assert preview.max_quantity == 10
    assert preview.profit == Decimal("50.0")
    assert preview.month_sales_after == Decimal("150.0")
    assert preview.tax == 0


def test_preview_sell_above_exemption_pays_fifteen_percent(player_book):
    """Venda que passa dos R$ 20 mil no mês: 15% sobre o lucro."""
    preview = _next_day_engine().preview_order(
        PLAYER, "ABCD", OrderAction.SELL, Decimal(10), 2500.0
    )

    # Lucro (2500 - 10) x 10 = 24.900; 15% = 3.735
    assert preview.profit == Decimal("24900.0")
    assert preview.tax == Decimal("3735.00")
    assert preview.tax_due_date is not None


def test_preview_sell_takes_the_closed_months_loss_from_the_ledger(
    player_book, monkeypatch: pytest.MonkeyPatch
):
    """O prejuízo de dezembro, fechado na cópia, abate o ganho da venda de janeiro: 15% de (24.900 - 50) = 3.727,50."""

    def history(_simulation_id, _user_id, since=None):
        events = [
            _equity_event(EquityEventType.BUY, date(2019, 11, 4), 20, "10"),
            _equity_event(EquityEventType.SELL, date(2019, 12, 3), 10, "5"),
        ]
        return [e for e in events if since is None or e.event_date >= since]

    monkeypatch.setattr(repository.portfolio, "get_equity_events", history)
    engine = _next_day_engine()

    preview = engine.preview_order(
        PLAYER, "ABCD", OrderAction.SELL, Decimal(10), 2500.0
    )

    assert engine._tax_ledgers[PLAYER_ID].next_month == (2020, 1)
    assert preview.profit == Decimal("24900.0")
    assert preview.tax == Decimal("3727.50")
    assert preview.month_sales_after == Decimal("25000.0")


@pytest.mark.parametrize("asset_class", [AssetClass.FII, AssetClass.ETF])
def test_preview_of_a_class_without_exemption_has_no_limit_nor_month_sales(
    player_book, monkeypatch: pytest.MonkeyPatch, asset_class: AssetClass
):
    monkeypatch.setattr(
        repository.stock,
        "get_stocks",
        lambda: [StockDTO(id=1, ticker="ABCD", name="Abcd", asset_class=asset_class)],
    )

    preview = _next_day_engine().preview_order(
        PLAYER, "ABCD", OrderAction.SELL, Decimal(10), 15.0
    )

    assert preview.exemption_limit is None
    assert preview.month_sales_before is None
    assert preview.month_sales_after is None
    assert preview.tax == Decimal("10.00" if asset_class is AssetClass.FII else "7.50")
    assert preview.tax_parts[0].profit == Decimal(50)


def test_preview_month_sales_leave_out_the_short_part_of_the_sale(player_book):
    """Vender 30 com 10 em carteira: só as 10 entram nas vendas do mês."""
    preview = _next_day_engine().preview_order(
        PLAYER, "ABCD", OrderAction.SELL, Decimal(30), 15.0
    )

    assert preview.month_sales_before == 0
    assert preview.month_sales_after == Decimal(150)


def test_preview_and_portfolio_follow_the_measure_of_the_government(player_book):
    """Alíquota a 30% e isenção zerada: a venda pequena paga, e a carteira mostra as regras novas."""
    engine = _next_day_engine()
    engine.use_tax_policy(
        PolicyTimeline(
            [
                measure(MeasureKind.STOCK_PROFIT_RATE, "0.30", effective=TODAY, id=1),
                measure(MeasureKind.STOCK_EXEMPTION, "0", effective=TODAY, id=2),
            ]
        ).on
    )
    preview = engine.preview_order(PLAYER, "ABCD", OrderAction.SELL, Decimal(10), 15.0)
    rules = engine.get_portfolio(PLAYER).income_tax_rules

    assert preview.exemption_limit == 0
    assert [(p.rate, p.profit) for p in preview.tax_parts] == [
        (Decimal("0.30"), Decimal(50))
    ]
    assert (rules.common.rate, rules.common.exemption_limit) == (Decimal("0.30"), 0)
    assert (rules.day_trade.rate, rules.day_trade.exemption_limit) == (
        Decimal("0.20"),
        None,
    )
    assert rules.fii.rate == Decimal("0.20")
    assert rules.crypto.exemption_limit == Decimal(35000)


def test_player_joining_mid_match_gets_the_starting_deposit_and_the_day_snapshot(
    player_book, captured_events, monkeypatch: pytest.MonkeyPatch
):
    """Quem entra com a partida em andamento recebe o depósito inicial datado de hoje e o snapshot do dia."""
    sim = bare_simulation()
    sim._engine = _engine()
    sim.settings = cast(
        "SimulationDTO", SimpleNamespace(id=1, starting_cash=Decimal("500"))
    )
    sim.statistics = ReportCache()
    sim._life = None
    user = PlayerDTO(id=USER_ID, user_id=USER_ID, client_id=PLAYER, nickname="Duda")
    monkeypatch.setattr(repository.player, "participants", lambda _id: [user])
    snapshots = []
    monkeypatch.setattr(
        Simulation, "_snapshot_users", lambda _, users: snapshots.extend(users)
    )
    monkeypatch.setattr(EventManager, "flush", lambda: None)

    sim.add_player(user, Decimal("500"))

    assert _cashflows(captured_events) == [
        (CashflowEventType.INITIAL_DEPOSIT, Decimal("500"))
    ]
    assert [e.event_date for e in captured_events] == [TODAY]
    assert snapshots == [user]
    assert sim._participants() == [user]
    assert sim._client_of_player(USER_ID) == PLAYER


@pytest.fixture
def crypto_book(player_book, monkeypatch: pytest.MonkeyPatch):
    """A carteira do jogador num catálogo com um ativo de cripto."""
    monkeypatch.setattr(
        repository.stock,
        "get_stocks",
        lambda: [
            StockDTO(id=1, ticker="ABCD", name="Abcd", asset_class=AssetClass.STOCK),
            StockDTO(id=2, ticker="BTC", name="Bitcoin", asset_class=AssetClass.CRYPTO),
        ],
    )


def test_preview_crypto_accepts_a_fraction_and_rounds_the_maximum_down(crypto_book):
    """Cripto compra fração: o máximo do caixa (R$ 880) vem em oito casas, para baixo."""
    preview = _engine().preview_order(
        PLAYER, "BTC", OrderAction.BUY, Decimal("0.5"), 3.0
    )

    assert preview.total == Decimal("1.5")
    assert preview.max_quantity == Decimal("293.33333333")


def test_preview_stock_maximum_stays_whole(crypto_book):
    """Fora da cripto, o máximo continua em unidades inteiras."""
    preview = _engine().preview_order(PLAYER, "ABCD", OrderAction.BUY, Decimal(1), 12.0)

    assert preview.max_quantity == Decimal("73")


def test_fraction_is_refused_outside_crypto(crypto_book):
    """Ação, FII, ETF e BDR só negociam unidades inteiras."""
    engine = _engine()

    with pytest.raises(UnprocessableEntityError, match="inteira"):
        engine.preview_order(PLAYER, "ABCD", OrderAction.BUY, Decimal("0.5"), 12.0)
    with pytest.raises(UnprocessableEntityError, match="inteira"):
        engine.check_quantity("ABCD", Decimal("1.5"))
    engine.check_quantity("ABCD", Decimal("2.00000000"))
    engine.check_quantity("BTC", Decimal("0.00000001"))


def test_dollar_of_the_day_is_one_without_a_history_source():
    assert _engine().dollar_on(TODAY) == Decimal(1)


def test_dollar_of_the_day_is_the_history_and_the_government_deviation_scales_it():
    engine = _engine()
    engine.use_dollar_history(lambda _day: Decimal(5))

    assert engine.dollar_today() == Decimal(5)

    # O governo desvia o dólar da história por um fator do dia
    engine.use_dollar_factor(lambda _day: 1.1)

    assert engine.dollar_today() == Decimal("5.5")
