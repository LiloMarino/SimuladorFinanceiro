"""
O dinheiro de fora da sala, medido pelo que ela aportou: entra junto com o aporte de cada
pessoa e bot, e o que já tinha entrado cresce a cada virada de mês com a economia.
"""

from collections.abc import Mapping
from decimal import Decimal

from backend.core.periods import MONTHS_PER_YEAR

# O teto do crescimento ao ano; o piso é zero
MAX_YEARLY_GROWTH = Decimal("0.15")
# As casas em que o banco de dados guarda o dinheiro: a conta em memória é a mesma que
# volta na retomada
STORED = Decimal("0.000001")


def count_contributions(
    counted: Mapping[int, Decimal], invested: Mapping[int, Decimal]
) -> tuple[Decimal, dict[int, Decimal]]:
    """O que foi aportado além do já contado, e o contado de agora, por id de jogador.

    Quem sai da partida deixa a parte dele, e a retomada conta só o que é novo.
    """
    result = dict(counted)
    new = Decimal(0)
    for player_id, amount in invested.items():
        stored = amount.quantize(STORED)
        new += stored - result.get(player_id, Decimal(0))
        result[player_id] = stored
    return new, result


def grow_for_month(total: Decimal, yearly_rate: Decimal) -> Decimal:
    """`total` mais 1/12 da taxa ao ano, presa entre zero e o teto."""
    rate = max(Decimal(0), min(MAX_YEARLY_GROWTH, yearly_rate))
    gain = max(Decimal(0), total) * rate / MONTHS_PER_YEAR
    return (total + gain).quantize(STORED)
