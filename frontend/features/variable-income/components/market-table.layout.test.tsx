import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import type { HousePick, MarketQuote } from "@/types";
import { MarketTable } from "./market-table";

const quote = (ticker: string): MarketQuote => ({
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
});

function render(
  housePicks: ReadonlyMap<string, HousePick["side"]>,
  quotes: MarketQuote[] = [quote("PETR4"), quote("VALE3")],
) {
  return renderToStaticMarkup(
    <MemoryRouter>
      <MarketTable quotes={quotes} holdings={new Map()} housePicks={housePicks} message={null} />
    </MemoryRouter>,
  );
}

describe("MarketTable com a base grande", () => {
  const quotes = (count: number) => Array.from({ length: count }, (_, i) => quote(`T${String(i).padStart(3, "0")}`));

  it("acima de 100 ações as colunas ficam de largura fixa, uma <col> por coluna, para não pularem ao rolar", () => {
    const html = render(new Map(), quotes(101));
    expect(html).toContain("table-fixed");
    expect(html.match(/<col /g)?.length).toBe(html.match(/<th /g)?.length);
    expect(html.match(/data-index="/g)?.length).toBeLessThan(101);
  });

  it("a Faixa do dia some abaixo do 2xl: cabeçalho, células e a <col> do colgroup levam a mesma marca", () => {
    const html = render(new Map(), quotes(101));
    const range = html.match(/<th [^>]*class="[^"]*hidden 2xl:table-cell[^"]*"/g);
    expect(range).toHaveLength(1);
    expect(html.match(/<col [^>]*class="hidden 2xl:table-column/g)).toHaveLength(1);
    const cells = html.match(/<td [^>]*class="[^"]*hidden 2xl:table-cell/g)?.length ?? 0;
    expect(cells).toBe(html.match(/data-index="/g)?.length);
  });

  it("o mínimo da tabela virtualizada cabe na largura que sobra em 1366 px, e cresce com a Faixa do dia no 2xl", () => {
    const html = render(new Map(), quotes(101));
    expect(html).toContain("min-w-[700px]");
    expect(html).toContain("2xl:min-w-[860px]");
  });

  it("com até 100 ações a tabela segue automática, sem colunas fixas", () => {
    const html = render(new Map(), quotes(100));
    expect(html).not.toContain("table-fixed");
    expect(html).not.toContain("<colgroup");
  });
});
