from collections import defaultdict
from datetime import date
from decimal import Decimal

from sqlalchemy import Case, and_, case, func, select
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.daily_equity_flow import DailyEquityFlowDTO
from backend.core.dto.events.base_event import BaseEventDTO
from backend.core.dto.events.cashflow import CashflowEventDTO, ProfessionDetailDTO
from backend.core.dto.events.credit import CreditEventDTO, LoanDTO
from backend.core.dto.events.derivative import DerivativeEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.events.fixed_income import FixedIncomeEventDTO
from backend.core.dto.events.strategy import StrategyEventDTO
from backend.core.dto.real_estate import PropertyDetailDTO
from backend.core.enum import (
    CASHFLOW_TYPES_WITH_LIFE_EVENT,
    CASHFLOW_TYPES_WITH_PROFESSION,
    CASHFLOW_TYPES_WITH_PROFESSION_ACTION,
    PLAYER_KINDS_WITH_COLOR,
    AssetClass,
    CashflowEventType,
    DerivativeEventType,
    EquityEventType,
    FutureContract,
    OptionKind,
)
from backend.core.models.models import (
    EventCashflow,
    EventCredit,
    EventDerivative,
    EventEquity,
    EventFixedIncome,
    GovernmentEvent,
    Loans,
    Players,
    RealEstateProperties,
    Stock,
    StrategyLog,
)
from backend.core.repository.copy_rows import copy_rows
from backend.core.repository.stock_scope import outside_ventures
from backend.core.repository.stock_scope import stock_ids as resolve_stock_ids
from backend.core.repository.strategy import log_rows


def _key_in(event: CashflowEventDTO, types: frozenset[CashflowEventType]) -> str | None:
    """A chave do evento, só na coluna do tipo que a guarda."""
    return event.life_event_key if event.event_type in types else None


