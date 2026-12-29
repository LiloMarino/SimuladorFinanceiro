import { describe, expect, it } from "vitest";
import type { StrategyInfo } from "@/types";
import { botNameProblem, drawBotName, isDrawnName, namingChanged } from "./bot-names";
import { NAME_MAX_LENGTH, NAME_TOO_LONG } from "./name-limit";

const strategy = {
  name: "Comprar e segurar",
  bot_names: ["Tio Patinhas", "Vovô Investidor", "Paciência"].map((name) => ({ name, params: {} })),
  params: [],
} as unknown as StrategyInfo;

const byAudience = {
  name: "Cotas de gestoras",
  bot_names: [
    { name: "Cotista", params: { audience: "growth" } },
    { name: "Caçador de Ágio", params: { audience: "performance" } },
    { name: "Dona Cota", params: { audience: "income" } },
  ],
  params: [{ key: "audience", default: "performance" }],
} as unknown as StrategyInfo;

describe("drawBotName", () => {
  it("sorteia entre os nomes da estratégia que a sala não tem", () => {
    // Só "Paciência" está livre: qualquer sorteio cai nele
    const taken = ["tio patinhas", "Vovô Investidor"];
    expect(drawBotName(strategy, taken, {}, () => 0)).toBe("Paciência");
    expect(drawBotName(strategy, taken, {}, () => 0.99)).toBe("Paciência");
  });

  it("usa o sorteio para escolher a posição na lista livre", () => {
    // Três livres: 0,5 × 3 = 1,5 → índice 1
    expect(drawBotName(strategy, [], {}, () => 0.5)).toBe("Vovô Investidor");
  });

  it("vira '<estratégia> 2' quando a lista acaba e sobe até o menor número livre", () => {
    const all = ["Tio Patinhas", "Vovô Investidor", "Paciência"];
    expect(drawBotName(strategy, all, {})).toBe("Comprar e segurar 2");
    expect(drawBotName(strategy, [...all, "Comprar e segurar 2"], {})).toBe("Comprar e segurar 3");
  });

  it("sorteia só o nome que pede os parâmetros do bot", () => {
    expect(drawBotName(byAudience, [], { audience: "growth" })).toBe("Cotista");
    expect(drawBotName(byAudience, [], { audience: "income" })).toBe("Dona Cota");
    // Sem o parâmetro vale o padrão da estratégia
    expect(drawBotName(byAudience, [], {})).toBe("Caçador de Ágio");
  });

  it("numera quando o nome do público já está na sala", () => {
    expect(drawBotName(byAudience, ["Dona Cota"], { audience: "income" })).toBe("Cotas de gestoras 2");
  });
});

describe("namingChanged", () => {
  it("acusa a troca que muda o nome que serve, e só ela", () => {
    expect(namingChanged(byAudience, { audience: "performance" }, { audience: "income" })).toBe(true);
    expect(namingChanged(byAudience, {}, { audience: "performance" })).toBe(false);
    expect(namingChanged(byAudience, { quota_pct: "40" }, { quota_pct: "50" })).toBe(false);
    expect(namingChanged(strategy, {}, { audience: "income" })).toBe(false);
  });
});

describe("isDrawnName", () => {
  it("reconhece o nome da lista e o numerado, não o digitado", () => {
    expect(isDrawnName("Paciência", strategy)).toBe(true);
    expect(isDrawnName("Comprar e segurar 7", strategy)).toBe(true);
    expect(isDrawnName("Meu bot", strategy)).toBe(false);
  });
});

describe("nome numerado dentro do limite", () => {
  const long = { name: "Cruzamento de médias 50/200", bot_names: [], params: [] } as unknown as StrategyInfo;

  it("corta o nome da estratégia para caber em 20 caracteres", () => {
    const drawn = drawBotName(long, [], {});
    expect(drawn).toBe("Cruzamento de médi 2");
    expect(drawn.length).toBeLessThanOrEqual(20);
    expect(isDrawnName(drawn, long)).toBe(true);
  });
});

describe("botNameProblem", () => {
  const messages = { missing: "vazio", taken: "repetido" };

  it("recusa o nome que já está na sala, sem distinguir maiúsculas nem espaços nas pontas", () => {
    expect(botNameProblem(" ana ", ["Ana"], messages)).toBe("repetido");
    expect(botNameProblem("Bia", ["Ana"], messages)).toBeNull();
  });

  it("recusa o vazio e o longo demais", () => {
    expect(botNameProblem("   ", [], messages)).toBe("vazio");
    expect(botNameProblem("a".repeat(NAME_MAX_LENGTH + 1), [], messages)).toBe(NAME_TOO_LONG);
  });
});
