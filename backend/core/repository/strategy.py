from datetime import date
from decimal import Decimal
from typing import Literal

from sqlalchemy import ColumnElement, and_, delete, func, or_, select, update
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.events.strategy import StrategyEventDTO
from backend.core.dto.strategy import StrategyLogRowDTO
from backend.core.enum import (
    OrderType,
    StrategyAction,
    StrategyKey,
    StrategyLogKind,
    StrategyOrderStatus,
)
from backend.core.models.models import FixedIncomeAsset, Loans, Stock, StrategyLog

type LogFilter = Literal["all", "orders", "modes"]

ORDER = StrategyLogKind.ORDER.value
ERROR_SEEN = StrategyLogKind.ERROR_SEEN.value
# As chaves de `params` do prazo contratado e do número do empréstimo nas linhas de crédito
TERM_MONTHS = "term_months"
LOAN_NUMBER = "loan_number"


def event_dto(row: StrategyLog, ticker: str | None) -> StrategyEventDTO:
    return StrategyEventDTO(
        simulation_id=row.simulation_id,
        player_id=row.player_id,
        fund_id=row.fund_id,
        event_date=row.event_date,
        created_at=row.created_at,
        kind=StrategyLogKind(row.kind),
        strategy_key=StrategyKey(row.strategy_key) if row.strategy_key else None,
        params=row.params,
        action=StrategyAction(row.action) if row.action else None,
        ticker=ticker,
        asset_uuid=row.asset_uuid,
        loan_id=row.loan_id,
        quantity=row.quantity,
        price=row.price,
        order_type=OrderType(row.order_type) if row.order_type else None,
        order_id=row.order_id,
        reason=row.reason,
        status=StrategyOrderStatus(row.status) if row.status else None,
        detail=row.detail,
    )


def contract_term(params: dict | None) -> int | None:
    """O prazo em meses que a linha de contratação guarda em `params`."""
    term = params.get(TERM_MONTHS) if params else None
    return None if term is None else int(term)


def loan_number(params: dict | None) -> int | None:
    """O número do empréstimo que a linha de crédito guarda em `params`."""
    number = params.get(LOAN_NUMBER) if params else None
    return None if number is None else int(number)


def row_dto(
    row: StrategyLog,
    ticker: str | None,
    asset_name: str | None,
    annual_rate: Decimal | None,
) -> StrategyLogRowDTO:
    return StrategyLogRowDTO(
        id=row.id,
        event_date=row.event_date,
        kind=StrategyLogKind(row.kind),
        strategy_key=StrategyKey(row.strategy_key) if row.strategy_key else None,
        strategy_name=None,
        action=StrategyAction(row.action) if row.action else None,
        ticker=ticker,
        asset_name=asset_name,
        quantity=row.quantity,
        price=row.price,
        order_type=OrderType(row.order_type) if row.order_type else None,
        reason=row.reason,
        status=StrategyOrderStatus(row.status) if row.status else None,
        # O rastro do erro fica na faixa de erro; na tabela só a causa da recusa
        detail=row.detail if row.kind == ORDER else None,
        annual_rate=annual_rate,
        term_months=contract_term(row.params),
        loan_number=loan_number(row.params),
    )


def log_models(
    events: list[StrategyEventDTO], stock_ids: dict[tuple[int, str], int]
) -> list[StrategyLog]:
    """As linhas a gravar; a linha que cita um código que não é ativo grava sem o ativo."""
    return [
        StrategyLog(
            simulation_id=e.simulation_id,
            player_id=e.player_id,
            fund_id=e.fund_id,
            event_date=e.event_date,
            created_at=e.created_at,
            kind=e.kind.value,
            strategy_key=e.strategy_key.value if e.strategy_key else None,
            params=e.params,
            action=e.action.value if e.action else None,
            stock_id=stock_ids.get((e.simulation_id, e.ticker)) if e.ticker else None,
            asset_uuid=e.asset_uuid,
            loan_id=e.loan_id,
            quantity=e.quantity,
            price=e.price,
            order_type=e.order_type.value if e.order_type else None,
            order_id=e.order_id,
            reason=e.reason,
            status=e.status.value if e.status else None,
            detail=e.detail,
        )
        for e in events
    ]


