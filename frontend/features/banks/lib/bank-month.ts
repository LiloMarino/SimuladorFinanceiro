import type { BankPanel } from "@/types";

type MonthPanel = Pick<BankPanel, "month" | "month_result" | "tax">;

/** O lucro do mês até agora, já sem o imposto. */
export const netMonthProfit = ({ month_result: result, tax }: MonthPanel) => Number(result) - Number(tax);

/** O resultado do mês linha a linha, com o sinal de cada uma; a soma é o lucro depois do imposto. */
export function monthLines({ month, tax }: Pick<MonthPanel, "month" | "tax">) {
  return [
    { key: "received", label: "Juro recebido dos empréstimos", value: Number(month.interest_income) },
    { key: "cash", label: "Rendimento do caixa parado", value: Number(month.cash_interest) },
    {
      key: "paid",
      label: "Juro pago a quem aplicou",
      value: -(Number(month.deposit_interest) + Number(month.securities_interest)),
    },
    { key: "operating", label: "Custo de funcionamento", value: -Number(month.operating_cost) },
    { key: "losses", label: "Perdas com calote", value: -Number(month.losses) },
    { key: "tax", label: "Imposto sobre o lucro", value: -Number(tax) },
  ] as const;
}
