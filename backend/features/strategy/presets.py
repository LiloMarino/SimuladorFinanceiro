"""
O catálogo de presets das estratégias: cada um é um conjunto completo de parâmetros
com chave estável, nome de tela e, depois da medição nos futuros de teste, um nível.
"""

from __future__ import annotations

from collections.abc import Iterator
from copy import deepcopy
from dataclasses import dataclass

from backend.core.dto.strategy import AssetTargetDTO, StrategyParamValue
from backend.core.enum import (
    AssetRule,
    StrategyKey,
    StrategyPresetLevel,
    TargetKind,
)
from backend.features.strategy.asset_rule import DEFAULT_COUNT
from backend.features.strategy.base_strategy import BaseStrategy
from backend.features.strategy.rebalance import (
    MAX_DEVIATION_KEY,
    MAX_IMBALANCE_KEY,
    TARGETS_KEY,
)
from backend.features.strategy.registry import STRATEGIES

DEFAULT_NAME = "Padrão"
FIXED_INCOME_DEFAULT_NAME = "100% CDI"
PERMANENT_PORTFOLIO_NAME = "Carteira permanente"
# Cada parte da carteira permanente, em % da carteira
PERMANENT_PORTFOLIO_SHARE = 25
# Os limites de rebalancear no teto da faixa: a carteira permanente mexe pouco
PERMANENT_PORTFOLIO_MAX_DEVIATION = 20
PERMANENT_PORTFOLIO_MAX_IMBALANCE = 30


@dataclass(frozen=True)
class StrategyPreset:
    """Um conjunto completo de parâmetros de uma estratégia, pronto para ligar."""

    # Estável: o que fica gravado e o que a tela usa para achar o preset (`rsi.default`)
    key: str
    strategy_key: StrategyKey
    # O nome que a tela mostra
    name: str
    params: dict[str, StrategyParamValue]
    # Nulo até a medição nos futuros de teste
    level: StrategyPresetLevel | None = None


def default_params(strategy: type[BaseStrategy]) -> dict[str, StrategyParamValue]:
    """
    Os padrões declarados nos `ParamSpec` da estratégia, a alavancagem inclusa. A lista
    própria de ações, que a partida calcula ao ligar, não faz parte.
    """
    params: dict[str, StrategyParamValue] = {}
    for spec in strategy.params:
        if spec.default is not None:
            params[spec.key] = deepcopy(spec.default)
    return params


def _default_preset(strategy: type[BaseStrategy]) -> StrategyPreset:
    is_fixed_income = strategy.key is StrategyKey.FIXED_INCOME
    return StrategyPreset(
        key=f"{strategy.key.value}.default",
        strategy_key=strategy.key,
        name=FIXED_INCOME_DEFAULT_NAME if is_fixed_income else DEFAULT_NAME,
        params=default_params(strategy),
    )


def _permanent_portfolio() -> StrategyPreset:
    """Um quarto em ações pela regra, um em Tesouro prefixado, um em CDI de liquidez diária e um em conta em dólar."""
    targets: list[AssetTargetDTO] = [
        {
            "kind": TargetKind.RULE_STOCKS,
            "rule": AssetRule.MOST_TRADED.value,
            "count": DEFAULT_COUNT,
            "target_pct": PERMANENT_PORTFOLIO_SHARE,
        },
        *(
            {"kind": kind, "target_pct": PERMANENT_PORTFOLIO_SHARE}
            for kind in (
                TargetKind.TREASURY_PREFIXED,
                TargetKind.DAILY_CDI,
                TargetKind.DOLLAR_ACCOUNT,
            )
        ),
    ]
    strategy = STRATEGIES[StrategyKey.TARGET_REBALANCE]
    return StrategyPreset(
        key=f"{StrategyKey.TARGET_REBALANCE.value}.permanent_portfolio",
        strategy_key=StrategyKey.TARGET_REBALANCE,
        name=PERMANENT_PORTFOLIO_NAME,
        params={
            **default_params(strategy),
            TARGETS_KEY: targets,
            MAX_DEVIATION_KEY: PERMANENT_PORTFOLIO_MAX_DEVIATION,
            MAX_IMBALANCE_KEY: PERMANENT_PORTFOLIO_MAX_IMBALANCE,
        },
    )


def _playable() -> Iterator[type[BaseStrategy]]:
    """As estratégias de toda sala; as que exigem uma expansão têm o catálogo delas à parte."""
    return (s for s in STRATEGIES.values() if s.requires_expansion is None)


