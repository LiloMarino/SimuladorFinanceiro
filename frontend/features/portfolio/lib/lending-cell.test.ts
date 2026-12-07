import { describe, expect, it } from "vitest";
import type { PortfolioState } from "@/types";
import { lendingCellOf } from "./lending-cell";

type StockPosition = PortfolioState["variable_income"][number];

const lending = (patch: Partial<NonNullable<StockPosition["lending"]>> = {}): StockPosition["lending"] => ({
  enabled: false,
  lent: "0",
  return_on: null,
  monthly_income: "3.33",
  ...patch,
});

const position = (patch: Partial<Pick<StockPosition, "size" | "reserved" | "leverage" | "lending">> = {}) => ({
  size: "100",
  reserved: "0",
  leverage: null,
  lending: lending(),
  ...patch,
});

describe("lendingCellOf", () => {
  it("ações livres sem empréstimo ligado oferecem emprestar, com o rendimento do mês", () => {
    expect(lendingCellOf(position())).toEqual({ kind: "available", monthlyIncome: "3.33" });
  });

  it("parte das ações reservada ainda oferece emprestar as livres", () => {
    expect(lendingCellOf(position({ reserved: "40" }))).toEqual({ kind: "available", monthlyIncome: "3.33" });
  });

  it("empréstimo ligado mostra as emprestadas e o rendimento", () => {
    const state = lendingCellOf(position({ lending: lending({ enabled: true, lent: "100" }) }));
    expect(state).toEqual({ kind: "lent", lent: "100", monthlyIncome: "3.33" });
  });

  it("devolução pedida mostra o pregão em que as ações voltam", () => {
    const state = lendingCellOf(
      position({ lending: lending({ enabled: true, lent: "100", return_on: "2024-03-05" }) }),
    );
    expect(state).toEqual({ kind: "returning", returnOn: "2024-03-05" });
  });

  it("todas as ações reservadas em ordens mostram quantas estão na ordem de venda", () => {
    expect(lendingCellOf(position({ reserved: "100" }))).toEqual({ kind: "reserved", reserved: "100" });
  });

  it("posição alavancada não se empresta e diz o lado", () => {
    const leverage = { side: "margin" } as NonNullable<StockPosition["leverage"]>;
    expect(lendingCellOf(position({ leverage, lending: null }))).toEqual({ kind: "leveraged", side: "margin" });
  });

  it("ativo que não rende empréstimo fica sem controle", () => {
    expect(lendingCellOf(position({ lending: null }))).toEqual({ kind: "unsupported" });
  });
});
