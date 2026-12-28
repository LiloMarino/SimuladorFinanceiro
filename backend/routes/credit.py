from decimal import Decimal
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, status

from backend.core.dto.credit import (
    ContractLoanRequestDTO,
    CreditOverviewDTO,
    LoanQuoteDTO,
    PayrollLoanDTO,
    PayrollQuoteDTO,
    PrepayLoanRequestDTO,
    PrepaymentPreviewDTO,
)
from backend.features.simulation.credit_preview_kinds import (
    LOAN_QUOTE,
    PAYROLL_QUOTE,
    PREPAYMENT,
)
from backend.routes.dependencies import (
    AccountId,
    ActingClient,
    ActiveSimulation,
    CurrentPlayer,
)
from backend.routes.tags import ApiTag

credit_router = APIRouter(prefix="/api/credit", tags=[ApiTag.CREDIT])


@credit_router.get(
    "",
    response_model=CreditOverviewDTO,
    summary="Obter o crédito",
    description="Retorna a dívida, a nota de risco, a oferta de empréstimo, os empréstimos, as próximas parcelas, o histórico de 12 meses e as sugestões para subir a nota.",
)
def get_credit(
    simulation: ActiveSimulation, player: CurrentPlayer, acting: ActingClient
):
    return simulation.get_credit(player, acting)


@credit_router.get(
    "/quote",
    response_model=LoanQuoteDTO,
    summary="Simular um empréstimo",
    description="Calcula parcela, juro no prazo, cronograma completo, alavancagem antes e depois, a nota projetada e quanto passa do limite. Traz também a oferta de cada banco de jogador que empresta, com o motivo da que não atende; `bank_id` detalha a de um deles.",
)
def quote_loan(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    account: AccountId,
    amount: Annotated[Decimal, Query(gt=0)],
    term_months: Annotated[int, Query()],
    bank_id: Annotated[
        int | None, Query(description="Banco de jogador a simular")
    ] = None,
):
    return simulation.watch_preview(
        LOAN_QUOTE,
        player,
        "common" if bank_id is None else str(bank_id),
        (amount, term_months, bank_id),
        account,
    )


@credit_router.post(
    "/loans",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Contratar um empréstimo",
    description="Assina o empréstimo com o juro de hoje, travado até o fim, e credita o valor no caixa. Com `bank_id`, o credor é o banco do jogador: o dinheiro sai do caixa dele e as parcelas voltam para ele.",
)
def contract_loan(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    acting: ActingClient,
    payload: ContractLoanRequestDTO,
):
    simulation.contract_loan(
        player, acting, payload.amount, payload.term_months, payload.bank_id
    )


@credit_router.get(
    "/payroll/quote",
    response_model=PayrollQuoteDTO,
    summary="Simular um consignado",
    description="Só para o Servidor, na conta pessoal. Calcula parcela, juro no prazo, a margem consignável (35% do salário líquido do mês) livre e o maior valor que ela sustenta no prazo.",
)
def quote_payroll(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    account: AccountId,
    amount: Annotated[Decimal, Query(gt=0)],
    term_months: Annotated[int, Query()],
):
    return simulation.watch_preview(
        PAYROLL_QUOTE, player, "personal", (amount, term_months), account
    )


@credit_router.post(
    "/payroll",
    response_model=PayrollLoanDTO,
    summary="Contratar um consignado",
    description="Assina o consignado com a Selic do dia mais 2 pontos ao ano, travados até o fim, e credita o valor no caixa. A parcela sai do salário na virada do mês, a partir da primeira virada que vem 30 dias ou mais depois do contrato. Quitar e amortizar usam as rotas dos empréstimos, com o id devolvido.",
)
def contract_payroll(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    acting: ActingClient,
    payload: ContractLoanRequestDTO,
):
    return simulation.contract_payroll(
        player, acting, payload.amount, payload.term_months
    )


@credit_router.get(
    "/loans/{loan_id}/prepayment",
    response_model=PrepaymentPreviewDTO,
    summary="Prévia de pagar antes",
    description="Mostra as duas formas de amortizar (diminuir o prazo ou a parcela) com o juro economizado de cada uma, e o que custa quitar tudo hoje.",
)
def preview_prepayment(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    account: AccountId,
    loan_id: UUID,
    amount: Annotated[Decimal, Query(ge=0)] = Decimal(0),
):
    return simulation.watch_preview(
        PREPAYMENT, player, str(loan_id), (loan_id, amount), account
    )


@credit_router.post(
    "/loans/{loan_id}/prepayment",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Amortizar um empréstimo",
    description="Paga uma parte do saldo devedor agora e diminui o prazo ou a parcela.",
)
def prepay_loan(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    acting: ActingClient,
    loan_id: UUID,
    payload: PrepayLoanRequestDTO,
):
    simulation.prepay_loan(player, acting, loan_id, payload.amount, payload.mode)


@credit_router.post(
    "/loans/{loan_id}/payoff",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Quitar um empréstimo",
    description="Paga o saldo devedor do dia, sem os juros que ainda não correram.",
)
def payoff_loan(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    acting: ActingClient,
    loan_id: UUID,
):
    simulation.payoff_loan(player, acting, loan_id)


@credit_router.post(
    "/loans/{loan_id}/overdue",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Pagar a parcela em atraso",
    description="Paga as parcelas em atraso do empréstimo com a multa de 2% e a mora até hoje.",
)
def pay_overdue(
    simulation: ActiveSimulation,
    player: CurrentPlayer,
    acting: ActingClient,
    loan_id: UUID,
):
    simulation.pay_overdue(player, acting, loan_id)
