import type { AssetCorporateEvents, News, OrderPreviewRequest, Position } from "@/types";
import { fakeOrderPreview } from "./fake-order-preview";

const PREVIEW_PATH = /^\/api\/variable-income\/[^/]+\/order-preview$/;
const EVENTS_PATH = /^\/api\/variable-income\/([^/]+)\/corporate-events$/;
const NEWS_PATH = /^\/api\/variable-income\/[^/]+\/news$/;
const POSITION_PATH = /^\/api\/portfolio\/([A-Z0-9]+)$/;
const LATENCY_MS = 150;

const json = (body: unknown) =>
  new Response(JSON.stringify(body), { status: 200, headers: { "Content-Type": "application/json" } });

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

const pathOf = (input: RequestInfo | URL) =>
  typeof input === "string" ? input : input instanceof URL ? input.pathname : new URL(input.url).pathname;

/** O ativo do exemplo sem provento nem manchete: o gráfico do palco não busca nada na rede. */
const emptyEvents = (ticker: string): AssetCorporateEvents => ({
  ticker,
  asset_class: "STOCK",
  dividend_yield_12m: null,
  per_share_12m: "0.00",
  yield_on_cost: null,
  received_total: "0.00",
  payments_count: 0,
  match_start_date: "2023-01-02",
  events: [],
});

const NO_NEWS: News[] = [];

/** O jogador do exemplo começa sem o ativo: a boleta do palco abre uma posição nova, nunca a posição real da partida. */
const emptyPosition = (ticker: string): Position => ({
  ticker,
  size: "0",
  reserved: "0",
  total_cost: "0",
  avg_price: "0",
  current_price: "0",
  current_value: "0",
  return_value: "0",
  return_pct: "0",
  leverage: null,
  lending: null,
});

/**
 * Responde só a prévia da ordem, a posição, os proventos e as manchetes do ativo do palco; qualquer outra
 * chamada segue para a rede. Devolve a função que restaura o `fetch` original.
 */
export function installStageFetch() {
  const original = window.fetch;

  window.fetch = async (input, init) => {
    const path = pathOf(input);
    if (PREVIEW_PATH.test(path) && typeof init?.body === "string") {
      await wait(LATENCY_MS);
      return json(fakeOrderPreview(JSON.parse(init.body) as OrderPreviewRequest));
    }
    const events = EVENTS_PATH.exec(path);
    if (events) return json(emptyEvents(decodeURIComponent(events[1] ?? "")));
    if (NEWS_PATH.test(path)) return json(NO_NEWS);
    const position = POSITION_PATH.exec(path);
    if (position) return json(emptyPosition(decodeURIComponent(position[1] ?? "")));
    return original(input, init);
  };

  return () => {
    window.fetch = original;
  };
}
