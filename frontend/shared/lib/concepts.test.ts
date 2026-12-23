import { describe, expect, it } from "vitest";
import { CONCEPTS } from "./concepts";

const pages = Object.keys(import.meta.glob("../../../docs/docs/**/*.md"));

describe("catálogo de conceitos", () => {
  it("leva cada conceito a uma página que existe na documentação", () => {
    const missing = Object.values(CONCEPTS)
      .map((concept) => concept.docs)
      .filter((docs) => !pages.includes(`../../../docs/docs/${docs}.md`));
    expect(missing).toEqual([]);
  });
});

describe("Banco Central na partida", () => {
  const bank = CONCEPTS.centralBank.now;

  it("sem nada do governo, segue a Selic da história", () => {
    expect(bank({ by_government: false, selic: "0.1", history_selic: "0.1" })).toBe(
      "Selic de 10,00%, a mesma da história.",
    );
  });

  it("autônomo, diz quanto está acima da história pela inflação do governo", () => {
    expect(bank({ by_government: false, selic: "0.112", history_selic: "0.1" })).toBe(
      "Selic de 11,20%, 1,20 ponto acima da história (10,00%), pela inflação que o governo pôs.",
    );
  });

  it("com o presidente decidindo, o Banco Central não reage", () => {
    expect(bank({ by_government: true, selic: "0.09", history_selic: "0.1" })).toBe(
      "Quem decide é o presidente: Selic de 9,00%, contra 10,00% na história. O Banco Central não reage.",
    );
  });
});

describe("ligações da economia na partida", () => {
  it("diz quando o efeito do juro ainda não chegou à inflação", () => {
    expect(CONCEPTS.lag.now({ gap: "-0.02", inflation: "0" })).toBe(
      "No último mês, o juro real ficou 2,0 pontos abaixo do da história. O efeito ainda não chegou ao IPCA.",
    );
  });

  it("diz quanto o desemprego soma à inflação", () => {
    expect(CONCEPTS.phillips.now({ gap: "-0.01", inflation: "0.35" })).toBe(
      "Desemprego 1,0 ponto abaixo do da história: soma 0,35 ponto ao IPCA.",
    );
  });
});
