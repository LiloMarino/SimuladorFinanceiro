"""
A estatal na tela da ação, por ação: preço, valor justo, dividendos, a política e quem tem as
ações; o resultado de um ano; e a série de preço e valor justo desde a fundação.
"""

from collections.abc import Callable, Mapping
from datetime import date
from decimal import Decimal

from backend.core import repository
from backend.core.dates import add_months, next_month_start
from backend.core.dto.state_company import (
    StateCompanyDetailDTO,
    StateCompanyDTO,
    StateCompanyHoldersDTO,
    StateCompanyMonthDetailDTO,
    StateCompanyMonthDTO,
    StateCompanyYearDTO,
    StateNextOrderDTO,
    StatePolicyPayoutDTO,
    StatePricePointDTO,
    StateProfitTotalsDTO,
)
from backend.core.enum import (
    PlayerKind,
    StateCompanyOrigin,
    StateCompanyStatus,
    StateMonthReason,
)
from backend.core.exceptions.http_exceptions import NotFoundError
from backend.features.state_companies import payout, reference
from backend.features.state_companies.book import (
    MarketPrice,
    StateCompanyBook,
)
from backend.features.state_companies.orders import StateOrder, order_start
from backend.features.state_companies.panel import can_command

SHARE_PLACES = Decimal("0.0001")
PRICE_PLACES = Decimal("0.01")


def _per_share(value: Decimal, shares: int) -> Decimal:
    return (value / shares).quantize(SHARE_PLACES)


def _dividend_per_share(
    company: StateCompanyDTO, treasury_dividend: Decimal
) -> Decimal:
    """O dividendo de cada ação a partir da parte que foi ao Tesouro."""
    return _per_share(treasury_dividend / company.government_share, company.shares)


def _paid_fraction(order: StateOrder) -> Decimal:
    """A fração do lucro que vira dividendo: o dividendo de um real de lucro sob a ordem."""
    return payout.dividend(Decimal(1), order.dividend_policy, order.control)


def _month_row(
    book: StateCompanyBook,
    company: StateCompanyDTO,
    month: date,
    stored: StateCompanyMonthDTO | None = None,
) -> StateCompanyMonthDetailDTO:
    """O mês por ação; a ordem e o payout só existem onde o lucro foi apurado."""
    profit = None if stored is None else stored.profit
    reason = book.month_reason(company, month, profit)
    settled = reason in (StateMonthReason.PAID, StateMonthReason.LOSS)
    order = book.orders(month).get(company.ticker, StateOrder())
    return StateCompanyMonthDetailDTO(
        month=month,
        reason=reason,
        profit=None if profit is None else _per_share(profit, company.shares),
        dividend=(
            None
            if stored is None
            else _dividend_per_share(company, stored.treasury_dividend)
        ),
        dividend_policy=order.dividend_policy if settled else None,
        control=order.control if settled else None,
        payout=_paid_fraction(order) if settled else None,
    )


def _totals(
    company: StateCompanyDTO, months: list[StateCompanyMonthDTO]
) -> StateProfitTotalsDTO:
    """Soma em reais e divide por ação uma vez só, sem acumular o arredondamento dos meses."""
    return StateProfitTotalsDTO(
        profit=_per_share(sum((m.profit for m in months), Decimal(0)), company.shares),
        dividend=_dividend_per_share(
            company, sum((m.treasury_dividend for m in months), Decimal(0))
        ),
    )


def build_year(
    book: StateCompanyBook, ticker: str, year: int | None
) -> StateCompanyYearDTO | None:
    """
    Um ano de resultado da fundada; sem `year`, o do último mês fechado. None quando a ação
    não é de estatal fundada ou nenhum mês dela fechou.
    """
    company = book.company(ticker)
    if company is None or company.origin is not StateCompanyOrigin.FOUNDED:
        return None
    bounds = repository.state_company.month_bounds(company.id)
    years = [] if bounds is None else list(range(bounds[0].year, bounds[1].year + 1))
    if year is None:
        if not years:
            return None
        year = years[-1]
    elif year not in years:
        raise NotFoundError(f"A estatal não tem resultado em {year}.")
    stored = repository.state_company.months_of(
        company.id, since=date(year - 1, 1, 1), until=date(year, 12, 1)
    )
    current = [m for m in stored if m.month.year == year]
    previous = [m for m in stored if m.month.year < year]
    months = [_month_row(book, company, m.month, m) for m in current]
    founded_on = company.founded_on
    if founded_on is not None and founded_on.year == year:
        months.insert(0, _month_row(book, company, founded_on.replace(day=1)))
    return StateCompanyYearDTO(
        year=year,
        years=years,
        months=months,
        totals=_totals(company, current),
        previous=_totals(company, previous) if previous else None,
    )


def build_history(
    book: StateCompanyBook, ticker: str, *, simulation_id: int, today: date
) -> list[StatePricePointDTO]:
    """A fundação, cada mês fechado e, na vendida, o mês da venda; vazia fora da fundada."""
    company = book.company(ticker)
    if company is None or company.founded_on is None:
        return []
    closes = repository.venture.month_end_closes(simulation_id, company.stock_id, today)
    fair_values: list[tuple[date, Decimal | None]] = [
        (company.founded_on.replace(day=1), company.invested)
    ]
    fair_values.extend(
        (m.month, m.fair_value) for m in repository.state_company.months_of(company.id)
    )
    sold_month = book.privatized_month(company)
    if sold_month is not None and sold_month <= today.replace(day=1):
        fair_values.append((sold_month, None))
    return [
        StatePricePointDTO(
            month=month,
            price=(
                None
                if (close := closes.get(month)) is None
                else Decimal(str(close)).quantize(PRICE_PLACES)
            ),
            fair_value=(
                None if fair_value is None else _per_share(fair_value, company.shares)
            ),
        )
        for month, fair_value in fair_values
    ]


