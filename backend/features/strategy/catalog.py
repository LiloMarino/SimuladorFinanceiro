"""
O que as estratégias oferecem antes de haver motor: a lista com os padrões da
data, os parâmetros completos e a validação. A sala (bots no lobby) e a partida
(automático do jogador) leem o mesmo catálogo.
"""

from __future__ import annotations

from collections.abc import Collection
from datetime import date

from backend.core import repository
from backend.core.dto.strategy import (
    AssetTargetDTO,
    StrategyInfoDTO,
    StrategyParamDTO,
    StrategyParamValue,
)
from backend.core.enum import AssetRule, StrategyParamKind
from backend.features.strategy.asset_rule import target_params
from backend.features.strategy.base_strategy import (
    LEVERAGE_KEY,
    MAX_TICKERS,
    TARGET_DEBT_KEY,
    BaseStrategy,
    ParamSpec,
)
from backend.features.strategy.registry import STRATEGIES

# Ações padrão: as de maior volume financeiro médio nos últimos pregões, ao ligar
DEFAULT_TICKER_COUNT = 10
DEFAULT_TICKER_SESSIONS = 60
LEVERAGE_KEYS = {LEVERAGE_KEY, TARGET_DEBT_KEY}


def known_tickers() -> set[str]:
    """Todas as ações cadastradas, as mesmas que o motor da partida conhece."""
    return {stock.ticker for stock in repository.stock.get_stocks()}


def infos(
    today: date,
    simulation_id: int | None,
    known: Collection[str],
    *,
    funds_enabled: bool,
    government_enabled: bool,
    for_fund: bool = False,
) -> list[StrategyInfoDTO]:
    """As estratégias do app que a sala pode jogar, com os padrões calculados para `today`.

    Com `for_fund`, só as que operam a carteira de uma gestora.
    """
    tickers = default_tickers(today, simulation_id)
    return [
        StrategyInfoDTO(
            key=cls.key.value,
            name=cls.name,
            bot_names=list(cls.bot_names),
            summary=cls.summary,
            description=cls.description,
            group=cls.group,
            view=cls.view_kind,
            term_hint=cls.term_hint,
            # A gestora não alavanca: o crédito automático é da conta pessoal
            supports_leverage=cls.supports_leverage and not for_fund,
            params=[
                param_dto(spec, tickers, today, simulation_id, known)
                for spec in cls.params
                if not for_fund or spec.key not in LEVERAGE_KEYS
            ],
        )
        for cls in STRATEGIES.values()
        if cls.available(
            funds_enabled=funds_enabled, government_enabled=government_enabled
        )
        and (cls.fund_account or not for_fund)
    ]


def with_defaults(
    cls: type[BaseStrategy],
    params: dict[str, StrategyParamValue],
    today: date,
    simulation_id: int | None,
    known: Collection[str],
) -> dict[str, StrategyParamValue]:
    """Os parâmetros da estratégia, com o padrão no lugar do que faltou."""
    resolved: dict[str, StrategyParamValue] = {}
    for spec in cls.params:
        if spec.key in params:
            resolved[spec.key] = params[spec.key]
        elif spec.kind is StrategyParamKind.CHOICE:
            resolved[spec.key] = _choice_default(cls, spec, params)
        elif spec.kind is StrategyParamKind.TICKERS:
            resolved[spec.key] = default_tickers(today, simulation_id)
        elif spec.kind is StrategyParamKind.TICKER:
            resolved[spec.key] = default_asset(spec, today, simulation_id, known)
        elif spec.kind is StrategyParamKind.TARGETS:
            resolved[spec.key] = default_targets(spec, today, simulation_id, known)
        elif spec.default is not None:
            resolved[spec.key] = spec.default
    return resolved


def _choice_default(
    cls: type[BaseStrategy],
    spec: ParamSpec,
    params: dict[str, StrategyParamValue],
) -> StrategyParamValue:
    """A escolha ausente: os parâmetros gravados com a lista de ações (ou o ativo) e sem a regra abrem na Lista própria; os demais, no padrão."""
    custom = AssetRule.CUSTOM.value
    saved_list = any(
        other.enabled_by == spec.key
        and other.enabled_when == (custom,)
        and other.key in params
        for other in cls.params
    )
    return custom if saved_list else spec.default or custom