def with_cited_terms():
    """
    A linha do registro com o ticker do ativo, o nome do título de renda fixa e o juro do
    empréstimo que ela cita; vazios nas linhas que não citam um.
    """
    return (
        select(StrategyLog, Stock.ticker, FixedIncomeAsset.name, Loans.annual_rate)
        .outerjoin(Stock, Stock.id == StrategyLog.stock_id)
        .outerjoin(
            FixedIncomeAsset,
            and_(
                FixedIncomeAsset.simulation_id == StrategyLog.simulation_id,
                FixedIncomeAsset.asset_uuid == StrategyLog.asset_uuid,
            ),
        )
        .outerjoin(
            Loans,
            and_(
                Loans.simulation_id == StrategyLog.simulation_id,
                Loans.id == StrategyLog.loan_id,
            ),
        )
    )


def owner_clauses(
    player_id: int | None, fund_id: int | None
) -> list[ColumnElement[bool]]:
    """As linhas da gestora `fund_id`; sem ela, as da conta pessoal (de `player_id`, ou de todos)."""
    if fund_id is not None:
        return [StrategyLog.fund_id == fund_id]
    clauses: list[ColumnElement[bool]] = [StrategyLog.fund_id.is_(None)]
    if player_id is not None:
        clauses.append(StrategyLog.player_id == player_id)
    return clauses


def log_where(
    simulation_id: int, player_id: int, kind: LogFilter, fund_id: int | None
) -> list[ColumnElement[bool]]:
    """As linhas do registro do jogador ou da gestora que o filtro `kind` mostra."""
    where = [
        StrategyLog.simulation_id == simulation_id,
        StrategyLog.kind != ERROR_SEEN,
        *owner_clauses(player_id, fund_id),
    ]
    if kind == "orders":
        where.append(StrategyLog.kind == ORDER)
    elif kind == "modes":
        where.append(StrategyLog.kind != ORDER)
    return where


# A ordem do registro: o dia e, no mesmo dia, a linha gravada por último, primeiro
LOG_ORDER = (StrategyLog.event_date.desc(), StrategyLog.id.desc())


