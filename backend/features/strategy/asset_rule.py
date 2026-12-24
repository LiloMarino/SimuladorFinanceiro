"""
A regra com que o automático escolhe as ações e cotas que opera: os parâmetros que a
tela mostra (regra, quantidade, cotas de gestoras e lista própria) e a lista de cada dia.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal

from backend.core.dates import next_month_start
from backend.core.dto.strategy import StrategyParamOptionDTO, StrategyParamValue
from backend.core.enum import AssetRule, StrategyParamKind
from backend.features.strategy.asset_ranking import TRADED_SESSIONS
from backend.features.strategy.base_strategy import (
    MAX_COUNT,
    MIN_COUNT,
    ParamSpec,
    param_int,
    param_ticker,
    param_tickers,
)
from backend.features.strategy.context import QuotaLiquidity, StrategyContext
from backend.features.variable_income.dividends import TRAILING_MONTHS, month_start

RULE_KEY = "asset_rule"
COUNT_KEY = "asset_count"
# O padrão da regra de um automático novo
DEFAULT_RULE = AssetRule.MOST_TRADED
DEFAULT_COUNT = 10
# O comprar e segurar abre com uma ação só; a lista dos automáticos mensais vai de MIN_COUNT a MAX_COUNT
MIN_SINGLE_COUNT = 1
DEFAULT_SINGLE_COUNT = 1

FUND_QUOTAS_KEY = "include_fund_quotas"
# A cota entra na lista depois destes pregões negociada, e só quando a posição que o
# automático abriria cabe nestes pregões do volume médio dela
MIN_QUOTA_SESSIONS = TRADED_SESSIONS
MAX_POSITION_SESSIONS = 5
# As cotas de gestoras formam um setor só
QUOTA_SECTOR = "Gestoras"

_QUOTAS_ENTRY = (
    "A regra passa a escolher também cotas de gestoras, que ocupam vagas como as "
    f"ações. Uma cota entra depois de {MIN_QUOTA_SESSIONS} pregões negociada e quando "
    "a posição que o automático abriria nela cabe em "
    f"{MAX_POSITION_SESSIONS} pregões do volume médio dela. Ex.: numa cota que negocia "
    "R$ 10.000 por dia cabe uma posição de até R$ 50.000; uma posição de R$ 80.000 "
    "fica de fora, e entra a próxima da lista. A cota que você já tem continua na "
    "lista enquanto estiver entre as escolhidas da regra."
)
_QUOTAS_BY_RULE = (
    f" Em Mais proventos, vale o rendimento que a cota pagou em {TRAILING_MONTHS} "
    f"meses, e cota listada há menos de {TRAILING_MONTHS} meses fica de fora só dessa "
    "regra. Em Uma por setor, as cotas formam um setor só, "
    f"{QUOTA_SECTOR}, e entra a mais negociada dele."
)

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


def quotas_param(hint: str, *, by_rule: bool = False) -> ParamSpec:
    """A opção de a regra escolher também cotas de gestoras; com `by_rule`, só aparece com uma regra escolhida."""
    return ParamSpec(
        key=FUND_QUOTAS_KEY,
        label="Incluir cotas de gestoras",
        kind=StrategyParamKind.BOOLEAN,
        default=True,
        enabled_by=RULE_KEY if by_rule else None,
        enabled_when=_RULES_WITH_COUNT if by_rule else None,
        hint=hint,
        funds_only=True,
    )


def quotas_hint(tail: str = _QUOTAS_BY_RULE) -> str:
    """A dica da opção: a regra de entrada de uma cota, com o que muda na estratégia em `tail`."""
    return _QUOTAS_ENTRY + tail


def list_params(tickers_label: str, tickers_hint: str) -> tuple[ParamSpec, ...]:
    """Os parâmetros da estratégia que opera uma lista de ações: a regra, a quantidade, as cotas e a lista própria."""
    return (
        ParamSpec(
            key=RULE_KEY,
            label="Como escolher as ações",
            kind=StrategyParamKind.CHOICE,
            default=DEFAULT_RULE.value,
            options=_options(monthly=True),
            hint=(
                "A regra que monta a lista de ações do automático. Fundos imobiliários, "
                "ETFs, BDRs e cripto ficam de fora das regras; a Lista própria aceita "
                "qualquer ativo."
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
        quotas_param(quotas_hint(), by_rule=True),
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
    """Os parâmetros do comprar e segurar: a regra, a quantidade, as cotas e o ativo da Lista própria."""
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
        quotas_param(
            quotas_hint(
                _QUOTAS_BY_RULE + " A cota só entra no momento da escolha, no começo."
            ),
            by_rule=True,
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
    rule, count, *_ = list_params("", "")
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
    """Os ativos do dia: os que o automático opera e os que saíram da lista."""

    tickers: list[str]
    leaving: list[str] = field(default_factory=list)


def includes_quotas(params: dict[str, StrategyParamValue]) -> bool:
    """A opção das cotas vem ligada, também nos parâmetros gravados sem ela."""
    return params.get(FUND_QUOTAS_KEY) is not False


def _held(ctx: StrategyContext, ticker: str) -> bool:
    holding = ctx.holdings.get(ticker)
    return holding is not None and holding.size > 0


def _enters(
    ctx: StrategyContext,
    ticker: str,
    liquidity: QuotaLiquidity,
    position: Decimal | None,
) -> bool:
    """
    Se a cota entra na lista da conta: a que ela já tem, sempre; a nova, com pregões e
    volume para a `position` que o automático abriria (nula, nenhuma nova entra).
    """
    quote = ctx.quotes.get(ticker)
    # Só a cota viva no mercado da conta: a da gestora incorporada e a conta de gestora não têm
    if quote is None or quote.fund is None:
        return False
    if _held(ctx, ticker):
        return True
    return (
        position is not None
        and liquidity.sessions >= MIN_QUOTA_SESSIONS
        and float(position) <= MAX_POSITION_SESSIONS * liquidity.traded
    )


def account_list(
    ctx: StrategyContext,
    rule: AssetRule,
    day: date,
    count: int,
    *,
    position: Decimal | None,
    quotas: bool,
) -> list[str]:
    """
    As `count` primeiras escolhas da regra no mês de `day` para a conta. A cota barrada
    não ocupa vaga: entra o próximo da lista.
    """
    if ctx.ranking is None:
        return []
    funds = ctx.ranking.quotas(day)
    picks: list[str] = []
    one_quota = rule is AssetRule.ONE_PER_SECTOR
    for ticker in ctx.ranking.ranked(rule, day):
        if len(picks) == count:
            break
        liquidity = funds.get(ticker)
        if liquidity is not None:
            sector_taken = one_quota and any(t in funds for t in picks)
            if (
                not quotas
                or sector_taken
                or not _enters(ctx, ticker, liquidity, position)
            ):
                continue
        picks.append(ticker)
    return picks


def asset_list(
    ctx: StrategyContext,
    params: dict[str, StrategyParamValue],
    position: Decimal,
) -> AssetList:
    """
    A lista de hoje: a do jogador na Lista própria, ou a do mês da regra com os ativos que
    saíram dela. `position` é o dinheiro que o automático poria num ativo novo.
    """
    rule = rule_of(params)
    if rule is AssetRule.CUSTOM:
        return AssetList(param_tickers(params, "tickers"))
    count = param_int(params, COUNT_KEY)
    quotas = includes_quotas(params)
    current = account_list(ctx, rule, ctx.date, count, position=position, quotas=quotas)
    previous_day = month_start(ctx.date) - timedelta(days=1)
    # Passou pela lista o que está nas escolhas deste mês ou do anterior, com as cotas novas,
    # só com as que a conta tem ou sem cota nenhuma: a ação que uma cota tira da lista sai dela
    listed = [
        ticker
        for day in (previous_day, ctx.date)
        for money, included in ((position, quotas), (None, quotas), (None, False))
        for ticker in account_list(
            ctx, rule, day, count, position=money, quotas=included
        )
    ]
    return AssetList(current, [t for t in dict.fromkeys(listed) if t not in current])


def chosen_assets(
    ctx: StrategyContext, params: dict[str, StrategyParamValue]
) -> list[str]:
    """
    Os ativos do comprar e segurar: o do jogador, ou as primeiras escolhas da regra no
    primeiro mês da estratégia em que há o que escolher. A cota nova entra só enquanto a
    conta não tem nenhum dos escolhidos.
    """
    rule = rule_of(params)
    if rule is AssetRule.CUSTOM:
        return [param_ticker(params, "asset")]
    count = param_int(params, COUNT_KEY)
    quotas = includes_quotas(params)
    month = month_start(ctx.started_on or ctx.date)
    while month <= ctx.date:
        kept = account_list(ctx, rule, month, count, position=None, quotas=quotas)
        if any(_held(ctx, t) for t in kept):
            return kept
        picks = account_list(
            ctx, rule, month, count, position=ctx.investable / count, quotas=quotas
        )
        if picks:
            return picks
        month = next_month_start(month)
    return []


def sell_leaving(ctx: StrategyContext, leaving: list[str]) -> None:
    """Vende a parte livre das ações que saíram da lista do mês, ao preço do dia."""
    for ticker in leaving:
        holding = ctx.holdings.get(ticker)
        if holding is None or ctx.quotes.get(ticker) is None or holding.free <= 0:
            continue
        ctx.sell(ticker, holding.free, "Saiu da lista da regra")
