from __future__ import annotations

from decimal import Decimal
from typing import Any, cast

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
from backend.features.technical_analysis.streaming import Bar, Window


class MovingAverageCross(BaseStrategy):
    """
    Compra quando a média curta cruza a longa para cima e vende tudo do ativo
    quando cruza para baixo. A ordem é a mercado e o ativo sem histórico
    suficiente fica sem sinal.
    """

    key = StrategyKey.MOVING_AVERAGE_CROSS
    name = "Cruzamento de médias 50/200"
    bot_names = ("O Grafista", "Cruza-Média", "Linha do Tempo")
    summary = "Compra quando a média curta passa a longa."
    description = (
        "Compra quando a média curta passa a longa para cima; vende tudo daquele "
        "ativo quando cruza para baixo."
    )
    group = StrategyGroup.TACTIC
    supports_leverage = True
    view_kind = StrategyView.SIGNAL
    term_hint = (
        "Média móvel é o preço médio dos últimos N pregões. Ex.: a média de 50 dias a "
        "R$ 32 cruzando para cima a de 200 dias a R$ 31 mostra que a alta recente "
        "ficou mais forte que a tendência longa: sinal de compra."
    )
    params = (
        ParamSpec(
            key="short_window",
            label="Média curta",
            kind=StrategyParamKind.INT,
            default=50,
            min=5,
            max=100,
            unit="dias",
            hint=(
                "Média dos preços de fechamento dos últimos dias. Com 50 dias, ela "
                "reage rápido: acompanha o preço de perto. Quanto menor, mais sinais "
                "(e mais falsos)."
            ),
        ),
        ParamSpec(
            key="long_window",
            label="Média longa",
            kind=StrategyParamKind.INT,
            default=200,
            min=50,
            max=400,
            unit="dias",
            hint=(
                "Média de mais dias, que mostra a tendência de fundo. Precisa ser "
                "maior que a curta. Quando a curta passa por cima dela, o preço "
                "começou a subir mais do que a tendência."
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
    def validate(
        cls, params: dict[str, StrategyParamValue], known_tickers: set[str]
    ) -> dict[str, str]:
        errors = super().validate(params, known_tickers)
        short, long_ = params.get("short_window"), params.get("long_window")
        if (
            "short_window" not in errors
            and "long_window" not in errors
            and isinstance(short, int)
            and isinstance(long_, int)
            and long_ <= short
        ):
            errors["long_window"] = "A média longa precisa ser maior que a curta."
        return errors

    @classmethod
    def needed_days(cls, params: dict[str, StrategyParamValue]) -> int:
        # A média longa de hoje e a de ontem
        return _windows(params)[1] + 1

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        short, long_ = _windows(params)
        percent = Decimal(param_int(params, "cash_pct"))
        assets = asset_list(ctx, params, ctx.investable * percent / 100)
        sell_leaving(ctx, assets.leaving)

        # Cada compra parte do caixa que sobrou das anteriores do dia
        cash = ctx.cash
        for ticker in assets.tickers:
            tracked = ctx.track(ticker, AverageGap, short, long_)
            quote = ctx.quotes.get(ticker)
            if tracked is None or quote is None:
                continue

            gap, bar = tracked
            before, now = gap.before(), gap.with_close(bar.close)
            up, down = _crossed_up(before, now), _crossed_down(before, now)
            if up:
                price = Decimal(str(quote.close))
                quantity = ctx.affordable(ticker, cash * percent / 100)
                if quantity > 0:
                    ctx.buy(
                        ticker,
                        quantity,
                        f"A média de {short} dias cruzou a de {long_} para cima",
                    )
                    cash -= price * quantity
            elif down:
                holding = ctx.holdings.get(ticker)
                free = holding.free if holding else 0
                if free > 0:
                    ctx.sell(
                        ticker,
                        free,
                        f"A média de {short} dias cruzou a de {long_} para baixo",
                    )

    def signal(
        self, history: pd.DataFrame, params: dict[str, StrategyParamValue]
    ) -> Signal | None:
        short, long_ = _windows(params)
        if len(history) < long_ + 1:
            return None

        close = _close(history)
        short_avg, long_avg, up, down = _crossings(close, short, long_)
        shown = slice(-CHART_DAYS, None)

        def line(
            key: str, label: str, style: SignalLineStyle, series: pd.Series
        ) -> SignalLineDTO:
            window = series.iloc[shown].dropna()
            return SignalLineDTO(
                key=key,
                label=label,
                style=style,
                pane=SignalPane.PRICE,
                points=[
                    SignalPointDTO(date=day.date(), value=round(float(value), 2))
                    for day, value in window.items()
                ],
            )

        markers = [
            SignalMarkerDTO(date=day.date(), side="buy")
            for day in up.iloc[shown].index[up.iloc[shown]]
        ] + [
            SignalMarkerDTO(date=day.date(), side="sell")
            for day in down.iloc[shown].index[down.iloc[shown]]
        ]
        return Signal(
            lines=[
                line("price", "Preço", SignalLineStyle.PRICE, close),
                line(
                    "short", f"Média de {short} dias", SignalLineStyle.FAST, short_avg
                ),
                line("long", f"Média de {long_} dias", SignalLineStyle.SLOW, long_avg),
            ],
            markers=sorted(markers, key=lambda m: m.date),
        )


def _close(frame: pd.DataFrame) -> pd.Series:
    return cast(pd.Series, frame["close"])


def _windows(params: dict[str, StrategyParamValue]) -> tuple[int, int]:
    return param_int(params, "short_window"), param_int(params, "long_window")


class AverageGap:
    """A distância entre a média curta e a longa dos fechamentos, que avança um pregão por vez."""

    def __init__(self, short: int, long_: int) -> None:
        self._short = Window(short)
        self._long = Window(long_)

    def push(self, bar: Bar) -> None:
        self._short.push(bar.close)
        self._long.push(bar.close)

    def before(self) -> float:
        """A distância no último pregão que entrou."""
        return self._short.mean() - self._long.mean()

    def with_close(self, close: float) -> float:
        """A distância de um pregão que fecha em `close` depois do último que entrou."""
        return self._short.mean_with(close) - self._long.mean_with(close)


# O cruzamento vale para a série inteira e para o valor de um dia: sem média ainda (NaN), não há cruzamento
def _crossed_up(before: Any, gap: Any) -> Any:
    return (before <= 0) & (gap > 0)


def _crossed_down(before: Any, gap: Any) -> Any:
    return (before >= 0) & (gap < 0)


def _crossings(
    close: pd.Series, short: int, long_: int
) -> tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """As duas médias e os dias em que a curta cruzou a longa para cima e para baixo."""
    short_avg = indicators.sma(close, short)
    long_avg = indicators.sma(close, long_)
    gap = cast(pd.Series, short_avg - long_avg)
    before = gap.shift(1)
    return short_avg, long_avg, _crossed_up(before, gap), _crossed_down(before, gap)
