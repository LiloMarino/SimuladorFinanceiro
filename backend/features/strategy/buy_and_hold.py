from __future__ import annotations

from decimal import Decimal

import pandas as pd

from backend.core.dto.strategy import SignalLineDTO, SignalPointDTO, StrategyParamValue
from backend.core.enum import (
    SignalLineStyle,
    SignalPane,
    StrategyGroup,
    StrategyKey,
    StrategyParamKind,
    StrategyView,
)
from backend.features.strategy.asset_rule import chosen_assets, single_params
from backend.features.strategy.base_strategy import (
    CHART_DAYS,
    BaseStrategy,
    ParamSpec,
    Signal,
)
from backend.features.strategy.context import StrategyContext

# ETF que reproduz o Ibovespa
DEFAULT_ASSET = "BOVA11"


class BuyAndHold(BaseStrategy):
    """
    Referência de renda variável: todo o caixa vira cotas de um ativo, ou de várias em
    partes iguais, que nunca são vendidas: inteiras, ou em fração (até oito casas) na
    cripto. O que sobra do arredondamento fica no caixa até o dia seguinte.
    """

    key = StrategyKey.BUY_AND_HOLD
    name = "Comprar e segurar"
    bot_names = ("Tio Patinhas", "Vovô Investidor", "Paciência")
    summary = "Compra um ETF do Ibovespa e não vende mais."
    description = (
        "Põe o caixa em cotas de um ETF do Ibovespa, todo dia, e nunca vende. "
        "É a régua da renda variável: acompanha o mercado sem tentar ganhar dele. "
        "Em vez do ETF, uma regra pode escolher de 1 a 15 ações, e o caixa se divide "
        "em partes iguais entre elas."
    )
    group = StrategyGroup.REFERENCE
    supports_leverage = True
    view_kind = StrategyView.SIGNAL
    term_hint = (
        "ETF é um fundo que reproduz um índice e é negociado como uma ação. O BOVA11 "
        "copia o Ibovespa: se o índice sobe 10%, a cota sobe cerca de 10%."
    )
    params = single_params(
        ParamSpec(
            key="asset",
            label="Ativo",
            kind=StrategyParamKind.TICKER,
            default=DEFAULT_ASSET,
            hint=(
                "A ação ou o ETF que recebe todo o caixa. O padrão é o BOVA11; se a "
                "partida não tem o BOVA11, o padrão é a ação mais negociada dela."
            ),
        )
    )

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        chosen = [t for t in chosen_assets(ctx, params) if t in ctx.quotes]
        if not chosen or ctx.cash <= 0:
            return

        # O caixa completa cada ação até a parte igual do total (caixa mais o que já
        # está nelas); as de menor valor compram primeiro
        values = {t: _value(ctx, t) for t in chosen}
        share = (ctx.cash + sum(values.values(), Decimal(0))) / len(chosen)
        remaining = ctx.cash
        for ticker in sorted(chosen, key=lambda t: values[t]):
            need = share - values[ticker]
            if need <= 0:
                continue
            quantity = ctx.affordable(ticker, min(need, remaining))
            if quantity > 0:
                ctx.buy(ticker, quantity, f"Pôs o caixa parado em {ticker}")
                remaining -= quantity * Decimal(str(ctx.quotes[ticker].buy_price))

    def signal(
        self, history: pd.DataFrame, params: dict[str, StrategyParamValue]
    ) -> Signal | None:
        if history.empty:
            return None

        close = history["close"].iloc[-CHART_DAYS:]
        return Signal(
            lines=[
                SignalLineDTO(
                    key="price",
                    label="Preço",
                    style=SignalLineStyle.PRICE,
                    pane=SignalPane.PRICE,
                    points=[
                        SignalPointDTO(date=day.date(), value=round(float(value), 2))
                        for day, value in close.items()
                    ],
                )
            ],
            markers=[],
        )


def _value(ctx: StrategyContext, ticker: str) -> Decimal:
    """O que a posição vale hoje, ao fechamento."""
    holding = ctx.holdings.get(ticker)
    if holding is None:
        return Decimal(0)
    return Decimal(str(ctx.quotes[ticker].close)) * holding.size
