from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pandas as pd

from backend.core.dto.credit import CreditOfferDTO, LoanDTO, OverdueDTO
from backend.core.dto.fixed_income_asset import FixedIncomeOfferDTO
from backend.core.dto.strategy import StrategyParamValue
from backend.core.enum import CreditGrade, FixedIncomeType, RateIndexType
from backend.features.strategy.base_strategy import BaseStrategy
from backend.features.strategy.context import (
    FixedHolding,
    Holding,
    Indicators,
    Quote,
    RankingSource,
    StrategyContext,
)
from backend.features.technical_analysis.streaming import Bar, Streaming

TODAY = date(2004, 6, 1)
BAR_COLUMNS = ["open", "high", "low", "close", "volume"]


def closes(
    values: list[float],
    *,
    volumes: list[int] | None = None,
    highs: list[float] | None = None,
    lows: list[float] | None = None,
) -> pd.DataFrame:
    """Histórico OHLCV de pregões consecutivos que terminam em `TODAY`.

    Sem `highs`, `lows` e `volumes`, a máxima e a mínima são o fechamento e o volume é 1000."""
    index = pd.bdate_range(end=pd.Timestamp(TODAY), periods=len(values))
    return pd.DataFrame(
        {
            "open": values,
            "high": highs or values,
            "low": lows or values,
            "close": values,
            "volume": volumes or [1000] * len(values),
        },
        index=index,
    )


def offer(
    rate_index: RateIndexType = RateIndexType.CDI,
    interest_rate: str = "1.00",
    tax: str = "0.15",
    name: str = "CDB Teste",
    player_cap: str | None = None,
    daily_liquidity: bool = False,
) -> FixedIncomeOfferDTO:
    return FixedIncomeOfferDTO(
        asset_uuid=uuid.uuid4(),
        name=name,
        issuer="Banco",
        investment_type=FixedIncomeType.CDB,
        rate_index=rate_index,
        maturity_date=date(2006, 1, 2),
        interest_rate=Decimal(interest_rate),
        daily_liquidity=daily_liquidity,
        player_cap=None if player_cap is None else Decimal(player_cap),
        index_rate=Decimal("0.14"),
        effective_annual_rate=Decimal("0.14"),
        tax_exempt=False,
        income_tax_rate_at_start=Decimal("0.225"),
        income_tax_rate_at_maturity=Decimal(tax),
    )


def credit_offer(
    max_amount: str = "100000", rate: str | None = "0.15", available: bool = True
) -> CreditOfferDTO:
    return CreditOfferDTO(
        available=available,
        selic=Decimal("0.14"),
        spread=Decimal("0.01"),
        annual_rate=None if rate is None else Decimal(rate),
        best_fixed_income_rate=None,
        max_amount=Decimal(max_amount),
        debt_limit=Decimal("0.5"),
        debt_limit_amount=Decimal(max_amount),
    )


def loan(
    number: int = 1,
    balance: str = "10000",
    *,
    rate: str = "0.15",
    age_days: int = 60,
    overdue: str | None = None,
) -> LoanDTO:
    """Empréstimo em aberto; `overdue` é o total de uma parcela em atraso, com multa e mora."""
    late = (
        []
        if overdue is None
        else [
            OverdueDTO(
                installment_number=1,
                due_date=TODAY - timedelta(days=10),
                days_late=10,
                installment=Decimal(overdue),
                fee=Decimal(0),
                interest=Decimal(0),
                total=Decimal(overdue),
            )
        ]
    )
    return LoanDTO(
        id=uuid.uuid4(),
        number=number,
        principal=Decimal(balance),
        term_months=60,
        annual_rate=Decimal(rate),
        grade=CreditGrade.AAA,
        contract_date=TODAY - timedelta(days=age_days),
        installment=Decimal("300"),
        paid_installments=0,
        total_installments=60,
        balance=Decimal(balance),
        overdue_charges=Decimal(0),
        next_due=TODAY + timedelta(days=20),
        overdue=late,
        lender=None,
    )


def replay[S: Streaming](
    frame: pd.DataFrame, kind: Callable[..., S], *params: Any
) -> tuple[S, Bar] | None:
    """O indicador com todos os pregões do histórico menos o último dentro, e o candle do último."""
    if frame.empty:
        return None
    state = kind(*params)
    bars = [Bar(*row) for row in frame[BAR_COLUMNS].itertuples(index=False, name=None)]
    for bar in bars[:-1]:
        state.push(bar)
    return state, bars[-1]


def context(
    *,
    cash: str = "10000",
    installments_due: str = "0",
    gross_cash: str | None = None,
    history: dict[str, pd.DataFrame] | None = None,
    holdings: dict[str, Holding] | None = None,
    fixed_holdings: list[FixedHolding] | None = None,
    offers: list[FixedIncomeOfferDTO] | None = None,
    fractional: frozenset[str] = frozenset(),
    debt: str = "0",
    grade: CreditGrade | None = None,
    loans: list[LoanDTO] | None = None,
    credit_offer: CreditOfferDTO | None = None,
    networth: str | None = None,
    ranking: RankingSource | None = None,
    started_on: date | None = None,
) -> StrategyContext:
    frames = history or {}
    return StrategyContext(
        date=TODAY,
        cash=Decimal(cash),
        gross_cash=Decimal(cash) + Decimal(installments_due)
        if gross_cash is None
        else Decimal(gross_cash),
        installments_due=Decimal(installments_due),
        holdings=holdings or {},
        fixed_holdings=fixed_holdings or [],
        fixed_offers=offers or [],
        quotes={
            ticker: Quote(
                ticker,
                ticker,
                float(frame["close"].iloc[-1]),
                1000,
                None,
                None,
                ticker in fractional,
            )
            for ticker, frame in frames.items()
        },
        indicators=Indicators(Decimal("0.14"), Decimal("0.14"), Decimal("0.05")),
        open_orders=[],
        seed=1,
        history_source=lambda ticker, days: frames[ticker].iloc[-days:],
        stream_source=lambda ticker, kind, *params: replay(
            frames[ticker], kind, *params
        ),
        debt=Decimal(debt),
        grade=grade,
        loans=loans or [],
        offer_source=None if credit_offer is None else (lambda: credit_offer),
        networth_source=None if networth is None else (lambda: Decimal(networth)),
        ranking=ranking,
        started_on=started_on,
    )


def first_day_with_intents(
    strategy: BaseStrategy,
    prices: list[float],
    params: dict[str, StrategyParamValue],
    *,
    start: int,
    **ctx_kwargs: Any,
) -> StrategyContext:
    """O contexto do primeiro dia da série, a partir de `start`, em que a estratégia enfileira ordens."""
    ctx: StrategyContext | None = None
    for end in range(start, len(prices) + 1):
        ctx = context(history={"AAA": closes(prices[:end])}, **ctx_kwargs)
        strategy.next(ctx, params)
        if ctx.intents:
            break
    assert ctx is not None
    return ctx
