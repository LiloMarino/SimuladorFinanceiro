import { describe, expect, it } from "vitest";
import { capitalOf } from "./venture-capital";

describe("capital do banco e da empresa na sala", () => {
  it("é a parte do caixa inicial, e pelo menos o mínimo", () => {
    expect(capitalOf(0.5, "100000", "50000")).toBe(50_000);
    expect(capitalOf(0.75, "100000", "50000")).toBe(75_000);
    expect(capitalOf(0.5, "150", "100")).toBe(100);
  });
});
