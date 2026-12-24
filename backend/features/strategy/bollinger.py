from __future__ import annotations

from decimal import Decimal
from typing import cast

import pandas as pd

from backend.core.dto.strategy import (
    SignalLineDTO,
    SignalMarkerDTO,
    SignalPointDTO,
    StrategyParamValue,
)
from backend.core.enum import (
    SignalLineStyle,
    SignalPane,
    StrategyGroup,
    StrategyKey,
    StrategyParamKind,
    StrategyView,
)
from backend.features.strategy.asset_rule import asset_list, list_params, sell_leaving
from backend.features.strategy.base_strategy import (
    CHART_DAYS,
    BaseStrategy,
    ParamSpec,
    Signal,
    param_int,
)
from backend.features.strategy.context import StrategyContext
from backend.features.technical_analysis import indicators
from backend.features.technical_analysis.streaming import BollingerBands

# A largura da banda é guardada em décimos de desvio: 20 são 2,0 desvios
WIDTH_STEPS = 10


class Bollinger(BaseStrategy):
    """
    Compra no dia em que o fechamento cai para baixo da banda de baixo (o preço se afastou
    demais da média) e vende a parte livre do ativo no dia em que ele fecha acima da banda
    de cima. A ordem é a mercado e o ativo sem histórico suficiente fica sem sinal.
    """

    key = StrategyKey.BOLLINGER
    name = "Bandas de Bollinger"
    bot_names = ("Elástico", "Banda Larga", "Dentro da Faixa")
    summary = (
        "Compra quando o preço cai abaixo da faixa normal e vende quando sobe acima."
    )
    description = (
        "Compra no dia em que o fechamento cai abaixo da banda de baixo, e vende o que "
        "tem daquele ativo no dia em que ele fecha acima da banda de cima. A banda "
        "acompanha o preço: abre quando ele oscila muito e fecha quando fica calmo."
    )
    group = StrategyGroup.TACTIC
    supports_leverage = True
    view_kind = StrategyView.SIGNAL
    term_hint = (
        "As bandas de Bollinger são a média dos últimos fechamentos com uma faixa de "
        "alguns desvios-padrão (o quanto o preço costuma se afastar da média) para "
        "cima e para baixo. Ex.: uma ação que tem média de R$ 20 e desvio de R$ 1, "
        "com 2 desvios, tem a banda de R$ 18 a R$ 22. Fechar abaixo de R$ 18 é um "
        "preço fora do comum para baixo (compra); acima de R$ 22, para cima (venda)."
    )
    params = (
        ParamSpec(
            key="window",
            label="Janela da média",
            kind=StrategyParamKind.INT,
            default=20,
            min=10,
            max=60,
            unit="dias",
            hint=(
                "Quantos pregões entram na média e no desvio. Com 20 dias, a banda "
                "olha para o último mês. Quanto menor, mais a banda acompanha o preço "
                "(e mais sinais falsos)."
            ),
        ),
        ParamSpec(
            key="width",
            label="Largura da banda",
            kind=StrategyParamKind.INT,
            default=20,
            min=10,
            max=30,
            unit="décimos de desvio",
            hint=(
                "Quantos desvios-padrão a banda tem para cada lado da média, em "
                "décimos: 20 são 2,0 desvios. Com média de R$ 20 e desvio de R$ 1, 2,0 "
                "desvios dão a banda de R$ 18 a R$ 22. Quanto maior, mais larga a "
                "banda e mais raro o sinal."
            ),
        ),
        ParamSpec(
            key="cash_pct",
            label="Quanto do caixa por compra",
            kind=StrategyParamKind.PERCENT,
            default=20,
            min=5,
            max=100,
            unit="%",
            hint=(
                "Parte do caixa disponível que cada compra usa. Com R$ 10.000 e 20%, "
                "cada compra gasta até R$ 2.000."
            ),
        ),
        *list_params(
            "Ações da lista própria",
            "A estratégia só compra e vende estas ações. A lista já vem com as 10 "
            "mais negociadas da partida (maior volume financeiro médio nos últimos "
            "60 pregões, calculado ao ligar), e você a edita à vontade.",
        ),
    )

    @classmethod
    def needed_days(cls, params: dict[str, StrategyParamValue]) -> int:
        # As bandas de hoje e as de ontem
        return param_int(params, "window") + 1

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        window = param_int(params, "window")
        deviations = _deviations(params)
        percent = Decimal(param_int(params, "cash_pct"))
        assets = asset_list(ctx, params, ctx.investable * percent / 100)
        sell_leaving(ctx, assets.leaving)

        # Cada compra parte do caixa que sobrou das anteriores do dia
        cash = ctx.cash
        for ticker in assets.tickers:
            tracked = ctx.track(ticker, BollingerBands, window)
            quote = ctx.quotes.get(ticker)
            if tracked is None or quote is None:
                continue

            index, bar = tracked
            before = index.bands(deviations)
            now = index.bands_with(bar.close, deviations)
            dipped = index.last_close >= before.lower and bar.close < now.lower
            rallied = index.last_close <= before.upper and bar.close > now.upper
            if dipped:
                price = Decimal(str(quote.close))
                quantity = ctx.affordable(ticker, cash * percent / 100)
                if quantity > 0:
                    ctx.buy(
                        ticker,
                        quantity,
                        f"Fechou abaixo da banda de baixo ({_width_text(params)} desvios)",
                    )
                    cash -= price * quantity
            elif rallied:
                holding = ctx.holdings.get(ticker)
                free = holding.free if holding else 0
                if free > 0:
                    ctx.sell(
                        ticker,
                        free,
                        f"Fechou acima da banda de cima ({_width_text(params)} desvios)",
                    )

    def signal(
        self, history: pd.DataFrame, params: dict[str, StrategyParamValue]
    ) -> Signal | None:
        window = param_int(params, "window")
        deviations = _deviations(params)
        if len(history) < self.needed_days(params):
            return None

        close = cast(pd.Series, history["close"])
        bands = indicators.bollinger(close, window, deviations)
        # O cruzamento vale para a série inteira: sem banda ainda (NaN), não há cruzamento
        dipped = (close.shift(1) >= bands.lower.shift(1)) & (close < bands.lower)
        rallied = (close.shift(1) <= bands.upper.shift(1)) & (close > bands.upper)
        shown = slice(-CHART_DAYS, None)

        def line(
            key: str, label: str, style: SignalLineStyle, series: pd.Series
        ) -> SignalLineDTO:
            visible = series.iloc[shown].dropna()
            return SignalLineDTO(
                key=key,
                label=label,
                style=style,
                pane=SignalPane.PRICE,
                points=[
                    SignalPointDTO(date=day.date(), value=round(float(value), 2))
                    for day, value in visible.items()
                ],
            )

        markers = [
            SignalMarkerDTO(date=day.date(), side="buy")
            for day in dipped.iloc[shown].index[dipped.iloc[shown]]
        ] + [
            SignalMarkerDTO(date=day.date(), side="sell")
            for day in rallied.iloc[shown].index[rallied.iloc[shown]]
        ]
        return Signal(
            lines=[
                line("price", "Preço", SignalLineStyle.PRICE, close),
                line(
                    "middle",
                    f"Média de {window} dias",
                    SignalLineStyle.SLOW,
                    bands.middle,
                ),
                line("upper", "Banda de cima", SignalLineStyle.CHANNEL, bands.upper),
                line("lower", "Banda de baixo", SignalLineStyle.CHANNEL, bands.lower),
            ],
            markers=sorted(markers, key=lambda m: m.date),
        )


def _deviations(params: dict[str, StrategyParamValue]) -> float:
    return param_int(params, "width") / WIDTH_STEPS


def _width_text(params: dict[str, StrategyParamValue]) -> str:
    """A largura como o jogador lê: 20 décimos são "2,0"."""
    return f"{_deviations(params):.1f}".replace(".", ",")
