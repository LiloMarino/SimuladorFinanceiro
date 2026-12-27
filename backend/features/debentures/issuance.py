"""
As debêntures que as empresas da bolsa emitem no mês: quem emite, de que tipo, em quanto
tempo vence e com que volume. O sorteio recebe a semente da partida e o mês, então refazer o
mês dá as mesmas emissões.
"""

from __future__ import annotations

import random
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_DOWN, Decimal

from backend.core.enum import CreditGrade, DebentureKind
from backend.core.money import CENT
from backend.features.debentures.rules import (
    INCENTIVIZED_KEYWORDS,
    ISSUER_GRADES,
    MAX_TERM_YEARS,
    MAX_VOLUME_SHARE,
    MIN_TERM_YEARS,
    MIN_VOLUME_SHARE,
    MONTHLY_ISSUES,
)


@dataclass(frozen=True)
class IssuerCandidate:
    """Uma ação da partida que pode emitir: a nota de hoje (None sem 6 meses de preço) e a
    classificação que a base guarda."""

    ticker: str
    grade: CreditGrade | None
    sector: str | None = None
    segment: str | None = None


@dataclass(frozen=True)
class IssuancePlan:
    """Uma emissão do mês."""

    ticker: str
    kind: DebentureKind
    grade: CreditGrade
    term_years: int
    volume: Decimal


def kind_of(sector: str | None, segment: str | None) -> DebentureKind:
    """Incentivada só em energia, saneamento e transporte, pelo setor e segmento da ação."""
    text = f"{sector or ''} {segment or ''}".lower()
    if any(word in text for word in INCENTIVIZED_KEYWORDS):
        return DebentureKind.INCENTIVIZED
    return DebentureKind.COMMON


def eligible(
    candidates: Sequence[IssuerCandidate], recent_issuers: Collection[str]
) -> list[IssuerCandidate]:
    """As ações com nota de AAA a B e sem título emitido nos últimos 12 meses (`recent_issuers`
    vem de quem chama), na ordem do ticker."""
    return sorted(
        (
            candidate
            for candidate in candidates
            if candidate.grade in ISSUER_GRADES
            and candidate.ticker not in recent_issuers
        ),
        key=lambda candidate: candidate.ticker,
    )


def monthly_issuances(
    *,
    seed: int,
    month: date,
    candidates: Sequence[IssuerCandidate],
    recent_issuers: Collection[str],
    room_capital: Decimal,
) -> list[IssuancePlan]:
    """
    As emissões do mês: até 3 emissores sorteados entre os que podem, prazo de 2 a 5 anos e o
    volume do mês, entre 5% e 15% do que a sala aportou, dividido por igual entre eles.
    """
    pool = eligible(candidates, recent_issuers)
    if not pool or room_capital <= 0:
        return []
    rng = random.Random(f"{seed}:debenture-issues:{month:%Y-%m}")
    chosen = rng.sample(pool, min(MONTHLY_ISSUES, len(pool)))
    share = MIN_VOLUME_SHARE + (MAX_VOLUME_SHARE - MIN_VOLUME_SHARE) * Decimal(
        rng.random()
    )
    volume = (room_capital * share / len(chosen)).quantize(CENT, ROUND_DOWN)
    return [
        IssuancePlan(
            ticker=candidate.ticker,
            kind=kind_of(candidate.sector, candidate.segment),
            # A lista de quem pode só tem quem tem nota
            grade=candidate.grade or CreditGrade.B,
            term_years=rng.randint(MIN_TERM_YEARS, MAX_TERM_YEARS),
            volume=volume,
        )
        for candidate in chosen
    ]
