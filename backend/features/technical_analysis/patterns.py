"""
Padrões de vela sobre o histórico OHLC, do mais antigo ao mais novo.

Cada padrão é uma regra fixa sobre abertura, máxima, mínima e fechamento. Nas
regras, "corpo" é a distância entre abertura e fechamento, "sombra de cima" e
"sombra de baixo" são o que passa do corpo até a máxima e a mínima, e "amplitude"
é a máxima menos a mínima da vela. A tendência anterior é o fechamento da vela
que vem antes do padrão contra a média dos 5 fechamentos até ela: abaixo da média
é queda, acima é alta.

Os padrões de baixa que espelham um de alta usam a regra dele sobre as velas espelhadas
(`_Candles.mirrored`): o preço de cabeça para baixo, em que alta vira queda.

O gráfico, o desafio da vela do lobby e o "E se ele acertou?" leem estas mesmas regras, então
o padrão marcado na tela é o padrão conferido depois.
"""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from functools import cached_property
from typing import cast

import numpy as np
import numpy.typing as npt
import pandas as pd

from backend.core.dto.candle_patterns import (
    CandlePatternCode,
    CandlePatternDTO,
    CandlePatternsDTO,
    CandlePatternsUpdateDTO,
    PatternBaselineDTO,
    PatternDirection,
    PatternStatsDTO,
)

# Pregões depois do fim do padrão em que o desfecho é medido
OUTCOME_SESSIONS = 5
# Pregões que compõem a tendência anterior
TREND_SESSIONS = 5
# Corpo até esta fração da amplitude é doji
DOJI_BODY_SHARE = 0.1
# Corpo grande: pelo menos esta fração da amplitude
LARGE_BODY_SHARE = 0.5
# Nas velas dos soldados e dos corvos, o corpo ocupa quase toda a amplitude
SOLID_BODY_SHARE = 0.6
# No marubozu o corpo é a vela inteira, com esta folga para as sombras
MARUBOZU_BODY_SHARE = 0.95
# No pião o corpo vai do limite do doji até esta fração da amplitude
SPINNING_TOP_BODY_SHARE = 0.3
# Na pinça as duas pontas estão no mesmo preço, com esta folga (fração do fechamento)
TWEEZER_TOLERANCE = 0.001

type Mask = npt.NDArray[np.bool_]


@dataclass(frozen=True)
class Pattern:
    code: CandlePatternCode
    candles: int
    direction: PatternDirection


@dataclass(frozen=True)
class Occurrence:
    code: CandlePatternCode
    start: pd.Timestamp
    end: pd.Timestamp
    # Posição da última vela do padrão na tabela
    end_pos: int


@dataclass(frozen=True)
class _Candles:
    """As colunas da tabela como vetores, com o que as regras medem de cada vela."""

    open: npt.NDArray[np.float64]
    high: npt.NDArray[np.float64]
    low: npt.NDArray[np.float64]
    close: npt.NDArray[np.float64]
    range: npt.NDArray[np.float64]
    body: npt.NDArray[np.float64]
    upper: npt.NDArray[np.float64]
    lower: npt.NDArray[np.float64]
    top: npt.NDArray[np.float64]
    bottom: npt.NDArray[np.float64]
    bull: Mask
    bear: Mask
    downtrend: Mask
    uptrend: Mask

    @staticmethod
    def of(frame: pd.DataFrame) -> _Candles:
        o = frame["open"].to_numpy(dtype=float)
        h = frame["high"].to_numpy(dtype=float)
        low = frame["low"].to_numpy(dtype=float)
        c = frame["close"].to_numpy(dtype=float)
        top, bottom = np.maximum(o, c), np.minimum(o, c)
        previous = frame["close"].shift(1)
        average = previous.rolling(TREND_SESSIONS).mean()
        return _Candles(
            open=o,
            high=h,
            low=low,
            close=c,
            range=h - low,
            body=np.abs(c - o),
            upper=h - top,
            lower=bottom - low,
            top=top,
            bottom=bottom,
            bull=c > o,
            bear=c < o,
            downtrend=(previous < average).to_numpy(dtype=bool),
            uptrend=(previous > average).to_numpy(dtype=bool),
        )

    @cached_property
    def mirrored(self) -> _Candles:
        """As mesmas velas com o preço de cabeça para baixo: a de alta vira de baixa e a máxima vira mínima."""
        return _Candles(
            open=-self.open,
            high=-self.low,
            low=-self.high,
            close=-self.close,
            range=self.range,
            body=self.body,
            upper=self.lower,
            lower=self.upper,
            top=-self.bottom,
            bottom=-self.top,
            bull=self.bear,
            bear=self.bull,
            downtrend=self.uptrend,
            uptrend=self.downtrend,
        )


