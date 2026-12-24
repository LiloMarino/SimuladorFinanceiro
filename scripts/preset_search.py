"""
O espaço de busca dos presets: de cada `ParamSpec` da estratégia sai a forma de sortear
o parâmetro no Optuna, sem uma lista escrita à mão por estratégia.

- inteiro e percentual: um inteiro dentro da faixa (na escala logarítmica quando a faixa
  cobre três ordens de grandeza, como o caixa que o rebalanceamento aplica);
- escolha e liga/desliga: uma das opções (a escolha das ações sai sem a Lista própria e
  sem as regras que a busca excluiu);
- parâmetro liberado por outro só é sorteado com o outro ligado;
- um parâmetro pode ter teto próprio na busca (o caixa mínimo do rebalanceamento só vai
  até o caixa da rodada), sem mudar a faixa que o jogador vê;
- ticker e lista de tickers ficam de fora: o catálogo os calcula para a partida;
- os alvos do rebalanceamento saem de um peso por tipo de alvo.

`fit_to_space` faz o caminho inverso: de um candidato pronto (um preset do catálogo, o
melhor de um relatório) acha os valores que o sorteio teria dado a ele, ou diz por que o
candidato não cabe no espaço de hoje.
"""

from __future__ import annotations

import json
from collections.abc import Collection, Mapping, Sequence
from copy import deepcopy
from typing import Any, Protocol, cast, overload

from backend.core.dto.strategy import AssetTargetDTO, StrategyParamValue
from backend.core.enum import AssetRule, StrategyParamKind, TargetKind
from backend.features.strategy.asset_rule import RULE_KEY, target_params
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


class OutsideSpaceError(ValueError):
    """O candidato não cabe no espaço de busca de hoje; a mensagem diz qual parâmetro e por quê."""


class ReplayTrial:
    """
    Um `Trial` que devolve os valores dados e recusa o que o espaço de busca não sorteia:
    parâmetro que falta, valor fora da faixa ou do passo, opção que não existe. Guarda o
    que o sorteio pediu, que é o que o Optuna precisa para enfileirar o candidato.
    """

    def __init__(self, values: Mapping[str, object]) -> None:
        self.values = values
        self.asked: dict[str, object] = {}

    def suggest_int(
        self, name: str, low: int, high: int, *, step: int = 1, log: bool = False
    ) -> int:
        value = self._value(name)
        if (
            not isinstance(value, int)
            or isinstance(value, bool)
            or not low <= value <= high
            or (value - low) % step
        ):
            by_step = f" de {step} em {step}" if step > 1 else ""
            raise OutsideSpaceError(
                f"{name} = {value!r} fora da faixa de {low} a {high}{by_step}"
            )
        self.asked[name] = value
        return value

    @overload
    def suggest_categorical(self, name: str, choices: Sequence[bool]) -> bool: ...

    @overload
    def suggest_categorical(self, name: str, choices: Sequence[str]) -> str: ...

    def suggest_categorical(self, name: str, choices: Sequence[Any]) -> Any:
        value = self._value(name)
        if not any(
            type(choice) is type(value) and choice == value for choice in choices
        ):
            raise OutsideSpaceError(
                f"{name} = {value!r} fora das opções {list(choices)}"
            )
        self.asked[name] = value
        return value

    def _value(self, name: str) -> object:
        if name not in self.values:
            raise OutsideSpaceError(f"falta o parâmetro {name}, que o espaço sorteia")
        return self.values[name]


def fit_to_space(
    strategy: type[BaseStrategy],
    params: Mapping[str, StrategyParamValue],
    ceilings: Mapping[str, int] | None = None,
    excluded: Collection[AssetRule] = (),
) -> tuple[dict[str, object], dict[str, StrategyParamValue]]:
    """
    Os valores que o sorteio teria dado ao candidato (o que o Optuna enfileira) e os
    parâmetros que a busca joga a partir deles. O candidato só cabe se o sorteio o
    reproduz inteiro; o contrário levanta `OutsideSpaceError` dizendo o que não bate.
    """
    values: dict[str, object] = {}
    for spec in strategy.params:
        if spec.kind is StrategyParamKind.TARGETS:
            values.update(_target_values(spec, params.get(spec.key)))
        elif spec.key in params:
            values[spec.key] = params[spec.key]
    replay = ReplayTrial(values)
    sampled = sample_params(strategy, replay, ceilings, excluded)
    for key, value in params.items():
        if key not in sampled:
            raise OutsideSpaceError(f"o parâmetro {key} não existe mais na busca")
        if _canonical(sampled[key]) != _canonical(value):
            raise OutsideSpaceError(
                f"{key} = {value!r} não sai do sorteio (o espaço daria {sampled[key]!r})"
            )
    return replay.asked, sampled


