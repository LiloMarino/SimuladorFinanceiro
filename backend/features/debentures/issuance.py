"""
As debêntures que as empresas da bolsa emitem no mês: quem emite, de que tipo, em quanto
tempo vence e com que volume. O sorteio recebe a semente da partida e o mês, então refazer o
mês dá as mesmas emissões.
"""

from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_DOWN, Decimal
from string import digits

from backend.core.dto.stock import StockDTO
from backend.core.enum import AssetClass, AssetOrigin, CreditGrade, DebentureKind
from backend.core.money import CENT
from backend.features.debentures.rules import (
    INCENTIVIZED_KEYWORDS,
    ISSUER_GRADES,
    MAX_TERM_YEARS,
    MAX_VOLUME_SHARE,
    MIN_ISSUE_VOLUME,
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


def can_issue(stock: StockDTO) -> bool:
    """Debênture é título de companhia brasileira: a empresa de fora fica sem nota e sem emissão."""
    return (
        stock.asset_class is AssetClass.STOCK and stock.origin is AssetOrigin.DOMESTIC
    )


def company_of(ticker: str) -> str:
    """A empresa de uma ação é o ticker sem os dígitos do fim: PETR3 e PETR4 são a PETR."""
    return ticker.rstrip(digits)


def eligible(
    candidates: Sequence[IssuerCandidate], recent_issuers: Collection[str]
) -> list[IssuerCandidate]:
    """As ações com nota de AAA a B cuja empresa não emitiu nos últimos 12 meses
    (`recent_issuers` são os tickers que emitiram, e vêm de quem chama), na ordem do ticker."""
    recent_companies = {company_of(ticker) for ticker in recent_issuers}
    return sorted(
        (
            candidate
            for candidate in candidates
            if candidate.grade in ISSUER_GRADES
            and company_of(candidate.ticker) not in recent_companies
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
    As emissões do mês: até 3 emissores sorteados entre os que podem, um por empresa, prazo de
    2 a 5 anos e o volume do mês, entre 5% e 15% do que a sala aportou, dividido por igual
    entre eles, com o piso de cada emissão.
    """
    pool = eligible(candidates, recent_issuers)
    if not pool or room_capital <= 0:
        return []
    rng = random.Random(f"{seed}:debenture-issues:{month:%Y-%m}")
    companies: defaultdict[str, list[IssuerCandidate]] = defaultdict(list)
    for candidate in pool:
        companies[company_of(candidate.ticker)].append(candidate)
    # Cada empresa entra no sorteio com uma ação; quem tem mais de uma sorteia qual
    pool = [
        shares[0] if len(shares) == 1 else rng.choice(shares)
        for shares in companies.values()
    ]
    chosen = rng.sample(pool, min(MONTHLY_ISSUES, len(pool)))
    share = MIN_VOLUME_SHARE + (MAX_VOLUME_SHARE - MIN_VOLUME_SHARE) * Decimal(
        rng.random()
    )
    volume = max(
        (room_capital * share / len(chosen)).quantize(CENT, ROUND_DOWN),
        MIN_ISSUE_VOLUME,
    )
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