def _back(values: npt.NDArray[np.float64], n: int) -> npt.NDArray[np.float64]:
    """
    O vetor deslocado: a posição i traz a vela `n` pregões antes (NaN no começo). Um
    histórico mais curto que `n` sai inteiro NaN.
    """
    out = np.full_like(values, np.nan)
    out[n:] = values[: max(len(values) - n, 0)]
    return out


def _back_mask(mask: Mask, n: int) -> Mask:
    out = np.zeros_like(mask)
    out[n:] = mask[: max(len(mask) - n, 0)]
    return out


def _doji(k: _Candles) -> Mask:
    """Amplitude com algo e corpo de até 10% dela: abriu e fechou quase no mesmo preço."""
    return (k.range > 0) & (k.body <= DOJI_BODY_SHARE * k.range)


def _long_lower_shadow(k: _Candles) -> Mask:
    return (
        (k.body > DOJI_BODY_SHARE * k.range)
        & (k.lower >= 2 * k.body)
        & (k.upper <= k.body)
    )


def _long_upper_shadow(k: _Candles) -> Mask:
    return (
        (k.body > DOJI_BODY_SHARE * k.range)
        & (k.upper >= 2 * k.body)
        & (k.lower <= k.body)
    )


def _hammer(k: _Candles) -> Mask:
    """Depois de uma queda: corpo pequeno no alto e sombra de baixo de pelo menos 2 corpos."""
    return _long_lower_shadow(k) & k.downtrend


def _hanging_man(k: _Candles) -> Mask:
    """O formato do martelo depois de uma alta."""
    return _long_lower_shadow(k) & k.uptrend


def _inverted_hammer(k: _Candles) -> Mask:
    """Depois de uma queda: corpo pequeno embaixo e sombra de cima de pelo menos 2 corpos."""
    return _long_upper_shadow(k) & k.downtrend


def _shooting_star(k: _Candles) -> Mask:
    """O formato do martelo invertido depois de uma alta."""
    return _long_upper_shadow(k) & k.uptrend


def _dragonfly_doji(k: _Candles) -> Mask:
    """Depois de uma queda: doji quase sem sombra de cima."""
    return _doji(k) & (k.upper <= DOJI_BODY_SHARE * k.range) & k.downtrend


def _bullish_marubozu(k: _Candles) -> Mask:
    """Vela de alta em que o corpo é quase a amplitude inteira."""
    return k.bull & (k.range > 0) & (k.body >= MARUBOZU_BODY_SHARE * k.range)


def _spinning_top(k: _Candles) -> Mask:
    """Corpo pequeno, maior que o do doji, com sombra maior ou igual a ele dos dois lados."""
    return (
        (k.body > DOJI_BODY_SHARE * k.range)
        & (k.body <= SPINNING_TOP_BODY_SHARE * k.range)
        & (k.upper >= k.body)
        & (k.lower >= k.body)
    )


def _bullish_engulfing(k: _Candles) -> Mask:
    """Vela de alta com corpo maior que cobre por inteiro o corpo da vela de baixa anterior."""
    return (
        _back_mask(k.bear, 1)
        & k.bull
        & (k.open <= _back(k.close, 1))
        & (k.close >= _back(k.open, 1))
        & (k.body > _back(k.body, 1))
    )


def _large_body(k: _Candles, n: int) -> Mask:
    """A vela `n` pregões antes tem corpo de pelo menos metade da amplitude."""
    return _back(k.body, n) >= LARGE_BODY_SHARE * _back(k.range, n)


def _solid(k: _Candles, n: int) -> Mask:
    """A vela `n` pregões antes tem corpo de pelo menos 60% da amplitude."""
    return _back(k.body, n) >= SOLID_BODY_SHARE * _back(k.range, n)


def _body_middle(k: _Candles, n: int) -> npt.NDArray[np.float64]:
    """O meio do corpo da vela `n` pregões antes."""
    return (_back(k.open, n) + _back(k.close, n)) / 2


