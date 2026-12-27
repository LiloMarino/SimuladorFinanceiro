"""O pagamento por cota: o provento que uma entidade paga a quem tem a cota dela."""

from decimal import ROUND_DOWN, Decimal

from backend.core.money import CENT

PER_QUOTA_STEP = Decimal("0.000001")


def holder_payment(quotas: Decimal, paid_per_quota: Decimal) -> Decimal:
    """O rendimento de um cotista em reais, arredondado para baixo no centavo."""
    return (quotas * paid_per_quota).quantize(CENT, ROUND_DOWN)
