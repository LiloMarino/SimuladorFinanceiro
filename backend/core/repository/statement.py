from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy import ColumnElement, Subquery, and_, case, func, or_, select
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.statement import (
    StatementAssetCountDTO,
    StatementFacetsDTO,
    StatementPageDTO,
    StatementRowDTO,
    StatementSummaryDTO,
    StatementTypeCountDTO,
)
from backend.core.enum import AssetClass, CashflowEventType, StatementDirection
from backend.core.models.models import EventCashflow, Stock


@dataclass(frozen=True)
class StatementFilter:
    """O que o extrato mostra; cada campo vazio deixa tudo passar."""

    start: date | None = None
    end: date | None = None
    direction: StatementDirection = StatementDirection.ALL
    types: list[CashflowEventType] = field(default_factory=list)
    tickers: list[str] = field(default_factory=list)
    without_asset: bool = False


def _types_with_sign(positive: bool) -> list[str]:
    return [
        t.value for t in CashflowEventType if (t.sign > 0 if positive else t.sign < 0)
    ]


def _delta() -> ColumnElement[Decimal]:
    """O efeito do lançamento no caixa: o valor com o sinal do tipo, zero nos que só registram estado."""
    return case(
        (EventCashflow.event_type.in_(_types_with_sign(True)), EventCashflow.amount),
        (EventCashflow.event_type.in_(_types_with_sign(False)), -EventCashflow.amount),
        else_=Decimal(0),
    )


def _ledger(simulation_id: int, portfolio_id: int, *, with_balance: bool) -> Subquery:
    """
    Os lançamentos da carteira com o efeito de cada um no caixa e, se pedido, o saldo depois dele.

    O saldo soma todos os lançamentos em ordem (data, id), antes de qualquer filtro: com filtro
    ligado, ele continua sendo o caixa real daquele ponto.
    """
    delta = _delta()
    columns: list[Any] = [
        EventCashflow.id,
        EventCashflow.event_date,
        EventCashflow.event_type,
        EventCashflow.amount,
        EventCashflow.quantity,
        EventCashflow.life_event_key,
        EventCashflow.stock_id,
        delta.label("delta"),
    ]
    if with_balance:
        balance = func.sum(delta).over(
            order_by=(EventCashflow.event_date, EventCashflow.id)
        )
        columns.append(balance.label("balance_after"))
    return (
        select(*columns)
        .where(
            EventCashflow.simulation_id == simulation_id,
            EventCashflow.portfolio_id == portfolio_id,
        )
        .subquery("ledger")
    )


def _where(chosen: StatementFilter, ledger: Subquery) -> list[ColumnElement[bool]]:
    """O filtro sobre as colunas do livro; o ativo vem do join com `Stock`."""
    columns = ledger.c
    conditions: list[ColumnElement[bool]] = []
    if chosen.start is not None:
        conditions.append(columns.event_date >= chosen.start)
    if chosen.end is not None:
        conditions.append(columns.event_date <= chosen.end)
    if chosen.direction is StatementDirection.IN:
        conditions.append(columns.delta > 0)
    elif chosen.direction is StatementDirection.OUT:
        conditions.append(columns.delta < 0)
    if chosen.types:
        conditions.append(columns.event_type.in_([t.value for t in chosen.types]))
    asset_conditions: list[ColumnElement[bool]] = []
    if chosen.tickers:
        asset_conditions.append(Stock.ticker.in_(chosen.tickers))
    if chosen.without_asset:
        asset_conditions.append(columns.stock_id.is_(None))
    if asset_conditions:
        conditions.append(or_(*asset_conditions))
    return conditions