def _bullish_harami(k: _Candles) -> Mask:
    """Vela de baixa grande e vela de alta dentro do corpo dela, com até metade do tamanho."""
    return (
        _back_mask(k.bear, 1)
        & _large_body(k, 1)
        & k.bull
        & (k.top <= _back(k.top, 1))
        & (k.bottom >= _back(k.bottom, 1))
        & (k.body <= _back(k.body, 1) / 2)
    )


def _piercing_line(k: _Candles) -> Mask:
    """
    Vela de baixa grande e vela de alta que abre abaixo do fechamento dela e fecha acima do
    meio do corpo, sem cobri-lo.
    """
    return (
        _back_mask(k.bear, 1)
        & _large_body(k, 1)
        & k.bull
        & (k.open < _back(k.close, 1))
        & (k.close > _body_middle(k, 1))
        & (k.close < _back(k.open, 1))
    )


def _tweezer_bottom(k: _Candles) -> Mask:
    """Depois de uma queda: vela de baixa e vela de alta com a mínima no mesmo preço."""
    return (
        _back_mask(k.downtrend, 1)
        & _back_mask(k.bear, 1)
        & k.bull
        & (np.abs(k.low - _back(k.low, 1)) <= TWEEZER_TOLERANCE * np.abs(k.close))
    )


def _bullish_kicker(k: _Candles) -> Mask:
    """Vela de baixa de corpo cheio e vela de alta de corpo cheio que já abre na abertura dela ou acima."""
    return (
        _back_mask(k.bear, 1)
        & _solid(k, 1)
        & k.bull
        & _solid(k, 0)
        & (k.open >= _back(k.open, 1))
    )


def _morning_star(k: _Candles) -> Mask:
    """
    Vela de baixa grande, vela pequena (corpo de até um terço do da primeira, na
    metade de baixo dela) e vela de alta que fecha acima do meio da primeira.
    """
    middle = _body_middle(k, 2)
    return (
        _back_mask(k.bear, 2)
        & _large_body(k, 2)
        & (_back(k.body, 1) <= _back(k.body, 2) / 3)
        & (_back(k.top, 1) <= middle)
        & k.bull
        & (k.close > middle)
    )


def _three_white_soldiers(k: _Candles) -> Mask:
    """
    Três velas de alta com corpo cheio, cada uma abrindo dentro do corpo da anterior e
    fechando mais alto que ela.
    """
    mask = np.ones(len(k.close), dtype=bool)
    for n in (2, 1, 0):
        mask &= _back_mask(k.bull, n) & _solid(k, n)
    for n in (1, 0):
        mask &= (_back(k.close, n) > _back(k.close, n + 1)) & (
            _back(k.open, n) >= _back(k.open, n + 1)
        )
        mask &= _back(k.open, n) <= _back(k.close, n + 1)
    return mask


def _three_inside_up(k: _Candles) -> Mask:
    """Harami de alta e vela de alta que fecha acima da abertura da primeira."""
    return _back_mask(_bullish_harami(k), 1) & k.bull & (k.close > _back(k.open, 2))


def _three_outside_up(k: _Candles) -> Mask:
    """Engolfo de alta e vela de alta que fecha acima dele."""
    return _back_mask(_bullish_engulfing(k), 1) & k.bull & (k.close > _back(k.close, 1))


def _bullish_abandoned_baby(k: _Candles) -> Mask:
    """
    Vela de baixa grande, doji inteiro abaixo das duas vizinhas, sem encostar nas sombras
    delas, e vela de alta que fecha acima do meio da primeira.
    """
    return (
        _back_mask(k.bear, 2)
        & _large_body(k, 2)
        & _back_mask(_doji(k), 1)
        & (_back(k.high, 1) < _back(k.low, 2))
        & (_back(k.high, 1) < k.low)
        & k.bull
        & (k.close > _body_middle(k, 2))
    )


def _rising_three_methods(k: _Candles) -> Mask:
    """
    Vela de alta grande, três velas com corpo de até metade do dela e dentro da faixa entre a
    mínima e a máxima dela, e outra vela de alta grande que fecha acima da primeira.
    """
    mask = (
        _back_mask(k.bull, 4)
        & _large_body(k, 4)
        & k.bull
        & _large_body(k, 0)
        & (k.close > _back(k.close, 4))
    )
    for n in (3, 2, 1):
        mask &= (
            (_back(k.body, n) <= _back(k.body, 4) / 2)
            & (_back(k.top, n) <= _back(k.high, 4))
            & (_back(k.bottom, n) >= _back(k.low, 4))
        )
    return mask


