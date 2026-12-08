import { describe, expect, it } from "vitest";
import type { MarketQuote } from "@/types";
import {
  ALL_SECTORS,
  NO_FILTERS,
  NO_SECTOR,
  activeFilterCount,
  applyStockFilters,
  assetClassCounts,
  originCounts,
} from "./stock-filters";

const quote = (ticker: string, extra: Partial<MarketQuote> = {}): MarketQuote => ({
  id: 1,
  ticker,
  name: `Empresa ${ticker}`,
  asset_class: "STOCK",
  origin: "DOMESTIC",
  open: 30,
  high: 31,
  low: 29,
  close: 30.5,
  volume: 1000,
  price_date: "2012-03-07",
  change: 0.5,
  change_pct: 0.0166,
  sparkline: [30, 30.2, 30.5],
  sector: null,
  segment: null,
  state_owned: false,
  fund: false,
  ...extra,
});

const BASE = [
  quote("PETR4", { sector: "Energia" }),
  quote("VALE3", { sector: "Mineração" }),
  quote("HGLG11", { asset_class: "FII" }),
  quote("AAPL34", { asset_class: "BDR", origin: "FOREIGN", sector: "Tecnologia" }),
];

describe("applyStockFilters", () => {
  const held = new Map([["VALE3", "10"]]);

  it("sem filtro devolve a base inteira", () => {
    expect(applyStockFilters(BASE, NO_FILTERS, held)).toHaveLength(4);
  });

  it("a busca olha o ticker e o nome, sem diferenciar maiúsculas", () => {
    const found = applyStockFilters(BASE, { ...NO_FILTERS, search: " vale " }, held);
    expect(found.map((q) => q.ticker)).toEqual(["VALE3"]);
  });

  it("tipo, origem, carteira e setor se combinam", () => {
    expect(applyStockFilters(BASE, { ...NO_FILTERS, assetClass: "FII" }, held).map((q) => q.ticker)).toEqual([
      "HGLG11",
    ]);
    expect(applyStockFilters(BASE, { ...NO_FILTERS, origins: ["FOREIGN"] }, held).map((q) => q.ticker)).toEqual([
      "AAPL34",
    ]);
    expect(applyStockFilters(BASE, { ...NO_FILTERS, onlyHeld: true }, held).map((q) => q.ticker)).toEqual(["VALE3"]);
    expect(applyStockFilters(BASE, { ...NO_FILTERS, sector: "Energia" }, held).map((q) => q.ticker)).toEqual(["PETR4"]);
    expect(applyStockFilters(BASE, { ...NO_FILTERS, sector: NO_SECTOR }, held).map((q) => q.ticker)).toEqual([
      "HGLG11",
    ]);
  });

  it("as duas origens marcadas valem como nenhuma marcada", () => {
    expect(applyStockFilters(BASE, { ...NO_FILTERS, origins: ["DOMESTIC", "FOREIGN"] }, held)).toHaveLength(4);
  });
});

describe("activeFilterCount", () => {
  it("sem filtro, zero", () => {
    expect(activeFilterCount(NO_FILTERS)).toBe(0);
    expect(activeFilterCount({ ...NO_FILTERS, search: "   " })).toBe(0);
  });

  it("cada filtro vale um; as origens marcadas valem um só", () => {
    expect(
      activeFilterCount({
        search: "pet",
        assetClass: "STOCK",
        origins: ["DOMESTIC", "FOREIGN"],
        onlyHeld: true,
        sector: "Energia",
      }),
    ).toBe(5);
    expect(activeFilterCount({ ...NO_FILTERS, origins: ["FOREIGN"] })).toBe(1);
    expect(activeFilterCount({ ...NO_FILTERS, sector: ALL_SECTORS })).toBe(0);
  });
});

describe("contagens da base", () => {
  it("origem sem ativo na base não entra", () => {
    expect(originCounts(BASE.filter((q) => q.origin === "DOMESTIC"))).toEqual([{ value: "DOMESTIC", count: 3 }]);
  });

  it("só os tipos que existem na base entram, na ordem das telas", () => {
    expect(assetClassCounts(BASE)).toEqual([
      { value: "STOCK", count: 2 },
      { value: "FII", count: 1 },
      { value: "BDR", count: 1 },
    ]);
  });

  it("cada origem leva a contagem da base inteira", () => {
    expect(originCounts(BASE)).toEqual([
      { value: "DOMESTIC", count: 3 },
      { value: "FOREIGN", count: 1 },
    ]);
  });
});
