from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

from backend.core.dto.strategy import (
    AllocationViewDTO,
    RankingViewDTO,
    StrategyParamValue,
    ThermometerRowDTO,
    ThermometerViewDTO,
    ThermometerVotesDTO,
)
from backend.core.enum import (
    StrategyGroup,
    StrategyKey,
    StrategyParamKind,
    StrategyView,
)
from backend.features.strategy.asset_rule import asset_list, list_params, sell_leaving
from backend.features.strategy.base_strategy import (
    BaseStrategy,
    ParamSpec,
    param_int,
)
from backend.features.strategy.context import StrategyContext
from backend.features.technical_analysis.streaming import (
    Bar,
    StreamingMacd,
    WilderRsi,
    Window,
)

# Os limites de compra e de venda são guardados em centésimos de nota: 30 são +0,30
SCORE_STEPS = 100

# Cada indicador vota de -1 (vender) a +1 (comprar), linear entre os pontos abaixo
RSI_PERIOD = 14
RSI_BUY, RSI_SELL = 30.0, 70.0
LONG_AVERAGE_DAYS = 200
# Distância do preço à média de 200 dias que vale o voto cheio (10%)
TREND_FULL_VOTE = 0.10
BAND_DAYS = 20
BAND_DEVIATIONS = 2.0
# Diferença entre a linha do MACD e o sinal, sobre o preço, que vale o voto cheio (1%)
MACD_FULL_VOTE = 0.01


@dataclass(frozen=True)
class Reading:
    """Os quatro votos de um pregão e a nota, a média deles."""

    rsi: float
    trend: float
    bollinger: float
    macd: float

    @property
    def score(self) -> float:
        return (self.rsi + self.trend + self.bollinger + self.macd) / 4


def clip(vote: float) -> float:
    return max(-1.0, min(1.0, vote))


def rsi_vote(rsi: float) -> float:
    """IFR de 30 ou menos vota +1, de 70 ou mais vota -1, e o de 50 vota 0."""
    return clip((50.0 - rsi) / ((RSI_SELL - RSI_BUY) / 2))


def trend_vote(close: float, average: float) -> float:
    """Dez por cento ou mais acima da média de 200 dias vota +1, e dez por cento ou mais abaixo, -1."""
    return clip((close / average - 1) / TREND_FULL_VOTE)


def bollinger_vote(close: float, middle: float, std: float) -> float:
    """Na banda de baixo (ou abaixo dela) vota +1, na de cima (ou acima) vota -1, e na média vota 0."""
    half_band = BAND_DEVIATIONS * std
    if half_band == 0:
        # Janela sem oscilação: qualquer saída da média já passa das duas bandas
        return 0.0 if close == middle else (1.0 if close < middle else -1.0)
    return clip((middle - close) / half_band)


def macd_vote(line: float, signal: float, close: float) -> float:
    """A linha do MACD um por cento do preço acima do sinal vota +1, e um por cento abaixo, -1."""
    return clip((line - signal) / close / MACD_FULL_VOTE)


class ThermometerState:
    """Os indicadores dos quatro votos de um ativo, avançando um pregão por vez."""

    def __init__(self) -> None:
        self._rsi = WilderRsi(RSI_PERIOD)
        self._long = Window(LONG_AVERAGE_DAYS)
        self._band = Window(BAND_DAYS)
        self._macd = StreamingMacd()
        self._last_close = math.nan

    def push(self, bar: Bar) -> None:
        self._rsi.push(bar)
        self._long.push(bar.close)
        self._band.push(bar.close)
        self._macd.push(bar)
        self._last_close = bar.close

    def reading(self) -> Reading | None:
        """Os votos do último pregão que entrou; nulo sem os 200 pregões da média longa."""
        return _reading(
            self._last_close,
            self._rsi.value(),
            self._long.mean(),
            self._band.mean(),
            self._band.std(),
            self._macd.line(),
            self._macd.signal(),
        )

    def reading_with(self, close: float) -> Reading | None:
        """Os votos de um pregão que fecha em `close` depois do último que entrou."""
        return _reading(
            close,
            self._rsi.value_with(close),
            self._long.mean_with(close),
            self._band.mean_with(close),
            self._band.std_with(close),
            self._macd.line_with(close),
            self._macd.signal_with(close),
        )


