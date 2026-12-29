import { describe, expect, it } from "vitest";
import { holderLabel, oneIssuerLabel, offersDescription, paperLabel } from "./issuers";

describe("textos da página Ofertas públicas", () => {
  it("só gestoras falam de cota e de cotista", () => {
    expect(offersDescription(["fund"])).toBe(
      "Cotas novas vendidas pela própria gestora, a preço fixo e por tempo limitado. A compra sai pelo detalhe da cota, na renda variável.",
    );
    expect(holderLabel(["fund"])).toBe("cotista");
  });

  it("banco e empresa falam de ação", () => {
    expect(paperLabel(["bank", "company"])).toBe("a ação");
    expect(holderLabel(["bank", "company"])).toBe("acionista");
  });

  it("com os três tipos junta cotas e ações", () => {
    expect(offersDescription(["fund", "bank", "company"])).toBe(
      "Cotas e ações novas vendidas pela própria gestora, pelo próprio banco ou pela própria empresa, a preço fixo e por tempo limitado. A compra sai pelo detalhe do papel, na renda variável.",
    );
    expect(oneIssuerLabel(["fund", "bank", "company"])).toBe("uma gestora, um banco ou uma empresa");
  });
});
