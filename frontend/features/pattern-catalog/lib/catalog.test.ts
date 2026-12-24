import { describe, expect, it } from "vitest";
import type { CandlePatternCode } from "@/types";
import { PATTERN_INFO } from "@/shared/lib/candle-patterns";
import { candleCount, cardNumber, CATALOG_ORDER, CATALOG_SECTIONS, neighbors, sectionPatterns } from "./catalog";

describe("catálogo de padrões de vela", () => {
  it("tem cada padrão que o gráfico reconhece uma vez só", () => {
    const codes = Object.keys(PATTERN_INFO) as CandlePatternCode[];

    expect([...CATALOG_ORDER].sort()).toEqual([...codes].sort());
  });

  it("as seções cobrem o catálogo inteiro, na ordem das cartas", () => {
    expect(CATALOG_SECTIONS.flatMap(({ side }) => sectionPatterns(side))).toEqual(CATALOG_ORDER);
  });

  it("os de alta e os de baixa ficam em pares espelhados, com o mesmo número de velas", () => {
    const up = sectionPatterns("up");
    const down = sectionPatterns("down");

    expect(up).toHaveLength(down.length);
    up.forEach((code, index) => expect(candleCount(code)).toBe(candleCount(down[index] ?? code)));
  });

  it("numera as cartas e acha os vizinhos", () => {
    expect(cardNumber("hammer")).toBe("01");
    expect(cardNumber("spinning_top")).toBe("32");
    expect(neighbors("hammer")).toEqual({ previous: null, next: "inverted_hammer" });
    expect(neighbors("spinning_top")).toEqual({ previous: "doji", next: null });
  });
});
