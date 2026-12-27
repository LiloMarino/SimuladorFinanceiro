import { describe, expect, it } from "vitest";
import { contributionPrice, holderRole, premiumMath } from "./bank-shares";

const rules = {
  offer_sessions: 5,
  preference_sessions: 5,
  leftover_sessions: 5,
  premium_factor: "2",
  premium_limit: "0.20",
  premium_min_months: 3,
};

describe("conta do prêmio", () => {
  it("mostra o ROE, a SELIC, o fator e o prêmio", () => {
    expect(premiumMath({ roe: "0.20", selic: "0.12", premium: "0.16", rules })).toBe(
      "ROE de 20,00% menos SELIC de 12,00% dá 8,00%; vezes 2, prêmio de 16,00%.",
    );
  });

  it("diz quando o prêmio bate no limite", () => {
    expect(premiumMath({ roe: "0.30", selic: "0.12", premium: "0.20", rules })).toContain("limitado a 20,00%");
  });

  it("sem meses suficientes, o prêmio é zero", () => {
    expect(premiumMath({ roe: null, selic: "0.12", premium: "0", rules })).toBe(
      "Com menos de 3 meses fechados, o prêmio é zero.",
    );
  });
});

describe("preço do aporte", () => {
  it("sobe com o tamanho do aporte enquanto há prêmio", () => {
    expect(contributionPrice("116", "0.00016", 0)).toBe(116);
    expect(contributionPrice("116", "0.00016", 20_000)).toBe(119.2);
  });

  it("sem prêmio, é o mesmo para qualquer valor", () => {
    expect(contributionPrice("100.64", "0", 20_000)).toBe(100.64);
  });
});

describe("papel do acionista", () => {
  const holder = { kind: "player" as const, player_id: 1, nickname: "Ana", color: null, quotas: "10", share: "0.1" };

  it("separa o dono, o formador de mercado, o bot e o jogador", () => {
    expect(holderRole(holder, 1)).toBe("Dono");
    expect(holderRole(holder, 2)).toBe("Acionista");
    expect(holderRole({ ...holder, kind: "bot" }, 2)).toBe("Bot");
    expect(holderRole({ ...holder, kind: "maker", player_id: null }, 1)).toBe("Formador de mercado");
  });
});
