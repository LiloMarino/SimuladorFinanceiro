from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import Field

from backend.core.dto.base import BaseDTO
from backend.core.enum import CreditGrade, PrepaymentMode


class LadderTierDTO(BaseDTO):
    grade: CreditGrade
    min_points: int
    # Pontos ao ano somados à SELIC (0.05 = SELIC + 5); nulo na nota sem crédito
    spread: Decimal | None
    # Fração do patrimônio que a dívida pode chegar a ser
    debt_limit: Decimal


class RatingPartDTO(BaseDTO):
    points: Decimal
    max_points: Decimal


class RatingLeverageDTO(RatingPartDTO):
    # Dívida sobre o patrimônio no fechamento do mês (0.259 = 25,9%); nulo sem patrimônio positivo
    value: Decimal | None


class RatingVolatilityDTO(RatingPartDTO):
    # Volatilidade anual no fechamento do mês; nula com pouco histórico
    value: Decimal | None


class RatingPaymentsDTO(RatingPartDTO):
    # Parcelas que atrasaram nos últimos 12 meses
    late_installments: int


class RatingDTO(BaseDTO):
    grade: CreditGrade
    points: int
    # A nota e os pontos de antes da última mudança; nulos quando nada mudou
    previous_grade: CreditGrade | None
    previous_points: int | None
    # Dia do próximo fechamento mensal da alavancagem e da volatilidade
    next_review: date
    leverage: RatingLeverageDTO
    volatility: RatingVolatilityDTO
    payments: RatingPaymentsDTO
    ladder: list[LadderTierDTO]


class CreditOfferDTO(BaseDTO):
    # Falso na nota D: o crédito novo fica bloqueado
    available: bool
    selic: Decimal
    spread: Decimal | None
    # Juro anual da oferta: o maior entre SELIC + spread e o piso da renda fixa
    annual_rate: Decimal | None
    # Renda fixa mais cara do dia, a que sustenta o piso do juro
    best_fixed_income_rate: Decimal | None
    # Quanto ainda cabe no limite da nota
    max_amount: Decimal
    debt_limit: Decimal
    # Limite de dívida em reais: fração da nota sobre o patrimônio
    debt_limit_amount: Decimal


class LoanOfferDTO(BaseDTO):
    """O que um credor cobra pelo valor e prazo pedidos."""

    # Nulos no crédito comum
    bank_id: int | None
    lender: str | None
    annual_rate: Decimal
    # O maior valor que este credor empresta a quem pede
    max_amount: Decimal
    installment: Decimal
    total_interest: Decimal
    total_paid: Decimal
    # Por que este credor não atende o pedido; nulo quando atende
    unavailable: str | None
    # O menor total entre os que atendem
    cheapest: bool


class OverdueDTO(BaseDTO):
    installment_number: int
    due_date: date
    days_late: int
    installment: Decimal
    fee: Decimal
    interest: Decimal
    total: Decimal


class LoanDTO(BaseDTO):
    id: UUID
    # "Empréstimo N": a ordem em que o jogador contratou
    number: int
    principal: Decimal
    term_months: int
    annual_rate: Decimal
    grade: CreditGrade
    contract_date: date
    installment: Decimal
    paid_installments: int
    total_installments: int
    # Saldo do dia, com as parcelas em atraso dentro dele
    balance: Decimal
    # Multa e mora das parcelas em atraso, à parte do saldo
    overdue_charges: Decimal
    next_due: date | None
    overdue: list[OverdueDTO]
    # O banco de jogador credor; nulo no crédito comum
    lender: str | None


class UpcomingInstallmentDTO(BaseDTO):
    due_date: date
    # O número do empréstimo; nulo no consignado, que não tem número
    loan_number: int | None
    installment_number: int
    total_installments: int
    amount: Decimal


class MonthPaymentsDTO(BaseDTO):
    month: date
    on_time: int
    paid_late: int
    late: int


class SuggestionKind(Enum):
    PAYOFF = "PAYOFF"
    VOLATILITY = "VOLATILITY"
    ON_TIME = "ON_TIME"
    # Caminho de volta da nota D
    RECOVER = "RECOVER"


class SuggestionDTO(BaseDTO):
    kind: SuggestionKind
    target_grade: CreditGrade | None
    # Quitar: quanto pagar e o juro que isso poupa nos empréstimos
    amount: Decimal | None = None
    interest_saved: Decimal | None = None
    # Alavancagem depois de quitar (0.2 = 20%); nula sem patrimônio positivo
    leverage_after: Decimal | None = None
    # Volatilidade anual que leva à próxima nota (0.12 = 12%)
    volatility: Decimal | None = None


class PayrollLoanDTO(BaseDTO):
    id: UUID
    principal: Decimal
    term_months: int
    annual_rate: Decimal
    contract_date: date
    installment: Decimal
    paid_installments: int
    total_installments: int
    balance: Decimal
    # A data da próxima parcela, que sai do salário; nula depois da última
    next_due: date | None


