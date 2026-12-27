"""
O que cada jogador fez com as empresas que comanda: a liderança do setor, o ano de recessão
fechado no lucro e a debênture quitada no vencimento. Funções puras sobre os meses fechados
das empresas, para que a retomada da partida chegue às mesmas contas.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from backend.core.dto.company import CompanyMonthDTO
from backend.core.enum import CompanySector
from backend.features.banks.rules import RECESSION_MIN_MONTHS
from backend.features.companies.ranking import leads_sector
from backend.features.economy.growth import MacroMonth

MONTHS_PER_YEAR = 12


@dataclass(frozen=True)
class CompanyFacts:
    """Os marcos de um jogador com as empresas dele."""

    founded: bool = False
    # A maior sequência de meses fechados em 1º no ranking do setor, numa mesma empresa
    lead_streak: int = 0
    # Fechou no lucro um ano inteiro que teve recessão
    profitable_recession_year: bool = False
    # Quitou no vencimento uma debênture que a própria empresa emitiu
    paid_debenture_at_maturity: bool = False


NO_COMPANY_FACTS = CompanyFacts()


@dataclass(frozen=True)
class OwnDebenture:
    """Uma debênture que a empresa do jogador emitiu."""

    maturity_date: date
    # O dia em que a empresa pagou tudo o que devia nela; nulo enquanto deve
    paid_on: date | None = None
    # O dia do calote; nulo se ela nunca deixou de pagar
    defaulted_on: date | None = None


@dataclass(frozen=True)
class CompanyRecord:
    """Uma empresa que o jogador comanda, com o que as conquistas leem dela."""

    company_id: int
    sector: CompanySector
    # Os meses fechados com o jogador no comando, do primeiro ao último
    months: Sequence[CompanyMonthDTO] = ()
    # A fatia que cada empresa da sala vendeu no setor, por mês fechado (no dia 1º)
    sector_shares: Mapping[date, Mapping[int, Decimal]] = field(default_factory=dict)
    debentures: Sequence[OwnDebenture] = ()
    # Falso para quem assumiu a empresa de outro numa assembleia
    founded: bool = True


def recession_months(months: Sequence[MacroMonth]) -> frozenset[date]:
    """Os meses (no dia 1º) que fazem parte de uma recessão: sequências de meses fechados com
    o PIB de 12 meses negativo, de pelo menos o mínimo deles, inclusive a que ainda não
    acabou."""
    found: set[date] = set()
    streak: list[date] = []
    for month in [*months, None]:
        if month is not None and month.growth < 0:
            streak.append(month.month_end.replace(day=1))
            continue
        if len(streak) >= RECESSION_MIN_MONTHS:
            found.update(streak)
        streak = []
    return frozenset(found)


def lead_streak(record: CompanyRecord) -> int:
    """A maior sequência de meses fechados seguidos com a empresa em 1º no setor."""
    best = streak = 0
    for month in record.months:
        shares = record.sector_shares.get(month.month, {})
        if leads_sector(record.sector, shares, record.company_id):
            streak += 1
            best = max(best, streak)
        else:
            streak = 0
    return best


def profitable_recession_year(
    record: CompanyRecord, recession: frozenset[date]
) -> bool:
    """Se a empresa fechou os 12 meses de algum ano do calendário, com algum deles em
    recessão, e a soma do lucro do ano ficou acima de zero."""
    years: dict[int, list[CompanyMonthDTO]] = defaultdict(list)
    for month in record.months:
        years[month.month.year].append(month)
    return any(
        len(months) == MONTHS_PER_YEAR
        and any(month.month in recession for month in months)
        and sum((month.profit for month in months), Decimal(0)) > 0
        for months in years.values()
    )


def paid_at_maturity(debenture: OwnDebenture) -> bool:
    """Se a empresa pagou tudo no vencimento, sem calote e sem resgatar antes."""
    return (
        debenture.paid_on is not None
        and debenture.defaulted_on is None
        and debenture.paid_on >= debenture.maturity_date
    )


def company_facts(
    records: Sequence[CompanyRecord], recession: frozenset[date]
) -> CompanyFacts:
    """Os marcos do jogador somando todas as empresas que ele comanda ou comandava ao
    quebrarem."""
    if not records:
        return NO_COMPANY_FACTS
    return CompanyFacts(
        founded=any(record.founded for record in records),
        lead_streak=max(lead_streak(record) for record in records),
        profitable_recession_year=any(
            profitable_recession_year(record, recession) for record in records
        ),
        paid_debenture_at_maturity=any(
            paid_at_maturity(debenture)
            for record in records
            for debenture in record.debentures
        ),
    )
