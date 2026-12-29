import { describe, expect, it } from "vitest";
import { NAME_MAX_LENGTH, NAME_TOO_LONG } from "@/shared/lib/name-limit";
import type { BacktestSetup, MonteCarloSetup, StrategyInfo } from "@/types";
import { backtestSchema, formValues } from "./form";

const strategies = [{ key: "buy_and_hold", params: [] }] as unknown as StrategyInfo[];

const backtestSetup = {
  coverage: { first_date: "2010-01-04", real_end: "2024-12-31", generated_end: "2030-12-31" },
  suggested_name: "Backtest 1",
  config: {
    name: "Backtest antigo",
    start_date: "2020-01-02",
    end_date: "2021-01-04",
    starting_cash: "50000.00",
    monthly_contribution: "300.00",
    price_impact: "OFF",
    participants: [{ nickname: "Antigo", color: "chart-1", strategy_key: "buy_and_hold", params: {} }],
  },
} as unknown as BacktestSetup;

const roundConfig = {
  name: "Rodada guardada",
  years: 3,
  future_count: 80,
  new_futures: true,
  starting_cash: "25000.50",
  monthly_contribution: "750.00",
  price_impact: "REALISTIC",
  participants: [{ nickname: "Da rodada", color: "chart-2", strategy_key: "buy_and_hold", params: {} }],
};

const futuresSetup = (config: MonteCarloSetup["config"]) =>
  ({ max_years: 10, suggested_name: "Muitos futuros", config }) as MonteCarloSetup;

describe("formValues no modo muitos futuros", () => {
  it("abre com a configuração da rodada: anos, quantidade, quais futuros, dinheiro, impacto e estratégias", () => {
    const values = formValues(
      backtestSetup,
      strategies,
      futuresSetup(roundConfig as MonteCarloSetup["config"]),
      "futures",
    );

    expect(values.name).toBe("Rodada guardada");
    expect([values.years, values.futureCount, values.newFutures]).toEqual(["3", "80", true]);
    expect(values.priceImpact).toBe("REALISTIC");
    expect(values.startingCash).toContain("25.000,50");
    expect(values.monthlyContribution).toContain("750,00");
    expect(values.participants.map((p) => p.nickname)).toEqual(["Da rodada"]);
  });

  it("sem rodada guardada abre com o backtest mais recente e os futuros padrão", () => {
    const values = formValues(backtestSetup, strategies, futuresSetup(null), "futures");

    expect(values.name).toBe("Muitos futuros");
    expect([values.years, values.futureCount, values.newFutures]).toEqual(["5", "50", false]);
    expect(values.priceImpact).toBe("OFF");
    expect(values.participants.map((p) => p.nickname)).toEqual(["Antigo"]);
  });
});

describe("backtestSchema nos nomes e nas cores das estratégias", () => {
  const schema = backtestSchema(backtestSetup.coverage, strategies, futuresSetup(null));
  const values = formValues(backtestSetup, strategies, futuresSetup(null), "period");
  const first = values.participants[0]!;

  /** Os problemas das estratégias, cada um como "posição campo: mensagem". */
  const problems = (...changes: Partial<typeof first>[]) => {
    const participants = changes.map((change) => ({ ...first, ...change }));
    const result = schema.safeParse({ ...values, participants });
    return result.error?.issues.map((issue) => `${issue.path.slice(1).join(" ")}: ${issue.message}`) ?? [];
  };

  it("recusa o nome repetido, sem distinguir maiúsculas nem espaços nas pontas", () => {
    expect(problems({ nickname: "Ana", color: "chart-1" }, { nickname: " ana ", color: "chart-2" })).toEqual([
      "0 nickname: Outra estratégia já tem esse nome. Sorteie outro ou mude.",
      "1 nickname: Outra estratégia já tem esse nome. Sorteie outro ou mude.",
    ]);
  });

  it("recusa a cor repetida", () => {
    expect(problems({ nickname: "Ana" }, { nickname: "Bia" })).toEqual([
      "0 color: Outra estratégia já usa essa cor.",
      "1 color: Outra estratégia já usa essa cor.",
    ]);
  });

  it("recusa o nome vazio e o longo demais", () => {
    expect(problems({ nickname: "   " })).toEqual(["0 nickname: Dê um nome à estratégia."]);
    expect(problems({ nickname: "a".repeat(NAME_MAX_LENGTH + 1) })).toEqual([`0 nickname: ${NAME_TOO_LONG}`]);
  });
});
