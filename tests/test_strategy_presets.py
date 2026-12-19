"""O catálogo de presets: chaves únicas, parâmetros que a estratégia aceita e os presets de partida."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import cast

import pytest

from backend.core.dto.strategy import AssetTargetDTO
from backend.core.enum import StrategyKey, StrategyPresetLevel, TargetKind
from backend.features.strategy.base_strategy import MAX_TARGETS_SUM
from backend.features.strategy.presets import (
    FIXED_INCOME_DEFAULT_NAME,
    PRESETS,
    PresetMeasurement,
    presets_of,
)
from backend.features.strategy.registry import STRATEGIES

# Os tickers de uma partida de teste: o Padrão do Comprar e segurar usa o BOVA11
KNOWN_TICKERS = {"BOVA11", "PETR4", "VALE3"}


def test_the_keys_are_unique():
    keys = [preset.key for preset in PRESETS]

    assert len(keys) == len(set(keys))


@pytest.mark.parametrize("preset", PRESETS, ids=lambda preset: preset.key)
def test_every_preset_passes_the_validation_of_its_strategy(preset):
    strategy = STRATEGIES[preset.strategy_key]

    assert strategy.validate(preset.params, KNOWN_TICKERS) == {}


def test_every_strategy_has_a_default_preset_the_ones_of_an_expansion_included():
    for key in STRATEGIES:
        defaults = [p for p in presets_of(key) if p.key == f"{key.value}.default"]
        assert len(defaults) == 1, key


def test_the_fixed_income_default_is_the_100_percent_cdi():
    [default] = [
        p
        for p in presets_of(StrategyKey.FIXED_INCOME)
        if p.key == "fixed_income.default"
    ]

    assert default.name == FIXED_INCOME_DEFAULT_NAME == "100% CDI"


def test_the_permanent_portfolio_splits_the_whole_portfolio_in_four_equal_parts():
    permanent = next(p for p in PRESETS if p.key.endswith("permanent_portfolio"))
    targets = cast(list[AssetTargetDTO], permanent.params["targets"])

    assert permanent.name == "Carteira permanente"
    assert sum(t["target_pct"] for t in targets) == MAX_TARGETS_SUM
    assert [t.get("kind") for t in targets] == [
        TargetKind.RULE_STOCKS,
        TargetKind.TREASURY_PREFIXED,
        TargetKind.DAILY_CDI,
        TargetKind.DOLLAR_ACCOUNT,
    ]
    assert {t["target_pct"] for t in targets} == {25}


def test_the_100_percent_cdi_is_the_ruler_of_the_level_and_the_score():
    (cdi,) = [p for p in PRESETS if p.key == "fixed_income.default"]
    assert cdi.score == 10
    assert cdi.score_range == (10, 10)
    assert cdi.level is StrategyPresetLevel.MEDIUM


@pytest.mark.parametrize(
    ("ratio", "level"),
    [
        ("0.99", StrategyPresetLevel.EASY),
        ("1.00", StrategyPresetLevel.MEDIUM),
        ("1.29", StrategyPresetLevel.MEDIUM),
        ("1.30", StrategyPresetLevel.HARD),
        ("1.59", StrategyPresetLevel.HARD),
        ("1.60", StrategyPresetLevel.VERY_HARD),
        ("1.99", StrategyPresetLevel.VERY_HARD),
        ("2.00", StrategyPresetLevel.LEGENDARY),
    ],
)
def test_the_level_follows_the_ratio_against_the_100_percent_cdi(ratio, level):
    measured = PresetMeasurement.of(ratio, ratio, ratio)
    preset = replace(PRESETS[0], measured=measured)
    assert preset.level is level
    assert preset.score == 10 * Decimal(ratio)


def test_every_preset_score_sits_inside_its_range():
    for preset in PRESETS:
        low, high = preset.score_range
        assert low <= preset.score <= high, preset.key
