"""As empresas como as telas as veem: o que a sala enxerga de cada uma, os setores e o painel
do dono."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from backend.core.dto.company import (
    CompanyBalanceDTO,
    CompanyContractsDTO,
    CompanyDTO,
    CompanyFactoryDTO,
    CompanyHistoryDTO,
    CompanyMonthDTO,
    CompanyMonthRecordDTO,
    CompanyPanelDTO,
    CompanyPartyDTO,
    CompanySectorDTO,
    CompanySummaryDTO,
    SupplyContractDTO,
    SupplyContractRecordDTO,
)
from backend.core.enum import CompanySector, SupplyContractStatus
from backend.core.money import CENT
from backend.features.companies import contracts as supply_ledger
from backend.features.companies.market import (
    Economy,
    average_price,
    computer_supply_price,
    demand_factor,
    driver_value,
    factory_cost,
    factory_wages,
    market_units,
    material_price,
)
from backend.features.companies.rules import SECTORS
from backend.features.companies.supply import (
    break_fine,
    can_supply,
    market_price,
    price_band,
)
from backend.features.ventures.room_money import STORED

if TYPE_CHECKING:
    from backend.features.companies.book import Company, CompanyBook


def summary(
    book: CompanyBook, terms: CompanyDTO, owner: str, player_id: int
) -> CompanySummaryDTO:
    last = book.last_month(terms.id)
    live = None if terms.broken_on is not None else book.market.find_by_id(terms.id)
    return CompanySummaryDTO(
        company_id=terms.id,
        name=terms.name,
        ticker=terms.ticker,
        owner_nickname=owner,
        sector=terms.sector,
        founded_on=terms.state.founded_on,
        listed=terms.listed_on is not None,
        broken_on=terms.broken_on,
        liquidation=terms.state.liquidation,
        market_share=Decimal(0)
        if last is None or terms.broken_on is not None
        else last.market_share,
        equity=None if live is None else book.state(live).equity.quantize(CENT),
        grade=book.debt.shown_grade(terms.id, terms.state.grade),
        is_mine=terms.manager_player_id == player_id,
    )


def sector_info(
    book: CompanyBook, sector: CompanySector, economy: Economy, base: Decimal
) -> CompanySectorDTO:
    """O mercado do setor hoje; `base` é o tamanho do mercado de `book.market_base`."""
    capacity = book.factory_capacities[sector]
    rule = SECTORS[sector]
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
        tax_rate=book.tax_rate(sector, book.engine.current_date),
        tax_sector=rule.market_sector,
        tax_segment=rule.market_segment,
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


def _party(terms: CompanyDTO, owner: Callable[[int], str]) -> CompanyPartyDTO:
    return CompanyPartyDTO(
        company_id=terms.id,
        name=terms.name,
        owner_nickname=owner(terms.manager_player_id),
    )


def contracts(
    book: CompanyBook, company: Company, today: date, owner: Callable[[int], str]
) -> CompanyContractsDTO:
    """Os contratos da empresa, com quem ela pode fechar um e a faixa do preço; `owner` dá
    o apelido do dono pelo id."""
    economy = book.economy(today)
    price = market_price(economy)
    low, high = price_band(economy)
    mine = company.terms
    live = [other.terms for other in book.market.ventures.values()]
    # A empresa que quebrou segue nomeada nos contratos encerrados
    everyone = {terms.id: terms for terms in [*book.broken, *live]}

    def contract(record: SupplyContractRecordDTO) -> SupplyContractDTO:
        fine = (
            break_fine(supply_ledger.supply_terms(record, today))
            if record.status is SupplyContractStatus.ACTIVE
            else Decimal(0)
        )
        return SupplyContractDTO(
            contract_id=record.contract_id,
            supplier=_party(everyone[record.supplier_id], owner),
            buyer=_party(everyone[record.buyer_id], owner),
            price=record.price,
            units_per_month=record.units_per_month,
            market_price=price,
            starts_on=record.starts_on,
            ends_on=record.ends_on,
            closed_on=record.closed_on,
            months_left=supply_ledger.months_left(record, today),
            status=record.status,
            proposed_by_me=record.proposed_by_id == mine.id,
            break_fine=fine,
        )

    return CompanyContractsDTO(
        contracts=[contract(r) for r in book.contracts.of_company(mine.id)],
        partners=[
            _party(other, owner)
            for other in live
            if can_supply(mine.sector, other.sector)
            or can_supply(other.sector, mine.sector)
        ],
        market_price=price,
        computer_price=computer_supply_price(economy).quantize(CENT),
        min_price=low,
        max_price=high,
    )
