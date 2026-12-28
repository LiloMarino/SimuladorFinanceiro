import type { AssetCorporateEvents, News, OrderPreviewRequest, Position } from "@/types";
import { fakeProjection, fakeRedemptionQuote, scenarioOfAssetId } from "./fake-fixed-income";
import { fakeLoanQuote } from "./fake-loan-quote";
import { fakeOrderPreview } from "./fake-order-preview";

const PREVIEW_PATH = /^\/api\/variable-income\/[^/]+\/order-preview$/;
const EVENTS_PATH = /^\/api\/variable-income\/([^/]+)\/corporate-events$/;
const NEWS_PATH = /^\/api\/variable-income\/[^/]+\/news$/;
const POSITION_PATH = /^\/api\/portfolio\/([A-Z0-9]+)$/;
const LOAN_QUOTE_PATH = "/api/credit/quote";
const FIXED_INCOME_PATH = /^\/api\/fixed-income\/([^/]+)\/(projection|redemption|redeem)$/;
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
  covering: "0",
  total_cost: "0",
  avg_price: "0",
  current_price: "0",
  current_value: "0",
  return_value: "0",
  return_pct: "0",
  leverage: null,
  lending: null,
});

// Base só para ler caminhos relativos: o que importa é o caminho e os parâmetros
const URL_BASE = "http://stage.local";

/** O endereço inteiro da chamada, para ler os parâmetros da simulação do empréstimo. */
const urlOf = (input: RequestInfo | URL) =>
  input instanceof URL ? input : new URL(typeof input === "string" ? input : input.url, URL_BASE);

/** A resposta do título de renda fixa do palco para a cotação da aplicação, a cotação do resgate e o resgate. */
async function answerFixedIncome(action: string, assetId: string, url: URL): Promise<Response | null> {
  const scenario = scenarioOfAssetId(assetId);
  if (!scenario) return null;
  await wait(LATENCY_MS);
  const amount = url.searchParams.get("amount");
  if (action === "projection") return json(fakeProjection(Number(amount ?? 0)));
  if (action === "redeem") return json({});
  // Sem valor, o resgate é de tudo
  return scenario === "invest" ? null : json(fakeRedemptionQuote(scenario, amount === null ? null : Number(amount)));
}

/**
 * Responde só a prévia da ordem, a posição, os proventos e as manchetes do ativo do palco, a simulação do
 * empréstimo do exemplo de crédito e a cotação, o resgate e a aplicação do título de renda fixa do exemplo;
 * qualquer outra chamada segue para a rede. Devolve a função que restaura o `fetch` original.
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
    const url = urlOf(input);
    if (url.pathname === LOAN_QUOTE_PATH) {
      await wait(LATENCY_MS);
      const amount = Number(url.searchParams.get("amount") ?? 0);
      const term = Number(url.searchParams.get("term_months") ?? 0);
      return json(fakeLoanQuote(amount, term));
    }
    const fixedIncome = FIXED_INCOME_PATH.exec(url.pathname);
    if (fixedIncome) {
      const answer = await answerFixedIncome(fixedIncome[2] ?? "", decodeURIComponent(fixedIncome[1] ?? ""), url);
      if (answer) return answer;
    }
    const position = POSITION_PATH.exec(path);
    if (position) return json(emptyPosition(decodeURIComponent(position[1] ?? "")));
    return original(input, init);
  };

  return () => {
    window.fetch = original;
  };
}