def for_account(
    params: dict[str, StrategyParamValue], *, fund: bool
) -> dict[str, StrategyParamValue]:
    """Os parâmetros que a conta guarda: a da gestora não alavanca, e fica só com os do catálogo dela."""
    if not fund:
        return params
    return {key: value for key, value in params.items() if key not in LEVERAGE_KEYS}


def default_tickers(today: date, simulation_id: int | None) -> list[str]:
    return repository.stock.get_most_traded(
        today, DEFAULT_TICKER_SESSIONS, DEFAULT_TICKER_COUNT, simulation_id
    )


def default_asset(
    spec: ParamSpec, today: date, simulation_id: int | None, known: Collection[str]
) -> str:
    """O ativo preferido do parâmetro; sem ele na partida, a ação mais negociada."""
    if isinstance(spec.default, str) and spec.default in known:
        return spec.default
    most_traded = default_tickers(today, simulation_id)
    return most_traded[0] if most_traded else str(spec.default)


def default_targets(
    spec: ParamSpec, today: date, simulation_id: int | None, known: Collection[str]
) -> list[AssetTargetDTO]:
    """Os alvos preferidos do parâmetro; cada ação que a partida não tem cede à mais negociada que ainda não é alvo."""
    preferred = spec.default if isinstance(spec.default, list) else []
    taken = {t.get("ticker", "") for t in preferred if t.get("ticker") in known}
    fallback = (t for t in default_tickers(today, simulation_id) if t not in taken)
    targets: list[AssetTargetDTO] = []
    for target in preferred:
        # Só o alvo de ação carrega um código que a partida pode não ter
        ticker = target.get("ticker")
        if ticker is not None and ticker not in known:
            ticker = next(fallback, ticker)
            targets.append({**target, "ticker": ticker})
        else:
            targets.append(dict(target))  # type: ignore[arg-type]
    return targets


def param_dto(
    spec: ParamSpec,
    tickers: list[str],
    today: date,
    simulation_id: int | None,
    known: Collection[str],
) -> StrategyParamDTO:
    hint = spec.hint
    max_value = spec.max
    default: StrategyParamValue
    rule_param: StrategyParamDTO | None = None
    count_param: StrategyParamDTO | None = None
    if spec.kind is StrategyParamKind.TICKERS:
        default = tickers
        # O teto de ações vem do mesmo limite que a validação aplica
        max_value = MAX_TICKERS
    elif spec.kind is StrategyParamKind.TICKER:
        default = default_asset(spec, today, simulation_id, known)
        if default != spec.default:
            hint += f" Esta partida não tem o {spec.default}: o padrão é {default}."
    elif spec.kind is StrategyParamKind.TARGETS:
        default = default_targets(spec, today, simulation_id, known)
        rule_spec, count_spec = target_params()
        rule_param = param_dto(rule_spec, tickers, today, simulation_id, known)
        count_param = param_dto(count_spec, tickers, today, simulation_id, known)
        preferred = spec.default if isinstance(spec.default, list) else []
        for standard, chosen in zip(preferred, default, strict=True):
            if chosen.get("ticker") != standard.get("ticker"):
                hint += (
                    f" Esta partida não tem o {standard.get('ticker')}: "
                    f"o padrão é {chosen.get('ticker')}."
                )
    elif spec.kind is StrategyParamKind.BOOLEAN:
        default = bool(spec.default)
    elif spec.kind is StrategyParamKind.CHOICE:
        default = spec.default if isinstance(spec.default, str) else ""
    else:
        default = spec.default or 0
    return StrategyParamDTO(
        key=spec.key,
        label=spec.label,
        kind=spec.kind,
        default=default,
        min=spec.min,
        max=max_value,
        unit=spec.unit,
        hint=hint,
        enabled_by=spec.enabled_by,
        enabled_when=None if spec.enabled_when is None else list(spec.enabled_when),
        options=None if spec.options is None else list(spec.options),
        rule_param=rule_param,
        count_param=count_param,
    )
