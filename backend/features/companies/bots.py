"""Os bots e as empresas: quais bots fundam, em que setor e com que nome, o que o empresário
bot vê na virada do mês e o que ele faz com os contratos de fornecimento."""

from __future__ import annotations

from collections.abc import Collection, Sequence
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from backend.core.dates import add_months
from backend.core.dto.company import SupplyContractRecordDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import CompanySector, SupplyContractStatus
from backend.features.companies.manager import (
    DEBT_DUE_MONTHS,
    MANAGER_STYLES,
    ManagerRules,
    ManagerState,
    accepts_purchase,
    accepts_supply,
)
from backend.features.companies.market import (
    average_price,
    factory_cost,
    material_ratio,
    quality_reference,
)
from backend.features.companies.supply import can_supply, market_price
from backend.features.ventures.bots import drawn, shuffled

if TYPE_CHECKING:
    from backend.features.companies.book import Company, CompanyBook

# Nomes de pedras, que não lembram empresa de verdade
BOT_COMPANY_NAMES: tuple[tuple[str, str], ...] = (
    ("QRTZ3", "Quartzo S.A."),
    ("AGAT3", "Ágata S.A."),
    ("TPAZ3", "Topázio S.A."),
    ("JASP3", "Jaspe S.A."),
    ("ONIX3", "Ônix S.A."),
    ("OPAL3", "Opala S.A."),
    ("BERL3", "Berilo S.A."),
    ("TRML3", "Turmalina S.A."),
)
# Por quantos meses a empresa não volta a propor à outra que recusou
REFUSAL_PAUSE_MONTHS = 6
_LIVE = (SupplyContractStatus.PROPOSED, SupplyContractStatus.ACTIVE)


def founders(
    seed: int,
    bots: Sequence[PlayerDTO],
    count: int,
    bankers: Collection[PlayerDTO] = (),
) -> list[PlayerDTO]:
    """Os bots que fundam empresa nesta partida, pelo sorteio da semente. Quem foi sorteado
    para banqueiro vai para o fim da fila: com bots que bastem, o caixa de um bot não vai
    todo para o banco e a empresa."""
    taken = {bot.id for bot in bankers}
    order = drawn(seed, "bot-companies", bots)
    return sorted(order, key=lambda bot: bot.id in taken)[:count]


def styles(
    seed: int, bots: Sequence[PlayerDTO], bankers: Collection[PlayerDTO] = ()
) -> dict[int, ManagerRules]:
    """O estilo de empresário de cada bot, por id: a ordem do sorteio os reveza."""
    return {
        bot.id: MANAGER_STYLES[index % len(MANAGER_STYLES)]
        for index, bot in enumerate(founders(seed, bots, len(bots), bankers))
    }


def sectors(seed: int) -> list[CompanySector]:
    """Os setores na ordem em que os bots da partida os ocupam."""
    return shuffled(seed, "company-sectors", list(CompanySector))


def company_names(seed: int) -> list[tuple[str, str]]:
    """Os tickers e nomes na ordem em que a partida os usa."""
    return shuffled(seed, "company-names", BOT_COMPANY_NAMES)


# =========================
# O que o bot vê
# =========================


def _ready(book: CompanyBook, company: Company, day: date) -> int:
    """Quantas fábricas da empresa produzem no mês de `day`."""
    on = max(day.replace(day=1), company.terms.state.founded_on)
    return sum(record.ready_on <= on for record in book.factories(company))


def capacity(book: CompanyBook, company: Company, day: date) -> int:
    """O que as fábricas prontas produzem num mês."""
    sector = company.terms.sector
    return _ready(book, company, day) * book.factory_capacities[sector]


def factory_price(book: CompanyBook) -> Decimal:
    """O preço de uma fábrica nova hoje."""
    return factory_cost(book.base_capital, book.economy(book.engine.current_date))


def manager_state(book: CompanyBook, company: Company, last_day: date) -> ManagerState:
    """O balanço da empresa na virada do mês, com o mês que fechou em `last_day`, como o
    empresário bot o vê."""
    today = book.engine.current_date
    sector = company.terms.sector
    company_id = company.terms.id
    economy = book.economy(today)
    state = book.state(company)
    months = book.months(company_id)
    ready = _ready(book, company, today)
    debt = book.debt
    room, rate = debt.new_issue_terms(company)
    return ManagerState(
        sector=sector,
        economy=economy,
        economy_year_ago=(
            book.economy(add_months(last_day, -12)) if len(months) > 12 else None
        ),
        cash=state.cash,
        stock_units=state.stock_units,
        equity=state.equity,
        debt=state.debt,
        quality=state.quality,
        ready_factories=ready,
        building_factories=len(state.factories) - ready,
        costs=book.month_costs(sector, economy),
        quality_reference=quality_reference(
            sector, max(ready, 1) * book.factory_capacities[sector], economy
        ),
        factory_cost=factory_price(book),
        history=tuple(months[-12:]),
        last_average_price=(
            average_price(sector, book.economy(last_day)) if months else None
        ),
        closed_months=len(months),
        yearly_profit=sum((month.profit for month in months[-12:]), Decimal(0)),
        shares=company.account.quotas,
        listed=company.listed,
        debt_room=room,
        debt_rate=rate,
        debt_due=debt.due_by(company_id, add_months(today, DEBT_DUE_MONTHS)),
    )


