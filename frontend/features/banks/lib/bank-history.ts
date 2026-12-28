import type { MonthlyValue } from "@/shared/lib/monthly-split";
import type { BankHistory, BankPanel } from "@/types";

type Month = BankHistory["months"][number];

export type HistoryWindow = "year" | "all";

/** Os meses da janela: os 12 últimos ou todos desde a fundação. */
export const windowed = <T>(items: readonly T[], window: HistoryWindow) =>
  window === "year" ? items.slice(-12) : [...items];

/** A parte do crédito com parcela vencida no fim de cada mês, a partir do primeiro mês que a guarda. */
export function lateSeries(months: readonly Month[]) {
  const first = months.findIndex((month) => month.overdue !== null);
  if (first === -1) return [];
  return months.slice(first).map((month) => ({
    month: month.month,
    late: month.overdue === null || Number(month.credit) <= 0 ? null : Number(month.overdue) / Number(month.credit),
  }));
}

/** O mês de maior atraso; nulo sem atraso nenhum. */
export function worstLate(series: ReturnType<typeof lateSeries>) {
  return series.reduce<{ month: string; late: number } | null>(
    (worst, { month, late }) => (late !== null && late > (worst?.late ?? 0) ? { month, late } : worst),
    null,
  );
}

/** Os anos com mês fechado, do mais antigo ao mais recente. */
export const closedYears = (months: readonly Month[]) => [
  ...new Set(months.map((month) => Number(month.month.slice(0, 4)))),
];

/** O que o ano fechou: lucro, dividendos e quantos meses. */
export function yearSummary(months: readonly Month[], year: number) {
  const closed = months.filter((month) => Number(month.month.slice(0, 4)) === year);
  return {
    profit: closed.reduce((total, month) => total + Number(month.profit), 0),
    payout: closed.reduce((total, month) => total + Number(month.payout), 0),
    closed: closed.length,
  };
}

/** Os meses como as barras de lucro leem: o total, a parte paga em dividendos e o calote. */
export const profitBars = (months: readonly Month[]): MonthlyValue[] =>
  months.map((month) => ({
    month: month.month,
    total: Number(month.profit),
    part: Number(month.payout),
    extra: Number(month.losses),
  }));

/** Os dividendos dos últimos 12 meses sobre o valor do banco na bolsa; nulo fora dela ou sem mês fechado. */
export function dividendYield(
  months: readonly Month[],
  price: BankPanel["price"],
  quotas: BankPanel["quotas"],
): number | null {
  const worth = Number(price ?? 0) * Number(quotas);
  if (price === null || worth <= 0 || months.length === 0) return null;
  return months.slice(-12).reduce((total, month) => total + Number(month.payout), 0) / worth;
}
