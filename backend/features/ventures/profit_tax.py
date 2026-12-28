"""O imposto sobre o lucro do mês das entidades-jogador."""

from decimal import Decimal

from backend.features.ventures.room_money import STORED

# A parte do lucro que o prejuízo de meses anteriores pode abater
LOSS_OFFSET_LIMIT = Decimal("0.3")


def profit_tax(
    result: Decimal, tax_loss: Decimal, rate: Decimal
) -> tuple[Decimal, Decimal]:
    """O imposto sobre o resultado do mês e o prejuízo acumulado que sobra: o prejuízo de
    meses anteriores abate até `LOSS_OFFSET_LIMIT` do lucro."""
    if result <= 0:
        return Decimal(0), tax_loss - result
    offset = min(tax_loss, (result * LOSS_OFFSET_LIMIT).quantize(STORED))
    return ((result - offset) * rate).quantize(STORED), tax_loss - offset
