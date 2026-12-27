import { QueryClientProvider } from "@tanstack/react-query";
import type { ReactElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { findElements } from "@/layouts/partial/element-tree";
import { TableCell } from "@/shared/components/ui/table";
import { queryClient } from "@/shared/lib/queryClient";
import type { PortfolioState } from "@/types";
import { PositionLendingCell } from "./position-lending";
import { PositionsCard } from "./positions-card";

type StockPosition = PortfolioState["variable_income"][number];

const position = (ticker: string): StockPosition => ({
  ticker,
  name: `Empresa ${ticker}`,
  asset_class: "STOCK",
  size: "100",
  reserved: "0",
  covering: "0",
  total_cost: "4000",
  avg_price: "40",
  current_price: "42",
  current_value: "4200",
  return_value: "200",
  return_pct: "0.05",
  portfolio_pct: "0.25",
  dividend_yield_12m: "0.06",
  yield_on_cost: "0.065",
  dividends_received: "120",
  leverage: null,
  lending: { enabled: false, lent: "0", return_on: null, monthly_income: "3.33" },
});

const portfolio = (positions: StockPosition[]) => ({ variable_income: positions, fixed_income: [] }) as never;

// A taxa da dica do empréstimo vem da sala; a tabela não depende dela
vi.mock("@/shared/hooks/queries/useSimulationSettings", () => ({ useSimulationSettings: () => ({ data: undefined }) }));
// Sem partida em andamento, a aba de opções e futuros fica de fora
vi.mock("@/shared/hooks/useSimulation", () => ({ useSimulation: () => ({ simulation: undefined }) }));
vi.mock("@/shared/hooks/useOwnBank", () => ({ useOwnBank: () => null }));
vi.mock("@/shared/hooks/queries/useDerivativePositions", () => ({
  useDerivativePositions: () => ({ data: undefined }),
}));

afterEach(() => queryClient.clear());

describe("tabela de ações da carteira", () => {
  const html = renderToStaticMarkup(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <PositionsCard portfolio={portfolio([position("PETR4"), position("VALE3")])} />
      </MemoryRouter>
    </QueryClientProvider>,
  );

  it("ordena por Preço atual, Valor e Proventos, e Empréstimo não ordena", () => {
    expect(html).toContain("Ordenar por Preço atual");
    expect(html).toContain("Ordenar por Valor");
    expect(html).toContain("Ordenar por Proventos");
    expect(html).toContain("Empréstimo");
    expect(html).not.toContain("Ordenar por Empréstimo");
  });

  it("não tem botão Encerrar posição, e Sua parte só aparece com operação alavancada", () => {
    expect(html).not.toContain("Encerrar posição");
    expect(html).not.toContain("Sua parte");
  });

  it("traz o preço médio embaixo do preço atual e o % do investido embaixo do valor", () => {
    expect(html).toContain("médio");
    expect(html).toContain("do investido");
  });
});

describe("célula Empréstimo", () => {
  it("o clique na célula não chega à linha, que abriria a página da ação", () => {
    let tree: ReactElement | null = null;
    function Probe() {
      tree = PositionLendingCell({ position: position("PETR4") });
      return null;
    }
    renderToStaticMarkup(
      <QueryClientProvider client={queryClient}>
        <Probe />
      </QueryClientProvider>,
    );

    const [cell] = findElements(tree, (element) => element.type === TableCell);
    const onClick = cell?.props["onClick"] as ((event: { stopPropagation: () => void }) => void) | undefined;
    const stopPropagation = vi.fn();
    onClick?.({ stopPropagation });

    expect(stopPropagation).toHaveBeenCalledOnce();
  });
});
