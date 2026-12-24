from __future__ import annotations

from collections.abc import Callable
from decimal import Decimal
from typing import ClassVar

from backend.core.dto.strategy import StrategyParamOptionDTO, StrategyParamValue
from backend.core.enum import (
    FundAudience,
    StrategyGroup,
    StrategyKey,
    StrategyParamKind,
)
from backend.core.fund_reference import (
    FundReference,
    performance_premium,
    price_ceiling,
)
from backend.core.money import to_decimal
from backend.core.professions import Expansion
from backend.core.utils import format_quantity
from backend.features.strategy.base_strategy import (
    BaseStrategy,
    ParamSpec,
    param_fraction,
)
from backend.features.strategy.context import StrategyContext
from backend.features.strategy.fair_value_trading import (
    DAILY_SLICE,
    Candidate,
    cancel_open_orders,
    equity,
    opinion,
    place_purchases,
    plan_purchases,
    price_text,
    quantity,
)
from backend.features.strategy.leverage import financed_debt, risk_budget
from backend.features.strategy.liquidity import ZERO

# O parâmetro Público e o valor dele que julga a cota só pelo desempenho e pelo ágio; os outros
# valores são os de `FundAudience`
AUDIENCE_KEY = "audience"
NO_AUDIENCE = "performance"


def audience_of(params: dict[str, StrategyParamValue]) -> FundAudience | None:
    """O público do parâmetro; nulo para quem julga só desempenho e ágio, o da estratégia gravada sem o campo."""
    value = params.get(AUDIENCE_KEY, NO_AUDIENCE)
    return None if value == NO_AUDIENCE else FundAudience(value)


def fair_value(fund: FundReference, bias: float, factor: float = 1.0) -> float:
    """O valor que o bot dá à cota: o PL por cota mais o prêmio do desempenho e a opinião do dia.

    O `factor` do público multiplica o prêmio positivo.
    """
    premium = performance_premium(fund.performance)
    if premium > 0:
        premium *= factor
    return fund.nav * (1 + premium + bias)


def offer_value(fund: FundReference, value: float, factor: float = 1.0) -> float:
    """O valor que a venda do emissor é comparada: o maior entre o valor da cota e o fechamento da foto, até o teto de compra.

    O `factor` do público multiplica o ágio positivo da foto.
    """
    book = fund.book_price if fund.book_price is not None else value
    if fund.premium > 0 and factor != 1.0:
        book = fund.nav * (1 + fund.premium * factor)
    return min(max(value, book), price_ceiling(fund.nav))


