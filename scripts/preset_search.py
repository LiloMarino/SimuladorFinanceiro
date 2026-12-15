"""
O espaço de busca dos presets: de cada `ParamSpec` da estratégia sai a forma de sortear
o parâmetro no Optuna, sem uma lista escrita à mão por estratégia.

- inteiro e percentual: um inteiro dentro da faixa (na escala logarítmica quando a faixa
  cobre três ordens de grandeza, como o caixa que o rebalanceamento aplica);
- escolha e liga/desliga: uma das opções (a escolha das ações sai sem a Lista própria);
- parâmetro liberado por outro só é sorteado com o outro ligado;
- um parâmetro pode ter teto próprio na busca (o caixa mínimo do rebalanceamento só vai
  até o caixa da rodada), sem mudar a faixa que o jogador vê;
- ticker e lista de tickers ficam de fora: o catálogo os calcula para a partida;
- os alvos do rebalanceamento saem de um peso por tipo de alvo.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Protocol, overload

from backend.core.dto.strategy import AssetTargetDTO, StrategyParamValue
from backend.core.enum import AssetRule, StrategyParamKind, TargetKind
from backend.features.strategy.asset_rule import target_params
from backend.features.strategy.base_strategy import (
    MAX_TARGETS_SUM,
    BaseStrategy,
    ParamSpec,
    released,
)
from backend.features.strategy.registry import STRATEGIES

# Os pesos do rebalanceamento vão de 0 a 100 em passos de 5
WEIGHT_MAX = 100
WEIGHT_STEP = 5
# A faixa que cobre este tanto de vezes o mínimo pede a escala logarítmica
LOG_SCALE_RATIO = 1000


class Trial(Protocol):
    """O que o espaço de busca pede ao sorteio: o `Trial` do Optuna."""

    def suggest_int(
        self, name: str, low: int, high: int, *, step: int = 1, log: bool = False
    ) -> int: ...

    @overload
    def suggest_categorical(self, name: str, choices: Sequence[bool]) -> bool: ...

    @overload
    def suggest_categorical(self, name: str, choices: Sequence[str]) -> str: ...


def searchable() -> list[type[BaseStrategy]]:
    """As estratégias que a busca cobre: as de toda sala, sem as que exigem uma expansão."""
    return [s for s in STRATEGIES.values() if s.requires_expansion is None]


def sample_params(
    strategy: type[BaseStrategy],
    trial: Trial,
    ceilings: Mapping[str, int] | None = None,
) -> dict[str, StrategyParamValue]:
    """
    Os parâmetros de um candidato: cada parâmetro liberado é sorteado, na ordem em que a
    estratégia os declara. `ceilings` baixa o máximo sorteado de um parâmetro (por chave),
    com a escala e o mínimo da faixa dele.
    """
    ceilings = ceilings or {}
    params: dict[str, StrategyParamValue] = {}
    for spec in strategy.params:
        if _enabled(spec, params):
            value = _sample(spec, trial, ceilings.get(spec.key))
            if value is not None:
                params[spec.key] = value
        elif released(spec, params) and spec.default is not None:
            # A validação confere este parâmetro mesmo desligado (a dívida-alvo sem crédito)
            params[spec.key] = deepcopy(spec.default)
    return params


def _enabled(spec: ParamSpec, params: dict[str, StrategyParamValue]) -> bool:
    """Se o parâmetro que libera este está ligado (boolean) ou numa das opções que o liberam (escolha)."""
    if spec.enabled_by is None:
        return True
    chosen = params.get(spec.enabled_by)
    if spec.enabled_when is None:
        return chosen is True
    return chosen in spec.enabled_when


def _sample(
    spec: ParamSpec, trial: Trial, ceiling: int | None
) -> StrategyParamValue | None:
    if spec.kind in (StrategyParamKind.INT, StrategyParamKind.PERCENT):
        return _sample_number(spec, trial, ceiling=ceiling)
    if spec.kind is StrategyParamKind.BOOLEAN:
        return trial.suggest_categorical(spec.key, [False, True])
    if spec.kind is StrategyParamKind.CHOICE:
        return trial.suggest_categorical(spec.key, _choices(spec))
    if spec.kind is StrategyParamKind.TARGETS:
        return _sample_targets(spec, trial)
    return None


def _sample_number(
    spec: ParamSpec,
    trial: Trial,
    name: str | None = None,
    ceiling: int | None = None,
) -> int:
    if spec.min is None or spec.max is None:
        raise ValueError(f"O parâmetro {spec.key} não tem faixa para a busca.")
    wide = spec.min >= 1 and spec.max >= LOG_SCALE_RATIO * spec.min
    high = spec.max if ceiling is None else max(spec.min, min(spec.max, ceiling))
    return trial.suggest_int(name or spec.key, spec.min, high, log=wide)


def _choices(spec: ParamSpec) -> list[str]:
    """As opções da escolha; a Lista própria não entra, porque a lista de ações é da partida."""
    return [
        option.value
        for option in spec.options or ()
        if option.value != AssetRule.CUSTOM.value
    ]


def _sample_targets(spec: ParamSpec, trial: Trial) -> list[AssetTargetDTO]:
    """
    Um peso por tipo de alvo (o alvo de ação por ticker fica de fora), normalizado para
    somar a carteira inteira; o resto do arredondamento vai para o CDI de liquidez
    diária, e peso 0 tira o alvo. Sem nenhum peso, a lista sai vazia e a validação a recusa.
    """
    kinds = [
        TargetKind(option.value)
        for option in spec.options or ()
        if option.value != TargetKind.STOCK.value
    ]
    weights = {
        kind: trial.suggest_int(f"weight_{kind.value}", 0, WEIGHT_MAX, step=WEIGHT_STEP)
        for kind in kinds
    }
    total = sum(weights.values())
    if total == 0:
        return []
    shares = {
        kind: MAX_TARGETS_SUM * weight // total for kind, weight in weights.items()
    }
    shares[TargetKind.DAILY_CDI] += MAX_TARGETS_SUM - sum(shares.values())
    targets: list[AssetTargetDTO] = []
    for kind in kinds:
        if shares[kind] == 0:
            continue
        target: AssetTargetDTO = {"kind": kind, "target_pct": shares[kind]}
        if kind is TargetKind.RULE_STOCKS:
            rule_spec, count_spec = target_params()
            target["rule"] = trial.suggest_categorical(
                "target_rule", _choices(rule_spec)
            )
            target["count"] = _sample_number(count_spec, trial, "target_count")
        targets.append(target)
    return targets
