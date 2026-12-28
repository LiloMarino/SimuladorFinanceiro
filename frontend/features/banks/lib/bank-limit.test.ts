import { describe, expect, it } from "vitest";
import type { BankPanel } from "@/types";
import { holdNote } from "./bank-limit";

const plan: BankPanel["plan"] = {
  capture: {},
  grades: { AAA: "1.0000" },
  lines: { PERSONAL: "1.0000" },
  target_basel: "0.1500",
  cash_reserve: "0.2000",
  payout: "0.5000",
  credit_adjustment: "0",
  credit_paused: false,
  capture_paused: false,
};
const panel = { basel: "0.16", minimum_basel: "0.105", plan };

describe("o que segura o crédito", () => {
  it("diz a causa e para onde ir com Basileia, caixa e procura", () => {
    expect(holdNote({ ...panel, limit: "basel" })).toMatchObject({
      title: "A Basileia segura o crédito.",
      action: "credit",
      urgent: false,
    });
    expect(holdNote({ ...panel, limit: "cash" })).toMatchObject({
      title: "O caixa segura o crédito.",
      action: "capture",
    });
    expect(holdNote({ ...panel, limit: "demand" }).title).toBe("A procura segura o crédito.");
  });

  it("com o crédito pausado, diz a pausa no lugar do limite", () => {
    const paused = { ...plan, credit_paused: true };
    expect(holdNote({ ...panel, plan: paused, limit: null })).toMatchObject({
      tone: "info",
      title: "O crédito está pausado.",
      action: "credit",
      urgent: false,
    });
    // A Basileia abaixo do mínimo segue vindo primeiro
    expect(holdNote({ ...panel, basel: "0.09", plan: paused, limit: null }).blocked).toBe(true);
  });

  it("com o caixa segurando, diz o que fazer conforme a captação", () => {
    expect(holdNote({ ...panel, limit: "cash" }).detail).toContain("Pague mais nos títulos");
    const paused = { ...plan, capture_paused: true };
    expect(holdNote({ ...panel, plan: paused, limit: "cash" }).detail).toContain("Retome a captação");
  });

  it("sem crédito e sem título à venda, manda ligar a captação", () => {
    expect(holdNote({ ...panel, limit: null })).toMatchObject({ action: "capture", urgent: true });
    const selling = { ...plan, capture: { DAILY_CDB: { enabled: true, rate: "1", monthly_volume: "1000" } } };
    expect(holdNote({ ...panel, plan: selling, limit: null })).toMatchObject({ action: "credit", urgent: false });
  });

  it("perto do mínimo o capital é quem segura, e abaixo dele o banco está travado", () => {
    expect(holdNote({ ...panel, basel: "0.11", limit: "cash" })).toMatchObject({
      tone: "warning",
      action: "contribute",
      blocked: false,
    });
    expect(holdNote({ ...panel, basel: "0.09", limit: "cash" })).toMatchObject({
      tone: "destructive",
      blocked: true,
    });
  });
});
