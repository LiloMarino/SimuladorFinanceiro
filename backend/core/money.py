"""Dinheiro em Decimal: o centavo, a conversão exata e o arredondamento a centavos."""

from decimal import ROUND_HALF_EVEN, Decimal
from typing import Literal

CENT = Decimal("0.01")

# A origem de um lucro realizado: dividendos, juros da renda fixa, ganho nas vendas ou o custo
# das operações alavancadas, que entra negativo
RealizedKind = Literal["dividends", "interest", "sales_gain", "leverage_costs"]


def to_decimal(value: float | str) -> Decimal:
    """O número pelo texto, sem a expansão binária do float e sem arredondar: 0.1 vira 0,1."""
    return Decimal(str(value))


def round_cents(value: Decimal, rounding: str) -> Decimal:
    """O valor em centavos; o modo (`ROUND_*` do decimal) é de quem chama: a regra de cada conta diz qual."""
    return value.quantize(CENT, rounding)


def cents(value: Decimal) -> Decimal:
    """O valor em centavos, arredondando o meio para o par: a regra das contas de renda, imposto e preço."""
    return round_cents(value, ROUND_HALF_EVEN)
