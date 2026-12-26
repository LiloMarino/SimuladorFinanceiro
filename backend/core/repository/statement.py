from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from sqlalchemy import (
    ColumnElement,
    Select,
    String,
    Subquery,
    and_,
    case,
    cast,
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


def _ledger(
    simulation_id: int, player_id: int, as_of_id: int | None = None
) -> Subquery:
    """
    Os lançamentos da carteira com o efeito de cada um no caixa.

    Com `as_of_id`, só os de id até ele: o livro de um momento passado, para o agrupamento, o
    saldo e o total que dele saem.
    """
    delta = _delta()
    query = select(
        EventCashflow.id,
        EventCashflow.event_date,
        EventCashflow.event_type,
        EventCashflow.amount,
        EventCashflow.quantity,
        EventCashflow.life_event_key.label("life_event_key"),
        EventCashflow.stock_id,
        EventCashflow.derivative_code,
        delta.label("delta"),
        _monthly().label("monthly"),
    ).where(
        EventCashflow.simulation_id == simulation_id,
        EventCashflow.player_id == player_id,
    )
    if as_of_id is not None:
        query = query.where(EventCashflow.id <= as_of_id)
    return query.subquery()


def _without_asset(rows: Subquery) -> ColumnElement[bool]:
    """A linha não cita ativo nem contrato."""
    return and_(rows.c.stock_id.is_(None), rows.c.derivative_code.is_(None))


def _where(chosen: StatementFilter, ledger: Subquery) -> list[ColumnElement[bool]]:
    """
    O filtro sobre as colunas do livro; o ativo vem do join com `Stock`.

    Cada nome em `tickers` alcança o ativo e o contrato que se chamam assim: a opção aparece
    pela ação dela e pelo próprio código.
    """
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
        asset_conditions.append(columns.derivative_code.in_(chosen.tickers))
    if chosen.without_asset:
        asset_conditions.append(_without_asset(ledger))
    if asset_conditions:
        conditions.append(or_(*asset_conditions))
    return conditions


def _grouped(
    simulation_id: int,
    player_id: int,
    chosen: StatementFilter,
    as_of_id: int | None = None,
) -> Subquery:
    """
    As linhas do extrato como a lista as mostra: o filtro age sobre os lançamentos e, depois dele,
    os encargos diários de um mesmo mês, tipo e ativo viram uma linha só.

    A linha do mês fica no último lançamento do grupo (data e id dele) e traz a soma de `amount`
    e de `delta` e, em `sessions`, quantos pregões somou. Nos demais lançamentos `sessions` é
    nulo. `key` identifica o grupo, com ou sem filtro.
    """
    ledger = _ledger(simulation_id, player_id, as_of_id)
    columns = ledger.c
    month = cast(func.date_trunc("month", columns.event_date), String)
    # O lançamento comum é um grupo de si mesmo: o id entra na chave; no mensal, o mês entra
    partition = (
        columns.monthly,
        case((columns.monthly, func.date_trunc("month", columns.event_date))),
        columns.event_type,
        columns.stock_id,
        case((columns.monthly, null()), else_=columns.id),
    )
    group_key = case(
        (
            columns.monthly,
            func.concat_ws(
                "|", columns.event_type, month, func.coalesce(columns.stock_id, 0)
            ),
        ),
        else_=cast(columns.id, String),
    )
    newest_first = (columns.event_date.desc(), columns.id.desc())
    query = select(
        columns.id,
        columns.event_date,
        columns.event_type,
        columns.quantity,
        columns.life_event_key,
        columns.stock_id,
        columns.derivative_code,
        columns.monthly,
        group_key.label("key"),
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
    ).outerjoin(Stock, Stock.id == columns.stock_id)
    conditions = _where(chosen, ledger)
    if conditions:
        query = query.where(and_(*conditions))
    inner = query.subquery()
    return select(*inner.c).where(inner.c.position == 1).subquery()


def _balance_after(rows: Subquery) -> Subquery:
    """As linhas com o saldo depois de cada uma: a soma corrida dos `delta` em ordem (data, id)."""
    return select(
        *rows.c,
        func.sum(rows.c.delta)
        .over(order_by=(rows.c.event_date, rows.c.id))
        .label("balance_after"),
    ).subquery()


def _page_with_balance(
    simulation_id: int,
    player_id: int,
    chosen: StatementFilter,
    offset: int,
    limit: int,
    as_of_id: int | None,
) -> Select:
    """
    Uma página das linhas do extrato (ver `_grouped`), da mais nova à mais antiga, com o saldo.

    O saldo é a soma corrida dos `delta` das linhas agrupadas em ordem (data, id), antes de
    qualquer filtro: cada saldo é o anterior mais o valor da linha, no fim de cada mês e na linha
    do topo ele é o caixa real, e com filtro ligado a linha traz o saldo do grupo dela no extrato
    inteiro.
    """
    if chosen == StatementFilter():
        rows = _balance_after(_grouped(simulation_id, player_id, chosen, as_of_id))
        return (
            select(rows)
            .order_by(rows.c.event_date.desc(), rows.c.id.desc())
            .offset(offset)
            .limit(limit)
        )
    # A página é cortada sobre as linhas filtradas e só essas linhas buscam o saldo do extrato
    # inteiro pela chave: o join pela chave entre listas inteiras vira laço aninhado quadrático
    filtered = _grouped(simulation_id, player_id, chosen, as_of_id)
    cut = (
        select(filtered)
        .order_by(filtered.c.event_date.desc(), filtered.c.id.desc())
        .offset(offset)
        .limit(limit)
        .subquery()
    )
    everything = _balance_after(
        _grouped(simulation_id, player_id, StatementFilter(), as_of_id)
    )
    running = select(everything.c.key, everything.c.balance_after).subquery()
    return (
        select(*cut.c, running.c.balance_after)
        .select_from(cut.join(running, running.c.key == cut.c.key))
        .order_by(cut.c.event_date.desc(), cut.c.id.desc())
    )


class StatementRepository:
    @transactional
    def page(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        chosen: StatementFilter,
        offset: int,
        limit: int,
        as_of_id: int | None = None,
    ) -> StatementPageDTO:
        """
        Uma página das linhas que o filtro alcança, da mais nova à mais antiga.

        O corte `as_of_id` fixa o extrato no momento da primeira página: só contam os lançamentos
        de id até ele, nas linhas, no agrupamento, no saldo e no total. Sem corte, a página calcula
        o corte do momento (o maior id da carteira) e o devolve em `as_of_id`; carteira sem
        lançamento devolve nulo.

        O saldo de cada linha soma as linhas do extrato inteiro em ordem (data, id), antes de o
        filtro tirar qualquer uma (ver `_page_with_balance`). Os encargos diários do mês vêm somados.
        """
        if as_of_id is None:
            as_of_id = session.execute(
                select(func.max(EventCashflow.id)).where(
                    EventCashflow.simulation_id == simulation_id,
                    EventCashflow.player_id == player_id,
                )
            ).scalar_one()
        page = session.execute(
            _page_with_balance(
                simulation_id, player_id, chosen, offset, limit, as_of_id
            )
        ).all()
        rows = _grouped(simulation_id, player_id, chosen, as_of_id)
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
                    derivative_code=row.derivative_code,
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
            as_of_id=as_of_id,
        )

    @transactional
    def summary(
        self,
        session: Session,
        simulation_id: int,
        player_id: int,
        chosen: StatementFilter,
    ) -> StatementSummaryDTO:
        """Quanto as linhas filtradas puseram e tiraram do caixa, e quantas são."""
        rows = _grouped(simulation_id, player_id, chosen)
        delta = rows.c.delta
        inflow, outflow, count = session.execute(
            select(
                func.sum(case((delta > 0, delta), else_=Decimal(0))),
                func.sum(case((delta < 0, -delta), else_=Decimal(0))),
                func.count(),
            ).select_from(rows)
        ).one()
        everything = _grouped(simulation_id, player_id, StatementFilter())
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
        self, session: Session, simulation_id: int, player_id: int
    ) -> StatementFacetsDTO:
        """Quantas linhas cada tipo e cada ativo têm no extrato da carteira, sem filtro."""
        rows = _grouped(simulation_id, player_id, StatementFilter())
        by_type = session.execute(
            select(rows.c.event_type, func.count()).group_by(rows.c.event_type)
        ).all()
        # Os ativos vêm antes dos contratos, cada lista em ordem alfabética
        by_asset = [
            pair
            for column in (rows.c.ticker, rows.c.derivative_code)
            for pair in session.execute(
                select(column, func.count())
                .where(column.is_not(None))
                .group_by(column)
                .order_by(column)
            ).all()
        ]
        without_asset, first, last = session.execute(
            select(
                func.count().filter(_without_asset(rows)),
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
