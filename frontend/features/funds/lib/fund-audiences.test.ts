import { describe, expect, it } from "vitest";
import type { FundDetails } from "@/types";
import {
  audienceReasons,
  investedPlaces,
  investorMoneyAccount,
  investorReach,
  leftoverLead,
  leftoverPer100,
  refusingGroupsText,
} from "./fund-audiences";

type Audiences = NonNullable<FundDetails["audiences"]>;

const audiences = (overrides: Partial<Audiences> = {}): Audiences => ({
  assumed_performance: null,
  management_fee: "0.02",
  performance_fee: "0.2",
  distribution_rate: "0.95",
  attracts: ["income"],
  income_share: 0.5,
  income_reach: 1,
  drag: null,
  drag_cap_fraction: null,
  income_months: 12,
  income_paid_months: 12,
  income_yield: 0.08,
  income_cdi: 0.1,
  income_interest: 0.5,
  growth_interest: 0.25,
  ...overrides,
});

const reasons = (overrides: Partial<Audiences>) => {
  const { income, growth } = audienceReasons(audiences(overrides));
  return { income: income.replace(/\s/g, " "), growth: growth.replace(/\s/g, " ") };
};

type Money = NonNullable<FundDetails["investor_money"]>;

// Uma Multimercado: metade do dinheiro de quem busca renda não aceita o tipo dela
const money: Pick<Money, "total" | "free" | "groups"> = {
  total: "240000",
  free: "113000",
  groups: [
    { group: "GROWTH", audience: "growth", risk_types: [], total: "120000", free: "75000", reached: true },
    { group: "INCOME_ANY", audience: "income", risk_types: [], total: "60000", free: "38000", reached: true },
    { group: "INCOME_STOCK", audience: "income", risk_types: [], total: "30000", free: "18000", reached: false },
    { group: "INCOME_CONSERVATIVE", audience: "income", risk_types: [], total: "30000", free: "12000", reached: false },
  ],
};

describe("leftoverLead", () => {
  it("diz o desempenho suposto só enquanto a gestora não foi ao mercado", () => {
    expect(leftoverLead({ assumed_performance: null })).toBe("De cada R$ 100 que sobrarem numa emissão");
    expect(leftoverLead({ assumed_performance: 0.05 })).toBe(
      "Se a gestora render 5% acima do CDI, de cada R$ 100 que sobrarem numa emissão",
    );
  });
});

describe("audienceReasons", () => {
  it("diz a taxa que afasta quem busca crescimento e onde ela está no teto da sala", () => {
    expect(reasons({ drag: "MANAGEMENT_FEE", drag_cap_fraction: 1 }).growth).toBe(
      "A taxa de administração de 2% ao ano, no teto da sala, afasta quem busca crescimento.",
    );
    expect(reasons({ drag: "PERFORMANCE_FEE", drag_cap_fraction: 0.5 }).growth).toBe(
      "A taxa de performance de 20%, a 50% do teto da sala, afasta quem busca crescimento.",
    );
  });

  it("diz os meses que ficaram sem rendimento a quem busca renda", () => {
    const missed = (income_paid_months: number) =>
      reasons({ attracts: ["growth"], drag: "MISSED_MONTHS", income_paid_months }).income;

    expect(missed(4)).toBe("Pagou rendimento em 4 dos últimos 12 meses, e quem busca renda quer todo mês.");
    expect(missed(0)).toBe("Não pagou rendimento nos últimos 12 meses, e quem busca renda quer todo mês.");
  });

  it("diz quantos meses de rendimento faltam para o público de renda julgar", () => {
    const short = (income_months: number) =>
      reasons({ attracts: ["growth"], drag: "SHORT_HISTORY", income_months }).income;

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

  it("no empate diz o que a gestora oferece a cada público", () => {
    expect(reasons({ attracts: ["income", "growth"] })).toEqual({
      income: "Pagou rendimento em 12 dos últimos 12 meses: 8%, contra 10% do CDI.",
      growth: "Guarda 5% do lucro na gestora e cobra 2% de administração e 20% de performance.",
    });
  });
});

describe("leftoverPer100", () => {
  it("cada público compra a parte dele no dinheiro que aceita o tipo, vezes o interesse dele", () => {
    const sales = leftoverPer100({ income_share: 0.5, income_reach: 0.5, income_interest: 0.36, growth_interest: 0.8 });

    expect(sales).toEqual({ growth: { buys: 40, of: 50 }, income: { buys: 9, of: 25 }, buys: 49, unsold: 51 });
  });
});

describe("investorMoneyAccount", () => {
  it("o total menos o já em cotas e o de quem não aceita o tipo dá o livre", () => {
    const account = investorMoneyAccount(money);

    expect(account).toEqual({
      total: 240_000,
      invested: 97_000,
      refused: 30_000,
      free: 113_000,
      growth: 75_000,
      income: 38_000,
    });
    expect(account.total - account.invested - account.refused).toBe(account.free);
  });

  it("diz de quem é o dinheiro que não aceita o tipo", () => {
    expect(refusingGroupsText(money.groups)).toBe("Quem aceita só até Ações e quem aceita só Conservadora");
  });
});

describe("investedPlaces", () => {
  it("sem ação na bolsa, o aplicado está em cotas de gestoras", () => {
    expect(investedPlaces({ bank_shares: false, company_shares: false })).toEqual({
      shares: false,
      names: "gestoras",
      holdings: "cotas de gestoras",
    });
  });

  it("cita bancos e empresas conforme quem tem ação na bolsa", () => {
    expect(investedPlaces({ bank_shares: true, company_shares: false }).names).toBe("gestoras e bancos");
    expect(investedPlaces({ bank_shares: false, company_shares: true }).holdings).toBe(
      "cotas de gestoras e ações de empresas",
    );
    expect(investedPlaces({ bank_shares: true, company_shares: true })).toMatchObject({
      names: "gestoras, bancos e empresas",
      holdings: "cotas de gestoras e ações de bancos e empresas",
    });
  });
});

describe("investorReach", () => {
  it("soma o tamanho dos grupos alcançados, livre ou não", () => {
    const reach = investorReach(money.groups);

    expect(reach.groups.map((group) => group.fraction)).toEqual([0.5, 0.25, 0.125, 0.125]);
    expect(reach).toMatchObject({ reached: 180_000, reachedFraction: 0.75, missed: 60_000, missedFraction: 0.25 });
  });

  it("sem dinheiro nenhum não alcança nada", () => {
    expect(investorReach([]).reachedFraction).toBe(0);
  });
});
