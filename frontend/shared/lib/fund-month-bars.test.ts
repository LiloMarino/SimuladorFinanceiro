import { describe, expect, it } from "vitest";
import { fundMonthBars } from "./fund-month-bars";

const month = {
  month: "2022-03-01",
  profit: "12000",
  paid: "9000",
  rate: "0.95",
  profit_per_quota: "1.5",
  paid_per_quota: "1.125",
  cash_short: false,
};

describe("fundMonthBars", () => {
  it("desenha em reais por cota e deixa o total da gestora na dica", () => {
    const [bar] = fundMonthBars([month]);

    expect(bar).toMatchObject({ month: "2022-03-01", total: 1.5, part: 1.125 });
    expect(bar?.note).toContain("12.000,00");
    expect(bar?.note).not.toContain("caixa");
  });

  it("avisa na dica o mês em que o caixa não cobriu o rendimento", () => {
    const [bar] = fundMonthBars([{ ...month, cash_short: true }]);

    expect(bar?.note).toContain("O caixa não cobriu o rendimento");
  });
});
