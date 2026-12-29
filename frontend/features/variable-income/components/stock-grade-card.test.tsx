import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { StockGrade } from "@/types";
import { StockGradeCard } from "./stock-grade-card";

const GRADED_STOCK: StockGrade = {
  ticker: "VALE3",
  can_issue: true,
  grade: "A",
  volatility: "0.30",
  drawdown: "0.15",
  history: [
    { month: "2023-12-01", grade: "AA" },
    { month: "2024-01-01", grade: "A" },
    { month: "2024-02-01", grade: "A" },
  ],
};

// O formato de reais usa espaço que não quebra a linha; aqui ele vira espaço comum
const render = (grade: StockGrade) => renderToStaticMarkup(<StockGradeCard grade={grade} />).replace(/\u00a0/g, " ");

describe("nota na página da ação", () => {
  it("explica a nota pela oscilação e pela queda, com o histórico mensal", () => {
    const html = render(GRADED_STOCK);
    expect(html).toContain("A ação oscila 30% ao ano e está 15% abaixo do pico de 12 meses: 30 + 15 = 45, nota A.");
    expect(html).toContain("dez/23");
    expect(html).toContain("fev/24");
  });

  it("ação nova fica sem nota e diz por quê", () => {
    const html = render({
      ticker: "NOVA3",
      can_issue: true,
      grade: null,
      volatility: null,
      drawdown: null,
      history: [],
    });
    expect(html).toContain("menos de 6 meses de preço");
  });
});
