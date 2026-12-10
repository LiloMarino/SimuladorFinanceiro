import uuid

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.core.decorators.transactional_method import transactional
from backend.core.dto.events.credit import CreditEventDTO, CreditHistoryDTO, LoanDTO
from backend.core.enum import CreditEventType, CreditGrade, LoanKind, PrepaymentMode
from backend.core.models.models import EventCredit, Loans


def credit_event_dto(row: EventCredit) -> CreditEventDTO:
    return CreditEventDTO(
        simulation_id=row.simulation_id,
        player_id=row.player_id,
        loan_id=row.loan_id,
        event_type=CreditEventType(row.event_type),
        amount=row.amount,
        installment_number=row.installment_number,
        prepayment_mode=(
            PrepaymentMode(row.prepayment_mode) if row.prepayment_mode else None
        ),
        event_date=row.event_date,
        created_at=row.created_at,
    )


def loan_dto(row: Loans) -> LoanDTO:
    return LoanDTO(
        simulation_id=row.simulation_id,
        player_id=row.player_id,
        loan_id=row.id,
        kind=LoanKind(row.kind),
        principal=row.principal,
        annual_rate=row.annual_rate,
        term_months=row.term_months,
        grade=CreditGrade(row.grade) if row.grade else None,
        event_date=row.contracted_on,
    )


class CreditRepository:
    @transactional
    def get_history(
        self, session: Session, simulation_id: int, player_id: int
    ) -> CreditHistoryDTO:
        """Os empréstimos da carteira e os eventos de crédito dela, na ordem em que aconteceram."""
        loans = session.scalars(
            select(Loans)
            .where(Loans.simulation_id == simulation_id, Loans.player_id == player_id)
            .order_by(Loans.contracted_on)
        ).all()
        events = session.scalars(
            select(EventCredit)
            .where(
                EventCredit.simulation_id == simulation_id,
                EventCredit.player_id == player_id,
            )
            .order_by(EventCredit.id)
        ).all()
        return CreditHistoryDTO(
            loans={row.id: loan_dto(row) for row in loans},
            events=[credit_event_dto(row) for row in events],
        )

    @transactional
    def move_loans(
        self,
        session: Session,
        simulation_id: int,
        source_player_id: int,
        target_player_id: int,
        loan_ids: list[uuid.UUID],
    ) -> None:
        """Passa os empréstimos e os eventos deles à outra carteira: a dívida muda de dono com o histórico."""
        session.execute(
            update(Loans)
            .where(
                Loans.simulation_id == simulation_id,
                Loans.player_id == source_player_id,
                Loans.id.in_(loan_ids),
            )
            .values(player_id=target_player_id)
        )
        session.execute(
            update(EventCredit)
            .where(
                EventCredit.simulation_id == simulation_id,
                EventCredit.player_id == source_player_id,
                EventCredit.loan_id.in_(loan_ids),
            )
            .values(player_id=target_player_id)
        )
