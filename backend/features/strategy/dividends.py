from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from backend.core.dates import add_months, months_between, next_month_start
from backend.core.dto.strategy import StrategyParamOptionDTO, StrategyParamValue
from backend.core.enum import (
    AssetRule,
    StrategyGroup,
    StrategyKey,
    StrategyParamKind,
    StrategyView,
)
from backend.features.strategy.asset_rule import (
    account_list,
    includes_quotas,
    quotas_hint,
    quotas_param,
)
from backend.features.strategy.base_strategy import (
    BaseStrategy,
    ParamSpec,
    param_int,
)
from backend.features.strategy.context import StrategyContext

COUNT_KEY = "count"
REVIEW_KEY = "review"
SEMIANNUAL = "semiannual"
ANNUAL = "annual"
# Meses entre uma revisão da lista e a seguinte
REVIEW_MONTHS = {SEMIANNUAL: 6, ANNUAL: 12}
# A revisão acontece no primeiro pregão a partir da data dela; passada esta folga sem pregão, o dia deixa de ser candidato
REVIEW_WINDOW_DAYS = 10


class Dividends(BaseStrategy):
    """
    Mantém, em partes iguais, as ações de maior dividend yield (proventos de 12 meses sobre o
    preço). A lista é escolhida no primeiro pregão depois de ligada e refeita a cada revisão
    (semestral ou anual, contada do dia em que foi ligada): saem as que deixaram a lista e
    entram as novas. Quando nenhuma ação pagou dividendos, a estratégia olha de novo no
    primeiro pregão de cada mês, e a lista que achar vale até a revisão seguinte. Entre as revisões, o dinheiro que cai no caixa (os proventos) compra
    o ativo de menor peso da carteira.
    """

    key = StrategyKey.DIVIDENDS
    name = "Dividendos"
    bot_names = ("Renda Passiva", "Dono de Dividendos", "Caixa Pingando")
    summary = "Compra as ações que mais pagam dividendos e reinveste o que recebe."
    description = (
        "Compra, em partes iguais, as ações que mais pagaram proventos nos últimos 12 "
        "meses em relação ao preço. Refaz a lista a cada semestre ou ano, vendendo as que "
        "saíram e comprando as que entraram. Entre uma revisão e outra, reinveste os "
        "proventos que caem no caixa no ativo de menor peso da carteira."
    )
    group = StrategyGroup.TACTIC
    supports_leverage = True
    view_kind = StrategyView.NONE
    term_hint = (
        "Dividend yield é o quanto a ação pagou de proventos em 12 meses sobre o preço "
        "de hoje. Ex.: R$ 1 de proventos numa ação de R$ 10 é 10%; a mesma R$ 1 numa "
        "ação de R$ 50 é 2%. Proventos altos pagos por uma empresa que está em queda "
        "podem não se repetir: o yield olha o passado, e não garante o futuro."
    )
    params = (
        ParamSpec(
            key=COUNT_KEY,
            label="Quantidade de ações",
            kind=StrategyParamKind.INT,
            default=5,
            min=3,
            max=10,
            unit="ações",
            hint=(
                "Quantas ações a estratégia mantém, em partes iguais. Com 5 ações e "
                "R$ 10.000, cada uma recebe cerca de R$ 2.000. Se menos ações pagaram "
                "proventos no período, ela fica com as que achou; se nenhuma pagou, tenta de novo "
                "no mês seguinte."
            ),
        ),
        quotas_param(
            quotas_hint(
                " Vale o rendimento que a cota pagou em 12 meses: a listada há menos "
                "tempo fica de fora. Cota nova entra só na revisão da lista."
            )
        ),
        ParamSpec(
            key=REVIEW_KEY,
            label="Revisão da lista",
            kind=StrategyParamKind.CHOICE,
            default=ANNUAL,
            options=(
                StrategyParamOptionDTO(
                    value=SEMIANNUAL,
                    label="Semestral",
                    summary="Refaz a lista a cada 6 meses.",
                    hint=(
                        "A lista é refeita 6 meses depois do dia em que a estratégia "
                        "foi ligada, e de novo a cada 6 meses. Ex.: ligada em 10 de "
                        "janeiro, revê em 10 de julho e em 10 de janeiro."
                    ),
                ),
                StrategyParamOptionDTO(
                    value=ANNUAL,
                    label="Anual",
                    summary="Refaz a lista uma vez por ano.",
                    hint=(
                        "A lista é refeita 12 meses depois do dia em que a estratégia "
                        "foi ligada, e de novo a cada ano. Ex.: ligada em 10 de "
                        "janeiro, revê em 10 de janeiro do ano seguinte. Vender menos "
                        "vezes reduz as taxas e o imposto."
                    ),
                ),
            ),
            hint=(
                "De quanto em quanto tempo a lista é refeita, contado do dia em que a "
                "estratégia foi ligada. Na revisão, vende as ações que saíram da lista "
                "e compra as que entraram, em partes iguais."
            ),
        ),
    )

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        if ctx.started_on is None:
            return
        count = param_int(params, COUNT_KEY)
        quotas = includes_quotas(params)
        step = REVIEW_MONTHS[_review(params)]
        number = _review_number(ctx.started_on, step, ctx.date)
        chosen = _chosen(
            ctx, _anchor(ctx.started_on, step, number), ctx.date, count, quotas
        )
        if chosen is None:
            return
        day, current = chosen

        if _is_review_day(ctx, day, current):
            previous = _previous(ctx, ctx.started_on, step, number, count, quotas)
            _review_list(ctx, previous, current)
        else:
            # Fora da revisão nenhuma cota nova entra: seguem as que a conta tem
            current = account_list(
                ctx,
                AssetRule.TOP_DIVIDENDS,
                day,
                count,
                position=None,
                quotas=quotas,
            )
            _reinvest(ctx, current)


