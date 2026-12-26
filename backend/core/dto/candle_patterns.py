"""
Padrões de vela de uma ação: onde cada um apareceu no histórico, o que o preço fez
nos 5 pregões seguintes e quantas vezes ele acertou o lado que sugere.
"""

from datetime import date
from typing import Literal

from backend.core.dto.base import BaseDTO

type CandlePatternCode = Literal[
    "hammer",
    "inverted_hammer",
    "hanging_man",
    "shooting_star",
    "dragonfly_doji",
    "gravestone_doji",
    "bullish_marubozu",
    "bearish_marubozu",
    "doji",
    "spinning_top",
    "bullish_engulfing",
    "bearish_engulfing",
    "bullish_harami",
    "bearish_harami",
    "piercing_line",
    "dark_cloud_cover",
    "tweezer_bottom",
    "tweezer_top",
    "bullish_kicker",
    "bearish_kicker",
    "morning_star",
    "evening_star",
    "three_white_soldiers",
    "three_black_crows",
    "three_inside_up",
    "three_inside_down",
    "three_outside_up",
    "three_outside_down",
    "bullish_abandoned_baby",
    "bearish_abandoned_baby",
    "rising_three_methods",
    "falling_three_methods",
]

# O lado que o padrão sugere para o preço; o doji e o pião são indecisão e não sugerem lado
type PatternDirection = Literal["up", "down", "neutral"]


class CandlePatternDTO(BaseDTO):
    code: CandlePatternCode
    # Primeira e última vela do padrão (a mesma, nos de uma vela só)
    start: date
    end: date
    direction: PatternDirection
    # Variação do fechamento do 5º pregão depois do fim do padrão (0,028 = +2,8%);
    # None enquanto ainda não houve 5 pregões
    change_5d: float | None
    # Se o preço foi para o lado sugerido; None sem desfecho, sem lado ou sem variação
    hit: bool | None


class PatternStatsDTO(BaseDTO):
    code: CandlePatternCode
    # Ocorrências com desfecho e com variação diferente de zero
    checked: int
    hits: int


class PatternBaselineDTO(BaseDTO):
    """O que o preço fez nos 5 pregões seguintes a um pregão qualquer: a base de comparação dos padrões."""

    # Pregões com desfecho e com variação diferente de zero
    checked: int
    up: int
    down: int


class CandlePatternsDTO(BaseDTO):
    """A lista e as estatísticas contam o histórico inteiro até a data da simulação."""

    patterns: list[CandlePatternDTO]
    stats: list[PatternStatsDTO]
    baseline: PatternBaselineDTO


class CandlePatternsUpdateDTO(BaseDTO):
    """
    O que o último pregão muda nos padrões: os que terminam a partir de `from_date` (os recém-
    formados e os que ganharam desfecho), as estatísticas e a base inteiras. Quem tem a lista
    troca nela tudo o que termina de `from_date` em diante por `patterns`.
    """

    from_date: date | None
    patterns: list[CandlePatternDTO]
    stats: list[PatternStatsDTO]
    baseline: PatternBaselineDTO
