import type { MonthlyValue } from "@/shared/lib/monthly-split";
import { displayMoney } from "@/shared/lib/utils/display";
import type { FundReturns } from "@/types";

/** Os nomes das barras do lucro por cota: a parte é o rendimento pago. */
export const FUND_BAR_LABELS = {
  total: "Lucro",
  part: "Pago",
  partLegend: "Virou rendimento",
  rest: "Ficou na gestora",
  loss: "Prejuízo",
  unit: "por cota",
};

/** As barras dos meses fechados, em reais por cota; a dica leva o total em reais da gestora. */
export function fundMonthBars(months: FundReturns["months"]): MonthlyValue[] {
  return months.map((month) => {
    const note = [`Na gestora toda: ${displayMoney(month.profit)}`];
    if (month.cash_short) note.push("O caixa não cobriu o rendimento, e cada cota recebeu menos.");
    return {
      month: month.month,
      total: Number(month.profit_per_quota),
      part: Number(month.paid_per_quota),
      note: note.join("\n"),
    };
  });
}
