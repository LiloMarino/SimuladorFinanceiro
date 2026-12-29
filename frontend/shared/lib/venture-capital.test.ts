import { describe, expect, it } from "vitest";
import { capitalOf, fundCapitalOf } from "./venture-capital";

describe("capital do banco e da empresa na sala", () => {
  it("é a parte do caixa inicial, e pelo menos o mínimo", () => {
    expect(capitalOf(0.5, "100000", "50000")).toBe(50_000);
    expect(capitalOf(0.75, "100000", "50000")).toBe(75_000);
    expect(capitalOf(0.5, "150", "100")).toBe(100);
  });
});

describe("capital da gestora na sala", () => {
  it("é a parte do caixa inicial, e pode ser zero", () => {
    expect(fundCapitalOf(0.3, "100000")).toBe(30_000);
    expect(fundCapitalOf(0, "100000")).toBe(0);
    expect(fundCapitalOf(NaN, "100000")).toBe(0);
  });

  it("o que não chega a uma cota não sai do caixa", () => {
    expect(fundCapitalOf(0.01, "5000")).toBe(0);
    expect(fundCapitalOf(0.02, "5000")).toBe(100);
  });
});
