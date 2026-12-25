import { describe, expect, it } from "vitest";
import { ringArc, sliceAngles } from "./ring";

describe("sliceAngles", () => {
  it("reparte a volta pelas frações, com uma folga entre vizinhas", () => {
    // 50% e 50%: cada fatia ocupa meia volta menos a folga de 0,03 rad (0,015 de cada lado)
    const [first, second] = sliceAngles([0.5, 0.5]);
    expect(first?.start).toBeCloseTo(-Math.PI / 2 + 0.015, 10);
    expect(first?.end).toBeCloseTo(Math.PI / 2 - 0.015, 10);
    expect(second?.start).toBeCloseTo(Math.PI / 2 + 0.015, 10);
  });

  it("uma fatia única dá a volta inteira sem folga", () => {
    const [only] = sliceAngles([1]);
    expect((only?.end ?? 0) - (only?.start ?? 0)).toBeCloseTo(2 * Math.PI, 10);
  });
});

describe("ringArc", () => {
  it("desenha a volta inteira como dois círculos", () => {
    expect(ringArc(50, 50, 40, 30, -Math.PI / 2, (3 * Math.PI) / 2).match(/M/g)).toHaveLength(2);
  });

  it("marca o arco grande quando a fatia passa de meia volta", () => {
    expect(ringArc(50, 50, 40, 30, 0, Math.PI * 1.5)).toContain("0 1 1");
    expect(ringArc(50, 50, 40, 30, 0, Math.PI / 2)).toContain("0 0 1");
  });
});
