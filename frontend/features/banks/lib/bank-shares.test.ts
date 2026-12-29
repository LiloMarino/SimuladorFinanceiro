import { describe, expect, it } from "vitest";
import { contributionPrice } from "./bank-shares";

describe("preço do aporte", () => {
  it("sobe com o tamanho do aporte enquanto há prêmio", () => {
    expect(contributionPrice("116", "0.00016", 0)).toBe(116);
    expect(contributionPrice("116", "0.00016", 20_000)).toBe(119.2);
  });

  it("sem prêmio, é o mesmo para qualquer valor", () => {
    expect(contributionPrice("100.64", "0", 20_000)).toBe(100.64);
  });
});
