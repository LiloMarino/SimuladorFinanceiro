import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { MarketQuote } from "@/types";
import { NO_FILTERS, type StockFilters } from "../lib/stock-filters";
import { StockFilterColumn } from "./stock-filter-column";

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
  sector: "Energia",
  segment: null,
  state_owned: false,
  fund: false,
  ...extra,
});

const BASE = [
  quote("PETR4"),
  quote("VALE3"),
  quote("HGLG11", { asset_class: "FII", sector: null }),
  quote("AAPL34", { asset_class: "BDR", origin: "FOREIGN" }),
];
const DOMESTIC_ONLY = BASE.filter((q) => q.origin === "DOMESTIC");

const triggerDisabled = (html: string) =>
  /<button(?=[^>]*data-slot="combobox-trigger")[^>]*data-disabled=""/.test(html);

function render(filters: StockFilters = NO_FILTERS, quotes: MarketQuote[] = BASE) {
  return renderToStaticMarkup(
    <StockFilterColumn quotes={quotes} heldCount={1} filters={filters} onChange={() => undefined} />,
  );
}

describe("StockFilterColumn", () => {
  it("cada tipo mostra a contagem da base inteira, mesmo com busca e outros filtros ligados", () => {
    const filtered = render({ ...NO_FILTERS, search: "petr", sector: "Energia", onlyHeld: true });
    expect(filtered).toMatch(/Todos<span[^>]*>4</);
    expect(filtered).toMatch(/Ações<span[^>]*>2</);
    expect(filtered).toMatch(/FII<span[^>]*>1</);
  });

  it("tipo sem ativo na base some da lista", () => {
    const html = render();
    expect(html).not.toContain("ETF");
    expect(html).not.toContain("Cripto");
    expect(html).not.toContain("Cotas de gestoras");
  });

  it("o tipo escolhido fica marcado e as origens marcadas também", () => {
    const html = render({ ...NO_FILTERS, assetClass: "FII", origins: ["FOREIGN"] });
    expect(html).toMatch(/aria-pressed="true"[^>]*>FII/);
    expect(html.match(/role="checkbox"[^>]*aria-checked="true"/g)).toHaveLength(1);
  });

  it("com as duas origens na base, as duas aparecem com a contagem", () => {
    const html = render();
    expect(html).toContain("Origem");
    expect(html).toMatch(/Nacional<span[^>]*>3</);
    expect(html).toMatch(/Internacional<span[^>]*>1</);
  });

  it("com uma origem só na base, o grupo Origem some", () => {
    const html = render(NO_FILTERS, DOMESTIC_ONLY);
    expect(html).not.toContain("Origem");
    expect(html).not.toContain("Nacional");
  });

  it("o setor fica habilitado enquanto houver setor ou ativo sem setor", () => {
    expect(triggerDisabled(render())).toBe(false);
  });

  it("sem nenhuma opção além de Todos, o setor fica desabilitado", () => {
    expect(triggerDisabled(render(NO_FILTERS, []))).toBe(true);
  });
});
