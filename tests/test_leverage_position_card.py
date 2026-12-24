"""O que o card da posição lê da operação alavancada, e onde a venda a descoberto e a margem valem."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest

from backend.core.enum import AssetClass
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.features.variable_income.entities.order import MarketOrder
from tests.fakes import bare_simulation
from tests.test_leverage import (
    BUY,
    PLAYER,
    SELL,
    TICKER,
    LeverageEngine,
    _market,
    _trade,
    isolated,  # noqa: F401
    open_margin,
    open_short,
    short_with_fixed_income_complement,
)


def _info(engine: LeverageEngine, price: int | str):
    info = engine.leverage.position_info(PLAYER, TICKER, Decimal(price))
    assert info is not None
    return info


def test_own_share_of_a_short_falls_as_the_price_rises():
    """Vendido em 100 a R$ 40 (garantia R$ 6.000): a R$ 31 a parte do jogador é 93,5%; a R$ 40 é 50%."""
    engine = LeverageEngine("10000")
    open_short(engine, 100, 40)

    assert _info(engine, 40).share == Decimal("0.5")
    # Com o preço em R$ 31 a operação vale R$ 6.000 - R$ 3.100 = R$ 2.900 sobre R$ 3.100 devidos
    assert _info(engine, 31).share.quantize(Decimal("0.001")) == Decimal("0.935")


def test_short_card_lines_carry_the_collateral_split_and_the_costs():
    """Garantia em caixa e renda fixa bloqueada vêm da abertura; aluguel e proventos pagos começam zerados."""
    engine = short_with_fixed_income_complement()

    info = _info(engine, 40)

    assert (info.collateral, info.fi_block) == (Decimal("4500"), Decimal("1500"))
    assert (info.charges_paid, info.dividends_paid) == (0, 0)
    assert info.side.value == "short"


def test_margin_card_lines_carry_the_loan_and_a_share_of_fifty_percent():
    """Comprada com margem em 100 a R$ 40: R$ 2.000 emprestados, sem garantia em caixa, parte de 50%."""
    engine = LeverageEngine("4000")
    open_margin(engine, 100, 40)

    info = _info(engine, 40)

    assert info.loan == Decimal("2000")
    assert info.collateral == 0
    assert info.share == Decimal("0.5")
    assert info.side.value == "margin"


def test_selling_margin_shares_releases_the_fixed_income_block():
    """Sem caixa, a metade própria da margem fica na renda fixa bloqueada; vender tudo paga o empréstimo primeiro e solta o bloqueio."""
    engine = LeverageEngine("0")
    engine.fixed_broker.daily = Decimal("3000")
    open_margin(engine, 100, 40)
    assert engine.leverage.fi_blocked(PLAYER) == Decimal("2000")
    # Sem caixa, o banco empresta a compra inteira e a parte própria fica na renda fixa bloqueada
    assert _info(engine, 40).loan == Decimal("4000")

    _trade(engine, _market(SELL, 100, False), 40)

    assert engine.leverage.state(PLAYER, TICKER) is None
    assert engine.leverage.fi_blocked(PLAYER) == 0
    # A venda de R$ 4.000 quita o empréstimo inteiro e não sobra caixa
    assert engine.cash[PLAYER] == 0
    assert engine.fixed_broker.daily == Decimal("3000")


@pytest.mark.parametrize(
    ("asset_class", "allowed"),
    [
        (AssetClass.STOCK, True),
        (AssetClass.FII, True),
        (AssetClass.ETF, True),
        (AssetClass.BDR, True),
        (AssetClass.CRYPTO, False),
        (AssetClass.FUND, False),
    ],
)
def test_leverage_only_opens_on_the_leasable_classes(
    asset_class: AssetClass, allowed: bool
):
    """Ação, FII, ETF e BDR abrem operação alavancada; cripto e cota de gestora são recusadas."""
    engine = LeverageEngine("10000")
    engine.stocks = cast(Any, {TICKER: SimpleNamespace(id=1, asset_class=asset_class)})
    simulation = bare_simulation()
    simulation._engine = engine
    order = _market(SELL, 10, True)

    if allowed:
        simulation._ensure_can_leverage(order, by_policy=False)
    else:
        with pytest.raises(UnprocessableEntityError):
            simulation._ensure_can_leverage(order, by_policy=False)


@pytest.mark.parametrize("action", [BUY, SELL])
def test_leverage_is_refused_to_a_strategy_and_to_the_sovereign_fund(action):
    """A ordem de estratégia (política) e o Fundo Soberano recusam a operação alavancada nos dois lados."""
    engine = LeverageEngine("10000")
    simulation = bare_simulation()
    simulation._engine = engine
    order = cast(MarketOrder, _market(action, 10, True))

    with pytest.raises(ConflictError):
        simulation._ensure_can_leverage(order, by_policy=True)

    sovereign = SimpleNamespace(client_id=order.client_id)
    simulation._government = cast(
        Any, SimpleNamespace(sovereign_fund=lambda: sovereign)
    )
    with pytest.raises(ConflictError):
        simulation._ensure_can_leverage(order, by_policy=False)
