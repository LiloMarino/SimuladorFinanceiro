import { describe, expect, it } from "vitest";
import { panel } from "./company.fixture";
import { companyAlerts } from "./company-alerts";

describe("avisos da empresa", () => {
  it("avisa o caixa para menos de 3 meses", () => {
    const alerts = companyAlerts({ ...panel, months_of_cash: "2.4" });

    expect(alerts.map((alert) => alert.title)).toEqual(["O caixa paga 2,4 meses no ritmo de agora."]);
  });

  it("avisa a fábrica pronta que o plano do mês seguinte deixa parada", () => {
    const idle = { ...panel, next_plan: { ...panel.plan, production: 0 } };

    expect(companyAlerts(idle).map((alert) => alert.key)).toEqual(["idle"]);
  });

  it("fica calado com fôlego e fábrica ocupada, e na empresa quebrada", () => {
    expect(companyAlerts({ ...panel, months_of_cash: "6" })).toEqual([]);
    expect(companyAlerts({ ...panel, months_of_cash: "1", broken_on: "2015-06-30" })).toEqual([]);
  });
});
