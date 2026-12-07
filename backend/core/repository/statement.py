from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    ColumnElement,
    Subquery,
    and_,
    case,
    func,
    null,
    or_,
    select,
)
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


# Os encargos diários que o extrato soma por mês e por ativo: o aluguel e o juro cobrados, o ganho
# de quem empresta as ações e o resgate de renda fixa que cobriu um aluguel ou um juro
MONTHLY_TYPES = (
    CashflowEventType.SHORT_RENTAL_PAID,
    CashflowEventType.SHORT_RENTAL_INCOME,
    CashflowEventType.MARGIN_INTEREST,
)
MONTHLY_REDEEM_REASONS = (
    CashflowEventType.SHORT_RENTAL_PAID,
    CashflowEventType.MARGIN_INTEREST,
)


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


def _monthly() -> ColumnElement[bool]:
    """O lançamento entra na soma mensal: encargo diário, ou resgate automático que cobriu um."""
    return or_(
        EventCashflow.event_type.in_([t.value for t in MONTHLY_TYPES]),
        and_(
            EventCashflow.event_type
            == CashflowEventType.FIXED_INCOME_AUTO_REDEEM.value,
            EventCashflow.covered_type.in_([t.value for t in MONTHLY_REDEEM_REASONS]),
        ),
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
        _monthly().label("monthly"),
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


def _rows(
    simulation_id: int,
    portfolio_id: int,
    chosen: StatementFilter,
    *,
    with_balance: bool,
) -> Subquery:
    """
    As linhas do extrato como a lista as mostra: o filtro age sobre os lançamentos e, depois dele,
    os encargos diários de um mesmo mês, tipo e ativo viram uma linha só.

    A linha do mês fica no último lançamento do grupo (data e id dele, saldo depois dele) e
    traz a soma de `amount` e de `delta` e, em `sessions`, quantos pregões somou. Nos demais
    lançamentos `sessions` é nulo.
    """
    ledger = _ledger(simulation_id, portfolio_id, with_balance=with_balance)
    columns = ledger.c
    # O lançamento comum é um grupo de si mesmo: o id entra na chave; no mensal, o mês entra
    partition = (
        columns.monthly,
        case((columns.monthly, func.date_trunc("month", columns.event_date))),
        columns.event_type,
        columns.stock_id,
        case((columns.monthly, null()), else_=columns.id),
    )
    newest_first = (columns.event_date.desc(), columns.id.desc())
    selected: list[Any] = [
        columns.id,
        columns.event_date,
        columns.event_type,
        columns.quantity,
        columns.life_event_key,
        columns.stock_id,
        columns.monthly,
        Stock.ticker,
        Stock.asset_class,
        func.sum(columns.amount).over(partition_by=partition).label("amount"),
        func.sum(columns.delta).over(partition_by=partition).label("delta"),
        case(
            (columns.monthly, func.count().over(partition_by=partition)),
            else_=null(),
        ).label("sessions"),
        func.row_number()
        .over(partition_by=partition, order_by=newest_first)
        .label("position"),
    ]
    if with_balance:
        selected.append(columns.balance_after)
    query = select(*selected).outerjoin(Stock, Stock.id == columns.stock_id)
    conditions = _where(chosen, ledger)
    if conditions:
        query = query.where(and_(*conditions))
    inner = query.subquery("filtered")
    return select(*inner.c).where(inner.c.position == 1).subquery("rows")


class StatementRepository:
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
        Uma página das linhas que o filtro alcança, da mais nova à mais antiga.

        O saldo de cada linha soma todos os lançamentos da carteira em ordem (data, id),
        antes de o filtro tirar qualquer um: com filtro ligado, ele continua sendo o caixa
        real daquele ponto. Os encargos diários do mês vêm somados (ver `_rows`).
        """
        rows = _rows(simulation_id, portfolio_id, chosen, with_balance=True)
        page = session.execute(
            select(rows)
            .order_by(rows.c.event_date.desc(), rows.c.id.desc())
            .offset(offset)
            .limit(limit)
        ).all()
        total = session.execute(select(func.count()).select_from(rows)).scalar_one()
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
                    sessions=row.sessions,
                )
                for row in page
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
        """Quanto as linhas filtradas puseram e tiraram do caixa, e quantas são."""
        rows = _rows(simulation_id, portfolio_id, chosen, with_balance=False)
        delta = rows.c.delta
        inflow, outflow, count = session.execute(
            select(
                func.sum(case((delta > 0, delta), else_=Decimal(0))),
                func.sum(case((delta < 0, -delta), else_=Decimal(0))),
                func.count(),
            ).select_from(rows)
        ).one()
        everything = _rows(
            simulation_id, portfolio_id, StatementFilter(), with_balance=False
        )
        total_count = session.execute(
            select(func.count()).select_from(everything)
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
        """Quantas linhas cada tipo e cada ativo têm no extrato da carteira, sem filtro."""
        rows = _rows(simulation_id, portfolio_id, StatementFilter(), with_balance=False)
        by_type = session.execute(
            select(rows.c.event_type, func.count()).group_by(rows.c.event_type)
        ).all()
        by_asset = session.execute(
            select(rows.c.ticker, func.count())
            .where(rows.c.ticker.is_not(None))
            .group_by(rows.c.ticker)
            .order_by(rows.c.ticker)
        ).all()
        without_asset, first, last = session.execute(
            select(
                func.count().filter(rows.c.stock_id.is_(None)),
                func.min(rows.c.event_date),
                func.max(rows.c.event_date),
            ).select_from(rows)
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
