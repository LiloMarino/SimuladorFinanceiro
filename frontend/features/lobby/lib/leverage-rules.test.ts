import { describe, expect, it } from "vitest";
import {
  isLeverageRate,
  isMarginSpread,
  lendingWithinRental,
  marginSpreadToBody,
  marginSpreadToField,
} from "./leverage-rules";

describe("taxas de alavancagem do lobby", () => {
  it("aluguel e ganho aceitam de 0% a 100% e recusam campo vazio ou acima", () => {
    expect(isLeverageRate("0")).toBe(true);
    expect(isLeverageRate("3")).toBe(true);
    expect(isLeverageRate("100")).toBe(true);
    expect(isLeverageRate("")).toBe(false);
    expect(isLeverageRate("101")).toBe(false);
  });

  it("o acréscimo da margem vai de 0 a 20 pontos ao ano", () => {
    expect(isMarginSpread("0")).toBe(true);
    expect(isMarginSpread("4")).toBe(true);
    expect(isMarginSpread("20")).toBe(true);
    expect(isMarginSpread("")).toBe(false);
    expect(isMarginSpread("20,1")).toBe(false);
    expect(isMarginSpread("-1")).toBe(false);
  });

  it("o acréscimo vira fração com quatro casas no corpo e volta a pontos no campo", () => {
    // 4 pontos = 0,04; 2,5 pontos = 0,025
    expect(marginSpreadToBody("4")).toBe("0.0400");
    expect(marginSpreadToBody("2,5")).toBe("0.0250");
    expect(marginSpreadToField("0.04")).toBe("4");
    expect(marginSpreadToField("0.025")).toBe("2,5");
  });

  it("quem empresta não ganha mais do que o vendido paga", () => {
    expect(lendingWithinRental("1", "3")).toBe(true);
    expect(lendingWithinRental("3", "3")).toBe(true);
    expect(lendingWithinRental("4", "3")).toBe(false);
  });

  it("com um dos campos inválido a comparação fica para a regra de cada campo", () => {
    expect(lendingWithinRental("", "3")).toBe(true);
    expect(lendingWithinRental("4", "")).toBe(true);
  });
});