type Rule = Callable[[_Candles], Mask]


def _mirror(rule: Rule) -> Rule:
    """A regra de baixa que espelha a de alta."""
    return lambda k: rule(k.mirrored)


# Do mais específico para o mais geral: quando dois padrões terminam no mesmo pregão, vale o
# de mais velas e, com o mesmo número de velas, o que vem antes nesta lista
_RULES: list[tuple[Pattern, Rule]] = [
    (Pattern("rising_three_methods", 5, "up"), _rising_three_methods),
    (Pattern("falling_three_methods", 5, "down"), _mirror(_rising_three_methods)),
    (Pattern("bullish_abandoned_baby", 3, "up"), _bullish_abandoned_baby),
    (Pattern("bearish_abandoned_baby", 3, "down"), _mirror(_bullish_abandoned_baby)),
    (Pattern("three_white_soldiers", 3, "up"), _three_white_soldiers),
    (Pattern("three_black_crows", 3, "down"), _mirror(_three_white_soldiers)),
    (Pattern("morning_star", 3, "up"), _morning_star),
    (Pattern("evening_star", 3, "down"), _mirror(_morning_star)),
    (Pattern("three_inside_up", 3, "up"), _three_inside_up),
    (Pattern("three_inside_down", 3, "down"), _mirror(_three_inside_up)),
    (Pattern("three_outside_up", 3, "up"), _three_outside_up),
    (Pattern("three_outside_down", 3, "down"), _mirror(_three_outside_up)),
    (Pattern("bullish_kicker", 2, "up"), _bullish_kicker),
    (Pattern("bearish_kicker", 2, "down"), _mirror(_bullish_kicker)),
    (Pattern("bullish_engulfing", 2, "up"), _bullish_engulfing),
    (Pattern("bearish_engulfing", 2, "down"), _mirror(_bullish_engulfing)),
    (Pattern("piercing_line", 2, "up"), _piercing_line),
    (Pattern("dark_cloud_cover", 2, "down"), _mirror(_piercing_line)),
    (Pattern("bullish_harami", 2, "up"), _bullish_harami),
    (Pattern("bearish_harami", 2, "down"), _mirror(_bullish_harami)),
    (Pattern("tweezer_bottom", 2, "up"), _tweezer_bottom),
    (Pattern("tweezer_top", 2, "down"), _mirror(_tweezer_bottom)),
    (Pattern("dragonfly_doji", 1, "up"), _dragonfly_doji),
    (Pattern("gravestone_doji", 1, "down"), _mirror(_dragonfly_doji)),
    (Pattern("hammer", 1, "up"), _hammer),
    (Pattern("inverted_hammer", 1, "up"), _inverted_hammer),
    (Pattern("hanging_man", 1, "down"), _hanging_man),
    (Pattern("shooting_star", 1, "down"), _shooting_star),
    (Pattern("bullish_marubozu", 1, "up"), _bullish_marubozu),
    (Pattern("bearish_marubozu", 1, "down"), _mirror(_bullish_marubozu)),
    (Pattern("doji", 1, "neutral"), _doji),
    (Pattern("spinning_top", 1, "neutral"), _spinning_top),
]

PATTERNS: dict[CandlePatternCode, Pattern] = {p.code: p for p, _ in _RULES}

# O lado de cada regra como sinal: a variação do preço vezes ele é positiva quando o padrão acertou
_SIGNS = np.array(
    [{"up": 1.0, "down": -1.0, "neutral": 0.0}[p.direction] for p, _ in _RULES]
)


def _marks(frame: pd.DataFrame) -> npt.NDArray[np.intp]:
    """Para cada pregão, a posição em `_RULES` do padrão que termina nele, ou -1."""
    candles = _Candles.of(frame)
    marks = np.full(len(frame), -1, dtype=np.intp)
    for position, (_, rule) in enumerate(_RULES):
        marks[rule(candles) & (marks < 0)] = position
    return marks