# Os melhores da busca nos futuros de treino: o geral e o melhor fora das ações mais
# negociadas, para o catálogo ter bots diferentes entre si. Cada linha é a estratégia, o
# sufixo da chave, o nome de tela e o conjunto completo de parâmetros.
_TUNED: tuple[tuple[str, str, str, dict[str, StrategyParamValue]], ...] = (
    (
        "buy_and_hold",
        "best",
        "Melhor nos testes",
        {
            "asset_rule": "most_traded",
            "asset_count": 2,
            "leverage": False,
            "target_debt": 20,
        },
    ),
    (
        "buy_and_hold",
        "best_one_per_sector",
        "Melhor por setor",
        {
            "asset_rule": "one_per_sector",
            "asset_count": 2,
            "leverage": False,
            "target_debt": 20,
        },
    ),
    (
        "fixed_income",
        "best",
        "Melhor nos testes",
        {
            "indexer": "ipca",
            "term": "20",
        },
    ),
    (
        "target_rebalance",
        "best",
        "Melhor nos testes",
        {
            "targets": [
                {
                    "kind": TargetKind.RULE_STOCKS,
                    "target_pct": 63,
                    "rule": "most_traded",
                    "count": 4,
                },
                {"kind": TargetKind.DAILY_CDI, "target_pct": 1},
                {"kind": TargetKind.TREASURY_IPCA, "target_pct": 36},
            ],
            "max_deviation": 2,
            "max_imbalance": 30,
            "cash_threshold": 7,
            "leverage": False,
            "target_debt": 20,
        },
    ),
    (
        "target_rebalance",
        "best_one_per_sector",
        "Melhor por setor",
        {
            "targets": [
                {
                    "kind": TargetKind.RULE_STOCKS,
                    "target_pct": 59,
                    "rule": "one_per_sector",
                    "count": 3,
                },
                {"kind": TargetKind.DAILY_CDI, "target_pct": 41},
            ],
            "max_deviation": 3,
            "max_imbalance": 7,
            "cash_threshold": 1,
            "leverage": False,
            "target_debt": 20,
        },
    ),
    (
        "moving_average_cross",
        "best",
        "Melhor nos testes",
        {
            "short_window": 5,
            "long_window": 152,
            "cash_pct": 93,
            "asset_rule": "most_traded",
            "asset_count": 5,
            "leverage": True,
            "target_debt": 11,
        },
    ),
    (
        "moving_average_cross",
        "best_one_per_sector",
        "Melhor por setor",
        {
            "short_window": 96,
            "long_window": 100,
            "cash_pct": 99,
            "asset_rule": "one_per_sector",
            "asset_count": 4,
            "leverage": False,
            "target_debt": 20,
        },
    ),
    (
        "rsi",
        "best",
        "Melhor nos testes",
        {
            "period": 21,
            "buy_below": 50,
            "sell_above": 92,
            "cash_pct": 91,
            "asset_rule": "most_traded",
            "asset_count": 4,
            "leverage": False,
            "target_debt": 20,
        },
    ),
    (
        "rsi",
        "best_one_per_sector",
        "Melhor por setor",
        {
            "period": 19,
            "buy_below": 46,
            "sell_above": 95,
            "cash_pct": 36,
            "asset_rule": "one_per_sector",
            "asset_count": 3,
            "leverage": False,
            "target_debt": 20,
        },
    ),
    (
        "bollinger",
        "best",
        "Melhor nos testes",
        {
            "window": 45,
            "width": 28,
            "cash_pct": 91,
            "asset_rule": "most_traded",
            "asset_count": 14,
            "leverage": True,
            "target_debt": 7,
        },
    ),
    (
        "bollinger",
        "best_top_dividends",
        "Melhor em proventos",
        {
            "window": 45,
            "width": 30,
            "cash_pct": 52,
            "asset_rule": "top_dividends",
            "asset_count": 15,
            "leverage": False,
            "target_debt": 20,
        },
    ),
    (
        "market_thermometer",
        "best",
        "Melhor nos testes",
        {
            "buy_limit": 12,
            "sell_limit": -55,
            "cash_pct": 87,
            "asset_rule": "most_traded",
            "asset_count": 3,
            "leverage": True,
            "target_debt": 7,
        },
    ),
    (
        "market_thermometer",
        "best_one_per_sector",
        "Melhor por setor",
        {
            "buy_limit": 14,
            "sell_limit": -75,
            "cash_pct": 45,
            "asset_rule": "one_per_sector",
            "asset_count": 3,
            "leverage": True,
            "target_debt": 20,
        },
    ),
    (
        "volume_breakout",
        "best",
        "Melhor nos testes",
        {
            "high_window": 19,
            "volume_pct": 116,
            "exit_window": 39,
            "cash_pct": 98,
            "asset_rule": "most_traded",
            "asset_count": 5,
            "leverage": True,
            "target_debt": 30,
        },
    ),
    (
        "volume_breakout",
        "best_one_per_sector",
        "Melhor por setor",
        {
            "high_window": 77,
            "volume_pct": 163,
            "exit_window": 47,
            "cash_pct": 95,
            "asset_rule": "one_per_sector",
            "asset_count": 9,
            "leverage": False,
            "target_debt": 20,
        },
    ),
    (
        "momentum_12m",
        "best",
        "Melhor nos testes",
        {
            "top": 2,
            "asset_rule": "top_return",
            "asset_count": 11,
            "leverage": True,
            "target_debt": 32,
        },
    ),
)


def _tuned_presets() -> Iterator[StrategyPreset]:
    for strategy_key, suffix, name, params in _TUNED:
        yield StrategyPreset(
            key=f"{strategy_key}.{suffix}",
            strategy_key=StrategyKey(strategy_key),
            name=name,
            params=params,
        )


PRESETS: tuple[StrategyPreset, ...] = (
    *(_default_preset(strategy) for strategy in _playable()),
    _permanent_portfolio(),
    *_tuned_presets(),
)


def presets_of(strategy_key: StrategyKey) -> list[StrategyPreset]:
    """Os presets de uma estratégia, na ordem do catálogo."""
    return [preset for preset in PRESETS if preset.strategy_key is strategy_key]
