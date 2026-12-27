"""O que a gestora entregou nos meses fechados: o lucro e o pago por cota e o retorno contra o
CDI. O mês fecha quando o rendimento dele é pago, no primeiro pregão do mês seguinte."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from backend.core.dto.fund import (
    FundDistributionDTO,
    FundDTO,
    FundMonthResultDTO,
    FundResultTotalsDTO,
    FundReturnPeriodDTO,
    FundReturnPointDTO,
    FundReturnsDTO,
    FundYearDTO,
)
from backend.core.dto.venture import (
    VentureDayDTO,
)
from backend.core.exceptions.http_exceptions import NotFoundError
from backend.core.utils import ratio, required
from backend.features.funds.distribution import paid_since
from backend.features.funds.fund_book import cdi_growth

# Os meses do período curto do retorno e dos números da compra
PERIOD_MONTHS = 12
# O dinheiro aplicado no começo do período nas duas curvas do retorno
INVESTED = Decimal(100)


def closed_months(
    distributions: list[FundDistributionDTO],
) -> list[FundMonthResultDTO]:
    """Os meses fechados, do mais antigo ao mais novo."""
    return [
        FundMonthResultDTO(
            month=d.cum_date.replace(day=1),
            profit=d.realized_profit,
            paid=required(d.paid),
            rate=d.rate,
            profit_per_quota=ratio(d.realized_profit, d.quotas),
            paid_per_quota=required(d.paid_per_quota),
            cash_short=required(d.paid_per_quota) < d.per_quota,
        )
        for d in distributions
        if d.paid_on is not None
    ]


def _totals(months: list[FundMonthResultDTO]) -> FundResultTotalsDTO:
    return FundResultTotalsDTO(
        profit=sum((m.profit for m in months), Decimal(0)),
        paid=sum((m.paid for m in months), Decimal(0)),
        profit_per_quota=sum((m.profit_per_quota for m in months), Decimal(0)),
        paid_per_quota=sum((m.paid_per_quota for m in months), Decimal(0)),
    )


def year_result(
    distributions: list[FundDistributionDTO], year: int | None
) -> FundYearDTO | None:
    """Um ano de resultado; sem `year`, o do último mês fechado, e nulo sem mês fechado."""
    months = closed_months(distributions)
    years = sorted({m.month.year for m in months})
    if year is None:
        if not years:
            return None
        year = years[-1]
    elif year not in years:
        raise NotFoundError(f"A gestora não tem resultado em {year}.")
    of_year = [m for m in months if m.month.year == year]
    previous = [m for m in months if m.month.year == year - 1]
    return FundYearDTO(
        year=year,
        years=years,
        months=of_year,
        totals=_totals(of_year),
        previous=_totals(previous) if previous else None,
    )


def _period(
    distributions: list[FundDistributionDTO],
    start_day: date,
    start_nav: Decimal,
    ends: list[VentureDayDTO],
) -> FundReturnPeriodDTO:
    """R$ 100 aplicados em `start_day` ao patrimônio por cota `start_nav`, vistos no fim de cada mês."""
    points = [FundReturnPointDTO(day=start_day, fund=INVESTED, cdi=INVESTED)]
    cdi = Decimal(1)
    for end in ends:
        cdi *= cdi_growth(points[-1].day, end.day)
        paid = paid_since(distributions, start_day, end.day)
        points.append(
            FundReturnPointDTO(
                day=end.day,
                fund=INVESTED * (end.nav + paid) / start_nav,
                cdi=INVESTED * cdi,
            )
        )
    return FundReturnPeriodDTO(
        points=points,
        fund_return=points[-1].fund / INVESTED - 1,
        cdi_return=cdi - 1,
    )


def fund_returns(
    terms: FundDTO,
    distributions: list[FundDistributionDTO],
    month_ends: list[VentureDayDTO],
) -> FundReturnsDTO:
    """Os meses fechados e o retorno contra o CDI; `month_ends` é o último pregão de cada um."""
    months = closed_months(distributions)[-PERIOD_MONTHS:]
    twelve_months = since_listing = None
    if month_ends and terms.listed_on is not None and terms.offer_price is not None:
        since_listing = _period(
            distributions, terms.listed_on, terms.offer_price, month_ends
        )
        twelve_months = since_listing
        if len(month_ends) > PERIOD_MONTHS:
            base = month_ends[-PERIOD_MONTHS - 1]
            twelve_months = _period(
                distributions, base.day, base.nav, month_ends[-PERIOD_MONTHS:]
            )
    last = month_ends[-1] if month_ends else None
    return FundReturnsDTO(
        months=months,
        profitable_months=sum(1 for m in months if m.profit > 0),
        paid_per_quota=_totals(months).paid_per_quota,
        net_worth=last.nav * last.quotas if last else None,
        twelve_months=twelve_months,
        since_listing=since_listing,
    )
