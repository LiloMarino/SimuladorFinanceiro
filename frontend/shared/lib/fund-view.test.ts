import { describe, expect, it } from "vitest";
import { fundStage, isLosingMonth, managerQuotasOf, managerShareOf, netWorthOf } from "./fund-view";

describe("fundStage", () => {
  it("sem data de listagem a gestora está fechada", () => {
    expect(fundStage({ listed_on: null, offer_remaining: null })).toBe("closed");
  });

  it("listada com saldo a vender está em oferta", () => {
    expect(fundStage({ listed_on: "2024-03-01", offer_remaining: "300" })).toBe("offer");
  });

  it("listada sem oferta aberta já é negociada", () => {
    expect(fundStage({ listed_on: "2024-03-01", offer_remaining: null })).toBe("listed");
  });
});

describe("leituras da página", () => {
  const holders = [
    { kind: "player", player_id: 7, nickname: "Ana", color: "chart-1", quotas: "5800", share: "0.58" },
    { kind: "bot", player_id: null, nickname: "Bot", color: null, quotas: "4200", share: "0.42" },
  ] as const;

  it("o patrimônio soma as classes", () => {
    // 40.000 + 100.000 + 60.000 = 200.000
    const composition = [
      { asset_class: "cash", value: "40000", fraction: "0.2" },
      { asset_class: "stocks", value: "100000", fraction: "0.5" },
      { asset_class: "fixed_income", value: "60000", fraction: "0.3" },
    ] as const;
    expect(netWorthOf({ composition: [...composition], fees: { payable: "0", loan_debt: "0" } })).toBe(200_000);
  });

  it("o patrimônio desconta a taxa a pagar", () => {
    // 40.000 em caixa - 6.000 a pagar = 34.000
    const composition = [{ asset_class: "cash", value: "40000", fraction: "1" }] as const;
    expect(netWorthOf({ composition: [...composition], fees: { payable: "6000", loan_debt: "0" } })).toBe(34_000);
  });

  it("o patrimônio desconta a dívida dos empréstimos", () => {
    // 240.000 em caixa (200.000 emprestados) - 200.000 de dívida = 40.000
    const composition = [{ asset_class: "cash", value: "240000", fraction: "1" }] as const;
    expect(netWorthOf({ composition: [...composition], fees: { payable: "0", loan_debt: "200000" } })).toBe(40_000);
  });

  it("a parte e as cotas do gestor vêm da linha dele nos cotistas", () => {
    const fund = { holders: [...holders], manager_player_id: 7 };
    expect(managerShareOf(fund)).toBeCloseTo(0.58, 6);
    expect(managerQuotasOf(fund)).toBe(5800);
  });

  it("sem linha do gestor, a parte é zero", () => {
    expect(managerShareOf({ holders: [...holders], manager_player_id: 99 })).toBe(0);
  });
});

describe("isLosingMonth", () => {
  it("o mês sem lucro realizado é de prejuízo", () => {
    const row = { realized_profit: "-120.00" } as Parameters<typeof isLosingMonth>[0];
    expect(isLosingMonth(row)).toBe(true);
    expect(isLosingMonth({ ...row, realized_profit: "300.00" })).toBe(false);
  });
});
