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

const renderScrollable = (scrollable: boolean) =>
  renderToStaticMarkup(
    <MemoryRouter>
      <MarketTable
        quotes={[quote("PETR4")]}
        holdings={new Map()}
        housePicks={new Map()}
        message={null}
        scrollable={scrollable}
      />
    </MemoryRouter>,
  );

const NBSP = String.fromCharCode(160);
const BRL = `R$${NBSP}`;

describe("MarketTable", () => {
  it("na tela do app a tabela rola na horizontal, e sem rolagem ela fica na largura do pai", () => {
    expect(render(new Map())).toContain("overflow-x-auto");
    expect(renderScrollable(false)).toContain("overflow-x-clip");
  });

  it("preço a partir de R$ 10.000 sai curto, e abaixo disso completo", () => {
    const expensive = { ...quote("BTC"), close: 342190, high: 345000, low: 330000 };
    const html = render(new Map(), [expensive, quote("VALE3")]);
    expect(html).toContain(`${BRL}342,2${NBSP}mil`);
    expect(html).toContain(`${BRL}330${NBSP}mil`);
    expect(html).toContain(`${BRL}30,50`);
  });

  it("marca com o selo a ação que está no relatório da casa, com o lado", () => {
    const html = render(new Map<string, HousePick["side"]>([["PETR4", "buy"]]));
    expect(html).toContain("Casa: compra");
    expect(html).not.toContain("Casa: venda");
  });

  it("mostra o selo de venda na ação recomendada para vender", () => {
    const html = render(new Map<string, HousePick["side"]>([["VALE3", "sell"]]));
    expect(html).toContain("Casa: venda");
  });

  it("sem relatório, nenhuma ação leva o selo", () => {
    const html = render(new Map());
    expect(html).not.toContain("Casa:");
  });

  it("com base pequena, desenha todas as linhas, sem espaçador", () => {
    const quotes = Array.from({ length: 100 }, (_, i) => quote(`T${String(i).padStart(3, "0")}`));
    const html = render(new Map(), quotes);
    expect(html.match(/data-index="/g)).toHaveLength(100);
    expect(html).not.toContain('class="p-0"');
  });

  it("com base grande, só uma parte vira linha, na ordem de sorting.rows, e o resto vira espaçador", () => {
    const quotes = Array.from({ length: 500 }, (_, i) => quote(`T${String(i).padStart(3, "0")}`));
    const html = render(new Map(), quotes);

    const indexes = [...html.matchAll(/data-index="(\d+)"/g)].map((match) => Number(match[1]));
    expect(indexes.length).toBeGreaterThan(0);
    expect(indexes.length).toBeLessThan(100);
    expect(indexes).toEqual(indexes.map((_, position) => position));

    const tickers = [...html.matchAll(/font-mono font-semibold">(T\d{3})</g)].map((match) => match[1]);
    expect(tickers).toEqual(indexes.map((index) => quotes[index]?.ticker));
    expect(html).not.toContain("T499");

    // Espaçador abaixo da janela: as linhas fora dela ficam representadas por altura
    expect(html).toMatch(/<td colSpan="7" class="p-0" style="height:\d+px"/);
  });
});
