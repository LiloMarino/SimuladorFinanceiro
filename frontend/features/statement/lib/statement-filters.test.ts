import { describe, expect, it } from "vitest";
import {
  isFiltering,
  monthBounds,
  monthsBetween,
  newEntriesLabel,
  NO_FILTERS,
  statementParams,
} from "./statement-filters";

describe("newEntriesLabel", () => {
  it("concorda no singular e no plural", () => {
    expect(newEntriesLabel(1)).toBe("1 lançamento novo");
    expect(newEntriesLabel(12)).toBe("12 lançamentos novos");
  });
});

describe("statementParams", () => {
  it("sem filtro pede tudo", () => {
    expect(statementParams(NO_FILTERS).toString()).toBe("direction=all");
  });

  it("repete os tipos e os ativos e ignora a data em digitação", () => {
    const params = statementParams({
      ...NO_FILTERS,
      startDate: "2026-03-01",
      endDate: "31/0",
      direction: "out",
      types: ["STOCK_BUY", "TAX"],
      tickers: ["PETR4"],
      withoutAsset: true,
    });
    expect(params.getAll("types")).toEqual(["STOCK_BUY", "TAX"]);
    expect(params.getAll("tickers")).toEqual(["PETR4"]);
    expect(params.get("start_date")).toBe("2026-03-01");
    expect(params.has("end_date")).toBe(false);
    expect(params.get("direction")).toBe("out");
    expect(params.get("without_asset")).toBe("true");
  });
});

describe("isFiltering", () => {
  it("só conta data completa", () => {
    expect(isFiltering(NO_FILTERS)).toBe(false);
    expect(isFiltering({ ...NO_FILTERS, startDate: "01/0" })).toBe(false);
    expect(isFiltering({ ...NO_FILTERS, startDate: "2026-03-01" })).toBe(true);
    expect(isFiltering({ ...NO_FILTERS, direction: "in" })).toBe(true);
  });
});

describe("meses", () => {
  it("acha o primeiro e o último dia do mês", () => {
    expect(monthBounds("2026-03-15")).toEqual({ start: "2026-03-01", end: "2026-03-31" });
    expect(monthBounds("2024-02-10")).toEqual({ start: "2024-02-01", end: "2024-02-29" });
  });

  it("lista os meses do mais novo ao mais antigo", () => {
    expect(monthsBetween("2025-11-20", "2026-02-03")).toEqual(["2026-02-01", "2026-01-01", "2025-12-01", "2025-11-01"]);
  });
});
