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

  it("fica calado com fôlego e fábrica ocupada", () => {
    expect(companyAlerts({ ...panel, months_of_cash: "6" })).toEqual([]);
  });
});

describe("venda perdida por falta de produto", () => {
  const sold = { ...panel, last_month: { ...panel.last_month!, limit: "CAPACITY" as const } };

  it("com o plano abaixo da fábrica, pede mais produção", () => {
    // A fábrica pronta faz 1.200 e o plano pede 1.000
    expect(companyAlerts(sold).map((alert) => alert.action)).toEqual(["plan"]);
  });

  it("com o plano no máximo, pede uma fábrica", () => {
    const full = { ...sold, next_plan: { ...panel.plan, production: 1200 } };

    expect(companyAlerts(full).map((alert) => alert.action)).toEqual(["factory"]);
  });

  it("com o plano no máximo e uma fábrica em obra, fica calado", () => {
    const building = {
      ...sold,
      next_plan: { ...panel.plan, production: 1200 },
      factories: [...panel.factories, { ...panel.factories[0]!, factory_id: 12, ready: false }],
    };

    expect(companyAlerts(building)).toEqual([]);
  });
});