def _canonical(value: StrategyParamValue) -> object:
    """O valor sem a ordem dos alvos, que não muda a carteira."""
    if isinstance(value, list):
        return sorted(json.dumps(item, sort_keys=True, default=str) for item in value)
    return value


def searchable() -> list[type[BaseStrategy]]:
    """As estratégias que a busca cobre: as de toda sala. A busca joga sem expansões, e as que exigem uma só jogam na rodada de `scripts/monte_carlo.py --expansions`."""
    return [s for s in STRATEGIES.values() if s.requires_expansion is None]


def sample_params(
    strategy: type[BaseStrategy],
    trial: Trial,
    ceilings: Mapping[str, int] | None = None,
    excluded: Collection[AssetRule] = (),
) -> dict[str, StrategyParamValue]:
    """
    Os parâmetros de um candidato: cada parâmetro liberado é sorteado, na ordem em que a
    estratégia os declara. `ceilings` baixa o máximo sorteado de um parâmetro (por chave),
    com a escala e o mínimo da faixa dele. `excluded` são as regras de ação que o sorteio
    não oferece, nem na escolha da estratégia nem na do alvo de ações por regra.
    """
    ceilings = ceilings or {}
    params: dict[str, StrategyParamValue] = {}
    for spec in strategy.params:
        if spec.funds_only:
            continue
        if _enabled(spec, params):
            value = _sample(spec, trial, ceilings.get(spec.key), excluded)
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
    spec: ParamSpec,
    trial: Trial,
    ceiling: int | None,
    excluded: Collection[AssetRule],
) -> StrategyParamValue | None:
    if spec.kind in (StrategyParamKind.INT, StrategyParamKind.PERCENT):
        return _sample_number(spec, trial, ceiling=ceiling)
    if spec.kind is StrategyParamKind.BOOLEAN:
        return trial.suggest_categorical(spec.key, [False, True])
    if spec.kind is StrategyParamKind.CHOICE:
        return trial.suggest_categorical(spec.key, _choices(spec, excluded))
    if spec.kind is StrategyParamKind.TARGETS:
        return _sample_targets(spec, trial, excluded)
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


def _choices(spec: ParamSpec, excluded: Collection[AssetRule] = ()) -> list[str]:
    """As opções da escolha; a Lista própria não entra, porque a lista de ações é da partida, e as regras excluídas da busca também não."""
    barred = {AssetRule.CUSTOM.value, *(rule.value for rule in excluded)}
    return [option.value for option in spec.options or () if option.value not in barred]


def draws_asset_rule(strategy: type[BaseStrategy]) -> bool:
    """Se o sorteio da estratégia escolhe uma regra de ação: a da própria estratégia ou a do alvo de ações por regra."""
    return any(
        spec.key == RULE_KEY
        or (
            spec.kind is StrategyParamKind.TARGETS
            and TargetKind.RULE_STOCKS in _target_kinds(spec)
        )
        for spec in strategy.params
    )


def _target_kinds(spec: ParamSpec) -> list[TargetKind]:
    """Os tipos de alvo que têm peso no sorteio: o alvo de ação por ticker fica de fora."""
    return [
        TargetKind(option.value)
        for option in spec.options or ()
        if option.value != TargetKind.STOCK.value
    ]


def _shares_of(weights: Mapping[TargetKind, int]) -> dict[TargetKind, int] | None:
    """O percentual de cada tipo: o peso dividido pela soma, com o resto do arredondamento no CDI de liquidez diária; sem nenhum peso, nada."""
    total = sum(weights.values())
    if total == 0:
        return None
    shares = {
        kind: MAX_TARGETS_SUM * weight // total for kind, weight in weights.items()
    }
    shares[TargetKind.DAILY_CDI] += MAX_TARGETS_SUM - sum(shares.values())
    return shares