class CreditOverviewDTO(BaseDTO):
    # A dívida total: o saldo dos empréstimos com multa e mora, mais a taxa a pagar da gestora
    debt: Decimal
    # As duas partes da dívida; a taxa a pagar só existe na conta de uma gestora
    loan_debt: Decimal
    fee_payable: Decimal
    # Os empréstimos comuns e os consignados em aberto
    open_loans: int
    closed_loans: int
    # Patrimônio líquido e os ativos de onde ele sai
    networth: Decimal
    assets: Decimal
    cash: Decimal
    leverage: Decimal | None
    # Parcelas do próximo mês de vencimento
    next_installments_month: date | None
    next_installments_total: Decimal
    next_installments_first: date | None
    next_installments_last: date | None
    cash_covers_next: bool
    rating: RatingDTO
    offer: CreditOfferDTO
    loans: list[LoanDTO]
    # Os consignados em aberto: a dívida deles já está em `loan_debt`
    payroll_loans: list[PayrollLoanDTO]
    upcoming: list[UpcomingInstallmentDTO]
    history: list[MonthPaymentsDTO]
    suggestions: list[SuggestionDTO]
    # Rentabilidade da carteira nos últimos 12 meses; nula com menos de um ano
    portfolio_return_12m: Decimal | None


class InstallmentRowDTO(BaseDTO):
    number: int
    due_date: date
    interest: Decimal
    principal: Decimal
    payment: Decimal
    balance: Decimal


class LoanQuoteDTO(BaseDTO):
    amount: Decimal
    term_months: int
    annual_rate: Decimal
    monthly_rate: Decimal
    installment: Decimal
    total_interest: Decimal
    total_paid: Decimal
    due_day: int
    schedule: list[InstallmentRowDTO]
    # Nulos quando o patrimônio não é positivo
    leverage_before: Decimal | None
    leverage_after: Decimal | None
    # Nota e pontos projetados para o fechamento do mês
    projected_grade: CreditGrade
    projected_points: int
    # Dívida de hoje, o quanto o credor simulado empresta a esta conta e quanto o valor passa
    # disso (0 quando cabe)
    current_debt: Decimal
    max_amount: Decimal
    excess: Decimal
    cash_after: Decimal
    # Só na conta de uma gestora: o juro do primeiro mês por cota, a parte do empréstimo que
    # quita a taxa a pagar, a dívida depois e o patrimônio antes e depois
    first_month_interest_per_quota: Decimal | None = None
    fee_payable_settled: Decimal | None = None
    debt_after: Decimal | None = None
    networth_before: Decimal | None = None
    networth_after: Decimal | None = None
    # O banco de jogador da simulação; nulo no crédito comum
    bank_id: int | None = None
    # O crédito comum e o de cada banco que empresta, para este pedido; vazio quando nenhum empresta
    offers: list[LoanOfferDTO] = Field(default_factory=list)


class PayrollTermMaxDTO(BaseDTO):
    """O maior valor de consignado que a margem livre sustenta num prazo."""

    term_months: int
    max_amount: Decimal


class PayrollQuoteDTO(BaseDTO):
    amount: Decimal
    term_months: int
    annual_rate: Decimal
    monthly_rate: Decimal
    installment: Decimal
    total_interest: Decimal
    total_paid: Decimal
    # O salário líquido do mês, a margem que as parcelas podem ocupar, a que os consignados
    # ativos já usam e a que sobra
    net_salary: Decimal
    margin: Decimal
    margin_used: Decimal
    margin_free: Decimal
    # O maior valor que a margem livre sustenta no prazo pedido, e se a parcela cabe nela
    max_amount: Decimal
    fits_margin: bool
    # O maior valor da margem livre em cada prazo, do menor ao maior
    max_by_term: list[PayrollTermMaxDTO]
    # A margem que sobra depois desta parcela, a dívida e a alavancagem com o consignado assinado
    margin_free_after: Decimal
    debt_after: Decimal
    leverage_after: Decimal | None
    # O cronograma das parcelas
    schedule: list[InstallmentRowDTO]
    # O quanto o limite de dívida da nota ainda deixa tomar (o mesmo do empréstimo comum), e se o valor cabe nele
    debt_limit_room: Decimal
    fits_debt_limit: bool
    # A data em que cai a primeira parcela, depois da carência
    first_installment_date: date
    # O empréstimo comum do mesmo valor e prazo, para comparar; nulo sem crédito comum (nota D)
    common_annual_rate: Decimal | None
    common_total_interest: Decimal | None
    interest_saved: Decimal | None


class PrepaymentOptionDTO(BaseDTO):
    mode: PrepaymentMode
    installments_remaining: int
    installment: Decimal
    interest_saved: Decimal


class PrepaymentPreviewDTO(BaseDTO):
    balance: Decimal
    cash: Decimal
    shorten_term: PrepaymentOptionDTO | None
    reduce_installment: PrepaymentOptionDTO | None
    # Quitar: o que falta pagar em parcelas, o juro que ainda não correu e o saldo do dia
    payoff_installments: int
    payoff_remaining_payments: Decimal
    payoff_interest_saved: Decimal
    # Saldo do dia mais as parcelas em atraso com multa e mora
    payoff_amount: Decimal


class ContractLoanRequestDTO(BaseDTO):
    amount: Decimal
    term_months: int
    # O banco de jogador que empresta; nulo no crédito comum. O consignado é sempre da casa
    bank_id: int | None = None


class PrepayLoanRequestDTO(BaseDTO):
    amount: Decimal
    mode: PrepaymentMode
