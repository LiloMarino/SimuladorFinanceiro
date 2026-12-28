import type { LoanQuote } from "@/types";
import { GRADE_A_TERMS, gradeFor } from "../lib/concept-examples";

/** Dados do exemplo de crédito: nota A, SELIC de 10% mais 5 pontos, patrimônio de R$ 500.000 e nenhuma dívida. */
export const STAGE_SELIC = 0.1;
export const STAGE_LOAN_SPREAD = GRADE_A_TERMS.spread;
export const STAGE_LOAN_RATE = STAGE_SELIC + STAGE_LOAN_SPREAD;
export const STAGE_NETWORTH = 500_000;
export const STAGE_CREDIT_CASH = 100_000;
/** A nota A empresta até 60% do patrimônio. */
export const STAGE_DEBT_LIMIT = GRADE_A_TERMS.debtLimit;
/** Pontos da nota hoje: sem dívida a alavancagem vale os 40. */
export const STAGE_RATING_POINTS = 76;
/** Cada 10% de alavancagem tira 4 pontos da nota. */
const POINTS_PER_LEVERAGE = 40;
const CONTRACT_DATE = "2023-03-14";
const DUE_DAY = 14;

/** Arredonda para centavos com o meio para o par, como o servidor. */
function roundCents(value: number): number {
  const scaled = value * 100;
  const floor = Math.floor(scaled);
  const diff = scaled - floor;
  const EPSILON = 1e-7;
  const cents = Math.abs(diff - 0.5) < EPSILON ? (floor % 2 === 0 ? floor : floor + 1) : Math.round(scaled);
  return cents / 100;
}

const money = (value: number) => value.toFixed(2);

/** O vencimento da parcela N: o dia do contrato N meses depois. */
function dueDate(number: number): string {
  const [year, month] = CONTRACT_DATE.split("-").map(Number) as [number, number];
  const index = month - 1 + number;
  const dueYear = year + Math.floor(index / 12);
  const dueMonth = (index % 12) + 1;
  return `${dueYear}-${String(dueMonth).padStart(2, "0")}-${String(DUE_DAY).padStart(2, "0")}`;
}

/**
 * Simulação do empréstimo do exemplo pela Tabela Price, no mesmo cálculo do servidor: taxa mensal equivalente,
 * parcela fixa arredondada para centavos e a última parcela pagando o que sobra do saldo.
 */
export function fakeLoanQuote(amount: number, termMonths: number): LoanQuote {
  const rate = (1 + STAGE_LOAN_RATE) ** (1 / 12) - 1;
  const payment = roundCents((amount * rate) / (1 - (1 + rate) ** -termMonths));

  const schedule: LoanQuote["schedule"] = [];
  let balance = amount;
  let totalPaid = 0;
  for (let number = 1; number <= termMonths; number++) {
    const owed = balance * (1 + rate);
    const last = owed <= payment || number === termMonths;
    const paid = last ? owed : payment;
    const interest = balance * rate;
    balance = owed - paid;
    totalPaid += roundCents(paid);
    schedule.push({
      number,
      due_date: dueDate(number),
      interest: money(roundCents(interest)),
      principal: money(roundCents(paid - interest)),
      payment: money(roundCents(paid)),
      balance: money(roundCents(Math.max(balance, 0))),
    });
    if (last) break;
  }

  // O dinheiro entra no caixa e a dívida cresce igual: o patrimônio fica, e a alavancagem é a dívida sobre ele
  const leverageAfter = amount / STAGE_NETWORTH;
  const projectedPoints = Math.round(STAGE_RATING_POINTS - POINTS_PER_LEVERAGE * leverageAfter);

  return {
    amount: money(amount),
    term_months: termMonths,
    annual_rate: String(STAGE_LOAN_RATE),
    monthly_rate: String(rate),
    installment: money(payment),
    total_interest: money(roundCents(totalPaid - amount)),
    total_paid: money(roundCents(totalPaid)),
    due_day: DUE_DAY,
    schedule,
    leverage_before: "0",
    leverage_after: String(leverageAfter),
    projected_grade: gradeFor(projectedPoints),
    projected_points: projectedPoints,
    current_debt: "0.00",
    max_amount: money(STAGE_NETWORTH * STAGE_DEBT_LIMIT),
    excess: "0.00",
    cash_after: money(STAGE_CREDIT_CASH + amount),
    first_month_interest_per_quota: null,
    fee_payable_settled: null,
    debt_after: null,
    networth_before: null,
    networth_after: null,
    bank_id: null,
    offers: [],
  };
}
