import { describe, expect, it } from "vitest";
import { foundBlock } from "./company-found";

// O formato de reais usa espaço que não quebra a linha; aqui ele vira espaço comum
const plain = (text: string | undefined) => text?.replace(/\u00a0/g, " ");

const ready = {
  name: "Lojas Ipê",
  tickerFree: true,
  sector: "RETAIL" as const,
  capitalText: "120.000,00",
  cash: "150000.00",
  minCapital: "100000.00",
};

describe("fundar a empresa", () => {
  it("libera com nome, sigla livre, setor e capital entre o mínimo e o caixa", () => {
    expect(foundBlock(ready)).toBeNull();
  });

  it("pede o que falta, na ordem do formulário", () => {
    expect(foundBlock({ ...ready, name: "  ab " })?.field).toBe("name");
    expect(foundBlock({ ...ready, tickerFree: false })?.field).toBe("ticker");
    expect(foundBlock({ ...ready, sector: null })?.reason).toBe("Escolha o setor.");
  });

  it("recusa o capital abaixo do mínimo da sala ou acima do caixa", () => {
    expect(plain(foundBlock({ ...ready, capitalText: "99.999,99" })?.reason)).toBe(
      "O mínimo desta sala é R$ 100.000,00.",
    );
    expect(foundBlock({ ...ready, capitalText: "150.000,01" })?.reason).toBe("Passa do seu caixa.");
  });
});
