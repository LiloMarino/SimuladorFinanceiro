"""O crédito de um jogador visto de fora da partida: dívida, nota, atraso e custo do juro."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from uuid import UUID

from backend.core.dto.events.credit import CreditEventDTO, CreditHistoryDTO
from backend.core.dto.patrimonial_history import PatrimonialHistoryDTO
from backend.core.enum import CreditEventType, CreditGrade
from backend.core.utils import required
from backend.features.credit.credit_book import (
    ClientCredit,
    Loan,
    LoanContract,
    close_rating,
)
from backend.features.credit.price import ZERO
from backend.features.credit.rating import (
    RatingScore,
    history_rated_debt,
    leverage,
    payment_points,
)

# Os eventos que assinam um contrato: o empréstimo comum e o consignado
CONTRACT_EVENTS = (CreditEventType.CONTRACT, CreditEventType.PAYROLL_CONTRACT)


@dataclass(frozen=True)
class CreditStanding:
    debt: Decimal
    # Dívida sobre o patrimônio líquido; nulo sem patrimônio para a dívida caber
    leverage: Decimal | None
    grade: CreditGrade
    # Tem parcela em atraso (o "Negativado" do ranking)
    delinquent: bool
    # Quem já contratou: só ele tem custo de dívida para mostrar
    has_borrowed: bool
    interest_paid: Decimal
    paid_installments: int
    late_installments: int
    # Juro anual médio dos empréstimos, pesado pelo saldo devedor de hoje (ou pelo valor contratado, sem dívida aberta)
    cost_of_debt: Decimal | None


def credit_standing(
    credit: CreditHistoryDTO, history: list[PatrimonialHistoryDTO]
) -> CreditStanding:
    """Estado do crédito no último dia da série, reconstruído dos empréstimos e dos eventos."""
    events = credit.events
    last = history[-1]
    client = ClientCredit()
    interest_paid = ZERO
    # Parte de principal de cada parcela atrasada, que sai do saldo quando ela é paga
    late_principal: dict[tuple[UUID, int], Decimal] = {}
    for event in events:
        loan = client.contract_of(event.loan_id)
        if loan is not None:
            interest_paid += _interest_of(event, loan, late_principal)
        client.apply(event, credit.loans)

    day = last.snapshot_date
    closed = close_rating(history, day)
    late = client.recent_late(day)
    score = RatingScore(
        leverage_points=closed.leverage_points,
        volatility_points=closed.volatility_points,
        payment_points=payment_points(late),
    )
    debt = sum((loan.debt_on(day) for loan in client.open_contracts()), ZERO)
    return CreditStanding(
        debt=debt,
        leverage=leverage(history_rated_debt(last, debt), last.total_networth),
        grade=score.grade,
        delinquent=any(loan.overdue for loan in client.loans.values()),
        has_borrowed=any(e.event_type in CONTRACT_EVENTS for e in events),
        interest_paid=interest_paid,
        paid_installments=sum(
            1
            for e in events
            if e.event_type
            in (
                CreditEventType.INSTALLMENT_PAID,
                CreditEventType.PAYROLL_INSTALLMENT,
                CreditEventType.OVERDUE_PAID,
            )
        ),
        late_installments=len(client.late_dates()),
        cost_of_debt=_cost_of_debt(credit, client, day),
    )


def _interest_of(
    event: CreditEventDTO,
    loan: LoanContract,
    late_principal: dict[tuple[UUID, int], Decimal],
) -> Decimal:
    """
    Juro (e multa) que o pagamento carrega: o valor pago menos o principal que ele
    tira do saldo. A parcela atrasada guarda o principal dela para quando for paga.
    """
    state = loan.state
    match event.event_type:
        case CreditEventType.INSTALLMENT_PAID | CreditEventType.PAYROLL_INSTALLMENT:
            return event.amount - (state.cycle_balance - state.advance().cycle_balance)
        case CreditEventType.PREPAYMENT:
            after = state.prepay(
                event.amount, event.event_date, required(event.prepayment_mode)
            )
            return event.amount - (state.cycle_balance - after.cycle_balance)
        case CreditEventType.INSTALLMENT_LATE:
            late_principal[(loan.loan_id, state.next_number)] = (
                state.cycle_balance - state.advance().cycle_balance
            )
        case CreditEventType.OVERDUE_PAID:
            key = (loan.loan_id, event.installment_number or 0)
            return event.amount - late_principal.get(key, ZERO)
        case CreditEventType.PAYOFF:
            overdue = loan.overdue if isinstance(loan, Loan) else []
            principal = state.cycle_balance + sum(
                (late_principal.get((loan.loan_id, o.number), ZERO) for o in overdue),
                ZERO,
            )
            return event.amount - principal
    return ZERO


def _cost_of_debt(
    credit: CreditHistoryDTO, client: ClientCredit, day: date
) -> Decimal | None:
    open_loans = client.open_contracts()
    if open_loans:
        weighted = [(loan.annual_rate, loan.debt_on(day)) for loan in open_loans]
    else:
        weighted = [
            (loan.annual_rate, loan.principal) for loan in credit.loans.values()
        ]
    total = sum((weight for _, weight in weighted), ZERO)
    if total <= 0:
        return None
    return sum((rate * weight for rate, weight in weighted), ZERO) / total
