import type { CompanyMonth } from "@/types";

type MonthLine = { label: string; value: number };

/** A conta do mês, da receita ao lucro: o que entra positivo, o que sai negativo. */
export function monthLines(month: CompanyMonth): MonthLine[] {
  return [
    { label: "Receita das vendas", value: Number(month.revenue) },
    { label: "Custo do que vendeu", value: -Number(month.cost_of_goods) },
    { label: "Gasto com qualidade", value: -Number(month.quality_cost) },
    { label: "Desgaste das fábricas", value: -Number(month.depreciation) },
    { label: "Juros da dívida", value: -Number(month.interest) },
    { label: "Multas de contrato", value: -Number(month.fines) },
    { label: "Rescisões", value: -Number(month.severance) },
    { label: "Imposto", value: -Number(month.tax) },
  ].filter((line, index) => index < 2 || line.value !== 0);
}

/**
 * Por que o lucro e o caixa do mês andam diferentes: o que foi produzido e ficou no estoque
 * saiu do caixa e não entrou no custo, e o desgaste da fábrica entrou no custo sem sair do caixa.
 */
export function profitCashGap(month: CompanyMonth): string | null {
  const gap = Number(month.cash_change) - Number(month.profit);
  if (Math.abs(gap) < 0.01) return null;
  const stocked = month.produced - month.sold;
  if (stocked > 0) return "O caixa andou menos que o lucro porque parte do que a fábrica fez ficou no estoque.";
  if (stocked < 0) return "O caixa andou mais que o lucro porque a empresa vendeu do estoque que já tinha.";
  return "O caixa e o lucro andam diferentes pelo desgaste das fábricas e pela retirada do dono.";
}
