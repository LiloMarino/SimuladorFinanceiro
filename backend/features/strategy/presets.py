"""
O catálogo de presets das estratégias: cada um é um conjunto completo de parâmetros
com chave estável, nome de tela e a razão medida nos futuros de teste, de onde
saem o nível e a nota.
"""

from __future__ import annotations

from collections.abc import Iterator
from copy import deepcopy
from dataclasses import dataclass
from decimal import Decimal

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
# Os cortes do nível pela razão contra o 100% CDI, e a nota, que é a razão vezes 10
MEDIUM_RATIO = Decimal("1.0")
HARD_RATIO = Decimal("1.5")
SCORE_PER_RATIO = 10


@dataclass(frozen=True)
class StrategyPreset:
    """Um conjunto completo de parâmetros de uma estratégia, pronto para ligar."""

    # Estável: o que fica gravado e o que a tela usa para achar o preset (`rsi.default`)
    key: str
    strategy_key: StrategyKey
    # O nome que a tela mostra
    name: str
    params: dict[str, StrategyParamValue]
    # A razão mediana contra o 100% CDI nos futuros de teste: 1,80 terminou com 80% a mais
    ratio: Decimal

    @property
    def level(self) -> StrategyPresetLevel:
        """Fácil perde do 100% CDI, Médio rende até 50% a mais e Difícil, 50% ou mais."""
        if self.ratio >= HARD_RATIO:
            return StrategyPresetLevel.HARD
        if self.ratio >= MEDIUM_RATIO:
            return StrategyPresetLevel.MEDIUM
        return StrategyPresetLevel.EASY

    @property
    def score(self) -> Decimal:
        """A nota de 0 a 10 e além: o 100% CDI vale 10, e a razão 1,80 vale 18."""
        return SCORE_PER_RATIO * self.ratio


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


def _preset(
    strategy_key: StrategyKey,
    suffix: str,
    name: str,
    params: dict[str, StrategyParamValue],
) -> StrategyPreset:
    """O preset com a razão medida da chave: todo preset do catálogo passou pela medição."""
    key = f"{strategy_key.value}.{suffix}"
    return StrategyPreset(
        key=key,
        strategy_key=strategy_key,
        name=name,
        params=params,
        ratio=_MEASURED_RATIO[key],
    )


def _default_preset(strategy: type[BaseStrategy]) -> StrategyPreset:
    is_fixed_income = strategy.key is StrategyKey.FIXED_INCOME
    return _preset(
        strategy.key,
        "default",
        FIXED_INCOME_DEFAULT_NAME if is_fixed_income else DEFAULT_NAME,
        default_params(strategy),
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
    return _preset(
        StrategyKey.TARGET_REBALANCE,
        "permanent_portfolio",
        PERMANENT_PORTFOLIO_NAME,
        {
            **default_params(strategy),
            TARGETS_KEY: targets,
            MAX_DEVIATION_KEY: PERMANENT_PORTFOLIO_MAX_DEVIATION,
            MAX_IMBALANCE_KEY: PERMANENT_PORTFOLIO_MAX_IMBALANCE,
        },
    )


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


# Os que giram muito: limites apertados ou carteira larga com revisão frequente, que dão à
# estratégia um bot fácil de vencer.
_HIGH_TURNOVER: tuple[tuple[str, str, str, dict[str, StrategyParamValue]], ...] = (
    (
        "market_thermometer",
        "high_turnover",
        "Giro alto",
        {
            "buy_limit": 5,
            "sell_limit": -5,
            "cash_pct": 50,
            "asset_rule": "most_traded",
            "asset_count": 10,
            "leverage": False,
            "target_debt": 20,
        },
    ),
    (
        "dividends",
        "high_turnover",
        "Giro alto",
        {"count": 10, "review": "semiannual", "leverage": False, "target_debt": 20},
    ),
)

# A razão mediana de cada preset contra o 100% CDI nos futuros de teste, que a busca nunca
# viu: 100 futuros de 5 anos, temperatura 1, impacto de preço desligado, com as expansões
# ligadas só para quem as exige. O 100% CDI é a própria régua.
_MEASURED_RATIO: dict[str, Decimal] = {
    "buy_and_hold.best_one_per_sector": Decimal("1.80"),
    "buy_and_hold.best": Decimal("1.76"),
    "rsi.best": Decimal("1.61"),
    "target_rebalance.best": Decimal("1.42"),
    "market_thermometer.best": Decimal("1.42"),
    "rsi.best_one_per_sector": Decimal("1.39"),
    "market_thermometer.best_one_per_sector": Decimal("1.38"),
    "volume_breakout.best": Decimal("1.30"),
    "momentum_12m.default": Decimal("1.28"),
    "target_rebalance.best_one_per_sector": Decimal("1.17"),
    "momentum_12m.best": Decimal("1.13"),
    "moving_average_cross.best": Decimal("1.13"),
    "market_thermometer.default": Decimal("1.10"),
    "fixed_income.best": Decimal("1.06"),
    "target_rebalance.permanent_portfolio": Decimal("1.02"),
    "volume_breakout.best_one_per_sector": Decimal("1.01"),
    "fixed_income.default": Decimal("1.00"),
    "dividends.default": Decimal("1.00"),
    "moving_average_cross.default": Decimal("0.95"),
    "dividends.high_turnover": Decimal("0.95"),
    "moving_average_cross.best_one_per_sector": Decimal("0.94"),
    "target_rebalance.default": Decimal("0.94"),
    "bollinger.best_top_dividends": Decimal("0.91"),
    "bollinger.best": Decimal("0.91"),
    "state_companies.default": Decimal("0.88"),
    "buy_and_hold.default": Decimal("0.87"),
    "rsi.default": Decimal("0.83"),
    "bollinger.default": Decimal("0.80"),
    "fund_quotas.default": Decimal("0.78"),
    "volume_breakout.default": Decimal("0.78"),
    "market_thermometer.high_turnover": Decimal("0.76"),
}


def _listed_presets() -> Iterator[StrategyPreset]:
    for strategy_key, suffix, name, params in (*_TUNED, *_HIGH_TURNOVER):
        yield _preset(StrategyKey(strategy_key), suffix, name, params)


PRESETS: tuple[StrategyPreset, ...] = (
    # Toda estratégia tem o preset padrão, a que exige uma expansão inclusa: a partida sem ela esconde a estratégia
    *(_default_preset(strategy) for strategy in STRATEGIES.values()),
    _permanent_portfolio(),
    *_listed_presets(),
)


def presets_of(strategy_key: StrategyKey) -> list[StrategyPreset]:
    """Os presets de uma estratégia, na ordem do catálogo."""
    return [preset for preset in PRESETS if preset.strategy_key is strategy_key]