def _sample_targets(
    spec: ParamSpec, trial: Trial, excluded: Collection[AssetRule]
) -> list[AssetTargetDTO]:
    """
    Um peso por tipo de alvo (o alvo de ação por ticker fica de fora), normalizado para
    somar a carteira inteira; o resto do arredondamento vai para o CDI de liquidez
    diária, e peso 0 tira o alvo. Sem nenhum peso, a lista sai vazia e a validação a recusa.
    """
    kinds = _target_kinds(spec)
    weights = {
        kind: trial.suggest_int(f"weight_{kind.value}", 0, WEIGHT_MAX, step=WEIGHT_STEP)
        for kind in kinds
    }
    shares = _shares_of(weights)
    if shares is None:
        return []
    targets: list[AssetTargetDTO] = []
    for kind in kinds:
        if shares[kind] == 0:
            continue
        target: AssetTargetDTO = {"kind": kind, "target_pct": shares[kind]}
        if kind is TargetKind.RULE_STOCKS:
            rule_spec, count_spec = target_params()
            target["rule"] = trial.suggest_categorical(
                "target_rule", _choices(rule_spec, excluded)
            )
            target["count"] = _sample_number(count_spec, trial, "target_count")
        targets.append(target)
    return targets


def _target_values(
    spec: ParamSpec, targets: StrategyParamValue | None
) -> dict[str, object]:
    """
    Os valores do sorteio que dão estes alvos: um peso por tipo (soma e passo de
    `WEIGHT_STEP`, a primeira soma que reproduz os percentuais) e, no alvo de ações por
    regra, a regra e a quantidade.
    """
    if not isinstance(targets, list):
        raise OutsideSpaceError("faltam os alvos")
    kinds = _target_kinds(spec)
    wanted = dict.fromkeys(kinds, 0)
    values: dict[str, object] = {}
    for target in cast(list[AssetTargetDTO], targets):
        # Sem `kind`, o alvo é uma ação por ticker
        kind = TargetKind(target.get("kind", TargetKind.STOCK))
        if kind not in wanted:
            raise OutsideSpaceError("o alvo de ação por ticker não entra na busca")
        wanted[kind] = target["target_pct"]
        if kind is TargetKind.RULE_STOCKS:
            values["target_rule"] = target.get("rule")
            values["target_count"] = target.get("count")
    weights = _weights_for(wanted)
    if weights is None:
        raise OutsideSpaceError(
            f"os percentuais dos alvos { ({k.value: v for k, v in wanted.items() if v}) } "
            f"não saem de pesos de {WEIGHT_STEP} em {WEIGHT_STEP}"
        )
    values.update({f"weight_{kind.value}": weight for kind, weight in weights.items()})
    return values


def _weights_for(wanted: Mapping[TargetKind, int]) -> dict[TargetKind, int] | None:
    """Os pesos (múltiplos de `WEIGHT_STEP`, até `WEIGHT_MAX`) cujos percentuais são os pedidos; a soma 100 vem primeiro, porque nela o peso é o próprio percentual."""
    if not any(wanted.values()):
        return dict.fromkeys(wanted, 0)
    sums = [
        MAX_TARGETS_SUM,
        *range(WEIGHT_STEP, WEIGHT_MAX * len(wanted) + 1, WEIGHT_STEP),
    ]
    for total in sums:
        weights = {
            kind: WEIGHT_STEP * round(share * total / MAX_TARGETS_SUM / WEIGHT_STEP)
            for kind, share in wanted.items()
        }
        weights[TargetKind.DAILY_CDI] = total - sum(
            weight
            for kind, weight in weights.items()
            if kind is not TargetKind.DAILY_CDI
        )
        if (
            0 <= weights[TargetKind.DAILY_CDI] <= WEIGHT_MAX
            and all(0 <= weight <= WEIGHT_MAX for weight in weights.values())
            and _shares_of(weights) == dict(wanted)
        ):
            return weights
    return None
