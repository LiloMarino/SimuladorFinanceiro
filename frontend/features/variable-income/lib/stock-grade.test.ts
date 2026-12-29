import { describe, expect, it } from "vitest";
import { gradeReading } from "./stock-grade";

describe("leitura da nota da ação", () => {
  it("lê a nota da ação pelas duas partes da conta", () => {
    expect(gradeReading({ grade: "A", volatility: "0.30", drawdown: "0.15" })).toBe(
      "A ação oscila 30% ao ano e está 15% abaixo do pico de 12 meses: 30 + 15 = 45, nota A.",
    );
    expect(gradeReading({ grade: "AAA", volatility: "0.22", drawdown: "0" })).toBe(
      "A ação oscila 22% ao ano e está no pico de 12 meses: 22 + 0 = 22, nota AAA.",
    );
  });

  it("sem nota não há leitura", () => {
    expect(gradeReading({ grade: null, volatility: null, drawdown: null })).toBeNull();
  });
});
