import { describe, expect, it } from "vitest";

import { popLeft } from "./chart-helpers";

describe("posição do quadro da mira", () => {
  it("fica à direita da mira quando cabe", () => {
    expect(popLeft({ x: 100, width: 900 }, 320)).toBe(116);
  });

  it("passa para a esquerda perto da borda", () => {
    expect(popLeft({ x: 800, width: 900 }, 320)).toBe(464);
  });

  it("encosta na borda quando não cabe de nenhum dos lados", () => {
    expect(popLeft({ x: 310, width: 621 }, 320)).toBe(0);
    expect(popLeft({ x: 180, width: 300 }, 320)).toBe(0);
  });
});
