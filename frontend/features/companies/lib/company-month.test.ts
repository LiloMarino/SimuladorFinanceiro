import { describe, expect, it } from "vitest";
import { closedMonth } from "./company.fixture";
import { monthLines, profitCashGap } from "./company-month";

describe("a conta do mês", () => {
  it("vai da receita ao lucro e deixa de fora o que não aconteceu", () => {
    const lines = monthLines(closedMonth);

    expect(lines.map((line) => line.label)).toEqual([
      "Receita das vendas",
      "Custo do que vendeu",
      "Gasto com qualidade",
      "Desgaste das fábricas",
      "Juros da dívida",
      "Imposto",
    ]);
    expect(lines.reduce((sum, line) => sum + line.value, 0)).toBeCloseTo(Number(closedMonth.profit), 2);
  });

  it("explica o caixa abaixo do lucro pelo que foi para o estoque", () => {
    expect(profitCashGap(closedMonth)).toBe(
      "O caixa andou menos que o lucro porque parte do que a fábrica fez ficou no estoque.",
    );
    expect(profitCashGap({ ...closedMonth, cash_change: closedMonth.profit })).toBeNull();
  });
});
