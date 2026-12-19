import { QueryClientProvider } from "@tanstack/react-query";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { queryClient } from "@/shared/lib/queryClient";
import type { BacktestSetup, MonteCarloSetup, StrategyInfo } from "@/types";
import { formValues } from "../lib/form";
import { BacktestForm } from "./backtest-form";

// A cobertura das séries assina o realtime; a tela vazia não depende dele
vi.mock("@/shared/hooks/useRealtime", () => ({ useRealtime: () => {} }));

const strategies = [{ key: "buy_and_hold", name: "Comprar e segurar", params: [] }] as unknown as StrategyInfo[];

const setup = {
  coverage: { first_date: "2010-01-04", real_end: "2024-12-31", generated_end: "2030-12-31" },
  suggested_name: "Backtest 1",
  config: null,
} as unknown as BacktestSetup;

const futures = {
  max_years: 10,
  max_participants: 8,
  suggested_name: "Muitos futuros",
  config: null,
} as MonteCarloSetup;

describe("BacktestForm sem estratégias", () => {
  it("oferece só o botão de adicionar estratégia", () => {
    const values = { ...formValues(setup, strategies, futures, "period"), participants: [] };
    const html = renderToStaticMarkup(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter>
          <BacktestForm
            setup={setup}
            futures={futures}
            strategies={strategies}
            tickerOptions={[]}
            values={values}
            startDate="2020-01-02"
          />
        </MemoryRouter>
      </QueryClientProvider>,
    );

    expect(html).toContain("Nenhuma estratégia ainda");
    expect(html).toContain("Adicionar estratégia");
    expect(html).not.toContain("Adicionar Comprar e segurar");
  });
});
