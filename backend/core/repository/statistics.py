from collections import defaultdict
from dataclasses import fields
from datetime import date
from decimal import Decimal
from typing import cast
from uuid import UUID

from sqlalchemy import and_, func, or_, select, tuple_
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.orm import Session

from backend.core.daily_stats import DailyPoint, DailyStats, MonthClose
from backend.core.decorators.transactional_method import transactional
from backend.core.dto.events.credit import CreditEventDTO, CreditHistoryDTO, LoanDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.dto.player_history import PlayerHistoryDTO
from backend.core.dto.return_flows import ReturnFlowsDTO
from backend.core.enum import (
    CashflowEventType,
    EquityEventType,
    FixedIncomeEventType,
    PlayerKind,
)
from backend.core.models.models import (
    EventCashflow,
    EventCredit,
    EventEquity,
    EventFixedIncome,
    Loans,
    PlayerDailyStats,
    Players,
    Simulations,
    Snapshots,
    Stock,
    Users,
)
from backend.core.repository.credit import credit_event_dto, loan_dto
from backend.core.repository.player_nickname import HAS_NICKNAME, PLAYER_NICKNAME
from backend.core.repository.simulation import decode_settings

# Jogador numa simulação: o nickname é único entre os usuários
type PlayerKey = tuple[int, str]


# As colunas na ordem dos campos de cada tipo, para montar a linha por posição
_STATS_COLUMNS = [getattr(PlayerDailyStats, f.name) for f in fields(DailyStats)]
_POINT_COLUMNS = [getattr(PlayerDailyStats, name) for name in DailyPoint._fields]
_CLOSE_COLUMNS = [getattr(PlayerDailyStats, name) for name in MonthClose._fields]


