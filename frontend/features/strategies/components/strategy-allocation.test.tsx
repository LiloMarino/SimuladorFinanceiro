import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import type { StrategyAllocation } from "@/types";
import { AllocationBlock } from "./strategy-allocation";

// Carteira mista: três alvos de ações e a renda fixa, desbalanceamento 7,3 de 8 p.p.
const mixed: StrategyAllocation = {
  items: [
    { label: "PETR4", value: "4000", current_pct: "44.0", target_pct: "40.0", deviation_pp: "4.0" },
    { label: "VALE3", value: "1500", current_pct: "17.0", target_pct: "20.0", deviation_pp: "-3.0" },
    { label: "ITUB4", value: "1000", current_pct: "8.0", target_pct: "10.0", deviation_pp: "-2.0" },
    { label: "Renda fixa", value: "2500", current_pct: "25.0", target_pct: "30.0", deviation_pp: "-5.0" },
  ],
  limit_pp: 5,
  imbalance_pp: "7.3",
  imbalance_limit_pp: 8,
  has_liquid_offer: true,
  today: [],
};

const text = (html: string) => html.replace(/<!-- -->/g, "").replace(/ /g, " ");

describe("AllocationBlock", () => {
  it("mostra um item por alvo, a renda fixa incluída", () => {
    const html = renderToStaticMarkup(<AllocationBlock allocation={mixed} />);
    for (const label of ["PETR4", "VALE3", "ITUB4", "Renda fixa"]) {
      expect(html.match(new RegExp(`>${label}<`, "g"))).toHaveLength(1);
    }
    expect(html.match(/Meta<\/span>/g)).toHaveLength(4);
  });

  it("mostra o selo do desbalanceamento como 'x de 8 p.p.' com a dica ao lado", () => {
    const html = renderToStaticMarkup(<AllocationBlock allocation={mixed} />);
    expect(text(html)).toContain("7,3 de 8 p.p.");
    expect(html).toContain("O que é desbalanceamento");
  });

  it("a aplicação do caixa sai como uma linha só em 'O que ela faria hoje'", () => {
    const reason = "Caixa de R$ 3.000,00 aplicado: R$ 1.000,00 em VALE3, R$ 500,00 em ITUB4 e R$ 1.500,00 no CDB";
    const html = renderToStaticMarkup(<AllocationBlock allocation={{ ...mixed, today: [reason] }} />);
    expect(html.match(/<li[ >]/g)).toHaveLength(1);
    expect(html).toContain("Caixa de R$ 3.000,00 aplicado");
  });
});
