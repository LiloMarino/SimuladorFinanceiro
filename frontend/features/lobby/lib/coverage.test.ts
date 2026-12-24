import { describe, expect, it } from "vitest";
import type { SeriesCoverage } from "@/types";
import { checkCoverage, seriesEnd } from "./coverage";

const stock = (realEnd: string | null, generatedEnd: string | null) =>
  ({
    kind: "STOCK",
    key: "PETR4",
    start: "2000-01-03",
    real_end: realEnd,
    generated_end: generatedEnd,
  }) as SeriesCoverage;

const ending = (series: SeriesCoverage, endDate: string) =>
  checkCoverage([series], "2010-01-04", endDate).endingBeforeEnd;

describe("fim da cobertura", () => {
  it("sem futuro gerado, o dado acaba no último dia real", () => {
    const series = stock("2026-09-30", null);

    expect(seriesEnd(series)).toBe("2026-09-30");
    expect(ending(series, "2030-12-31")).toEqual([series]);
  });

  it("não avisa quando o futuro gerado chega à data final", () => {
    expect(ending(stock("2026-09-30", "2030-12-31"), "2030-12-31")).toEqual([]);
  });

  it("avisa com a data do futuro gerado quando ele acaba antes da data final", () => {
    const series = stock("2026-09-30", "2028-12-31");

    expect(seriesEnd(series)).toBe("2028-12-31");
    expect(ending(series, "2030-12-31")).toEqual([series]);
  });
});
