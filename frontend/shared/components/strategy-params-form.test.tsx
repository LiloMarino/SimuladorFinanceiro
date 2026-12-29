import { isValidElement, type ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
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
      options: [
        { value: "stock", label: "Ação", summary: "Uma ação que você escolhe.", hint: "" },
        { value: "rule_stocks", label: "Ações pela regra", summary: "As ações que uma regra escolhe.", hint: "" },
        {
          value: "treasury_prefixed",
          label: "Tesouro prefixado",
          summary: "Título de taxa travada.",
          hint: "A taxa fica travada na compra.",
        },
      ],
      rule_param: {
        key: "rule",
        label: "Regra",
        kind: "choice",
        default: "most_traded",
        hint: "",
        options: [{ value: "most_traded", label: "Mais negociadas", summary: "As de maior volume.", hint: "" }],
      },
      count_param: { key: "count", label: "Quantas", kind: "int", default: 10, min: 3, max: 15, hint: "" },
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

  it("mostra a ação, a regra com a quantidade e o título de cada alvo", () => {
    const html = flat(
      render({
        targets: [
          { ticker: "PETR4", target_pct: 30 },
          { kind: "rule_stocks", rule: "most_traded", count: 10, target_pct: 30 },
          { kind: "treasury_prefixed", target_pct: 20 },
        ],
        cash_threshold: 1000,
      }),
    );
    expect(html).toContain("PETR4");
    expect(html).toContain("Mais negociadas");
    expect(html).toContain('value="10"');
    expect(html).toContain("Tesouro prefixado");
    expect(html).toContain("Título de taxa travada.");
    expect(html).toMatch(/Metas somam <b[^>]*>80%<\/b> · Renda fixa fica com <b[^>]*>20%<\/b>/);
  });
});

describe("StrategyParamsForm com regra de escolha das ações", () => {
  const withRule = {
    ...rebalance,
    params: [
      {
        key: "asset_rule",
        label: "Como escolher as ações",
        kind: "choice",
        default: "most_traded",
        hint: "",
        options: [
          { value: "most_traded", label: "Mais negociadas", summary: "", hint: "" },
          { value: "custom", label: "Lista própria", summary: "", hint: "" },
        ],
      },
      {
        key: "asset_count",
        label: "Tamanho da lista",
        kind: "int",
        default: 10,
        min: 3,
        max: 15,
        unit: "ações",
        hint: "",
        enabled_by: "asset_rule",
        enabled_when: ["most_traded"],
      },
    ],
  } as unknown as StrategyInfo;

  it("deixa o tamanho da lista habilitado com Mais negociadas", () => {
    const values = { asset_rule: "most_traded", asset_count: 10 };
    const html = renderToStaticMarkup(
      <StrategyParamsForm
        strategy={withRule}
        draft={toDraft(values)}
        saved={values}
        errors={{}}
        tickerOptions={tickers}
        cash="10000"
        onChange={() => {}}
      />,
    );
    const input = /<input id="strategy-param-asset_count"[^>]*>/.exec(html)?.[0] ?? "";
    expect(input).not.toBe("");
    expect(input).not.toContain(' disabled=""');
  });
});

/** O clique do botão com esse texto na árvore que o formulário devolve. */
function clickOf(node: ReactNode, label: string): (() => void) | undefined {
  if (Array.isArray(node)) return node.map((child: ReactNode) => clickOf(child, label)).find(Boolean);
  if (!isValidElement<{ children?: ReactNode; onClick?: () => void }>(node)) return undefined;
  return node.props.children === label ? node.props.onClick : clickOf(node.props.children, label);
}

describe("StrategyParamsForm com o botão de restaurar", () => {
  const form = (restoreLabel?: string, onChange = vi.fn()) =>
    StrategyParamsForm({
      strategy: rebalance,
      draft: { cash_threshold: "5000", targets: [{ ticker: "PETR4", target_pct: "10" }] },
      saved: {},
      errors: {},
      tickerOptions: tickers,
      cash: "10000",
      ...(restoreLabel && { restoreLabel }),
      onChange,
    });

  it("repõe os valores padrão da estratégia", () => {
    const onChange = vi.fn();

    clickOf(form("Voltar ao padrão", onChange), "Voltar ao padrão")?.();

    expect(onChange).toHaveBeenCalledWith({
      cash_threshold: "1000",
      targets: [{ ticker: "BOVA11", target_pct: "60" }],
    });
  });

  it("sem rótulo, sai sem o botão", () => {
    expect(renderToStaticMarkup(form())).not.toContain("padrão</button>");
  });
});
