import { describe, expect, it } from "vitest";
import { adjustmentText, BASEL_ZONES, PRICE_ZONES, zoneIndex } from "./bank-dials";

describe("trechos dos controles de risco", () => {
  it("o juro a meio ponto do mercado, para cima ou para baixo, ainda é perto dele", () => {
    expect(zoneIndex(PRICE_ZONES, -0.75)).toBe(0);
    expect(zoneIndex(PRICE_ZONES, -0.5)).toBe(1);
    expect(zoneIndex(PRICE_ZONES, 0.5)).toBe(1);
    expect(zoneIndex(PRICE_ZONES, 0.75)).toBe(2);
  });

  it("o que passa das pontas cai no primeiro ou no último trecho", () => {
    expect(zoneIndex(BASEL_ZONES, 8)).toBe(0);
    expect(zoneIndex(BASEL_ZONES, 12.5)).toBe(1);
    expect(zoneIndex(BASEL_ZONES, 40)).toBe(3);
  });

  it("escreve o juro do banco com sinal", () => {
    expect(adjustmentText(0)).toBe("igual ao mercado");
    expect(adjustmentText(0.5)).toBe("+0,5 pt");
    expect(adjustmentText(-1.75)).toBe("-1,75 pt");
  });
});