def _review(params: dict[str, StrategyParamValue]) -> str:
    value = params.get(REVIEW_KEY)
    return value if isinstance(value, str) else ANNUAL


def _anchor(started_on: date, step: int, number: int) -> date:
    """A data da revisão `number`; a 0 é a escolha inicial, no primeiro pregão depois de ligada."""
    if number == 0:
        return started_on + timedelta(days=1)
    return add_months(started_on, step * number)


def _review_number(started_on: date, step: int, today: date) -> int:
    """A última revisão cuja data já chegou."""
    number = max(0, months_between(started_on, today) // step)
    while _anchor(started_on, step, number + 1) <= today:
        number += 1
    while number > 0 and _anchor(started_on, step, number) > today:
        number -= 1
    return number


def _chosen(
    ctx: StrategyContext, anchor: date, until: date, count: int, quotas: bool
) -> tuple[date, list[str]] | None:
    """
    A lista da revisão e o dia em que ela vale: o da data da revisão, ou o do primeiro mês
    seguinte, até `until`, em que algum ativo tem provento. Sem nenhum, não há lista.
    """
    day = anchor
    while day <= until:
        tickers = account_list(
            ctx,
            AssetRule.TOP_DIVIDENDS,
            day,
            count,
            position=ctx.investable / count,
            quotas=quotas,
        )
        if tickers:
            return day, tickers
        day = next_month_start(day)
    return None


def _previous(
    ctx: StrategyContext,
    started_on: date,
    step: int,
    number: int,
    count: int,
    quotas: bool,
) -> list[str]:
    """
    O que passou pela lista da revisão anterior, até o mês em que a revisão `number` começa:
    as ações dela e as cotas que a conta tem.
    """
    if number == 0:
        return []
    anchor = _anchor(started_on, step, number)
    before = anchor.replace(day=1) - timedelta(days=1)
    chosen = _chosen(ctx, _anchor(started_on, step, number - 1), before, count, quotas)
    if chosen is None:
        return []
    listed = [
        ticker
        for included in (quotas, False)
        for ticker in account_list(
            ctx,
            AssetRule.TOP_DIVIDENDS,
            chosen[0],
            count,
            position=None,
            quotas=included,
        )
    ]
    return list(dict.fromkeys(listed))


def _is_review_day(ctx: StrategyContext, anchor: date, tickers: list[str]) -> bool:
    """Hoje é o primeiro pregão a partir da data da revisão: o pregão anterior é de antes dela."""
    if ctx.date - anchor > timedelta(days=REVIEW_WINDOW_DAYS):
        return False
    previous = ctx.previous_session(tickers)
    if previous is None:
        previous = ctx.date - timedelta(days=1)
    return previous < anchor


def _value(ctx: StrategyContext, ticker: str) -> Decimal:
    quote = ctx.quotes.get(ticker)
    holding = ctx.holdings.get(ticker)
    if quote is None or holding is None:
        return Decimal(0)
    return Decimal(str(quote.close)) * holding.size


def _review_list(ctx: StrategyContext, previous: list[str], current: list[str]) -> None:
    """Vende as ações que saíram da lista e compra as que entraram, em partes iguais do total."""
    # O dinheiro das vendas entra no caixa antes das compras
    cash = ctx.cash
    for ticker in previous:
        holding = ctx.holdings.get(ticker)
        quote = ctx.quotes.get(ticker)
        if ticker in current or holding is None or quote is None:
            continue
        if holding.free > 0:
            ctx.sell(
                ticker, holding.free, "Saiu da lista das que mais pagam dividendos"
            )
            cash += Decimal(str(quote.close)) * holding.free

    chosen = [t for t in current if t in ctx.quotes]
    if not chosen:
        return
    invested = sum((_value(ctx, t) for t in {*previous, *current}), Decimal(0))
    share = (ctx.cash + invested) / len(chosen)

    for ticker in chosen:
        if ticker in previous:
            continue
        price = Decimal(str(ctx.quotes[ticker].close))
        quantity = ctx.affordable(ticker, min(share - _value(ctx, ticker), cash))
        if quantity > 0:
            ctx.buy(ticker, quantity, "Entrou na lista das que mais pagam dividendos")
            cash -= price * quantity


def _reinvest(ctx: StrategyContext, current: list[str]) -> None:
    """O caixa compra o ativo de menor peso da lista, até a parte igual dele (ou uma unidade inteira)."""
    chosen = [t for t in current if t in ctx.quotes]
    if not chosen or ctx.cash <= 0:
        return
    values = {t: _value(ctx, t) for t in chosen}
    share = (ctx.cash + sum(values.values(), Decimal(0))) / len(chosen)
    # O de menor peso; no empate, o que vem antes na lista
    ticker = min(chosen, key=lambda t: values[t])
    price = Decimal(str(ctx.quotes[ticker].buy_price))
    quantity = ctx.affordable(ticker, min(ctx.cash, max(share - values[ticker], price)))
    if quantity > 0:
        ctx.buy(
            ticker, quantity, "Reinvestiu o dinheiro no ativo de menor peso da carteira"
        )
