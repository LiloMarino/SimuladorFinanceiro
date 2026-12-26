import { describe, expect, it } from "vitest";
import type { FundDetails } from "@/types";
import { attractedText, audienceReason } from "./fund-audiences";

type Audiences = NonNullable<FundDetails["audiences"]>;

const audiences = (overrides: Partial<Audiences> = {}): Audiences => ({
  attracts: ["income"],
  income_share: 0.5,
  drag: null,
  drag_cap_fraction: null,
  income_months: 12,
  income_paid_months: 12,
  income_yield: 0.08,
  income_cdi: 0.1,
  ...overrides,
});

const LEVERAGE: FundDetails["leverage"] = {
  risk_type: "MULTIMARKET",
  limit: "0.70",
  net_worth: "1000000",
  limit_amount: "700000",
  used: "0",
  pending: "0",
  opening_share: "0.5",
  operators_share: "1",
  operators_min_share: "0.10",
  blocked: null,
};

const reason = (overrides: Partial<Audiences>) =>
  audienceReason({
    management_fee: "0.02",
    performance_fee: "0.2",
    distribution_rate: "0.95",
    leverage: LEVERAGE,
    audiences: audiences(overrides),
  })?.replace(/\s/g, " ");

describe("attractedText", () => {
  it("diz quem a gestora mais atrai: um, os dois ou nenhum", () => {
    expect(attractedText(audiences({ attracts: ["growth"] }))).toBe("Quem busca crescimento");
    expect(attractedText(audiences({ attracts: ["income", "growth"] }))).toBe("Os dois por igual");
    expect(attractedText(audiences({ attracts: [] }))).toBe("Nenhum hoje");
  });
});

describe("audienceReason", () => {
  it("diz a taxa que afasta e onde ela está no teto da sala", () => {
    expect(reason({ drag: "MANAGEMENT_FEE", drag_cap_fraction: 1 })).toBe(
      "A taxa de administração de 2% ao ano, no teto da sala, afasta quem busca crescimento.",
    );
    expect(reason({ drag: "PERFORMANCE_FEE", drag_cap_fraction: 0.5 })).toBe(
      "A taxa de performance de 20%, a 50% do teto da sala, afasta quem busca crescimento.",
    );
  });

  it("diz os meses que ficaram sem rendimento", () => {
    expect(reason({ drag: "MISSED_MONTHS", income_paid_months: 4 })).toBe(
      "Pagou rendimento em 4 dos últimos 12 meses, e quem busca renda quer todo mês.",
    );
    expect(reason({ drag: "MISSED_MONTHS", income_paid_months: 0 })).toBe(
      "Não pagou rendimento nos últimos 12 meses, e quem busca renda quer todo mês.",
    );
  });

  it("diz quantos meses de rendimento faltam para o público de renda julgar", () => {
    const short = (income_months: number) => reason({ attracts: ["growth"], drag: "SHORT_HISTORY", income_months });

    expect(short(0)).toBe(
      "Nenhum mês de rendimento fechou ainda, e quem busca renda só julga a gestora a partir do terceiro.",
    );
    expect(short(1)).toBe(
      "Com 1 mês de rendimento fechado, quem busca renda ainda não julga a gestora: isso começa no terceiro.",
    );
    expect(short(2)).toBe(
      "Com 2 meses de rendimento fechados, quem busca renda ainda não julga a gestora: isso começa no terceiro.",
    );
  });

  it("diz o tipo que afasta quem busca renda", () => {
    expect(reason({ attracts: ["growth"], drag: "RISK_TYPE" })).toBe(
      "O tipo Multimercado, que deixa prender até 70% do patrimônio em operações alavancadas, afasta quem busca renda, que prefere menos risco.",
    );
  });

  it("sem desempenho acima do CDI explica por que ninguém compra", () => {
    expect(reason({ attracts: [] })).toContain("não rende acima do CDI");
  });

  it("no empate não há quem fique de fora", () => {
    expect(reason({ attracts: ["income", "growth"] })).toBeUndefined();
  });
});
