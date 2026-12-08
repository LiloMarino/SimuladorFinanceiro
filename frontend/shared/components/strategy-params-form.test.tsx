import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { StrategyInfo } from "@/types";
import { toDraft } from "@/shared/lib/strategy-params";
import { StrategyParamsForm } from "./strategy-params-form";

const rebalance = {
  key: "target_rebalance",
  name: "Rebalanceamento por meta",
  bot_names: [],
  summary: "",
  description: "",
  group: "reference",
  view: "allocation",
  term_hint: null,
  supports_leverage: true,
  params: [
    {
      key: "targets",
      label: "Alvos",
      kind: "targets",
      default: [{ ticker: "BOVA11", target_pct: 60 }],
      min: 1,
      max: 100,
      unit: "%",
      hint: "",
    },
    {
      key: "cash_threshold",
      label: "Aplicar o caixa quando passar de",
      kind: "int",
      default: 1000,
      min: 1,
      max: 1000000,
      unit: "R$",
      hint: "",
    },
  ],
} as unknown as StrategyInfo;

const tickers = [
  { ticker: "PETR4", name: "Petrobras" },
  { ticker: "VALE3", name: "Vale" },
  { ticker: "ITUB4", name: "Itaú" },
  { ticker: "BOVA11", name: "iShares Ibovespa" },
];

const flat = (html: string) => html.replace(/<!-- -->/g, "").replace(/ /g, " ");

function render(values: Record<string, unknown>) {
  const draft = toDraft(values as Parameters<typeof toDraft>[0]);
  return renderToStaticMarkup(
    <StrategyParamsForm
      strategy={rebalance}
      draft={draft}
      saved={values as Parameters<typeof toDraft>[0]}
      errors={{}}
      tickerOptions={tickers}
      cash="10000"
      onChange={() => {}}
    />,
  );
}

describe("StrategyParamsForm do rebalanceamento por meta", () => {
  it("mostra a soma das metas e a sobra da renda fixa", () => {
    const html = flat(
      render({
        targets: [
          { ticker: "PETR4", target_pct: 40 },
          { ticker: "VALE3", target_pct: 20 },
          { ticker: "ITUB4", target_pct: 10 },
        ],
        cash_threshold: 1000,
      }),
    );
    expect(html).toContain("Metas somam <b");
    expect(html).toMatch(/Metas somam <b[^>]*>70%<\/b> · Renda fixa fica com <b[^>]*>30%<\/b>/);
  });

  it("escreve o valor do caixa com 'R$' na frente e o padrão com a faixa", () => {
    const html = flat(render({ targets: [{ ticker: "PETR4", target_pct: 60 }], cash_threshold: 1000 }));
    expect(html).toContain("Aplicar o caixa quando passar de");
    expect(html).toContain("Padrão R$ 1.000 · de R$ 1 a R$ 1.000.000");
    // O "R$" é o complemento do começo do campo, antes do número
    expect(html).toMatch(/data-align="inline-start"[^>]*>R\$<\/div>/);
  });
});
