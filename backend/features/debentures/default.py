"""
O calote de uma debênture: quem pode dar, com que chance no mês e quanto o acordo paga.

O sorteio recebe a semente da partida, o emissor e o mês, então refazer o mês dá o mesmo
resultado.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from backend.core.enum import CreditGrade
from backend.features.banks.day import recession_force
from backend.features.debentures.rules import (
    DEFAULT_GRADE,
    DEFAULT_MONTHLY_NORMAL,
    DEFAULT_MONTHLY_RECESSION,
    RECOVERY_MAX,
    RECOVERY_MIN,
)


@dataclass(frozen=True)
class DefaultDraw:
    """O resultado do mês de um emissor: se deu calote e, se deu, quanto o acordo paga."""

    defaulted: bool
    # A fração da dívida que o acordo paga; nula sem calote
    recovery: Decimal | None


def monthly_default_chance(
    grade: CreditGrade, unemployment: Decimal, gdp: Decimal
) -> Decimal:
    """
    A chance de calote no mês: zero fora da nota CCC; na CCC, de 2% na economia normal a 5% na
    recessão cheia, pela mesma força de recessão do crédito dos bancos.
    """
    if grade is not DEFAULT_GRADE:
        return Decimal(0)
    force = recession_force(unemployment, gdp)
    return (
        DEFAULT_MONTHLY_NORMAL
        + (DEFAULT_MONTHLY_RECESSION - DEFAULT_MONTHLY_NORMAL) * force
    )


def _rng(seed: int, issuer: str, month: date) -> random.Random:
    # Semente em texto: o random a passa por um hash fixo, igual em todo processo
    return random.Random(f"{seed}:debenture-default:{issuer}:{month:%Y-%m}")


def recovery_share(seed: int, issuer: str, month: date) -> Decimal:
    """A fração da dívida que o acordo do calote de `issuer` em `month` paga: de 10% a 70%,
    sorteada por igual, com média de 40%."""
    rng = _rng(seed, issuer, month)
    # O primeiro número do gerador decide se há calote; o segundo, quanto o acordo paga
    rng.random()
    recovery = RECOVERY_MIN + (RECOVERY_MAX - RECOVERY_MIN) * Decimal(rng.random())
    return recovery.quantize(Decimal("0.0001"))


def draw_default(
    *,
    seed: int,
    issuer: str,
    month: date,
    grade: CreditGrade,
    unemployment: Decimal,
    gdp: Decimal,
) -> DefaultDraw:
    """
    O sorteio do calote de um emissor num mês. `issuer` é o ticker da empresa da bolsa ou o
    código da empresa de jogador; `month` vale pelo ano e mês.
    """
    chance = monthly_default_chance(grade, unemployment, gdp)
    if chance <= 0:
        return DefaultDraw(defaulted=False, recovery=None)
    if Decimal(_rng(seed, issuer, month).random()) >= chance:
        return DefaultDraw(defaulted=False, recovery=None)
    return DefaultDraw(defaulted=True, recovery=recovery_share(seed, issuer, month))
