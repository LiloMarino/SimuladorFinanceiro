"""Os bancos como as telas os veem: o que a sala enxerga de cada um e o painel do dono."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from backend.core.dto.bank import (
    BankCaptureDTO,
    BankCellViewDTO,
    BankCreditPriceDTO,
    BankHistoryDTO,
    BankIssuanceViewDTO,
    BankMonthDTO,
    BankPanelDTO,
    BankPlanDTO,
    BankProductViewDTO,
    BankSummaryDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.enum import BankProduct, IndicatorSeries
from backend.core.indicators import annual_index_rate
from backend.core.money import CENT
from backend.core.utils import required
from backend.features.banks.balance import month_result
from backend.features.banks.day import (
    cells_of,
    credit_rate,
    default_rate,
    deposits_of,
    reserved_cash,
)
from backend.features.banks.market import credit_cap, price_appeal
from backend.features.banks.rules import (
    BACKING_LINE,
    BASEL_CRITICAL,
    BASEL_MINIMUM,
    CREDIT_ADJUSTMENT_STEP,
    GRADES,
    LINES,
    MATURITY_WINDOW,
    MAX_CREDIT_ADJUSTMENT,
    PRODUCTS,
)
from backend.features.ventures import views as venture_views
from backend.features.ventures.offer import offer_ends_on
from backend.features.ventures.room_money import STORED
from backend.features.ventures.shares import ROE_MONTHS

if TYPE_CHECKING:
    from backend.features.banks.book import Bank, BankBook


def _ratio(basel: Decimal | None) -> Decimal | None:
    # Para baixo: o índice mostrado só alcança um degrau quando o balanço alcança
    return None if basel is None else basel.quantize(STORED, ROUND_DOWN)


def _on_sale(plan: BankPlanDTO) -> dict[BankProduct, BankCaptureDTO]:
    """A captação como a sala a vê: com ela pausada, nenhum título está à venda."""
    if not plan.capture_paused:
        return plan.capture
    return {
        product: choice.model_copy(update={"enabled": False})
        for product, choice in plan.capture.items()
    }


def summary(
    book: BankBook,
    bank: Bank,
    viewer: PlayerDTO,
    owner: str,
    frozen_until: date | None,
) -> BankSummaryDTO:
    """O banco como a sala o vê, com as ações de `viewer`."""
    balance = book.balance(bank)
    terms = bank.terms
    nav = book.market.nav(bank)
    mine = venture_views.quotas_of(book.engine, bank, viewer)
    remaining = bank.account.offer_remaining
    offering = remaining is not None and terms.listed_on is not None
    return BankSummaryDTO(
        id=bank.terms.id,
        ticker=bank.terms.ticker,
        name=bank.terms.name,
        owner_player_id=bank.terms.manager_player_id,
        owner=owner,
        basel=_ratio(balance.basel),
        credit=balance.receivables,
        capture=_on_sale(terms.plan),
        credit_adjustment=terms.plan.credit_adjustment,
        equity=balance.equity,
        quotas=bank.account.quotas,
        nav=nav,
        price=book.market.price(bank) if bank.listed and nav is not None else None,
        my_quotas=mine,
        viewer_share=venture_views.share_of(mine, bank.account.quotas).quantize(STORED),
        listed_on=terms.listed_on,
        offer_quotas=terms.offer_quotas if offering else None,
        offer_remaining=remaining if offering else None,
        offer_price=terms.offer_price if offering else None,
        offer_ends_on=offer_ends_on(required(terms.listed_on)) if offering else None,
        frozen_until=frozen_until,
    )


def _credit_prices() -> list[BankCreditPriceDTO]:
    steps = int(MAX_CREDIT_ADJUSTMENT / CREDIT_ADJUSTMENT_STEP)
    return [
        BankCreditPriceDTO(
            adjustment=step * CREDIT_ADJUSTMENT_STEP,
            demand=price_appeal(step * CREDIT_ADJUSTMENT_STEP).quantize(STORED),
        )
        for step in range(-steps, steps + 1)
    ]


def history(months: list[BankMonthDTO]) -> BankHistoryDTO:
    """Os meses fechados, do mais antigo ao mais novo, com o retorno dos mais recentes."""
    recent = months[-ROE_MONTHS:]
    roe = None
    if recent:
        equity = sum((month.equity for month in recent), Decimal(0)) / len(recent)
        if equity > 0:
            profit = sum((month.profit for month in recent), Decimal(0))
            roe = (profit / equity).quantize(STORED)
    return BankHistoryDTO(months=months, roe=roe, roe_months=len(recent))


def panel(
    book: BankBook, bank: Bank, today: date, header: BankSummaryDTO
) -> BankPanelDTO:
    """O painel do dono, com os juros e o calote do crédito na economia de `today`."""
    terms = bank.terms
    balance = book.balance(bank)
    selic = annual_index_rate(IndicatorSeries.SELIC, today)
    cells = cells_of(terms.state)
    lent_by_all = book.credit_outstanding()
    multipliers = book.multipliers(today)
    views: list[BankCellViewDTO] = []
    for line in LINES:
        for grade in GRADES:
            cell = cells.get((line, grade))
            rate = credit_rate(line, grade, selic)
            contracted = cell.adjustment if cell and cell.current > 0 else Decimal(0)
            views.append(
                BankCellViewDTO(
                    line=line,
                    grade=grade,
                    current=cell.current if cell else Decimal(0),
                    overdue=sum(cell.overdue, Decimal(0)) if cell else Decimal(0),
                    rate=rate.quantize(STORED),
                    contract_rate=(rate + contracted).quantize(STORED),
                    default_rate=default_rate(line, grade, multipliers[grade]).quantize(
                        STORED
                    ),
                    market_cap=credit_cap(book.public.total, (line, grade)).quantize(
                        CENT, ROUND_DOWN
                    ),
                    market_lent=lent_by_all.get((line, grade), Decimal(0)).quantize(
                        CENT, ROUND_DOWN
                    ),
                )
            )

    deposits = deposits_of(terms.state)
    held = book.held(bank)
    daily = deposits.get(BankProduct.DAILY_CDB)
    run_amount = (balance.run_rate * daily.balance) if daily else Decimal(0)
    return BankPanelDTO(
        **dict(header),
        plan=terms.plan,
        cash=balance.cash,
        free_cash=balance.free_cash,
        reserved_cash=reserved_cash(
            balance, terms.plan, book.outstanding(bank, BankProduct.DAILY_CDB)
        ).quantize(CENT),
        credit_current=balance.total_current,
        credit_overdue=balance.total_overdue,
        player_loans=balance.player_loans,
        debtors=book.lending.debtors(bank, today),
        player_loan_limit=book.lending.person_limit(bank),
        credit_prices=_credit_prices(),
        public_deposits={
            product: deposits[product].balance if product in deposits else Decimal(0)
            for product in PRODUCTS
        },
        player_securities={
            product: held.get(product, Decimal(0)) for product in PRODUCTS
        },
        securities=balance.securities,
        tax=balance.tax,
        tax_rate=book.tax_rate(today),
        risk_assets=balance.risk_assets,
        minimum_basel=BASEL_MINIMUM,
        equity_above_minimum=balance.spare_equity.quantize(STORED, ROUND_DOWN),
        cells=views,
        products=[
            BankProductViewDTO(
                product=product,
                rate_cap=rules.rate_cap,
                term_months=rules.term_months,
                backing_line=BACKING_LINE.get(product),
            )
            for product, rules in PRODUCTS.items()
        ],
        issuances=[
            BankIssuanceViewDTO(
                product=product,
                issued_on=issuance.issued_on,
                rate=issuance.rate,
                volume=issuance.volume,
                sold=issuance.sold,
                available=book.available(bank, product),
            )
            for product in PRODUCTS
            if (issuance := book.open_issuance(bank, product)) is not None
        ],
        month=terms.state.month,
        month_result=month_result(terms.state.month),
        limit=terms.state.limit,
        critical_basel=BASEL_CRITICAL,
        run_rate=balance.run_rate,
        run_amount=run_amount.quantize(CENT, ROUND_DOWN),
        capital_to_minimum=balance.capital_to_minimum,
        deadline=terms.state.deadline,
        maturing_securities=book.maturing(bank),
        maturity_window_days=MATURITY_WINDOW.days,
    )