# =========================
# Contratos de fornecimento
# =========================


def _live(book: CompanyBook, company_id: int) -> list[SupplyContractRecordDTO]:
    return [
        record
        for record in book.contracts.of_company(company_id)
        if record.status in _LIVE
    ]


def _contracted(book: CompanyBook, company_id: int, *, supplying: bool) -> int:
    """As unidades por mês dos contratos aceitos da empresa, do lado de quem fornece ou de
    quem compra."""
    return sum(
        record.units_per_month
        for record in book.contracts.of_company(company_id)
        if record.status is SupplyContractStatus.ACTIVE
        and (record.supplier_id if supplying else record.buyer_id) == company_id
    )


def _spare(book: CompanyBook, company: Company, today: date) -> int:
    """O que a fábrica produz além do que o último mês vendeu e dos contratos aceitos."""
    months = book.months(company.terms.id)
    sold = months[-1].sold if months else 0
    supplied = _contracted(book, company.terms.id, supplying=True)
    return capacity(book, company, today) - sold - supplied


def _material_need(book: CompanyBook, company: Company, today: date) -> int:
    """O material que as fábricas cheias gastam e os contratos aceitos ainda não cobrem."""
    need = material_ratio(company.terms.sector) * capacity(book, company, today)
    return int(need) - _contracted(book, company.terms.id, supplying=False)


def accepts(
    book: CompanyBook,
    company: Company,
    record: SupplyContractRecordDTO,
    today: date,
) -> bool:
    """O bot aceita a proposta que recebeu: como fornecedor, se paga o preço de mercado e
    cabe na fábrica que sobra; como comprador, se sai mais barata que o fornecedor do
    computador e cabe no material das fábricas cheias."""
    economy = book.economy(today)
    if record.supplier_id == company.terms.id:
        return accepts_supply(
            record.price,
            record.units_per_month,
            _spare(book, company, today),
            economy,
        )
    contracted = _contracted(book, company.terms.id, supplying=False)
    return accepts_purchase(
        company.terms.sector,
        record.price,
        record.units_per_month + contracted,
        capacity(book, company, today),
        economy,
    )


def _refused_lately(
    book: CompanyBook, company_id: int, partner_id: int, today: date
) -> bool:
    """A outra empresa recusou ou deixou vencer uma proposta desta há pouco."""
    since = add_months(today, -REFUSAL_PAUSE_MONTHS)
    return any(
        record.status is SupplyContractStatus.REFUSED
        and record.proposed_by_id == company_id
        and partner_id in (record.supplier_id, record.buyer_id)
        and record.closed_on is not None
        and record.closed_on >= since
        for record in book.contracts.of_company(company_id)
    )


def proposal(
    book: CompanyBook, company: Company, today: date
) -> tuple[int, Decimal, int] | None:
    """O contrato que o bot propõe na virada do mês, ao preço de mercado: a outra empresa,
    o preço e as unidades por mês. A indústria oferece a fábrica que sobra, e quem compra
    dela pede o material que falta; um contrato por vez, e nenhum sem mês fechado."""
    company_id = company.terms.id
    sector = company.terms.sector
    if not book.months(company_id) or _live(book, company_id):
        return None
    partners = sorted(
        (
            other
            for other in book.market.ventures.values()
            if other.terms.id != company_id
            and not _refused_lately(book, company_id, other.terms.id, today)
        ),
        key=lambda other: other.terms.id,
    )
    price = market_price(book.economy(today))
    if sector is CompanySector.INDUSTRY:
        spare = _spare(book, company, today)
        if spare * 10 < capacity(book, company, today):
            return None
        for partner in partners:
            if not can_supply(sector, partner.terms.sector):
                continue
            units = min(spare, _material_need(book, partner, today))
            if units > 0:
                return partner.terms.id, price, units
        return None
    need = _material_need(book, company, today)
    if need <= 0:
        return None
    for partner in partners:
        if can_supply(partner.terms.sector, sector):
            return partner.terms.id, price, need
    return None