def _reading(
    close: float,
    rsi: float,
    average: float,
    middle: float,
    std: float,
    line: float,
    signal: float,
) -> Reading | None:
    # Indicador ainda sem valor (NaN): a ação não vota
    if any(
        math.isnan(value) for value in (close, rsi, average, middle, std, line, signal)
    ):
        return None
    return Reading(
        rsi=rsi_vote(rsi),
        trend=trend_vote(close, average),
        bollinger=bollinger_vote(close, middle, std),
        macd=macd_vote(line, signal, close),
    )


class MarketThermometer(BaseStrategy):
    """
    Quatro indicadores (IFR, média de 200 dias, Bollinger e MACD) votam de -1 a +1 em cada
    ação, e a nota é a média dos votos. Compra no dia em que a nota passa do limite de
    compra e vende a parte livre no dia em que cai abaixo do limite de venda. A ação sem
    os 200 pregões da média longa não vota e fica sem ordem.
    """

    key = StrategyKey.MARKET_THERMOMETER
    name = "Termômetro do mercado"
    bot_names = ("Termômetro", "Febril", "Pulso do Mercado")
    summary = "Quatro indicadores votam, e a nota decide comprar ou vender."
    description = (
        "Quatro indicadores (IFR, média de 200 dias, bandas de Bollinger e MACD) dão um "
        "voto cada a cada ação, de -1 (vender) a +1 (comprar). A nota é a média dos "
        "quatro votos. Compra no dia em que a nota passa do limite de compra e vende o "
        "que tem da ação no dia em que ela cai abaixo do limite de venda."
    )
    group = StrategyGroup.TACTIC
    supports_leverage = True
    view_kind = StrategyView.THERMOMETER
    term_hint = (
        "Quatro indicadores dão um voto cada, de -1 (vender) a +1 (comprar), e a média "
        "é a nota. Ex.: IFR +1, média de 200 dias +0,5, Bollinger 0 e MACD -0,5 dão "
        "nota 0,25. O IFR mede se o preço subiu ou caiu rápido demais (30 ou menos vota "
        "+1, 70 ou mais vota -1). A média de 200 dias compara o preço com a tendência "
        "de longo prazo (10% acima vota +1, 10% abaixo vota -1). As bandas de Bollinger "
        "mostram onde o preço está na faixa dos últimos 20 pregões (na banda de baixo "
        "vota +1, na de cima vota -1). O MACD mede se o impulso de alta ou de queda "
        "está ganhando força (a linha 1% do preço acima do sinal vota +1, 1% abaixo "
        "vota -1)."
    )
    params = (
        ParamSpec(
            key="buy_limit",
            label="Comprar com nota acima de",
            kind=StrategyParamKind.INT,
            default=30,
            min=0,
            max=100,
            unit="centésimos",
            hint=(
                "A nota vai de -1 a +1, e aqui ela é contada em centésimos: 30 é a nota "
                "+0,30. Compra no dia em que a nota passa deste limite. Com 30, a "
                "nota 0,25 espera e a 0,40 compra. Quanto maior, mais rara a compra."
            ),
        ),
        ParamSpec(
            key="sell_limit",
            label="Vender com nota abaixo de",
            kind=StrategyParamKind.INT,
            default=-30,
            min=-100,
            max=0,
            unit="centésimos",
            hint=(
                "Em centésimos, como o limite de compra: -30 é a nota -0,30. Vende o "
                "que tem da ação no dia em que a nota cai abaixo deste limite. Com "
                "-30, a nota -0,20 segura e a -0,40 vende. Quanto mais perto de -100, "
                "mais a ação aguenta antes de ser vendida."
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
        # As 200 sessões da média longa de hoje e as de ontem
        return LONG_AVERAGE_DAYS + 1

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        buy_limit, sell_limit = _limits(params)
        percent = Decimal(param_int(params, "cash_pct"))
        assets = asset_list(ctx, params, ctx.investable * percent / 100)
        sell_leaving(ctx, assets.leaving)

        # Cada compra parte do caixa que sobrou das anteriores do dia
        cash = ctx.cash
        for ticker in assets.tickers:
            tracked = ctx.track(ticker, ThermometerState)
            quote = ctx.quotes.get(ticker)
            if tracked is None or quote is None:
                continue

            state, bar = tracked
            now = state.reading_with(bar.close)
            if now is None:
                continue
            score = now.score
            if score > buy_limit:
                before = state.reading()
                if before is None or before.score > buy_limit:
                    continue
                price = Decimal(str(quote.close))
                quantity = ctx.affordable(ticker, cash * percent / 100)
                if quantity > 0:
                    ctx.buy(
                        ticker,
                        quantity,
                        f"A nota do termômetro passou de {_text(buy_limit)} "
                        f"({_text(score)})",
                    )
                    cash -= price * quantity
            elif score < sell_limit:
                before = state.reading()
                if before is None or before.score < sell_limit:
                    continue
                holding = ctx.holdings.get(ticker)
                free = holding.free if holding else 0
                if free > 0:
                    ctx.sell(
                        ticker,
                        free,
                        f"A nota do termômetro caiu abaixo de {_text(sell_limit)} "
                        f"({_text(score)})",
                    )

    def view(
        self, ctx: StrategyContext, params: dict[str, StrategyParamValue]
    ) -> RankingViewDTO | AllocationViewDTO | ThermometerViewDTO | None:
        buy_limit, sell_limit = _limits(params)
        rows: list[ThermometerRowDTO] = []
        position = ctx.investable * Decimal(param_int(params, "cash_pct")) / 100
        for ticker in asset_list(ctx, params, position).tickers:
            quote = ctx.quotes.get(ticker)
            tracked = ctx.track(ticker, ThermometerState)
            reading = tracked[0].reading_with(tracked[1].close) if tracked else None
            holding = ctx.holdings.get(ticker)
            rows.append(
                ThermometerRowDTO(
                    ticker=ticker,
                    name=quote.name if quote else ticker,
                    score=None if reading is None else _round(reading.score),
                    votes=None
                    if reading is None
                    else ThermometerVotesDTO(
                        rsi=_round(reading.rsi),
                        trend=_round(reading.trend),
                        bollinger=_round(reading.bollinger),
                        macd=_round(reading.macd),
                    ),
                    verdict=None
                    if reading is None
                    else _verdict(reading.score, buy_limit, sell_limit),
                    held=holding is not None and holding.size > 0,
                )
            )
        # Quem tem nota vem na frente, da maior à menor
        rows.sort(key=lambda r: (r.score is None, -(r.score or 0), r.ticker))
        return ThermometerViewDTO(
            rows=rows,
            buy_limit=buy_limit,
            sell_limit=sell_limit,
            needed_days=self.needed_days(params),
        )


def _limits(params: dict[str, StrategyParamValue]) -> tuple[float, float]:
    return (
        param_int(params, "buy_limit") / SCORE_STEPS,
        param_int(params, "sell_limit") / SCORE_STEPS,
    )


def _verdict(
    score: float, buy_limit: float, sell_limit: float
) -> Literal["buy", "hold", "sell"]:
    if score > buy_limit:
        return "buy"
    return "sell" if score < sell_limit else "hold"


def _round(value: float) -> float:
    return round(value, 2)


def _text(value: float) -> str:
    """A nota como o jogador lê: com sinal e vírgula (+0,30)."""
    return f"{value:+.2f}".replace(".", ",")
