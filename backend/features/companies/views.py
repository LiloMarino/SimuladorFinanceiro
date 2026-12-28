"""As empresas como as telas as veem: o que a sala enxerga de cada uma, os setores e o painel
do dono."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from backend.core.dto.company import (
    CompanyBalanceDTO,
    CompanyDTO,
    CompanyFactoryDTO,
    CompanyHistoryDTO,
    CompanyMonthDTO,
    CompanyMonthRecordDTO,
    CompanyPanelDTO,
    CompanySectorDTO,
    CompanySummaryDTO,
)
from backend.core.enum import CompanySector
from backend.core.money import CENT
from backend.features.companies.market import (
    Economy,
    average_price,
    demand_factor,
    driver_value,
    factory_cost,
    factory_wages,
    market_units,
    material_price,
)
from backend.features.ventures.room_money import STORED

if TYPE_CHECKING:
    from backend.features.companies.book import Company, CompanyBook


def summary(
    book: CompanyBook, terms: CompanyDTO, owner: str, player_id: int
) -> CompanySummaryDTO:
    last = book.last_month(terms.id)
    return CompanySummaryDTO(
        company_id=terms.id,
        name=terms.name,
        ticker=terms.ticker,
        owner_nickname=owner,
        sector=terms.sector,
        founded_on=terms.state.founded_on,
        listed=terms.listed_on is not None,
        broken_on=terms.broken_on,
        market_share=Decimal(0)
        if last is None or terms.broken_on is not None
        else last.market_share,
        grade=None,
        is_mine=terms.manager_player_id == player_id,
    )


def sector_info(
    book: CompanyBook, sector: CompanySector, economy: Economy, base: Decimal
) -> CompanySectorDTO:
    """O mercado do setor hoje; `base` é o tamanho do mercado de `book.market_base`."""
    capacity = book.factory_capacities[sector]
    # O que as empresas do setor não venderam no último mês é dos concorrentes do computador
    players = sum(
        (
            last.market_share
            for company in book.market.ventures.values()
            if company.terms.sector is sector
            and (last := book.last_month(company.terms.id)) is not None
        ),
        Decimal(0),
    )
    return CompanySectorDTO(
        sector=sector,
        driver_value=driver_value(sector, economy).quantize(STORED),
        demand_factor=demand_factor(sector, economy).quantize(STORED),
        market_units=market_units(sector, base, economy),
        average_price=average_price(sector, economy).quantize(CENT),
        material_price=material_price(sector, economy).quantize(CENT),
        factory_cost=factory_cost(book.base_capital, economy).quantize(CENT),
        factory_capacity=capacity,
        factory_wages=factory_wages(sector, capacity, economy).quantize(CENT),
        computer_share=max(Decimal(0), 1 - players),
    )


def _month(record: CompanyMonthRecordDTO) -> CompanyMonthDTO:
    return CompanyMonthDTO(
        **record.model_dump(include=set(CompanyMonthDTO.model_fields))
    )


def history(months: Sequence[CompanyMonthRecordDTO]) -> CompanyHistoryDTO:
    return CompanyHistoryDTO(months=[_month(record) for record in months])


def panel(
    book: CompanyBook,
    company: Company,
    header: CompanySummaryDTO,
    today: date,
) -> CompanyPanelDTO:
    state = book.state(company)
    terms = company.terms
    last = book.last_month(terms.id)
    burn = terms.state.burn
    economy = book.economy(today)
    return CompanyPanelDTO(
        **dict(header),
        plan=terms.plan,
        next_plan=terms.next_plan,
        quality=state.quality,
        balance=CompanyBalanceDTO(
            cash=state.cash,
            stock_units=state.stock_units,
            stock_value=state.stock_value + state.material_value,
            factories_value=state.factories_value,
            debt=state.debt,
            equity=state.equity,
        ),
        factories=[
            CompanyFactoryDTO(
                factory_id=factory.factory_id,
                opened_on=factory.opened_on,
                ready_on=factory.ready_on,
                book_value=factory.book_value,
                ready=factory.ready(today),
            )
            for factory in state.factories
        ],
        last_month=None if last is None else _month(last),
        months_of_cash=(state.cash / burn).quantize(Decimal("0.1"), ROUND_DOWN)
        if burn > 0
        else None,
        sector_info=sector_info(book, terms.sector, economy, book.market_base(economy)),
    )
