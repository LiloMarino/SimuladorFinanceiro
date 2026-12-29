import { displayPercent, parseLocalDate } from "@/shared/lib/utils/display";

/** A alíquota da renda fixa do resgate imediato ao vencimento; uma só quando não muda com o prazo. */
export function displayTaxRange(atStart: string, atMaturity: string) {
  const end = displayPercent(atMaturity, 1);
  return Number(atStart) === Number(atMaturity) ? end : `${displayPercent(atStart, 1)} → ${end}`;
}

/** Mês das vendas que geram o DARF: a cobrança sai no último dia útil do mês seguinte. */
export function salesMonthName(dueDate: string): string {
  const due = parseLocalDate(dueDate);
  return new Intl.DateTimeFormat("pt-BR", { month: "long" }).format(new Date(due.getFullYear(), due.getMonth() - 1, 1));
}