class StatisticsRepository:
    @transactional
    def get_players_history(
        self, session: Session, simulation_ids: list[int]
    ) -> list[PlayerHistoryDTO]:
        return self._players_history(session, simulation_ids)

    @transactional
    def get_players_last(
        self, session: Session, simulation_id: int, until: dict[int, date]
    ) -> list[PlayerHistoryDTO]:
        """
        Cada jogador da partida com um ponto só: o último snapshot (ou, para quem está em
        `until` por id, o último até o dia dele) e o estado diário desse dia.
        """
        return self._players_history(session, [simulation_id], until=until)

    def _players_history(
        self,
        session: Session,
        simulation_ids: list[int],
        until: dict[int, date] | None = None,
    ) -> list[PlayerHistoryDTO]:
        # As leituras em massa passam pela conexão: as linhas chegam sem o ORM
        connection = session.connection()
        # O capital inicial de cada jogador vem da carteira dele (nunca do formulário),
        # garantindo métricas consistentes ao continuar/carregar simulações.
        players = connection.execute(
            select(
                Players.simulation_id,
                Players.id,
                Players.starting_cash,
                Players.color,
                Players.team,
                PLAYER_NICKNAME.label("nickname"),
                Players.kind,
                Simulations.name,
                Simulations.rules,
            )
            .outerjoin(Users, Users.id == Players.user_id)
            .join(Simulations, Simulations.id == Players.simulation_id)
            .where(HAS_NICKNAME, Players.simulation_id.in_(simulation_ids))
        ).all()
        snapshot_query = select(
            Snapshots.simulation_id,
            Snapshots.player_id,
            Snapshots.snapshot_date,
            Snapshots.total_equity,
            Snapshots.total_fixed,
            Snapshots.total_cash,
            Snapshots.total_networth,
            Snapshots.total_contribution,
            Snapshots.total_debt,
            Snapshots.margin_loan,
            Snapshots.short_value,
            Snapshots.derivative_value,
            Snapshots.derivative_guarantee,
            Snapshots.total_locked,
        ).where(Snapshots.simulation_id.in_(simulation_ids))
        if until is None:
            snapshot_query = snapshot_query.order_by(
                Snapshots.simulation_id, Snapshots.player_id, Snapshots.snapshot_date
            )
        else:
            snapshot_query = (
                snapshot_query.where(
                    or_(
                        Snapshots.player_id.not_in(list(until)),
                        *(
                            and_(
                                Snapshots.player_id == player_id,
                                Snapshots.snapshot_date <= day,
                            )
                            for player_id, day in until.items()
                        ),
                    )
                )
                .ext(distinct_on(Snapshots.simulation_id, Snapshots.player_id))
                .order_by(
                    Snapshots.simulation_id,
                    Snapshots.player_id,
                    Snapshots.snapshot_date.desc(),
                )
            )
        snapshots = connection.execute(snapshot_query).all()

        # Agrupa os snapshots por jogador em cada simulação, preservando a ordem de data
        grouped: dict[tuple[int, int], list[PatrimonialHistoryDTO]] = defaultdict(list)
        for (
            sim_id,
            player_id,
            day,
            equity,
            fixed,
            cash,
            networth,
            contribution,
            debt,
            margin_loan,
            short_value,
            derivative_value,
            derivative_guarantee,
            locked,
        ) in snapshots:
            grouped[(sim_id, player_id)].append(
                PatrimonialHistoryDTO(
                    snapshot_date=day,
                    total_equity=equity,
                    total_fixed=fixed,
                    total_cash=cash,
                    total_networth=networth,
                    total_contribution=contribution,
                    total_debt=debt,
                    margin_loan=margin_loan,
                    short_value=short_value,
                    derivative_value=derivative_value,
                    derivative_guarantee=derivative_guarantee,
                    total_locked=locked,
                )
            )

        # A linha completa do estado diário vem só do último dia de cada jogador
        stats = {
            (row.simulation_id, row.player_id): DailyStats.from_row(row)
            for row in connection.execute(
                select(
                    PlayerDailyStats.simulation_id,
                    PlayerDailyStats.player_id,
                    *_STATS_COLUMNS,
                ).where(
                    tuple_(
                        PlayerDailyStats.simulation_id,
                        PlayerDailyStats.player_id,
                        PlayerDailyStats.day,
                    ).in_(
                        [
                            (*key, history[-1].snapshot_date)
                            for key, history in grouped.items()
                        ]
                    )
                )
            )
        }

        info = {(p.simulation_id, p.id): p for p in players}
        settings = {p.simulation_id: decode_settings(p.name, p.rules) for p in players}
        return [
            PlayerHistoryDTO(
                player_nickname=info[key].nickname,
                color=info[key].color,
                team=info[key].team,
                is_bot=info[key].kind == PlayerKind.BOT.value,
                simulation_id=key[0],
                simulation_name=info[key].name,
                starting_cash=info[key].starting_cash,
                goal_net_worth=settings[key[0]].goal_net_worth,
                history=history,
                stats=stats[key],
            )
            for key, history in grouped.items()
        ]

    @transactional
    def get_players_daily(
        self, session: Session, simulation_ids: list[int]
    ) -> dict[PlayerKey, list[DailyPoint]]:
        """A série diária das curvas de cada jogador, um ponto por snapshot e em ordem de data."""
        daily: dict[PlayerKey, list[DailyPoint]] = defaultdict(list)
        rows = (
            session.connection()
            .execute(
                select(PlayerDailyStats.simulation_id, PLAYER_NICKNAME, *_POINT_COLUMNS)
                .join(Players, Players.id == PlayerDailyStats.player_id)
                .outerjoin(Users, Users.id == Players.user_id)
                .where(HAS_NICKNAME, PlayerDailyStats.simulation_id.in_(simulation_ids))
                .order_by(
                    PlayerDailyStats.simulation_id,
                    PlayerDailyStats.player_id,
                    PlayerDailyStats.day,
                )
            )
            .all()
        )
        for row in rows:
            daily[(row[0], row[1])].append(DailyPoint._make(row[2:]))
        return daily

    @transactional
    def get_players_month_closes(
        self, session: Session, simulation_ids: list[int]
    ) -> dict[PlayerKey, list[MonthClose]]:
        """A última linha de cada mês civil de cada jogador, em ordem de mês."""
        month = func.date_trunc("month", PlayerDailyStats.day)
        rows = (
            session.connection()
            .execute(
                select(PlayerDailyStats.simulation_id, PLAYER_NICKNAME, *_CLOSE_COLUMNS)
                .join(Players, Players.id == PlayerDailyStats.player_id)
                .outerjoin(Users, Users.id == Players.user_id)
                .where(HAS_NICKNAME, PlayerDailyStats.simulation_id.in_(simulation_ids))
                .ext(
                    distinct_on(
                        PlayerDailyStats.simulation_id,
                        PlayerDailyStats.player_id,
                        month,
                    )
                )
                .order_by(
                    PlayerDailyStats.simulation_id,
                    PlayerDailyStats.player_id,
                    month,
                    PlayerDailyStats.day.desc(),
                )
            )
            .all()
        )
        closes: dict[PlayerKey, list[MonthClose]] = defaultdict(list)
        for row in rows:
            closes[(row[0], row[1])].append(MonthClose._make(row[2:]))
        return closes

    @transactional
    def get_players_stats_on(
        self, session: Session, days: dict[PlayerKey, date]
    ) -> dict[PlayerKey, DailyStats]:
        """O estado diário completo de cada jogador no dia pedido para ele."""
        if not days:
            return {}
        rows = session.connection().execute(
            select(
                PlayerDailyStats.simulation_id,
                PLAYER_NICKNAME.label("nickname"),
                *_STATS_COLUMNS,
            )
            .join(Players, Players.id == PlayerDailyStats.player_id)
            .outerjoin(Users, Users.id == Players.user_id)
            .where(
                HAS_NICKNAME,
                tuple_(PlayerDailyStats.simulation_id, PlayerDailyStats.day).in_(
                    {(simulation_id, day) for (simulation_id, _), day in days.items()}
                ),
            )
        )
        # O filtro traz também os colegas que têm linha nesses dias: ficam os pedidos
        return {
            key: DailyStats.from_row(row)
            for row in rows
            if days.get(key := (row.simulation_id, row.nickname)) == row.day
        }

    @transactional
    def get_players_trades(
        self, session: Session, simulation_ids: list[int]
    ) -> dict[PlayerKey, list[EquityEventDTO]]:
        """Execuções de renda variável de cada jogador, em ordem de data."""
        rows = session.execute(
            select(EventEquity, Stock.ticker, PLAYER_NICKNAME)
            .join(Stock, Stock.id == EventEquity.stock_id)
            .join(Players, Players.id == EventEquity.player_id)
            .outerjoin(Users, Users.id == Players.user_id)
            .where(HAS_NICKNAME, EventEquity.simulation_id.in_(simulation_ids))
            .order_by(EventEquity.event_date, EventEquity.id)
        ).all()

        trades: dict[PlayerKey, list[EquityEventDTO]] = defaultdict(list)
        for event, ticker, nickname in rows:
            trades[(event.simulation_id, nickname)].append(
                EquityEventDTO(
                    simulation_id=event.simulation_id,
                    player_id=event.player_id,
                    event_date=event.event_date,
                    ticker=ticker,
                    event_type=EquityEventType(event.event_type),
                    quantity=event.quantity,
                    price=event.price,
                    impact_factor=event.impact_factor,
                )
            )
        return trades

    @transactional
    def get_players_unexpected(
        self, session: Session, simulation_ids: list[int]
    ) -> dict[PlayerKey, dict[str, int]]:
        """Quantos imprevistos de cada tipo (chave do evento) cada jogador sofreu."""
        rows = session.execute(
            select(
                EventCashflow.simulation_id,
                PLAYER_NICKNAME,
                EventCashflow.life_event,
                func.count(),
            )
            .join(Players, Players.id == EventCashflow.player_id)
            .outerjoin(Users, Users.id == Players.user_id)
            .where(
                HAS_NICKNAME,
                EventCashflow.simulation_id.in_(simulation_ids),
                EventCashflow.event_type == CashflowEventType.UNEXPECTED_EXPENSE.value,
            )
            .group_by(
                EventCashflow.simulation_id,
                PLAYER_NICKNAME,
                EventCashflow.life_event,
            )
        ).all()
        counts: dict[PlayerKey, dict[str, int]] = defaultdict(dict)
        for simulation_id, nickname, key, total in rows:
            # O imprevisto sempre guarda o tipo na coluna `life_event`
            counts[(simulation_id, nickname)][cast(str, key)] = total
        return counts

    @transactional
    def get_players_tax(
        self, session: Session, simulation_ids: list[int]
    ) -> dict[PlayerKey, Decimal]:
        """IR da renda variável que já saiu do caixa de cada jogador."""
        rows = session.execute(
            select(
                EventCashflow.simulation_id,
                PLAYER_NICKNAME,
                func.sum(EventCashflow.amount),
            )
            .join(Players, Players.id == EventCashflow.player_id)
            .outerjoin(Users, Users.id == Players.user_id)
            .where(
                HAS_NICKNAME,
                EventCashflow.simulation_id.in_(simulation_ids),
                EventCashflow.event_type == CashflowEventType.TAX.value,
            )
            .group_by(EventCashflow.simulation_id, PLAYER_NICKNAME)
        ).all()
        return {
            (simulation_id, nickname): total for simulation_id, nickname, total in rows
        }

    @transactional
    def get_players_credit(
        self, session: Session, simulation_ids: list[int]
    ) -> dict[PlayerKey, CreditHistoryDTO]:
        """Os empréstimos e os eventos de crédito de cada jogador, na ordem em que aconteceram."""
        loan_rows = session.execute(
            select(Loans, PLAYER_NICKNAME)
            .join(Players, Players.id == Loans.player_id)
            .outerjoin(Users, Users.id == Players.user_id)
            .where(HAS_NICKNAME, Loans.simulation_id.in_(simulation_ids))
        ).all()
        loans: dict[PlayerKey, dict[UUID, LoanDTO]] = defaultdict(dict)
        for loan, nickname in loan_rows:
            loans[(loan.simulation_id, nickname)][loan.id] = loan_dto(loan)
        rows = session.execute(
            select(EventCredit, PLAYER_NICKNAME)
            .join(Players, Players.id == EventCredit.player_id)
            .outerjoin(Users, Users.id == Players.user_id)
            .where(HAS_NICKNAME, EventCredit.simulation_id.in_(simulation_ids))
            .order_by(EventCredit.id)
        ).all()
        events: dict[PlayerKey, list[CreditEventDTO]] = defaultdict(list)
        for row, nickname in rows:
            events[(row.simulation_id, nickname)].append(credit_event_dto(row))
        return {
            key: CreditHistoryDTO(loans=loans[key], events=events[key])
            for key in events
        }

    @transactional
    def get_players_return_flows(
        self, session: Session, simulation_ids: list[int]
    ) -> dict[PlayerKey, ReturnFlowsDTO]:
        """
        Os totais do caixa e da renda fixa de cada jogador até o último snapshot dele:
        o mesmo recorte do patrimônio com que o retorno é medido.
        """
        last_snapshot = (
            select(func.max(Snapshots.snapshot_date))
            .where(
                Snapshots.simulation_id == EventCashflow.simulation_id,
                Snapshots.player_id == EventCashflow.player_id,
            )
            .scalar_subquery()
        )
        cashflow_rows = session.execute(
            select(
                EventCashflow.simulation_id,
                PLAYER_NICKNAME,
                EventCashflow.event_type,
                func.sum(EventCashflow.amount),
            )
            .join(Players, Players.id == EventCashflow.player_id)
            .outerjoin(Users, Users.id == Players.user_id)
            .where(
                HAS_NICKNAME,
                EventCashflow.simulation_id.in_(simulation_ids),
                EventCashflow.event_date <= last_snapshot,
                EventCashflow.event_type.in_([t.value for t in _CASHFLOW_FLOW_FIELDS]),
            )
            .group_by(
                EventCashflow.simulation_id, PLAYER_NICKNAME, EventCashflow.event_type
            )
        ).all()

        fixed_snapshot = (
            select(func.max(Snapshots.snapshot_date))
            .where(
                Snapshots.simulation_id == EventFixedIncome.simulation_id,
                Snapshots.player_id == EventFixedIncome.player_id,
            )
            .scalar_subquery()
        )
        fixed_rows = session.execute(
            select(
                EventFixedIncome.simulation_id,
                PLAYER_NICKNAME,
                EventFixedIncome.event_type,
                func.sum(EventFixedIncome.amount),
                func.sum(EventFixedIncome.tax_withheld),
            )
            .join(Players, Players.id == EventFixedIncome.player_id)
            .outerjoin(Users, Users.id == Players.user_id)
            .where(
                HAS_NICKNAME,
                EventFixedIncome.simulation_id.in_(simulation_ids),
                EventFixedIncome.event_date <= fixed_snapshot,
            )
            .group_by(
                EventFixedIncome.simulation_id,
                PLAYER_NICKNAME,
                EventFixedIncome.event_type,
            )
        ).all()

        totals: dict[PlayerKey, dict[str, Decimal]] = defaultdict(
            lambda: defaultdict(Decimal)
        )
        for simulation_id, nickname, event_type, amount in cashflow_rows:
            field = _CASHFLOW_FLOW_FIELDS[CashflowEventType(event_type)]
            totals[(simulation_id, nickname)][field] += amount
        for simulation_id, nickname, event_type, amount, withheld in fixed_rows:
            key = (simulation_id, nickname)
            kind = FixedIncomeEventType(event_type)
            if kind is FixedIncomeEventType.BUY:
                totals[key]["fixed_bought"] += amount
            # O título de banco quebrado segue no patrimônio até o pagamento, que entra
            # como resgate
            elif kind is not FixedIncomeEventType.LIQUIDATION:
                totals[key]["fixed_redeemed"] += amount
                totals[key]["fixed_tax_withheld"] += withheld
        return {key: ReturnFlowsDTO(**fields) for key, fields in totals.items()}