class EventRepository:
    @transactional
    def insert_many(self, session: Session, events: list[BaseEventDTO]) -> None:
        if not events:
            return

        buckets = defaultdict(list)

        for event in events:
            buckets[type(event)].append(event)

        # Uma consulta por lote resolve o ativo de todas as famílias que citam um
        stock_ids = resolve_stock_ids(
            session,
            {
                (event.simulation_id, event.ticker)
                for event in events
                if isinstance(
                    event,
                    CashflowEventDTO
                    | EquityEventDTO
                    | StrategyEventDTO
                    | DerivativeEventDTO,
                )
                and event.ticker
            },
        )

        if CashflowEventDTO in buckets:
            self._insert_cashflows(session, buckets[CashflowEventDTO], stock_ids)

        if EquityEventDTO in buckets:
            self._insert_equities(session, buckets[EquityEventDTO], stock_ids)

        if FixedIncomeEventDTO in buckets:
            self._insert_fixed_income(session, buckets[FixedIncomeEventDTO])

        # O empréstimo entra antes dos eventos dele, que apontam para a linha
        if LoanDTO in buckets:
            self._insert_loans(session, buckets[LoanDTO])

        if CreditEventDTO in buckets:
            self._insert_credit(session, buckets[CreditEventDTO])

        if StrategyEventDTO in buckets:
            self._insert_strategy(session, buckets[StrategyEventDTO], stock_ids)

        if DerivativeEventDTO in buckets:
            self._insert_derivatives(session, buckets[DerivativeEventDTO], stock_ids)

    @transactional
    def get_held_reserves(
        self, session: Session, simulation_id: int
    ) -> list[CashflowEventDTO]:
        """
        A devolução que falta a cada reserva de ordem gravada na partida, por jogador e
        ativo, datada do dia do último lançamento de reserva. A diferença só de centavos,
        do arredondamento das execuções parciais, não tem papéis e fica de fora.
        """
        reserve = EventCashflow.event_type == CashflowEventType.ORDER_RESERVE.value
        amount = func.sum(
            case((reserve, EventCashflow.amount), else_=-EventCashflow.amount)
        )
        quantity = func.sum(
            case((reserve, EventCashflow.quantity), else_=-EventCashflow.quantity)
        )
        rows = session.execute(
            select(
                EventCashflow.player_id,
                Stock.ticker,
                amount,
                quantity,
                func.max(EventCashflow.event_date),
            )
            .join(Stock, Stock.id == EventCashflow.stock_id)
            .where(
                EventCashflow.simulation_id == simulation_id,
                EventCashflow.event_type.in_(
                    [
                        CashflowEventType.ORDER_RESERVE.value,
                        CashflowEventType.ORDER_RESERVE_REFUND.value,
                    ]
                ),
            )
            .group_by(EventCashflow.player_id, Stock.ticker)
            .having(amount > 0, quantity > 0)
        ).all()
        return [
            CashflowEventDTO(
                simulation_id=simulation_id,
                player_id=player_id,
                event_type=CashflowEventType.ORDER_RESERVE_REFUND,
                amount=held,
                event_date=day,
                ticker=ticker,
                quantity=shares,
            )
            for player_id, ticker, held, shares, day in rows
        ]

    @transactional
    def get_cashflow_events(
        self, session: Session, simulation_id: int, player_id: int
    ) -> list[CashflowEventDTO]:
        """Os eventos de caixa da carteira na ordem em que aconteceram."""
        rows = session.execute(
            select(EventCashflow, Stock.ticker, RealEstateProperties.name)
            .outerjoin(Stock, Stock.id == EventCashflow.stock_id)
            .outerjoin(
                RealEstateProperties,
                and_(
                    RealEstateProperties.simulation_id == EventCashflow.simulation_id,
                    RealEstateProperties.id == EventCashflow.property_id,
                ),
            )
            .where(
                EventCashflow.simulation_id == simulation_id,
                EventCashflow.player_id == player_id,
            )
            .order_by(EventCashflow.event_date, EventCashflow.id)
        ).all()
        return [
            CashflowEventDTO(
                simulation_id=row.simulation_id,
                player_id=row.player_id,
                event_type=CashflowEventType(row.event_type),
                amount=row.amount,
                event_date=row.event_date,
                life_event_key=row.life_event_key,
                ticker=ticker,
                derivative_code=row.derivative_code,
                quantity=row.quantity,
                covered_type=CashflowEventType(row.covered_type)
                if row.covered_type
                else None,
                property_detail=PropertyDetailDTO(
                    id=row.property_id,
                    name=property_name,
                    rent=row.property_rent,
                    igpm_rate=row.igpm_rate,
                )
                if row.property_id is not None
                else None,
                profession_detail=ProfessionDetailDTO(
                    sold_share=row.sold_share,
                    price_deviation=row.price_deviation,
                    locked_dollar=row.locked_dollar,
                    spot_dollar=row.spot_dollar,
                    commission_capped=row.commission_capped,
                )
                if row.profession_action is not None
                or row.commission_capped is not None
                else None,
            )
            for row, ticker, property_name in rows
        ]

    @transactional
    def get_derivative_events(
        self, session: Session, simulation_id: int, player_id: int
    ) -> list[DerivativeEventDTO]:
        """Os eventos de opções e futuros da carteira na ordem em que aconteceram."""
        rows = session.execute(
            select(EventDerivative, Stock.ticker)
            .outerjoin(Stock, Stock.id == EventDerivative.stock_id)
            .where(
                EventDerivative.simulation_id == simulation_id,
                EventDerivative.player_id == player_id,
            )
            .order_by(EventDerivative.event_date, EventDerivative.id)
        ).all()
        return [
            DerivativeEventDTO(
                simulation_id=row.simulation_id,
                player_id=row.player_id,
                event_date=row.event_date,
                event_type=DerivativeEventType(row.event_type),
                ticker=ticker,
                option_kind=OptionKind(row.option_kind) if row.option_kind else None,
                contract=FutureContract(row.contract) if row.contract else None,
                expiry=row.expiry,
                strike=row.strike,
                code=row.code,
                quantity=row.quantity,
                covered=row.covered,
                cost=row.cost,
                mark=row.mark,
                guarantee=row.guarantee,
                shortfall=row.shortfall,
                price=row.price,
                result=row.result,
            )
            for row, ticker in rows
        ]

    @transactional
    def get_last_event_date(self, session: Session, simulation_id: int) -> date | None:
        """Data do evento mais recente da simulação, em qualquer tabela de evento."""
        dates = [
            session.execute(
                select(func.max(model.event_date)).where(
                    model.simulation_id == simulation_id
                )
            ).scalar_one_or_none()
            for model in (
                EventCashflow,
                EventEquity,
                EventFixedIncome,
                EventCredit,
                EventDerivative,
                GovernmentEvent,
            )
        ]
        return max((d for d in dates if d is not None), default=None)

    @transactional
    def get_daily_equity_flow(
        self,
        session: Session,
        simulation_id: int,
        since: date | None = None,
        ticker: str | None = None,
    ) -> list[DailyEquityFlowDTO]:
        """
        Quantidade líquida (compras - vendas) por ativo e dia, a partir de `since`.
        Desdobramento e venda de fração são ajustes da empresa, não pressão de mercado.
        Cota de gestora fica de fora: o preço dela nasce do livro de ofertas.
        """
        quantity = func.sum(
            Case(
                (
                    EventEquity.event_type == EquityEventType.BUY.value,
                    EventEquity.quantity,
                ),
                (
                    EventEquity.event_type == EquityEventType.SELL.value,
                    -EventEquity.quantity,
                ),
                else_=0,
            )
        )
        stmt = (
            select(Stock.ticker, EventEquity.event_date, quantity)
            .join(Stock, Stock.id == EventEquity.stock_id)
            .where(EventEquity.simulation_id == simulation_id)
            .where(outside_ventures())
            .group_by(Stock.ticker, EventEquity.event_date)
            .order_by(EventEquity.event_date)
        )
        if since is not None:
            stmt = stmt.where(EventEquity.event_date >= since)
        if ticker is not None:
            stmt = stmt.where(Stock.ticker == ticker)

        return [
            DailyEquityFlowDTO(ticker=t, flow_date=d, quantity=q)
            for t, d, q in session.execute(stmt).all()
            if q != 0
        ]

    @transactional
    def get_traded_volume(
        self, session: Session, simulation_id: int, start: date, end: date
    ) -> Decimal:
        """
        O volume negociado em [start, end): quantidade vezes preço das compras e vendas
        de ações, FIIs, ETFs e BDRs dos jogadores e dos bots. Cripto, cota de gestora e os
        jogadores gestora e Fundo Soberano ficam de fora, assim como
        desdobramento, fração, integralização e fusão.
        """
        volume = session.scalar(
            select(func.coalesce(func.sum(EventEquity.quantity * EventEquity.price), 0))
            .join(Stock, Stock.id == EventEquity.stock_id)
            .join(Players, Players.id == EventEquity.player_id)
            .where(
                EventEquity.simulation_id == simulation_id,
                EventEquity.event_type.in_(
                    [EquityEventType.BUY.value, EquityEventType.SELL.value]
                ),
                EventEquity.event_date >= start,
                EventEquity.event_date < end,
                Players.kind.in_([kind.value for kind in PLAYER_KINDS_WITH_COLOR]),
                Stock.asset_class.in_(
                    [
                        AssetClass.STOCK.value,
                        AssetClass.FII.value,
                        AssetClass.ETF.value,
                        AssetClass.BDR.value,
                    ]
                ),
            )
        )
        return Decimal(volume or 0)

    def _insert_cashflows(
        self,
        session: Session,
        cashflow_events: list[CashflowEventDTO],
        stock_ids: dict[tuple[int, str], int],
    ) -> None:
        copy_rows(
            session,
            EventCashflow,
            [
                {
                    "simulation_id": e.simulation_id,
                    "player_id": e.player_id,
                    "event_type": e.event_type.value,
                    "amount": e.amount,
                    "event_date": e.event_date,
                    "life_event": _key_in(e, CASHFLOW_TYPES_WITH_LIFE_EVENT),
                    "profession": _key_in(e, CASHFLOW_TYPES_WITH_PROFESSION),
                    "profession_action": _key_in(
                        e, CASHFLOW_TYPES_WITH_PROFESSION_ACTION
                    ),
                    "stock_id": stock_ids[e.simulation_id, e.ticker]
                    if e.ticker
                    else None,
                    "derivative_code": e.derivative_code,
                    "quantity": e.quantity,
                    "covered_type": e.covered_type.value if e.covered_type else None,
                    "property_id": e.property_detail.id if e.property_detail else None,
                    "property_rent": e.property_detail.rent
                    if e.property_detail
                    else None,
                    "igpm_rate": e.property_detail.igpm_rate
                    if e.property_detail
                    else None,
                    "sold_share": e.profession_detail.sold_share
                    if e.profession_detail
                    else None,
                    "price_deviation": e.profession_detail.price_deviation
                    if e.profession_detail
                    else None,
                    "locked_dollar": e.profession_detail.locked_dollar
                    if e.profession_detail
                    else None,
                    "spot_dollar": e.profession_detail.spot_dollar
                    if e.profession_detail
                    else None,
                    "commission_capped": e.profession_detail.commission_capped
                    if e.profession_detail
                    else None,
                }
                for e in cashflow_events
            ],
        )

    def _insert_equities(
        self,
        session: Session,
        equity_events: list[EquityEventDTO],
        stock_ids: dict[tuple[int, str], int],
    ) -> None:
        copy_rows(
            session,
            EventEquity,
            [
                {
                    "simulation_id": e.simulation_id,
                    "player_id": e.player_id,
                    "stock_id": stock_ids[e.simulation_id, e.ticker],
                    "event_type": e.event_type.value,
                    "quantity": e.quantity,
                    "price": e.price,
                    "event_date": e.event_date,
                    "impact_factor": e.impact_factor,
                    "order_type": None if e.order_type is None else e.order_type.value,
                }
                for e in equity_events
            ],
        )

    def _insert_fixed_income(
        self, session: Session, fixed_income_events: list[FixedIncomeEventDTO]
    ) -> None:
        copy_rows(
            session,
            EventFixedIncome,
            [
                {
                    "simulation_id": e.simulation_id,
                    "player_id": e.player_id,
                    "asset_id": e.asset_id,
                    "event_type": e.event_type.value,
                    "amount": e.amount,
                    "tax_withheld": e.tax_withheld,
                    "fx_rate": e.fx_rate,
                    "event_date": e.event_date,
                }
                for e in fixed_income_events
            ],
        )

    def _insert_strategy(
        self,
        session: Session,
        strategy_events: list[StrategyEventDTO],
        stock_ids: dict[tuple[int, str], int],
    ) -> None:
        copy_rows(session, StrategyLog, log_rows(strategy_events, stock_ids))

    def _insert_loans(self, session: Session, loans: list[LoanDTO]) -> None:
        copy_rows(
            session,
            Loans,
            [
                {
                    "id": e.loan_id,
                    "simulation_id": e.simulation_id,
                    "player_id": e.player_id,
                    "kind": e.kind.value,
                    "annual_rate": e.annual_rate,
                    "term_months": e.term_months,
                    "grade": e.grade.value if e.grade else None,
                    "contracted_on": e.event_date,
                    "principal": e.principal,
                }
                for e in loans
            ],
        )

    def _insert_credit(
        self, session: Session, credit_events: list[CreditEventDTO]
    ) -> None:
        copy_rows(
            session,
            EventCredit,
            [
                {
                    "simulation_id": e.simulation_id,
                    "player_id": e.player_id,
                    "loan_id": e.loan_id,
                    "event_type": e.event_type.value,
                    "amount": e.amount,
                    "installment_number": e.installment_number,
                    "prepayment_mode": e.prepayment_mode.value
                    if e.prepayment_mode
                    else None,
                    "event_date": e.event_date,
                }
                for e in credit_events
            ],
        )

    def _insert_derivatives(
        self,
        session: Session,
        derivative_events: list[DerivativeEventDTO],
        stock_ids: dict[tuple[int, str], int],
    ) -> None:
        copy_rows(
            session,
            EventDerivative,
            [
                {
                    "simulation_id": e.simulation_id,
                    "player_id": e.player_id,
                    "stock_id": stock_ids[e.simulation_id, e.ticker]
                    if e.ticker
                    else None,
                    "event_type": e.event_type.value,
                    "option_kind": e.option_kind.value if e.option_kind else None,
                    "contract": e.contract.value if e.contract else None,
                    "expiry": e.expiry,
                    "strike": e.strike,
                    "code": e.code,
                    "quantity": e.quantity,
                    "covered": e.covered,
                    "cost": e.cost,
                    "mark": e.mark,
                    "guarantee": e.guarantee,
                    "shortfall": e.shortfall,
                    "price": e.price,
                    "result": e.result,
                    "event_date": e.event_date,
                }
                for e in derivative_events
            ],
        )
