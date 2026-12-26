"""Negócios, giro e custo de impacto de cada jogador."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.daily_equity_flow import DailyEquityFlowDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.enum import AssetClass, EquityEventType
from backend.features.statistics import operations
from backend.features.variable_income.price_impact import PriceImpact

BUY, SELL = EquityEventType.BUY, EquityEventType.SELL
JAN, FEB = date(2020, 1, 6), date(2020, 2, 3)


def trade(
    day: date,
    kind: EquityEventType,
    quantity: int,
    price: str,
    impact_factor: str = "1",
):
    return EquityEventDTO(
        simulation_id=1,
        player_id=1,
        event_date=day,
        ticker="ITUB4",
        event_type=kind,
        quantity=Decimal(quantity),
        price=Decimal(price),
        impact_factor=Decimal(impact_factor),
    )


def test_impact_cost_charges_buys_above_and_sells_below_history():
    """
    Compra de 100 a R$ 11 com fator 1,1 (histórico R$ 10) custa R$ 100; venda de
    100 a R$ 9 com fator 0,9 (histórico R$ 10) custa mais R$ 100.
    """
    trades = [
        trade(JAN, BUY, 100, "11", "1.1"),
        trade(FEB, SELL, 100, "9", "0.9"),
    ]
    cost = operations.impact_cost(trades, enabled=True)

    assert cost is not None
    assert float(cost) == pytest.approx(200)


def test_selling_above_history_is_a_gain():
    cost = operations.impact_cost([trade(JAN, SELL, 100, "11", "1.1")], enabled=True)

    assert cost is not None
    assert float(cost) == pytest.approx(-100)


def test_impact_cost_is_none_with_impact_disabled():
    assert operations.impact_cost([trade(JAN, BUY, 1, "10")], enabled=False) is None


def test_only_market_buys_and_sells_carry_the_impact():
    trades = [
        trade(JAN, EquityEventType.SPLIT, 100, "0", "1.1"),
        trade(JAN, EquityEventType.FRACTION_SELL, 1, "5", "1.1"),
    ]

    assert operations.impact_cost(trades, enabled=True) == Decimal(0)


def test_impact_cost_from_the_recorded_factor_matches_the_rebuilt_one(
    monkeypatch: pytest.MonkeyPatch,
):
    """
    O fator que cada execução grava no dia dela dá o mesmo custo que reconstruir o fator
    dos eventos: a compra de segunda e a venda de terça empurram o preço dos dias seguintes.
    """
    monday, tuesday, wednesday, thursday = (date(2020, 1, d) for d in (6, 7, 8, 9))
    flows = [
        DailyEquityFlowDTO(ticker="ITUB4", flow_date=monday, quantity=Decimal(300_000)),
        DailyEquityFlowDTO(
            ticker="ITUB4", flow_date=tuesday, quantity=Decimal(-149_900)
        ),
        DailyEquityFlowDTO(ticker="ITUB4", flow_date=wednesday, quantity=Decimal(-200)),
        DailyEquityFlowDTO(ticker="ITUB4", flow_date=thursday, quantity=Decimal(50)),
    ]
    monkeypatch.setattr(
        repository.event,
        "get_daily_equity_flow",
        lambda simulation_id, since=None, ticker=None: [
            f for f in flows if since is None or f.flow_date >= since
        ],
    )
    monkeypatch.setattr(
        repository.stock,
        "get_average_volumes",
        lambda ticker, days, window, simulation_id=None: dict.fromkeys(
            days, 1_000_000.0
        ),
    )
    monkeypatch.setattr(
        repository.stock,
        "get_asset_classes",
        lambda _simulation_id: {"ITUB4": AssetClass.STOCK},
    )

    price_impact = PriceImpact(1, enabled=True, k=0.02, decay_days=20)
    executions = [
        (monday, BUY, 300_000, "10"),
        (tuesday, BUY, 100, "10.05"),
        (tuesday, SELL, 150_000, "10.05"),
        (wednesday, SELL, 200, "10.02"),
        (thursday, BUY, 50, "9.98"),
    ]
    recorded = []
    for day in (monday, tuesday, wednesday, thursday):
        price_impact.refresh(day)
        factor = Decimal(str(price_impact.factor("ITUB4", day)))
        recorded += [
            trade(d, kind, quantity, price, str(factor))
            for d, kind, quantity, price in executions
            if d == day
        ]
        # A corretora grava cada execução na memória do impacto
        for d, kind, quantity, _price in executions:
            if d == day:
                price_impact.record("ITUB4", d, Decimal(kind.quantity_sign * quantity))

    rebuilt = PriceImpact(1, enabled=True, k=0.02, decay_days=20).factors_on(
        "ITUB4", [monday, tuesday, wednesday, thursday]
    )
    expected = sum(
        (
            t.event_type.quantity_sign
            * t.quantity
            * (t.price - t.price / Decimal(str(rebuilt[t.event_date])))
            for t in recorded
        ),
        Decimal(0),
    )

    assert {t.impact_factor for t in recorded} != {Decimal(1)}
    assert operations.impact_cost(recorded, enabled=True) == expected


def test_turnover_and_monthly_volume():
    """R$ 3.000 negociados sobre patrimônio médio de R$ 1.500: girou 2 vezes."""
    trades = [
        trade(JAN, BUY, 100, "10"),
        trade(FEB, SELL, 50, "20"),
        trade(FEB, BUY, 50, "20"),
    ]
    history = [
        PatrimonialHistoryDTO(
            snapshot_date=day,
            total_networth=Decimal(networth),
            total_equity=Decimal(0),
            total_fixed=Decimal(0),
            total_cash=Decimal(networth),
            total_contribution=Decimal(0),
        )
        for day, networth in ((JAN, "1000"), (FEB, "2000"))
    ]

    assert operations.traded_volume(trades) == Decimal("3000")
    assert operations.turnover(trades, history) == Decimal("2")
    assert [
        (m.month, m.bought, m.sold) for m in operations.monthly_volume(trades, history)
    ] == [
        (date(2020, 1, 1), Decimal("1000"), Decimal("0")),
        (date(2020, 2, 1), Decimal("1000"), Decimal("1000")),
    ]


def test_the_traded_volume_counts_only_what_was_bought_and_sold():
    """As cotas recebidas na integralização mudam de carteira sem negócio."""
    trades = [
        trade(JAN, EquityEventType.TRANSFER_IN, 1000, "100"),
        trade(JAN, BUY, 100, "10"),
        trade(FEB, SELL, 50, "20"),
    ]

    assert operations.traded_volume(trades) == Decimal("2000")


def test_monthly_volume_covers_months_without_trades():
    """Março sem negócio entra zerado: o mapa de calor mostra o período inteiro."""
    march = date(2020, 3, 2)
    history = [
        PatrimonialHistoryDTO(
            snapshot_date=day,
            total_networth=Decimal(1000),
            total_equity=Decimal(0),
            total_fixed=Decimal(0),
            total_cash=Decimal(1000),
            total_contribution=Decimal(0),
        )
        for day in (JAN, march)
    ]

    months = operations.monthly_volume([trade(JAN, BUY, 1, "10")], history)

    assert [(m.month, m.bought, m.buy_count) for m in months] == [
        (date(2020, 1, 1), Decimal("10"), 1),
        (date(2020, 3, 1), Decimal("0"), 0),
    ]


@pytest.mark.parametrize(
    ("value", "style"),
    [
        (None, None),
        (Decimal("0.4"), "Segura"),
        (Decimal("1.96"), "Moderado"),
        (Decimal("2.94"), "Ativo"),
        (Decimal("4.81"), "Muito ativo"),
    ],
)
def test_turnover_style_names_how_much_the_portfolio_turned(value, style):
    assert operations.turnover_style(value) == style


def test_split_is_not_a_trade_and_the_fraction_counts_as_a_sale():
    trades = [
        trade(JAN, BUY, 100, "10"),
        trade(JAN, EquityEventType.SPLIT, 100, "0"),
        trade(JAN, EquityEventType.FRACTION_SELL, 1, "5"),
    ]
    history = [
        PatrimonialHistoryDTO(
            snapshot_date=JAN,
            total_networth=Decimal(1000),
            total_equity=Decimal(0),
            total_fixed=Decimal(0),
            total_cash=Decimal(1000),
            total_contribution=Decimal(0),
        )
    ]

    [month] = operations.monthly_volume(trades, history)

    assert (month.buy_count, month.sell_count) == (1, 1)
    assert (month.bought, month.sold) == (Decimal(1000), Decimal(5))