class FundQuotas(BaseStrategy):
    """
    Dá a cada cota de gestora um valor, o patrimônio por cota com um prêmio pelo
    desempenho contra o CDI, e negocia por ele: compra quando o livro vende abaixo do
    valor e vende quando alguém paga acima.
    """

    key = StrategyKey.FUND_QUOTAS
    name = "Cotas de gestoras"
    bot_names = ("Cotista", "Caçador de Ágio", "Dona Cota")
    bot_name_params: ClassVar[dict[str, dict[str, str]]] = {
        "Cotista": {AUDIENCE_KEY: FundAudience.GROWTH.value},
        "Caçador de Ágio": {AUDIENCE_KEY: NO_AUDIENCE},
        "Dona Cota": {AUDIENCE_KEY: FundAudience.INCOME.value},
    }
    summary = "Compra cota abaixo do valor que dá a ela e vende acima."
    description = (
        "Dá a cada cota de gestora um valor: o patrimônio por cota (o que a gestora "
        "tem dividido pelo número de cotas) mais ou menos um prêmio. O prêmio é "
        "o dobro de quanto a cota rendeu acima do CDI nos últimos 126 pregões, "
        "limitado a 20% para cima ou para baixo, e cada dia traz uma opinião própria "
        "de até 5%. Compra cota que o livro vende abaixo desse valor, vende a que "
        "alguém paga acima dele e nunca paga mais que 1,2 vez o patrimônio por cota. "
        "Na sobra de uma emissão, o ágio que a cota tinha no fechamento anterior ao "
        "anúncio também conta como valor: se o mercado pagava 10% acima do patrimônio, "
        "o preço fixo da sobra, igual ao patrimônio, é visto como barato. "
        "Com o Público em Renda ou Crescimento, o prêmio e o ágio pesam mais na "
        "gestora que agrada esse público (a que paga rendimento todo mês, ou a de "
        "taxa baixa que guarda o lucro) e menos na que não agrada, e a compra é só "
        "de gestora que rendeu acima do CDI. "
        "O caixa que não está reservado para cotas rende na renda fixa de liquidez diária."
    )
    group = StrategyGroup.TACTIC
    supports_leverage = True
    requires_expansion = Expansion.FUNDS
    fund_account = False
    term_hint = (
        "P/VP é o preço da cota dividido pelo patrimônio por cota: 1,10 é 10% de ágio "
        "(paga-se 10% a mais que o patrimônio) e 0,90 é 10% de deságio. O desempenho "
        "sobre o CDI é quanto a cota rendeu a mais ou a menos que a renda fixa: "
        "cota que rendeu 6% quando o CDI rendeu 4% está 2 pontos acima e ganha "
        "prêmio de 4%; é um bom valor ela custar um pouco mais que o patrimônio. "
        "Com o Público em Renda ou Crescimento, esse prêmio cresce ou encolhe "
        "conforme a gestora agrade o público escolhido."
    )
    params = (
        ParamSpec(
            key=AUDIENCE_KEY,
            label="Público",
            kind=StrategyParamKind.CHOICE,
            default=NO_AUDIENCE,
            options=(
                StrategyParamOptionDTO(
                    value=NO_AUDIENCE,
                    label="Só desempenho e ágio",
                    summary="Julga a cota pelo rendimento contra o CDI e pelo ágio.",
                    hint=(
                        "Taxas e rendimentos não mudam o valor que o bot dá à cota. "
                        "Ex.: a gestora 5 pontos acima do CDI ganha 10% de prêmio, "
                        "cobre o que cobrar."
                    ),
                ),
                StrategyParamOptionDTO(
                    value=FundAudience.INCOME.value,
                    label="Renda",
                    summary="Prefere a gestora que paga rendimento todo mês.",
                    hint=(
                        "Dá mais valor à gestora que pagou em todos os últimos meses, "
                        "perto do CDI, e menos à que falhou meses. Ex.: um prêmio de "
                        "10% vira até 15% na que sempre paga e até 5% na que nunca "
                        "paga. Só compra gestora que rendeu acima do CDI."
                    ),
                ),
                StrategyParamOptionDTO(
                    value=FundAudience.GROWTH.value,
                    label="Crescimento",
                    summary="Prefere a gestora de taxa baixa que guarda o lucro.",
                    hint=(
                        "Dá mais valor à gestora que cobra pouco e distribui pouco, e "
                        "menos à que cobra o teto da sala e distribui tudo. Ex.: um "
                        "prêmio de 10% vira 15% sem taxa e sem distribuição, e cerca "
                        "de 5% com as taxas no teto e 95% do lucro distribuído. Só "
                        "compra gestora que rendeu acima do CDI."
                    ),
                ),
            ),
            hint=(
                "O que mais pesa para o bot, além do rendimento contra o CDI. Ex.: "
                "com Renda, duas gestoras que renderam igual valem diferente quando "
                "só uma paga todo mês."
            ),
        ),
        ParamSpec(
            key="quota_pct",
            label="Parte do patrimônio em cotas",
            kind=StrategyParamKind.PERCENT,
            default=40,
            min=5,
            max=100,
            unit="%",
            hint=(
                "O máximo do patrimônio que fica em cotas de gestoras. Com "
                "R$ 10.000 e 40%, as cotas somam até R$ 4.000; o resto fica na renda fixa."
            ),
        ),
        ParamSpec(
            key="fund_pct",
            label="Teto por gestora",
            kind=StrategyParamKind.PERCENT,
            default=15,
            min=1,
            max=100,
            unit="%",
            hint=(
                "O máximo do patrimônio em uma só gestora. Com R$ 10.000 e 15%, "
                "uma gestora recebe até R$ 1.500. Por dia, a estratégia negocia "
                "até um quarto desse teto."
            ),
        ),
    )

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        self.run(ctx, params, lambda ticker: opinion(ctx.seed, ticker, ctx.date))

    def run(
        self,
        ctx: StrategyContext,
        params: dict[str, StrategyParamValue],
        bias_of: Callable[[str], float],
    ) -> None:
        """O dia da estratégia com a opinião de cada cota dada por `bias_of(ticker)`."""
        audience = audience_of(params)
        quota_pct = param_fraction(params, "quota_pct")
        fund_pct = param_fraction(params, "fund_pct")
        funds = sorted(
            (
                (quote, quote.fund)
                for quote in ctx.quotes.values()
                if quote.fund is not None
            ),
            key=lambda pair: pair[0].ticker,
        )

        # As ordens abertas de ontem saem; o caixa que as de compra prendiam volta ao bot
        available = cancel_open_orders(ctx, {quote.ticker for quote, _ in funds})

        total = equity(ctx, available)
        cap = fund_pct * total
        slice_value = cap * DAILY_SLICE
        quota_room = risk_budget(
            quota_pct, total, financed_debt(ctx, params)
        ) - _quota_value(ctx)

        # Cada cota: vende a que o livro paga acima do valor e candidata a compra as demais
        candidates: list[Candidate] = []
        for quote, fund in funds:
            factor = 1.0 if audience is None else fund.audiences.factor(audience)
            # O bot de um público só compra a gestora que rendeu acima do CDI
            shunned = audience is not None and fund.performance <= 0
            value = fair_value(fund, bias_of(quote.ticker), factor)
            held = ctx.holdings.get(quote.ticker)
            held_value = (
                to_decimal(quote.close) * held.size if held is not None else ZERO
            )
            worth = round(value, 2)

            # A venda do emissor: compra só no último pregão, e só se o preço fixo cabe no valor
            if fund.fixed_price is not None:
                offered = offer_value(fund, value, factor)
                if (
                    not shunned
                    and fund.fixed_price_last_session
                    and fund.fixed_price <= offered
                ):
                    candidates.append(
                        Candidate(
                            quote,
                            fund.fixed_price,
                            held_value,
                            f"Comprou {quote.ticker} da oferta a {price_text(fund.fixed_price)}, "
                            f"abaixo do valor de {price_text(round(offered, 2))}",
                        )
                    )
                continue

            if held is not None and quote.bid is not None and quote.bid > value:
                shares = min(
                    held.size,
                    max(quantity(slice_value, worth, quote), Decimal(1)),
                )
                ctx.sell(
                    quote.ticker,
                    shares,
                    f"Vendeu {format_quantity(shares)} {quote.ticker}: pagam "
                    f"{price_text(quote.bid)}, acima do valor de {price_text(worth)}",
                    worth,
                )
                continue

            if shunned:
                continue
            limit = min(worth, price_ceiling(fund.nav))
            candidates.append(
                Candidate(
                    quote,
                    limit,
                    held_value,
                    f"Deixou compra de {quote.ticker} a {price_text(limit)}, "
                    f"dentro do valor de {price_text(worth)}",
                )
            )

        # As compras e o caixa fora das cotas, que rende na renda fixa de liquidez diária
        place_purchases(
            ctx,
            plan_purchases(candidates, slice_value, cap, quota_room),
            available,
            cash_reason="Caixa para as cotas",
            idle_reason="o caixa fora das cotas",
        )


def _quota_value(ctx: StrategyContext) -> Decimal:
    """O valor das cotas de gestora que o bot tem, ao fechamento."""
    total = ZERO
    for ticker, holding in ctx.holdings.items():
        quote = ctx.quotes.get(ticker)
        if quote is not None and quote.fund is not None:
            total += to_decimal(quote.close) * holding.size
    return total