class StrategyRepository:
    @transactional
    def mode_rows(
        self,
        session: Session,
        simulation_id: int,
        player_id: int | None = None,
        fund_id: int | None = None,
    ) -> list[StrategyEventDTO]:
        """As linhas de modo (tudo menos ordens) na ordem em que aconteceram."""
        stmt = (
            select(StrategyLog, Stock.ticker)
            .outerjoin(Stock, Stock.id == StrategyLog.stock_id)
            .where(
                StrategyLog.simulation_id == simulation_id,
                StrategyLog.kind != ORDER,
                *owner_clauses(player_id, fund_id),
            )
            .order_by(StrategyLog.id)
        )
        return [event_dto(row, ticker) for row, ticker in session.execute(stmt).all()]

    @transactional
    def fund_mode_rows(
        self, session: Session, simulation_id: int
    ) -> list[StrategyEventDTO]:
        """As linhas de modo de todas as gestoras da partida, na ordem em que aconteceram."""
        stmt = (
            select(StrategyLog, Stock.ticker)
            .outerjoin(Stock, Stock.id == StrategyLog.stock_id)
            .where(
                StrategyLog.simulation_id == simulation_id,
                StrategyLog.kind != ORDER,
                StrategyLog.fund_id.is_not(None),
            )
            .order_by(StrategyLog.id)
        )
        return [event_dto(row, ticker) for row, ticker in session.execute(stmt).all()]

    @transactional
    def log_page(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        kind: LogFilter,
        offset: int,
        limit: int,
        fund_id: int | None = None,
    ) -> tuple[list[StrategyLogRowDTO], int]:
        """Uma página do registro do jogador ou da gestora, da linha mais recente para a mais antiga."""
        where = log_where(simulation_id, player_id, kind, fund_id)
        total = session.execute(
            select(func.count()).select_from(StrategyLog).where(*where)
        ).scalar_one()
        rows = session.execute(
            with_cited_terms()
            .where(*where)
            .order_by(*LOG_ORDER)
            .offset(offset)
            .limit(limit)
        ).all()
        return [
            row_dto(row, ticker, name, rate) for row, ticker, name, rate in rows
        ], total

    @transactional
    def log_before(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        kind: LogFilter,
        before: int | None,
        limit: int,
        fund_id: int | None = None,
    ) -> tuple[list[StrategyLogRowDTO], int]:
        """
        As `limit` linhas do registro mais antigas que a linha `before` (as mais recentes, sem
        ela), na ordem do registro, e o total do filtro. Linha que não está no filtro, ou que
        deixou de existir, não tem linhas antes dela.
        """
        where = log_where(simulation_id, player_id, kind, fund_id)
        total = session.execute(
            select(func.count()).select_from(StrategyLog).where(*where)
        ).scalar_one()
        older: list[ColumnElement[bool]] = []
        if before is not None:
            anchor = session.execute(
                select(StrategyLog.event_date).where(StrategyLog.id == before, *where)
            ).scalar_one_or_none()
            if anchor is None:
                return [], total
            older.append(
                or_(
                    StrategyLog.event_date < anchor,
                    and_(StrategyLog.event_date == anchor, StrategyLog.id < before),
                )
            )
        rows = session.execute(
            with_cited_terms().where(*where, *older).order_by(*LOG_ORDER).limit(limit)
        ).all()
        return [
            row_dto(row, ticker, name, rate) for row, ticker, name, rate in rows
        ], total

    @transactional
    def log_totals(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        fund_id: int | None = None,
    ) -> dict[LogFilter, int]:
        """O total de linhas do registro em cada filtro."""
        where = log_where(simulation_id, player_id, "all", fund_id)
        orders = session.execute(
            select(func.count())
            .select_from(StrategyLog)
            .where(*where, StrategyLog.kind == ORDER)
        ).scalar_one()
        everything = session.execute(
            select(func.count()).select_from(StrategyLog).where(*where)
        ).scalar_one()
        return {"all": everything, "orders": orders, "modes": everything - orders}

    @transactional
    def log_row_by_order(
        self, session: Session, simulation_id: int, order_id: str
    ) -> tuple[StrategyLogRowDTO, int, int | None] | None:
        """A linha da ordem, com o jogador e a gestora dona do registro em que ela está."""
        found = session.execute(
            with_cited_terms().where(
                StrategyLog.simulation_id == simulation_id,
                StrategyLog.order_id == order_id,
            )
        ).first()
        if found is None:
            return None
        row, ticker, name, rate = found
        return row_dto(row, ticker, name, rate), row.player_id, row.fund_id

    @transactional
    def order_counts(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        since: date,
        fund_id: int | None = None,
    ) -> dict[StrategyOrderStatus, int]:
        """Ordens enviadas desde `since`, por situação; o cancelamento em si não conta."""
        rows = session.execute(
            select(StrategyLog.status, func.count())
            .where(
                StrategyLog.simulation_id == simulation_id,
                StrategyLog.kind == ORDER,
                StrategyLog.action != StrategyAction.CANCEL.value,
                *owner_clauses(player_id, fund_id),
                StrategyLog.event_date >= since,
            )
            .group_by(StrategyLog.status)
        ).all()
        return {StrategyOrderStatus(status): count for status, count in rows if status}

    @transactional
    def last_order(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        fund_id: int | None = None,
    ) -> tuple[StrategyEventDTO, str | None, Decimal | None] | None:
        """A última ordem do registro, com o nome do título e o juro do empréstimo quando ela cita um."""
        found = session.execute(
            with_cited_terms()
            .where(
                StrategyLog.simulation_id == simulation_id,
                StrategyLog.kind == ORDER,
                *owner_clauses(player_id, fund_id),
            )
            .order_by(StrategyLog.event_date.desc(), StrategyLog.id.desc())
            .limit(1)
        ).first()
        return (
            None
            if found is None
            else (event_dto(found[0], found[1]), found[2], found[3])
        )

    @transactional
    def set_order_status(
        self,
        session: Session,
        simulation_id: int,
        order_id: str,
        status: StrategyOrderStatus,
    ) -> None:
        """A situação da ordem é a única coisa que muda numa linha já gravada."""
        session.execute(
            update(StrategyLog)
            .where(
                StrategyLog.simulation_id == simulation_id,
                StrategyLog.order_id == order_id,
            )
            .values(status=status.value)
        )

    @transactional
    def rewind(self, session: Session, simulation_id: int, resume_from: date) -> None:
        """
        Prepara a retomada: o registro volta ao último dia processado, e a ordem
        limitada que ficou aberta ou parcial foi cancelada com a parada.
        """
        session.execute(
            delete(StrategyLog).where(
                StrategyLog.simulation_id == simulation_id,
                StrategyLog.event_date > resume_from,
            )
        )
        session.execute(
            update(StrategyLog)
            .where(
                StrategyLog.simulation_id == simulation_id,
                StrategyLog.kind == ORDER,
                StrategyLog.order_type == OrderType.LIMIT.value,
                StrategyLog.status.in_(
                    [StrategyOrderStatus.OPEN.value, StrategyOrderStatus.PARTIAL.value]
                ),
            )
            .values(status=StrategyOrderStatus.CANCELED.value)
        )