def _changes(frame: pd.DataFrame) -> npt.NDArray[np.float64]:
    """Para cada pregão, a variação do fechamento até o 5º pregão depois dele; NaN sem ele."""
    closes = frame["close"].to_numpy(dtype=float)
    changes = np.full(len(closes), np.nan)
    changes[:-OUTCOME_SESSIONS] = closes[OUTCOME_SESSIONS:] / closes[:-OUTCOME_SESSIONS]
    return changes - 1


def detect(frame: pd.DataFrame) -> list[Occurrence]:
    """Os padrões do histórico, do mais antigo ao mais novo, no máximo um por pregão final."""
    marks = _marks(frame)
    found: list[Occurrence] = []
    for end in np.flatnonzero(marks >= 0):
        pattern, _ = _RULES[marks[end]]
        found.append(
            Occurrence(
                code=pattern.code,
                start=cast(pd.Timestamp, frame.index[end - pattern.candles + 1]),
                end=cast(pd.Timestamp, frame.index[end]),
                end_pos=int(end),
            )
        )
    return found


def outcome(frame: pd.DataFrame, occurrence: Occurrence) -> float | None:
    """
    Variação do fechamento do 5º pregão depois do fim do padrão, em fração (0,028 é
    +2,8%); None enquanto ainda não houve 5 pregões depois dele.
    """
    change = float(_changes(frame)[occurrence.end_pos])
    return None if np.isnan(change) else change


def _baseline(changes: npt.NDArray[np.float64]) -> PatternBaselineDTO:
    """Conta os pregões do histórico que subiram e caíram; zero e NaN ficam fora, como no placar."""
    up = int(np.count_nonzero(changes > 0))
    down = int(np.count_nonzero(changes < 0))
    return PatternBaselineDTO(checked=up + down, up=up, down=down)


def build_candle_patterns(
    frame: pd.DataFrame, since: date | None = None
) -> CandlePatternsDTO:
    """Os padrões do histórico, o placar de cada um e a base; `since` limita só a lista."""
    marks = _marks(frame)
    ends = np.flatnonzero(marks >= 0)
    rules = marks[ends]
    every_change = _changes(frame)
    changes = every_change[ends]
    # Positivo é acerto e negativo é erro; zero (sem lado ou sem variação) e NaN (sem
    # desfecho) ficam fora do placar
    moves = changes * _SIGNS[rules]
    is_hit = moves > 0
    is_checked = is_hit | (moves < 0)
    checked = np.bincount(rules[is_checked], minlength=len(_RULES))
    hits = np.bincount(rules[is_hit], minlength=len(_RULES))

    days = cast(list[date], list(cast(pd.DatetimeIndex, frame.index).date))
    first = 0 if since is None else bisect_left(days, since)
    patterns: list[CandlePatternDTO] = []
    for at in range(int(np.searchsorted(ends, first)), len(ends)):
        pattern, _ = _RULES[rules[at]]
        end = int(ends[at])
        patterns.append(
            CandlePatternDTO(
                code=pattern.code,
                start=days[end - pattern.candles + 1],
                end=days[end],
                direction=pattern.direction,
                change_5d=None
                if np.isnan(changes[at])
                else round(float(changes[at]), 4),
                hit=bool(is_hit[at]) if is_checked[at] else None,
            )
        )
    return CandlePatternsDTO(
        patterns=patterns,
        stats=[
            PatternStatsDTO(code=code, checked=int(checked[i]), hits=int(hits[i]))
            for i, code in enumerate(PATTERNS)
        ],
        baseline=_baseline(every_change),
    )


def build_candle_patterns_update(frame: pd.DataFrame) -> CandlePatternsUpdateDTO:
    """
    Só o que o último pregão mexe: o padrão que termina nos últimos `OUTCOME_SESSIONS + 1`
    pregões é novo ou acabou de ganhar o desfecho; os mais antigos já estão fechados.
    """
    if not len(frame):
        empty = build_candle_patterns(frame)
        return CandlePatternsUpdateDTO(
            from_date=None, patterns=[], stats=empty.stats, baseline=empty.baseline
        )
    from_date = frame.index[max(len(frame) - OUTCOME_SESSIONS - 1, 0)].date()
    recent = build_candle_patterns(frame, since=from_date)
    return CandlePatternsUpdateDTO(
        from_date=from_date,
        patterns=recent.patterns,
        stats=recent.stats,
        baseline=recent.baseline,
    )
