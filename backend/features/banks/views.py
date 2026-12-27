"""Os bancos como as telas os veem: o que a sala enxerga de cada um e o painel do dono."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from backend.core.dto.bank import (
    BankCellViewDTO,
    BankHistoryDTO,
    BankIssuanceViewDTO,
    BankMonthDTO,
    BankPanelDTO,
    BankProductViewDTO,
    BankSummaryDTO,
)
from backend.core.enum import BankProduct, IndicatorSeries
from backend.core.indicators import annual_index_rate
from backend.core.money import CENT
from backend.features.banks.balance import month_result
from backend.features.banks.day import (
    cells_of,
    credit_rate,
    default_rate,
    deposits_of,
    player_reserve_status,
    reserved_cash,
)
from backend.features.banks.market import credit_cap
from backend.features.banks.rules import (
    BACKING_LINE,
    BASEL_CRITICAL,
    BASEL_MINIMUM,
    GRADES,
    LINES,
    MATURITY_WINDOW,
    MAX_PLAYER_DISCOUNT,
    MAX_PLAYER_RESERVE,
    PLAYER_RESERVE_STEP,
    PRODUCTS,
)
from backend.features.ventures.room_money import STORED
from backend.features.ventures.shares import ROE_MONTHS

if TYPE_CHECKING:
    from backend.features.banks.book import Bank, BankBook


def _ratio(basel: Decimal | None) -> Decimal | None:
    # Para baixo: o índice mostrado só alcança um degrau quando o balanço alcança
    return None if basel is None else basel.quantize(STORED, ROUND_DOWN)


def summary(
    book: BankBook, bank: Bank, owner: str, frozen_until: date | None
) -> BankSummaryDTO:
    balance = book.balance(bank)
    return BankSummaryDTO(
        id=bank.terms.id,
        ticker=bank.terms.ticker,
        name=bank.terms.name,
        owner_player_id=bank.terms.manager_player_id,
        owner=owner,
        basel=_ratio(balance.basel),
        credit=balance.receivables,
        capture=bank.terms.plan.capture,
        lends_to_players=bank.terms.plan.lend_to_players,
        player_discount=bank.terms.plan.player_discount,
        frozen_until=frozen_until,
    )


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
            room = credit_cap(book.public.total, (line, grade)) - lent_by_all.get(
                (line, grade), Decimal(0)
            )
            views.append(
                BankCellViewDTO(
                    line=line,
                    grade=grade,
                    current=cell.current if cell else Decimal(0),
                    overdue=sum(cell.overdue, Decimal(0)) if cell else Decimal(0),
                    rate=credit_rate(line, grade, selic).quantize(STORED),
                    default_rate=default_rate(line, grade, multipliers[grade]).quantize(
                        STORED
                    ),
                    market_room=max(Decimal(0), room).quantize(CENT, ROUND_DOWN),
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
        player_loan_room=book.lending.room(bank),
        max_player_discount=MAX_PLAYER_DISCOUNT,
        player_reserve_status=player_reserve_status(
            balance,
            terms.plan,
            book.outstanding(bank, BankProduct.DAILY_CDB),
            book.maturing(bank),
        ),
        max_player_reserve=MAX_PLAYER_RESERVE,
        player_reserve_step=PLAYER_RESERVE_STEP,
        public_deposits={
            product: deposits[product].balance if product in deposits else Decimal(0)
            for product in PRODUCTS
        },
        player_securities={
            product: held.get(product, Decimal(0)) for product in PRODUCTS
        },
        securities=balance.securities,
        tax=balance.tax,
        equity=balance.equity,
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
