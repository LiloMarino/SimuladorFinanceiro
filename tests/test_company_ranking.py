"""O ranking de cada setor: as empresas da sala contra os concorrentes do computador."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from backend.core.dto.company import CompanySummaryDTO
from backend.core.enum import CompanySector
from backend.features.companies.ranking import (
    COMPUTER_COMPETITORS,
    company_ranking,
    leads_sector,
    sector_ranking,
)

RETAIL = CompanySector.RETAIL


def company(
    number: int,
    share: str,
    sector: CompanySector = RETAIL,
    *,
    mine: bool = False,
    broken: bool = False,
) -> CompanySummaryDTO:
    return CompanySummaryDTO(
        company_id=number,
        name=f"Empresa {number}",
        ticker=f"EMP{chr(64 + number)}3",
        owner_nickname=f"Dono {number}",
        sector=sector,
        founded_on=date(2015, 1, 2),
        listed=False,
        broken_on=date(2016, 1, 1) if broken else None,
        liquidation=None,
        market_share=Decimal(share),
        grade=None,
        equity=None,
        is_mine=mine,
    )


@pytest.mark.parametrize(
    "shares",
    [[], ["0.0375"], ["0.3333", "0.3333", "0.3334"], ["0.1234", "0.0567"], ["0.6"]],
)
def test_the_shares_of_each_sector_always_add_up_to_everything(shares: list[str]):
    companies = [company(n, share) for n, share in enumerate(shares, 1)]

    ranking = company_ranking(companies)

    assert [sector.sector for sector in ranking.sectors] == list(CompanySector)
    for sector in ranking.sectors:
        assert sum(row.share for row in sector.rows) == 1


def test_the_computer_splits_what_the_room_did_not_sell_under_invented_names():
    ranking = sector_ranking(RETAIL, [company(1, "0.1", mine=True)])

    computer = [row for row in ranking.rows if row.company_id is None]
    assert [row.name for row in computer] == list(COMPUTER_COMPETITORS[RETAIL])
    assert [row.share for row in computer] == [
        Decimal("0.405"),
        Decimal("0.297"),
        Decimal("0.198"),
    ]
    mine = next(row for row in ranking.rows if row.company_id == 1)
    assert (mine.position, mine.share, mine.is_mine) == (4, Decimal("0.1"), True)


def test_only_the_companies_of_the_sector_that_did_not_break_enter_it():
    companies = [
        company(1, "0.2"),
        company(2, "0.3", CompanySector.INDUSTRY),
        company(3, "0.1", broken=True),
    ]

    ranking = sector_ranking(RETAIL, companies)

    assert {row.company_id for row in ranking.rows} == {1, None}


def test_who_ties_shares_the_position():
    ranking = sector_ranking(RETAIL, [company(1, "0.25"), company(2, "0.25")])

    rows = {row.company_id: row for row in ranking.rows if row.company_id}
    assert rows[1].position == rows[2].position == 1
    assert ranking.rows[2].position == 3


def test_a_sector_without_companies_is_all_computer():
    ranking = sector_ranking(CompanySector.EXPORTER, [])

    assert [row.position for row in ranking.rows] == [1, 2, 3]
    assert all(row.company_id is None for row in ranking.rows)


# O maior concorrente do computador leva 45% do que a sala não vendeu: a empresa sozinha
# no setor lidera a partir de 45/145 da procura
LEAD = Decimal(45) / 145


def test_the_company_leads_from_the_share_of_the_biggest_computer_competitor():
    assert leads_sector(RETAIL, {1: LEAD + Decimal("0.000001")}, 1)
    assert not leads_sector(RETAIL, {1: LEAD - Decimal("0.000001")}, 1)


def test_the_company_leads_tied_with_another_of_the_room_and_not_below_it():
    assert leads_sector(RETAIL, {1: Decimal("0.4"), 2: Decimal("0.4")}, 1)
    assert not leads_sector(RETAIL, {1: Decimal("0.4"), 2: Decimal("0.41")}, 1)


def test_a_company_that_sold_nothing_never_leads():
    assert not leads_sector(RETAIL, {1: Decimal(1)}, 2)
