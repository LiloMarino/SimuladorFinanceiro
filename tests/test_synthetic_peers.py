"""Vantagem sobre os pares: o futuro gerado devolve metade dela aos pares de mesma classe e moeda."""

from dataclasses import replace
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

from backend.core.enum import AssetClass, Currency
from backend.features.import_data import synthetic
from backend.features.import_data.synthetic import MarketHistory, SeriesGenerator
from tests.test_synthetic_series import UNTIL, build_history, log_returns

STRONG_DRIFT = 0.001
PRICE_COLUMNS = ["open", "high", "low", "close"]


def with_drift(bars: pd.DataFrame, drift: float) -> pd.DataFrame:
    """Os mesmos pregões com `drift` a mais no retorno log de cada dia."""
    factor = np.exp(drift * np.arange(len(bars)))
    out = bars.copy()
    out[PRICE_COLUMNS] = bars[PRICE_COLUMNS].mul(factor, axis=0)
    return out


def peers_history(second_currency: Currency = Currency.BRL) -> MarketHistory:
    """BANK_A (mais forte) e BANK_B são ações; POWER e BANK_C são ETFs da mesma moeda."""
    base = build_history()
    assets = dict(base.assets)
    assets["BANK_A"] = replace(
        assets["BANK_A"],
        bars=with_drift(assets["BANK_A"].bars, STRONG_DRIFT),
        asset_class=AssetClass.STOCK,
        currency=Currency.BRL,
    )
    assets["BANK_B"] = replace(
        assets["BANK_B"], asset_class=AssetClass.STOCK, currency=second_currency
    )
    assets["POWER"] = replace(
        assets["POWER"], asset_class=AssetClass.ETF, currency=Currency.BRL
    )
    assets["BANK_C"] = replace(
        assets["BANK_C"], asset_class=AssetClass.ETF, currency=Currency.BRL
    )
    return MarketHistory(assets, base.indicators)


def generate(history: MarketHistory, ticker: str, discounted: bool) -> pd.DataFrame:
    """Os pregões gerados de um ativo, com o desconto do módulo ou sem desconto nenhum."""
    with patch.object(
        synthetic,
        "PEER_ADVANTAGE_DISCOUNT",
        synthetic.PEER_ADVANTAGE_DISCOUNT if discounted else 0.0,
    ):
        generated = SeriesGenerator(history).generate(UNTIL, seed=5, tickers=[ticker])
    return generated.assets[ticker]


def mean_return(bars: pd.DataFrame) -> float:
    return float(log_returns(bars["close"]).mean())


def real_advantage(history: MarketHistory) -> float:
    """Retorno médio diário de BANK_A menos o de BANK_B, nos pregões que os dois têm."""
    own = log_returns(history.assets["BANK_A"].bars["close"])
    peer = log_returns(history.assets["BANK_B"].bars["close"])
    return float(np.mean(own - peer))


def test_stronger_asset_gives_back_half_of_its_advantage_over_peers():
    history = peers_history()
    advantage = real_advantage(history)
    assert advantage > STRONG_DRIFT / 2

    shift = mean_return(generate(history, "BANK_A", True)) - mean_return(
        generate(history, "BANK_A", False)
    )

    assert shift == pytest.approx(-0.5 * advantage, rel=1e-6)


def test_weaker_peer_gains_what_the_stronger_gives_back():
    history = peers_history()
    advantage = real_advantage(history)

    shift = mean_return(generate(history, "BANK_B", True)) - mean_return(
        generate(history, "BANK_B", False)
    )

    assert shift == pytest.approx(0.5 * advantage, rel=1e-6)


@pytest.mark.parametrize("ticker", ["POWER", "BANK_C"])
def test_etf_with_peer_of_same_class_and_currency_is_unchanged(ticker):
    history = peers_history()

    pd.testing.assert_frame_equal(
        generate(history, ticker, False), generate(history, ticker, True)
    )


def test_other_currency_is_not_a_peer():
    history = peers_history(second_currency=Currency.USD)

    pd.testing.assert_frame_equal(
        generate(history, "BANK_A", False), generate(history, "BANK_A", True)
    )


def test_daily_volatility_does_not_change():
    history = peers_history()

    before = log_returns(generate(history, "BANK_A", False)["close"])
    after = log_returns(generate(history, "BANK_A", True)["close"])

    assert after.std() == pytest.approx(before.std(), rel=1e-9)
