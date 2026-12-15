"""
A regra com que o automático escolhe as ações que opera: os parâmetros que a tela
mostra (regra, quantidade e lista própria) e a lista de cada dia.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import timedelta

from backend.core.dto.strategy import StrategyParamOptionDTO, StrategyParamValue
from backend.core.enum import AssetRule, StrategyParamKind
from backend.features.strategy.base_strategy import (
    MAX_COUNT,
    MIN_COUNT,
    ParamSpec,
    param_int,
    param_ticker,
    param_tickers,
)
from backend.features.strategy.context import StrategyContext
from backend.features.variable_income.dividends import month_start

RULE_KEY = "asset_rule"
COUNT_KEY = "asset_count"
# O padrão da regra de um automático novo
DEFAULT_RULE = AssetRule.MOST_TRADED
DEFAULT_COUNT = 10
# O comprar e segurar abre com uma ação só; a lista dos automáticos mensais vai de MIN_COUNT a MAX_COUNT
MIN_SINGLE_COUNT = 1
DEFAULT_SINGLE_COUNT = 1

# O texto de cada regra: o nome, a frase ao lado dela e o critério com um exemplo
_OPTIONS: dict[AssetRule, tuple[str, str, str]] = {
    AssetRule.MOST_TRADED: (
        "Mais negociadas",
        "As de maior volume financeiro.",
        "Ordena as ações pelo volume financeiro médio por dia nos últimos 60 "
        "pregões (preço x quantidade negociada): as mais líquidas, onde é fácil "
        "comprar e vender. Ex.: uma ação que negocia R$ 50 milhões por dia vem "
        "antes de outra que negocia R$ 5 milhões.",
    ),
    AssetRule.TOP_RETURN: (
        "Maior alta em 12 meses",
        "As que mais subiram no último ano.",
        "Compara o preço de hoje com o de 252 pregões atrás (cerca de 12 meses) e "
        "fica com as que mais subiram. Ex.: uma que foi de R$ 20 para R$ 30 subiu "
        "50% e vem antes de outra que foi de R$ 50 para R$ 55 (10%). Ação com menos "
        "de 252 pregões de histórico fica de fora.",
    ),
    AssetRule.LOW_VOLATILITY: (
        "Menor oscilação",
        "As que balançam menos de um dia para o outro.",
        "Mede o quanto o preço varia de um dia para o outro nos últimos 252 pregões "
        "(o desvio-padrão da variação diária) e fica com as mais calmas. Ex.: uma "
        "ação que anda cerca de ±0,5% por dia oscila menos que outra que anda ±3%. "
        "Oscilar pouco traz preço mais previsível, e não garante ganho. Ação com "
        "menos de 252 pregões de histórico fica de fora.",
    ),
    AssetRule.TOP_DIVIDENDS: (
        "Mais proventos",
        "As que mais pagaram proventos pelo preço.",
        "Soma os proventos por ação pagos nos últimos 12 meses e divide pelo preço de "
        "hoje (o dividend yield). Ex.: R$ 2 de proventos numa ação de R$ 40 é 5% e "
        "vem antes de R$ 1 numa de R$ 50 (2%). Ação sem provento no período fica de "
        "fora, e a lista pode ter menos ações que a quantidade pedida.",
    ),
    AssetRule.ONE_PER_SECTOR: (
        "Uma por setor",
        "A mais negociada de cada setor.",
        "Escolhe a ação mais negociada (maior volume financeiro médio nos últimos "
        "60 pregões) de cada setor, para espalhar a carteira. Ex.: com bancos, "
        "energia e varejo, entra uma de cada. Com menos vagas que setores, ficam os "
        "setores cujas escolhidas são as mais negociadas.",
    ),
}
# O critério que vale em todo mês, e o da escolha única do comprar e segurar
_MONTHLY = (
    " A lista é refeita todo mês, no primeiro pregão, só com dados até o pregão "
    "anterior; a ação que sai da lista é vendida (com as taxas e o imposto de sempre)."
)
_ONCE = (
    " A escolha é feita uma vez, no primeiro pregão, e as ações ficam até o fim "
    "(sem vender)."
)
_CUSTOM_OPTION = (
    "Lista própria",
    "Você escolhe as ações.",
    "Usa exatamente as ações que você marcar, de qualquer classe, inclusive cripto. "
    "É a única regra que não muda sozinha: a lista só muda quando você a editar.",
)
_RULES_WITH_COUNT = tuple(r.value for r in AssetRule if r is not AssetRule.CUSTOM)
_CUSTOM = (AssetRule.CUSTOM.value,)


def _options(*, monthly: bool) -> tuple[StrategyParamOptionDTO, ...]:
    suffix = _MONTHLY if monthly else _ONCE
    ranked = (
        StrategyParamOptionDTO(
            value=rule.value, label=label, summary=summary, hint=hint + suffix
        )
        for rule, (label, summary, hint) in _OPTIONS.items()
    )
    label, summary, hint = _CUSTOM_OPTION
    custom = StrategyParamOptionDTO(
        value=AssetRule.CUSTOM.value, label=label, summary=summary, hint=hint
    )
    return (*ranked, custom)


def _count_spec(*, label: str, minimum: int, default: int, hint: str) -> ParamSpec:
    """A quantidade de ações que a regra entrega: a faixa vai de `minimum` até o teto de `MAX_COUNT`, e só vale nas regras (a Lista própria tem as ações dela)."""
    return ParamSpec(
        key=COUNT_KEY,
        label=label,
        kind=StrategyParamKind.INT,
        default=default,
        min=minimum,
        max=MAX_COUNT,
        unit="ações",
        enabled_by=RULE_KEY,
        enabled_when=_RULES_WITH_COUNT,
        hint=hint,
    )


def list_params(tickers_label: str, tickers_hint: str) -> tuple[ParamSpec, ...]:
    """Os parâmetros da estratégia que opera uma lista de ações: a regra, a quantidade e a lista própria."""
    return (
        ParamSpec(
            key=RULE_KEY,
            label="Como escolher as ações",
            kind=StrategyParamKind.CHOICE,
            default=DEFAULT_RULE.value,
            options=_options(monthly=True),
            hint=(
                "A regra que monta a lista de ações do automático. Só as ações entram "
                "nas regras (fundos imobiliários, ETFs, BDRs e cripto ficam de fora); a Lista "
                "própria aceita qualquer ativo."
            ),
        ),
        _count_spec(
            label="Tamanho da lista",
            minimum=MIN_COUNT,
            default=DEFAULT_COUNT,
            hint=(
                "Quantas ações a regra coloca na lista. Com 10, entram as 10 primeiras "
                "do critério; uma regra que não encontra tantas (como a de proventos) "
                "fica com as que achou."
            ),
        ),
        ParamSpec(
            key="tickers",
            label=tickers_label,
            kind=StrategyParamKind.TICKERS,
            enabled_by=RULE_KEY,
            enabled_when=_CUSTOM,
            hint=tickers_hint,
        ),
    )


def single_params(asset: ParamSpec) -> tuple[ParamSpec, ...]:
    """Os parâmetros do comprar e segurar: a regra, a quantidade de ações e o ativo da Lista própria."""
    return (
        ParamSpec(
            key=RULE_KEY,
            label="Como escolher o ativo",
            kind=StrategyParamKind.CHOICE,
            default=AssetRule.CUSTOM.value,
            options=_options(monthly=False),
            hint=(
                "A regra que escolhe o que recebe o caixa, uma vez, no primeiro "
                "pregão. Com a regra, valem as primeiras ações da lista dela, na "
                "quantidade que você marcar; a Lista própria usa o ativo que você "
                "marcar."
            ),
        ),
        _count_spec(
            label="Quantidade de ações",
            minimum=MIN_SINGLE_COUNT,
            default=DEFAULT_SINGLE_COUNT,
            hint=(
                "Quantas ações a regra escolhe no primeiro pregão. O caixa se divide em "
                "partes iguais entre elas, e nenhuma é vendida. Com 3, entram as 3 "
                "primeiras do critério; uma regra que não encontra tantas (como a de "
                "proventos) fica com as que achou."
            ),
        ),
        ParamSpec(
            key=asset.key,
            label=asset.label,
            kind=asset.kind,
            default=asset.default,
            hint=asset.hint,
            enabled_by=RULE_KEY,
            enabled_when=_CUSTOM,
        ),
    )


def rule_label(rule: str) -> str:
    """O nome da regra como a tela mostra ("Mais negociadas")."""
    return _OPTIONS[AssetRule(rule)][0]


def target_params() -> tuple[ParamSpec, ParamSpec]:
    """A regra e o tamanho da lista que um alvo de "ações pela regra" escolhe; a Lista própria fica de fora."""
    rule, count, _ = list_params("", "")
    ranked = tuple(
        o for o in _options(monthly=True) if o.value != AssetRule.CUSTOM.value
    )
    return (
        ParamSpec(
            key="rule",
            label="Regra",
            kind=rule.kind,
            default=DEFAULT_RULE.value,
            options=ranked,
            hint=rule.hint,
        ),
        ParamSpec(
            key="count",
            label=count.label,
            kind=count.kind,
            default=DEFAULT_COUNT,
            min=count.min,
            max=count.max,
            unit=count.unit,
            hint=count.hint,
        ),
    )


def rule_of(params: dict[str, StrategyParamValue]) -> AssetRule:
    """A regra dos parâmetros; sem ela (parâmetros gravados só com a lista), a Lista própria."""
    value = params.get(RULE_KEY)
    return AssetRule.CUSTOM if value is None else AssetRule(value)


@dataclass(frozen=True)
class AssetList:
    """As ações do dia: as que o automático opera e as que saíram da lista neste mês."""

    tickers: list[str]
    leaving: list[str] = field(default_factory=list)


def asset_list(
    ctx: StrategyContext, params: dict[str, StrategyParamValue]
) -> AssetList:
    """A lista de ações de hoje: a do jogador na Lista própria, ou a do mês da regra com as que saíram dela."""
    rule = rule_of(params)
    if rule is AssetRule.CUSTOM:
        return AssetList(param_tickers(params, "tickers"))
    if ctx.ranking is None:
        return AssetList([])
    count = param_int(params, COUNT_KEY)
    current = ctx.ranking.ranked(rule, ctx.date)[:count]
    previous_day = month_start(ctx.date) - timedelta(days=1)
    previous = ctx.ranking.ranked(rule, previous_day)[:count]
    return AssetList(current, [t for t in previous if t not in current])


def chosen_assets(
    ctx: StrategyContext, params: dict[str, StrategyParamValue]
) -> list[str]:
    """Os ativos do comprar e segurar: o do jogador, ou as primeiras escolhas da regra no primeiro mês da estratégia."""
    rule = rule_of(params)
    if rule is AssetRule.CUSTOM:
        return [param_ticker(params, "asset")]
    if ctx.ranking is None:
        return []
    first = ctx.ranking.first_ranked(rule, ctx.started_on or ctx.date, ctx.date)
    return first[: param_int(params, COUNT_KEY)]


def sell_leaving(ctx: StrategyContext, leaving: list[str]) -> None:
    """Vende a parte livre das ações que saíram da lista do mês, ao preço do dia."""
    for ticker in leaving:
        holding = ctx.holdings.get(ticker)
        if holding is None or ctx.quotes.get(ticker) is None or holding.free <= 0:
            continue
        ctx.sell(ticker, holding.free, "Saiu da lista de ações da regra")
