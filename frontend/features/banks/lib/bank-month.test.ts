import { describe, expect, it } from "vitest";
import { monthLines, netMonthProfit } from "./bank-month";

const panel = {
  month: {
    interest_income: "1000",
    cash_interest: "50",
    operating_cost: "120",
    deposit_interest: "300",
    securities_interest: "80",
    losses: "90",
    lent: "5000",
    raised: "4000",
    withdrawn: "0",
  },
  // Resultado antes do imposto: 1000 + 50 - 120 - 300 - 80 - 90
  month_result: "460",
  tax: "184",
};

describe("resultado do mês até agora", () => {
  it("fecha as linhas no lucro depois do imposto", () => {
    const total = monthLines(panel).reduce((sum, line) => sum + line.value, 0);

    expect(netMonthProfit(panel)).toBe(276);
    expect(total).toBeCloseTo(netMonthProfit(panel), 2);
  });
});
