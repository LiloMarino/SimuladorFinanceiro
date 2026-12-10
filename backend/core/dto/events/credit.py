from decimal import Decimal
from uuid import UUID

from backend.core.dto.base import BaseDTO
from backend.core.dto.events.base_event import PortfolioEventDTO
from backend.core.enum import CreditEventType, CreditGrade, LoanKind, PrepaymentMode


class LoanDTO(PortfolioEventDTO):
    """O empréstimo contratado: os termos travados na assinatura. A data do evento é a da contratação."""

    loan_id: UUID
    kind: LoanKind
    principal: Decimal
    annual_rate: Decimal
    term_months: int
    # A nota da assinatura; só o crédito comum tem
    grade: CreditGrade | None = None


class CreditEventDTO(PortfolioEventDTO):
    loan_id: UUID
    event_type: CreditEventType
    # Principal no contrato; valor pago nos demais eventos
    amount: Decimal
    # Parcela a que o evento se refere, nos eventos de parcela
    installment_number: int | None = None
    # Só na amortização
    prepayment_mode: PrepaymentMode | None = None


class CreditHistoryDTO(BaseDTO):
    """O que o crédito de um jogador guarda: os empréstimos pelo id e os eventos de crédito na ordem em que aconteceram."""

    loans: dict[UUID, LoanDTO]
    events: list[CreditEventDTO]