class StatementRepository:
    def _of_portfolio(
        self, simulation_id: int, portfolio_id: int
    ) -> tuple[ColumnElement[bool], ...]:
        return (
            EventCashflow.simulation_id == simulation_id,
            EventCashflow.portfolio_id == portfolio_id,
        )

    @transactional
    def page(
        self,
        session: Session,
        simulation_id: int,
        portfolio_id: int,
        chosen: StatementFilter,
        offset: int,
        limit: int,
    ) -> StatementPageDTO:
        """
        Uma página dos lançamentos que o filtro alcança, do mais novo ao mais antigo.

        O saldo de cada linha soma todos os lançamentos da carteira em ordem (data, id),
        antes de o filtro tirar qualquer um: com filtro ligado, ele continua sendo o caixa
        real daquele ponto.
        """
        ledger = _ledger(simulation_id, portfolio_id, with_balance=True)
        base = select(ledger, Stock.ticker, Stock.asset_class).outerjoin(
            Stock, Stock.id == ledger.c.stock_id
        )
        conditions = _where(chosen, ledger)
        if conditions:
            base = base.where(and_(*conditions))
        rows = session.execute(
            base.order_by(ledger.c.event_date.desc(), ledger.c.id.desc())
            .offset(offset)
            .limit(limit)
        ).all()
        total = session.execute(
            select(func.count()).select_from(base.order_by(None).subquery())
        ).scalar_one()
        return StatementPageDTO(
            items=[
                StatementRowDTO(
                    id=row.id,
                    date=row.event_date,
                    event_type=CashflowEventType(row.event_type),
                    amount=row.amount,
                    delta=row.delta,
                    balance_after=row.balance_after,
                    ticker=row.ticker,
                    asset_class=AssetClass(row.asset_class)
                    if row.asset_class
                    else None,
                    quantity=row.quantity,
                    detail=row.life_event_key,
                )
                for row in rows
            ],
            total=total,
        )

    @transactional
    def summary(
        self,
        session: Session,
        simulation_id: int,
        portfolio_id: int,
        chosen: StatementFilter,
    ) -> StatementSummaryDTO:
        """Quanto os lançamentos filtrados puseram e tiraram do caixa, e quantos são."""
        ledger = _ledger(simulation_id, portfolio_id, with_balance=False)
        delta = ledger.c.delta
        query = (
            select(
                func.sum(case((delta > 0, delta), else_=Decimal(0))),
                func.sum(case((delta < 0, -delta), else_=Decimal(0))),
                func.count(),
            )
            .select_from(ledger)
            .outerjoin(Stock, Stock.id == ledger.c.stock_id)
        )
        conditions = _where(chosen, ledger)
        if conditions:
            query = query.where(and_(*conditions))
        inflow, outflow, count = session.execute(query).one()
        total_count = session.execute(
            select(func.count()).where(*self._of_portfolio(simulation_id, portfolio_id))
        ).scalar_one()
        inflow = Decimal(inflow or 0)
        outflow = Decimal(outflow or 0)
        return StatementSummaryDTO(
            inflow=inflow,
            outflow=outflow,
            variation=inflow - outflow,
            count=count,
            total_count=total_count,
        )

    @transactional
    def facets(
        self, session: Session, simulation_id: int, portfolio_id: int
    ) -> StatementFacetsDTO:
        """Quantos lançamentos cada tipo e cada ativo têm na carteira, sem filtro."""
        scope = self._of_portfolio(simulation_id, portfolio_id)
        by_type = session.execute(
            select(EventCashflow.event_type, func.count())
            .where(*scope)
            .group_by(EventCashflow.event_type)
        ).all()
        by_asset = session.execute(
            select(Stock.ticker, func.count())
            .select_from(EventCashflow)
            .join(Stock, Stock.id == EventCashflow.stock_id)
            .where(*scope)
            .group_by(Stock.ticker)
            .order_by(Stock.ticker)
        ).all()
        without_asset, first, last = session.execute(
            select(
                func.count().filter(EventCashflow.stock_id.is_(None)),
                func.min(EventCashflow.event_date),
                func.max(EventCashflow.event_date),
            ).where(*scope)
        ).one()
        return StatementFacetsDTO(
            types=[
                StatementTypeCountDTO(event_type=CashflowEventType(name), count=count)
                for name, count in by_type
            ],
            assets=[
                StatementAssetCountDTO(ticker=ticker, count=count)
                for ticker, count in by_asset
            ],
            without_asset=without_asset,
            first_date=first,
            last_date=last,
        )