# Cada tipo de caixa que explica o retorno e o campo do total em que ele soma
_CASHFLOW_FLOW_FIELDS: dict[CashflowEventType, str] = {
    CashflowEventType.DIVIDEND: "dividends",
    CashflowEventType.OVERDRAFT_INTEREST: "overdraft_interest",
    CashflowEventType.LOAN_PROCEEDS: "loan_proceeds",
    CashflowEventType.LOAN_PAYMENT: "loan_payment",
    CashflowEventType.PAYROLL_PAYMENT: "loan_payment",
    CashflowEventType.CAMPAIGN_CONTRIBUTION: "campaign",
    CashflowEventType.CAMPAIGN_DONATION: "campaign",
    CashflowEventType.CAMPAIGN_ACTION: "campaign",
    CashflowEventType.OPTION_SELL: "derivative_received",
    CashflowEventType.OPTION_EXPIRY_RECEIVED: "derivative_received",
    CashflowEventType.FUTURE_GAIN: "derivative_received",
    CashflowEventType.OPTION_BUY: "derivative_paid",
    CashflowEventType.OPTION_BUY_FORCED: "derivative_paid",
    CashflowEventType.OPTION_EXPIRY_PAID: "derivative_paid",
    CashflowEventType.FUTURE_LOSS: "derivative_paid",
}
