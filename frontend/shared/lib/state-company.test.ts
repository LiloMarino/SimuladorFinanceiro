import { describe, expect, it } from "vitest";
import type { StateOrderPreview } from "@/types";
import { capLabel, stepEffect, stepLabel } from "./state-company";

describe("stepLabel", () => {
  it("o degrau sem controle e com controle", () => {
    expect(stepLabel("NONE")).toBe("Sem controle");
    expect(stepLabel("P10")).toBe("10%");
  });
});

describe("stepEffect", () => {
  const step = (partial: Partial<StateOrderPreview["steps"][number]>): StateOrderPreview["steps"][number] => ({
    control: "P10",
    percent: 10,
    held_points: "0.5",
    credit_points: "0.25",
    profit_cut: "0.1",
    price_factor: "0.9",
    dividend_factor: "0.8",
    monthly_treasury_dividend: null,
    blocked_reason: null,
    ...partial,
  });

  it("combustível e energia mostram o IPCA e o corte no dividendo", () => {
    expect(stepEffect(step({}), "FUEL")).toEqual({ main: "IPCA −0,5", dividend: "div. −20%" });
  });

  it("o banco mostra o juro do crédito, em duas casas quando precisa", () => {
    expect(stepEffect(step({}), "BANK")).toEqual({ main: "juro −0,25", dividend: "div. −20%" });
  });

  it("sem controle não há efeito", () => {
    expect(stepEffect(step({ control: "NONE" }), "FUEL")).toBeNull();
  });
});

describe("capLabel", () => {
  it("o rótulo traz o em uso e o teto", () => {
    expect(capLabel("0.7", "1.5")).toBe("0,7 de 1,5 ponto");
    expect(capLabel("1.5", "1.5")).toBe("1,5 de 1,5 ponto");
  });
});
