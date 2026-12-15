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


# O "melhor nos testes" de cada estratégia entra aqui, depois da busca, com o nível medido
PRESETS: tuple[StrategyPreset, ...] = (
    *(_default_preset(strategy) for strategy in _playable()),
    _permanent_portfolio(),
)


def presets_of(strategy_key: StrategyKey) -> list[StrategyPreset]:
    """Os presets de uma estratégia, na ordem do catálogo."""
    return [preset for preset in PRESETS if preset.strategy_key is strategy_key]
