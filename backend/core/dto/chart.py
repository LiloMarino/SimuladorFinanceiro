"""
O que o gráfico em tela cheia guarda e lê fora do histórico do ativo: os desenhos do
jogador e a série do Ibovespa da comparação.
"""

from datetime import date
from typing import Self

from pydantic import Field, model_validator

from backend.core.dto.base import BaseDTO
from backend.core.enum import DrawingKind

# Quantos pontos cada desenho tem: a linha de tendência, o retângulo e o Fibonacci vão de um
# ponto a outro; a horizontal e o texto ficam num ponto; o canal tem a linha e a largura
POINTS_PER_KIND: dict[DrawingKind, int] = {
    DrawingKind.TREND: 2,
    DrawingKind.HORIZONTAL: 1,
    DrawingKind.CHANNEL: 3,
    DrawingKind.RECTANGLE: 2,
    DrawingKind.FIBONACCI: 2,
    DrawingKind.TEXT: 1,
}

MAX_DRAWINGS_PER_TICKER = 200
MAX_TEXT_LENGTH = 200


class DrawingPointDTO(BaseDTO):
    """O ponto do desenho: o pregão (por data) e o preço."""

    date: date
    price: float


class ChartDrawingDTO(BaseDTO):
    kind: DrawingKind
    points: list[DrawingPointDTO]
    # O que o desenho de texto diz; os demais não têm texto
    text: str | None = Field(default=None, max_length=MAX_TEXT_LENGTH)

    @model_validator(mode="after")
    def points_fit_the_kind(self) -> Self:
        expected = POINTS_PER_KIND[self.kind]
        if len(self.points) != expected:
            raise ValueError(f"O desenho {self.kind.value} tem {expected} ponto(s)")
        if (self.kind is DrawingKind.TEXT) != bool(self.text):
            raise ValueError("Só o desenho de texto tem texto, e ele não fica vazio")
        return self


class ChartDrawingsDTO(BaseDTO):
    """Os desenhos de um ativo, na ordem em que foram feitos."""

    drawings: list[ChartDrawingDTO] = Field(max_length=MAX_DRAWINGS_PER_TICKER)


class IbovespaPointDTO(BaseDTO):
    """O fechamento do Ibovespa num pregão, em pontos."""

    date: date
    value: float
