"""O ranking de cada setor: as empresas dos jogadores contra os concorrentes do computador,
pela fatia do mercado no último mês fechado."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from decimal import ROUND_DOWN, Decimal
from typing import NamedTuple

from backend.core.dto.company import (
    CompanyRankDTO,
    CompanyRankingDTO,
    CompanySectorRankingDTO,
    CompanySummaryDTO,
)
from backend.core.enum import CompanySector

# A fatia sai com três casas, uma casa decimal de porcentagem
_SHARE_UNITS = 1000

# Os concorrentes do computador de cada setor, com a parte que cada um leva da fatia que as
# empresas da sala não venderam. Os nomes são inventados.
COMPUTER_COMPETITORS: dict[CompanySector, dict[str, Decimal]] = {
    CompanySector.RETAIL: {
        "Magazine Pitanga": Decimal("0.45"),
        "Rede Jacarandá": Decimal("0.33"),
        "Empório Aroeira": Decimal("0.22"),
    },
    CompanySector.BUILDER: {
        "Construtora Peroba": Decimal("0.45"),
        "Jatobá Engenharia": Decimal("0.33"),
        "Cedro Obras": Decimal("0.22"),
    },
    CompanySector.EXPORTER: {
        "Angico Exportadora": Decimal("0.45"),
        "Araucária Comércio Exterior": Decimal("0.33"),
        "Baraúna Trading": Decimal("0.22"),
    },
    CompanySector.INDUSTRY: {
        "Indústrias Jequitibá": Decimal("0.45"),
        "Metalúrgica Sucupira": Decimal("0.33"),
        "Fundição Imbuia": Decimal("0.22"),
    },
}


class _Row(NamedTuple):
    name: str
    company_id: int | None
    is_mine: bool
    share: Decimal


def _computer_rows(sector: CompanySector, players: Decimal) -> list[_Row]:
    """O que as empresas da sala não venderam, repartido entre os concorrentes do
    computador."""
    left = max(Decimal(0), 1 - players)
    competitors = COMPUTER_COMPETITORS[sector]
    total = sum(competitors.values(), Decimal(0))
    return [
        _Row(name, None, False, left * part / total)
        for name, part in competitors.items()
    ]


def _rounded(shares: Sequence[Decimal]) -> list[Decimal]:
    """As fatias arredondadas de modo que a soma continua 100%: a sobra vai, de milésimo em
    milésimo, para quem mais perdeu no corte."""
    units = [share * _SHARE_UNITS for share in shares]
    floors = [unit.to_integral_value(ROUND_DOWN) for unit in units]
    missing = int(_SHARE_UNITS - sum(floors, Decimal(0)))
    lost = sorted(range(len(units)), key=lambda i: units[i] - floors[i], reverse=True)
    for index in lost[:missing]:
        floors[index] += 1
    return [floor / _SHARE_UNITS for floor in floors]


def _sector_rows(sector: CompanySector, companies: Sequence[_Row]) -> list[_Row]:
    """As empresas da sala e os concorrentes do computador, da maior fatia para a menor."""
    players = sum((row.share for row in companies), Decimal(0))
    rows = [*companies, *_computer_rows(sector, players)]
    rows.sort(key=lambda row: (-row.share, row.name))
    return rows


def sector_ranking(
    sector: CompanySector, companies: Sequence[CompanySummaryDTO]
) -> CompanySectorRankingDTO:
    """O ranking de um setor, com a posição e a fatia de cada um; quem empata divide a
    posição. A empresa quebrada sai do ranking."""
    rows = _sector_rows(
        sector,
        [
            _Row(
                company.name, company.company_id, company.is_mine, company.market_share
            )
            for company in companies
            if company.sector is sector and company.broken_on is None
        ],
    )
    shares = _rounded([row.share for row in rows])
    return CompanySectorRankingDTO(
        sector=sector,
        rows=[
            CompanyRankDTO(
                position=1 + sum(other.share > row.share for other in rows),
                company_id=row.company_id,
                name=row.name,
                share=share,
                is_mine=row.is_mine,
            )
            for row, share in zip(rows, shares, strict=True)
        ],
    )


def company_ranking(companies: Sequence[CompanySummaryDTO]) -> CompanyRankingDTO:
    """O ranking de cada setor, inclusive os que ainda não têm empresa da sala."""
    return CompanyRankingDTO(
        sectors=[sector_ranking(sector, companies) for sector in CompanySector]
    )


def leads_sector(
    sector: CompanySector, shares: Mapping[int, Decimal], company_id: int
) -> bool:
    """Se a empresa, em `shares` por empresa do setor, ficou em 1º no mês: ninguém da sala
    nem do computador vendeu uma fatia maior que a dela."""
    own = shares.get(company_id, Decimal(0))
    rows = _sector_rows(
        sector,
        [_Row("", other, False, share) for other, share in shares.items()],
    )
    return own > 0 and all(row.share <= own for row in rows)
