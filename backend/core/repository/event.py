from collections import defaultdict
from datetime import date
from decimal import Decimal

from sqlalchemy import Case, func, select
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.daily_equity_flow import DailyEquityFlowDTO
from backend.core.dto.events.base_event import BaseEventDTO
from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.events.credit import CreditEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.events.fixed_income import FixedIncomeEventDTO
from backend.core.dto.events.strategy import StrategyEventDTO
from backend.core.dto.real_estate import PropertyDetailDTO
from backend.core.enum import (
    PLAYER_KINDS_WITH_COLOR,
    AssetClass,
    CashflowEventType,
    EquityEventType,
)
from backend.core.models.models import (
    EventCashflow,
    EventCredit,
    EventEquity,
    EventFixedIncome,
    GovernmentEvent,
    Players,
    Stock,
)
from backend.core.repository.strategy import log_models


class EventRepository:
    @transactional
    def insert_many(self, session: Session, events: list[BaseEventDTO]) -> None:
        if not events:
            return

        buckets = defaultdict(list)

        for event in events:
            buckets[type(event)].append(event)

        if CashflowEventDTO in buckets:
            self._insert_cashflows(session, buckets[CashflowEventDTO])

        if EquityEventDTO in buckets:
            self._insert_equities(session, buckets[EquityEventDTO])

        if FixedIncomeEventDTO in buckets:
            self._insert_fixed_income(session, buckets[FixedIncomeEventDTO])

        if CreditEventDTO in buckets:
            self._insert_credit(session, buckets[CreditEventDTO])

        if StrategyEventDTO in buckets:
            self._insert_strategy(session, buckets[StrategyEventDTO])

    @transactional
    def get_cashflow_events(
        self, session: Session, simulation_id: int, player_id: int
    ) -> list[CashflowEventDTO]:
        """Os eventos de caixa da carteira na ordem em que aconteceram."""
        rows = session.execute(
            select(EventCashflow, Stock.ticker)
            .outerjoin(Stock, Stock.id == EventCashflow.stock_id)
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
                created_at=row.created_at,
                life_event_key=row.life_event_key,
                ticker=ticker,
                quantity=row.quantity,
                covered_type=CashflowEventType(row.covered_type)
                if row.covered_type
                else None,
                property_detail=PropertyDetailDTO.model_validate(row.property_detail)
                if row.property_detail
                else None,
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
                (EventEquity.event_type == "BUY", EventEquity.quantity),
                (EventEquity.event_type == "SELL", -EventEquity.quantity),
                else_=0,
            )
        )
        stmt = (
            select(Stock.ticker, EventEquity.event_date, quantity)
            .join(Stock, Stock.id == EventEquity.stock_id)
            .where(EventEquity.simulation_id == simulation_id)
            .where(Stock.asset_class != AssetClass.FUND.value)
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
        self, session: Session, cashflow_events: list[CashflowEventDTO]
    ) -> None:
        tickers = {e.ticker for e in cashflow_events if e.ticker is not None}
        stock_map = {
            s.ticker: s.id
            for s in session.query(Stock).filter(Stock.ticker.in_(tickers)).all()
        }
        cashflow_models = [
            EventCashflow(
                simulation_id=e.simulation_id,
                player_id=e.player_id,
                event_type=e.event_type.value,
                amount=e.amount,
                event_date=e.event_date,
                created_at=e.created_at,
                life_event_key=e.life_event_key,
                stock_id=stock_map[e.ticker] if e.ticker is not None else None,
                quantity=e.quantity,
                covered_type=e.covered_type.value if e.covered_type else None,
                property_detail=e.property_detail.to_json()
                if e.property_detail
                else None,
            )
            for e in cashflow_events
        ]
        session.add_all(cashflow_models)

    def _insert_equities(
        self, session: Session, equity_events: list[EquityEventDTO]
    ) -> None:
        tickers = {e.ticker for e in equity_events}

        stocks = session.query(Stock).filter(Stock.ticker.in_(tickers)).all()
        stock_map = {s.ticker: s.id for s in stocks}

        equity_models = [
            EventEquity(
                simulation_id=e.simulation_id,
                player_id=e.player_id,
                stock_id=stock_map[e.ticker],
                event_type=e.event_type.value,
                quantity=e.quantity,
                price=e.price,
                event_date=e.event_date,
                created_at=e.created_at,
            )
            for e in equity_events
        ]
        session.add_all(equity_models)

    def _insert_fixed_income(
        self, session: Session, fixed_income_events: list[FixedIncomeEventDTO]
    ) -> None:
        fixed_income_models = [
            EventFixedIncome(
                simulation_id=e.simulation_id,
                player_id=e.player_id,
                asset_id=e.asset_id,
                event_type=e.event_type.value,
                amount=e.amount,
                tax_withheld=e.tax_withheld,
                fx_rate=e.fx_rate,
                event_date=e.event_date,
                created_at=e.created_at,
            )
            for e in fixed_income_events
        ]
        session.add_all(fixed_income_models)

    def _insert_strategy(
        self, session: Session, strategy_events: list[StrategyEventDTO]
    ) -> None:
        session.add_all(log_models(strategy_events))

    def _insert_credit(
        self, session: Session, credit_events: list[CreditEventDTO]
    ) -> None:
        session.add_all(
            EventCredit(
                simulation_id=e.simulation_id,
                player_id=e.player_id,
                loan_id=e.loan_id,
                event_type=e.event_type.value,
                amount=e.amount,
                installment_number=e.installment_number,
                annual_rate=e.annual_rate,
                term_months=e.term_months,
                grade=e.grade.value if e.grade else None,
                prepayment_mode=e.prepayment_mode.value if e.prepayment_mode else None,
                event_date=e.event_date,
                created_at=e.created_at,
            )
            for e in credit_events
        )
