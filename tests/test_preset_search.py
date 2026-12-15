"""O espaço de busca dos presets e o recorte das sementes entre processos."""

from __future__ import annotations

from decimal import Decimal
from typing import cast

import optuna
import pytest

from backend.core.dto.strategy import AssetTargetDTO, StrategyParamValue
from backend.core.enum import AssetRule, BacktestPriceImpact, StrategyKey, TargetKind
from backend.features.strategy.base_strategy import MAX_TARGETS_SUM
from backend.features.strategy.registry import STRATEGIES
from scripts.optimize_presets import SliceTask, play_slice, split_seeds
from scripts.preset_search import sample_params, searchable
from tests.test_backtest import events  # noqa: F401
from tests.test_monte_carlo import fresh_draft_marks  # noqa: F401
from tests.test_simulation_loader import started  # noqa: F401

optuna.logging.set_verbosity(optuna.logging.WARNING)

KNOWN_TICKERS = {"BOVA11", "PETR4", "VALE3"}
SAMPLES = 200
# Só estes campos dependem de outro parâmetro: a janela longa e a venda do IFR
CROSS_FIELDS = {"long_window", "sell_above"}


def targets_of(params: dict[str, StrategyParamValue]) -> list[AssetTargetDTO]:
    return cast(list[AssetTargetDTO], params.get("targets", []))


def draw(strategy, seed: int):
    study = optuna.create_study(sampler=optuna.samplers.RandomSampler(seed=seed))
    return sample_params(strategy, study.ask())


def fixed(strategy, values: dict):
    return sample_params(strategy, optuna.trial.FixedTrial(values))


def test_the_search_covers_every_strategy_without_an_expansion():
    keys = {strategy.key for strategy in searchable()}

    assert StrategyKey.FUND_QUOTAS not in keys
    assert StrategyKey.STATE_COMPANIES not in keys
    assert keys == {s.key for s in STRATEGIES.values() if s.requires_expansion is None}


@pytest.mark.parametrize("strategy", searchable(), ids=lambda s: s.key.value)
def test_the_drawn_params_pass_the_validation(strategy):
    refused = 0
    for seed in range(SAMPLES):
        params = draw(strategy, seed)
        errors = strategy.validate(params, KNOWN_TICKERS)
        assert set(errors) <= CROSS_FIELDS, errors
        refused += bool(errors)

    # A recusa pela regra entre dois campos é rara, e a busca a troca por outro candidato
    assert refused < SAMPLES // 2


@pytest.mark.parametrize("strategy", searchable(), ids=lambda s: s.key.value)
def test_the_own_list_of_stocks_is_never_drawn(strategy):
    for seed in range(SAMPLES):
        params = draw(strategy, seed)
        assert params.get("asset_rule") != AssetRule.CUSTOM.value
        assert "tickers" not in params
        for target in targets_of(params):
            assert target.get("kind") is not TargetKind.STOCK
            assert target.get("rule") != AssetRule.CUSTOM.value


def test_the_param_released_by_another_is_only_drawn_when_the_other_is_on():
    strategy = STRATEGIES[StrategyKey.RSI]

    off = fixed(
        strategy,
        {
            "period": 14,
            "buy_below": 30,
            "sell_above": 70,
            "cash_pct": 50,
            "asset_rule": AssetRule.MOST_TRADED.value,
            "asset_count": 10,
            "leverage": False,
        },
    )

    # Sem `target_debt` nos valores o sorteio falharia se o sorteasse; o padrão entra só para a validação
    assert off["target_debt"] == 20
    assert off["leverage"] is False
    assert strategy.validate(off, KNOWN_TICKERS) == {}
    for seed in range(SAMPLES):
        trial = optuna.create_study(
            sampler=optuna.samplers.RandomSampler(seed=seed)
        ).ask()
        params = sample_params(strategy, trial)
        assert ("target_debt" in trial.params) == params["leverage"]


def rebalance_weights(**weights: int) -> dict:
    values = {
        f"weight_{kind.value}": 0 for kind in TargetKind if kind is not TargetKind.STOCK
    }
    values.update({f"weight_{name}": weight for name, weight in weights.items()})
    return {
        **values,
        "target_rule": AssetRule.MOST_TRADED.value,
        "target_count": 10,
        "max_deviation": 5,
        "max_imbalance": 8,
        "cash_threshold": 1000,
        "leverage": False,
    }


def test_the_rebalance_weights_sum_the_whole_portfolio_with_the_remainder_in_the_cdi():
    strategy = STRATEGIES[StrategyKey.TARGET_REBALANCE]

    params = fixed(
        strategy,
        rebalance_weights(
            treasury_prefixed=5, treasury_ipca=5, dollar_account=5, daily_cdi=0
        ),
    )
    shares = {t.get("kind"): t["target_pct"] for t in targets_of(params)}

    assert sum(shares.values()) == MAX_TARGETS_SUM
    assert shares == {
        TargetKind.TREASURY_PREFIXED: 33,
        TargetKind.TREASURY_IPCA: 33,
        TargetKind.DOLLAR_ACCOUNT: 33,
        TargetKind.DAILY_CDI: 1,
    }
    assert strategy.validate(params, KNOWN_TICKERS) == {}


def test_a_zero_weight_removes_the_target():
    strategy = STRATEGIES[StrategyKey.TARGET_REBALANCE]

    params = fixed(strategy, rebalance_weights(rule_stocks=50, daily_cdi=50))
    kinds = [t.get("kind") for t in targets_of(params)]

    assert kinds == [TargetKind.RULE_STOCKS, TargetKind.DAILY_CDI]
    assert [t["target_pct"] for t in targets_of(params)] == [50, 50]


def test_without_any_weight_the_targets_come_empty_and_the_validation_refuses_them():
    strategy = STRATEGIES[StrategyKey.TARGET_REBALANCE]

    params = fixed(strategy, rebalance_weights())

    assert targets_of(params) == []
    assert "targets" in strategy.validate(params, KNOWN_TICKERS)


def test_the_seeds_are_split_in_contiguous_slices_with_the_extra_ones_first():
    assert split_seeds(1, 30, 6) == [(1, 5), (6, 5), (11, 5), (16, 5), (21, 5), (26, 5)]
    assert split_seeds(1, 7, 3) == [(1, 3), (4, 2), (6, 2)]
    assert split_seeds(10, 2, 6) == [(10, 1), (11, 1)]


def test_the_cdi_candidate_ends_equal_to_the_reference(events):  # noqa: F811
    results = play_slice(
        SliceTask(
            strategy_key=StrategyKey.FIXED_INCOME.value,
            candidates=[{}],
            seed_start=1,
            future_count=1,
            years=1,
            impact=BacktestPriceImpact.OFF,
            cash=Decimal(10000),
            contribution=Decimal(500),
        )
    )

    [result] = results
    assert result.net_worths == [result.reference]
