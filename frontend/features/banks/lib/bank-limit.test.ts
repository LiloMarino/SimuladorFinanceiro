import { describe, expect, it } from "vitest";
import type { BankPanel } from "@/types";
import { lendingStatus } from "./bank-limit";

const plan: BankPanel["plan"] = {
  capture: {},
  grades: { AAA: "1.0000" },
  lines: { PERSONAL: "1.0000" },
  target_basel: "0.1500",
  cash_reserve: "0.2000",
  payout: "0.5000",
  lend_to_players: false,
  player_discount: "0",
  player_reserve: "0.2500",
};
const panel = { basel: "0.16", minimum_basel: "0.105", plan };

describe("o que segura o crédito", () => {
  it("diz a causa e o que fazer para Basileia, caixa e procura", () => {
    const basel = lendingStatus({ ...panel, limit: "basel" });
    expect(basel.title).toContain("A Basileia segura o crédito");
    expect(basel.action).toContain("Aporte");
    expect(basel.blocked).toBe(false);

    const cash = lendingStatus({ ...panel, limit: "cash" });
    expect(cash.title).toContain("O caixa segura o crédito");
    expect(cash.action).toContain("com taxa ou volume maiores");
    const lending = lendingStatus({ ...panel, plan: { ...plan, lend_to_players: true }, limit: "cash" });
    expect(lending.action).toContain("reserve menos caixa a quem joga");

    const demand = lendingStatus({ ...panel, limit: "demand" });
    expect(demand.title).toContain("A procura segura o crédito");
    expect(demand.action).toContain("Mude a divisão");
  });

  it("abaixo do mínimo o banco está travado, qualquer que seja o limite", () => {
    expect(lendingStatus({ ...panel, basel: "0.09", limit: "cash" }).blocked).toBe(true);
  });
});