def _holders(
    book: StateCompanyBook,
    company: StateCompanyDTO,
    simulation_id: int,
    today: date,
    player_id: int | None,
    maker_stock: Decimal,
) -> StateCompanyHoldersDTO:
    """
    Quem tem as ações: o governo, o estoque do formador e as carteiras da partida
    separadas em quem vê, os outros jogadores, os bots e as gestoras.
    """
    players = bots = funds = you = Decimal(0)
    for held_by, kind, balance in repository.state_company.shares_by_player(
        simulation_id, company.stock_id, today
    ):
        if held_by == player_id:
            you += balance
        elif kind is PlayerKind.HUMAN:
            players += balance
        elif kind is PlayerKind.BOT:
            bots += balance
        else:
            funds += balance
    sold = company.status is StateCompanyStatus.PRIVATIZED
    return StateCompanyHoldersDTO(
        government=Decimal(0 if sold else book.government_shares(company, today)),
        maker=maker_stock,
        players=players,
        bots=bots,
        funds=funds,
        you=you,
    )


def _recent_dividends(company: StateCompanyDTO, today: date) -> Decimal | None:
    """O dividendo por ação dos 12 últimos meses fechados; None enquanto nenhum mês fechou."""
    if repository.state_company.month_bounds(company.id) is None:
        return None
    # O mês em curso já está gravado no último pregão dele, e aí são os 12 que acabam nele
    recent = repository.state_company.months_of(
        company.id, since=add_months(today.replace(day=1), -12)
    )[-12:]
    return _dividend_per_share(
        company, sum((m.treasury_dividend for m in recent), Decimal(0))
    )


def _next_order(
    book: StateCompanyBook,
    company: StateCompanyDTO,
    given: Mapping[str, StateOrder],
    today: date,
) -> StateNextOrderDTO | None:
    """A próxima mudança de política: a da próxima virada de mês que ainda não valeu."""
    ticker = company.ticker
    in_force = book.orders(today).get(ticker, StateOrder())
    month = today.replace(day=1)
    settled = (
        company.founded_on is not None
        and book.month_reason(company, month, None) is not StateMonthReason.FOUNDING
    )
    current_payout = _paid_fraction(in_force) if settled else None
    starts_on = order_start(today)
    order = given.get(ticker, StateOrder())
    # A ordem que o fechamento já agendou para o mês seguinte vem antes da dada depois dele
    next_month = next_month_start(today)
    if starts_on != next_month:
        scheduled = book.orders(next_month).get(ticker, StateOrder())
        if scheduled.dividend_policy is not in_force.dividend_policy:
            starts_on, order = next_month, scheduled
    if order.dividend_policy is in_force.dividend_policy:
        return None
    return StateNextOrderDTO(
        starts_on=starts_on,
        dividend_policy=order.dividend_policy,
        current_payout=current_payout,
    )


def build_detail(
    book: StateCompanyBook,
    ticker: str,
    *,
    simulation_id: int,
    today: date,
    market_price: MarketPrice,
    per_share_12m: Callable[[int], Decimal],
    maker_stock: Callable[[str], Decimal],
    player_id: int | None,
    is_president: bool,
    privatization_pending: bool,
    given: Mapping[str, StateOrder],
) -> StateCompanyDetailDTO | None:
    """
    O detalhe da estatal na tela da ação; None quando a ação não é de estatal da partida.
    `given` são as ordens já dadas, mesmo as que só valem no mês seguinte.
    """
    company = book.company(ticker)
    if company is None:
        return None
    founded = company.origin is StateCompanyOrigin.FOUNDED
    sold = company.status is StateCompanyStatus.PRIVATIZED
    if founded:
        dividends = _recent_dividends(company, today)
    else:
        dividends = per_share_12m(company.stock_id).quantize(SHARE_PLACES)
    price = market_price(ticker)
    return StateCompanyDetailDTO(
        ticker=ticker,
        origin=company.origin,
        status=company.status,
        founded_on=company.founded_on,
        privatized_on=company.privatized_on,
        size=company.size,
        government_share=Decimal(0) if sold else company.government_share,
        shares=book.shares_on(company, today),
        price=price,
        fair_value=(book.offer_price(company, today) if founded and not sold else None),
        dividends=dividends,
        dividend_policy=book.orders(today).get(ticker, StateOrder()).dividend_policy,
        policies=[
            StatePolicyPayoutDTO(dividend_policy=option, payout=ratio)
            for option, ratio in payout.PAYOUT.items()
        ],
        beta=Decimal(str(reference.MARKET_BETA)) if founded else None,
        can_command=can_command(
            company,
            is_president=is_president,
            privatization_pending=privatization_pending,
        ),
        next_order=None if sold else _next_order(book, company, given, today),
        holders=(
            _holders(
                book, company, simulation_id, today, player_id, maker_stock(ticker)
            )
            if founded
            else None
        ),
    )
