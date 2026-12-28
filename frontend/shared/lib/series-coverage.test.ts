import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import type { SeriesCoverage } from "@/types";
import { isOutdatedStock } from "./series-coverage";

const stock = (real_end: string | null) => ({ kind: "STOCK", real_end }) as SeriesCoverage;

describe("isOutdatedStock", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    // Segunda-feira de manhã
    vi.setSystemTime(new Date(2026, 1, 23, 9, 0));
  });
  afterEach(() => vi.useRealTimers());

  it("na segunda, o preço de sexta e o de quinta ainda estão em dia", () => {
    expect(isOutdatedStock(stock("2026-02-20"))).toBe(false);
    expect(isOutdatedStock(stock("2026-02-19"))).toBe(false);
  });

  it("com três dias úteis de atraso, a ação está desatualizada", () => {
    expect(isOutdatedStock(stock("2026-02-18"))).toBe(true);
  });

  it("sem dado real está desatualizada, e só ação conta", () => {
    expect(isOutdatedStock(stock(null))).toBe(true);
    expect(isOutdatedStock({ ...stock(null), kind: "INDEX" as SeriesCoverage["kind"] })).toBe(false);
  });
});
