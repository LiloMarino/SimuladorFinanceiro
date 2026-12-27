import { describe, expect, it } from "vitest";
import { lendingStatus } from "./bank-limit";

const panel = { basel: "0.16", minimum_basel: "0.105" };

describe("o que segura o crédito", () => {
  it("diz a causa e o que fazer para Basileia, caixa e procura", () => {
    const basel = lendingStatus({ ...panel, limit: "basel" });
    expect(basel.title).toContain("A Basileia segura o crédito");
    expect(basel.action).toContain("Aporte");
    expect(basel.blocked).toBe(false);

    const cash = lendingStatus({ ...panel, limit: "cash" });
    expect(cash.title).toContain("O caixa segura o crédito");
    expect(cash.action).toContain("Capte mais");

    const demand = lendingStatus({ ...panel, limit: "demand" });
    expect(demand.title).toContain("A procura segura o crédito");
    expect(demand.action).toContain("Mude a divisão");
  });

  it("abaixo do mínimo o banco está travado, qualquer que seja o limite", () => {
    expect(lendingStatus({ ...panel, basel: "0.09", limit: "cash" }).blocked).toBe(true);
  });
});
