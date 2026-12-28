import { describe, expect, it } from "vitest";
import { stepMultiplier, steppedQuantity } from "./quantity-step";

describe("stepMultiplier", () => {
  it("dá o salto de cada combinação de teclas", () => {
    expect(stepMultiplier({ shift: false, ctrl: false })).toBe(1);
    expect(stepMultiplier({ shift: true, ctrl: false })).toBe(5);
    expect(stepMultiplier({ shift: false, ctrl: true })).toBe(10);
    expect(stepMultiplier({ shift: true, ctrl: true })).toBe(100);
  });
});

describe("steppedQuantity", () => {
  it("anda o número de passos pedido, do tamanho do lote", () => {
    // 200 + 5 × 100 = 700
    expect(steppedQuantity(200, 100, 5)).toBe(700);
    // 1200 − 10 × 100 = 200
    expect(steppedQuantity(1200, 100, -10)).toBe(200);
    expect(steppedQuantity(3, 1, 100)).toBe(103);
  });

  it("respeita o piso e o teto pedidos", () => {
    // 95 + 5 × 5 = 120, que passa do teto
    expect(steppedQuantity(95, 5, 5, { min: 0, max: 100 })).toBe(100);
    expect(steppedQuantity(5, 5, -1, { min: 0, max: 100 })).toBe(0);
    expect(steppedQuantity(52, 1, -5, { min: 50 })).toBe(50);
  });

  it("para no mínimo de um passo", () => {
    expect(steppedQuantity(300, 100, -5)).toBe(100);
    expect(steppedQuantity(3, 1, -10)).toBe(1);
    expect(steppedQuantity(1, 1, -1)).toBe(1);
  });
});
