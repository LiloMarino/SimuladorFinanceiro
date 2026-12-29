import { describe, expect, it } from "vitest";
import {
  conveneBlockReason,
  frozenNotice,
  holderRole,
  holdingText,
  premiumMath,
  type VentureShares,
} from "./share-rules";

const rules = {
  offer_sessions: 5,
  preference_sessions: 5,
  leftover_sessions: 5,
  assembly_sessions: 5,
  invite_sessions: 5,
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

describe("papel do acionista", () => {
  const holder = { kind: "player" as const, player_id: 1, nickname: "Ana", color: null, quotas: "10", share: "0.1" };

  it("separa o dono, o formador de mercado, o bot e o jogador", () => {
    expect(holderRole(holder, 1)).toBe("Dono");
    expect(holderRole(holder, 2)).toBe("Acionista");
    expect(holderRole({ ...holder, kind: "bot" }, 2)).toBe("Bot");
    expect(holderRole({ ...holder, kind: "maker", player_id: null }, 1)).toBe("Formador de mercado");
  });
});

describe.each([
  { theEntity: "o banco", ofEntity: "do banco", alone: "sozinho", of: "do" as const },
  { theEntity: "a empresa", ofEntity: "da empresa", alone: "sozinha", of: "da" as const },
])("assembleia e governo, para $theEntity", (words) => {
  const panel = { convene_quotas: "150", my_quotas: "100" };
  const option = (
    block: VentureShares["assembly"]["options"][number]["block"],
    next: string | null = null,
  ): VentureShares["assembly"]["options"][number] => ({
    agenda: "REPLACE_MANAGER",
    can_convene: block === null,
    block,
    next_allowed_on: next,
  });

  it("escreve o motivo de quem não pode convocar", () => {
    expect(conveneBlockReason(option(null), panel, words)).toBeNull();
    expect(conveneBlockReason(undefined, panel, words)).toBeNull();
    expect(conveneBlockReason(option("share"), panel, words)).toBe(
      `Convocar exige 150 ações (10% ${words.ofEntity}) e você tem 100.`,
    );
    expect(conveneBlockReason(option("interval"), panel, words)).toBe(
      "Há uma assembleia de troca de dono a cada 3 meses.",
    );
    expect(conveneBlockReason(option("interval", "2015-09-01"), panel, words)).toContain("convocada em 01/09/2015.");
    expect(conveneBlockReason(option("unlisted"), panel, words)).toBe(
      `A assembleia só existe depois que ${words.theEntity} abre o capital.`,
    );
    expect(conveneBlockReason(option("manager"), panel, words)).toBe("A assembleia não abre agora.");
  });

  it("conta a quem olha quantas ações são dele", () => {
    const shares = { name: "Aurora", my_quotas: "0", quotas: "1000" };
    expect(holdingText(words, shares)).toBe(`Você ainda não tem ações ${words.of} Aurora`);
    expect(holdingText(words, { ...shares, my_quotas: "250" })).toBe("Você tem 250 ações (25,0%)");
  });

  it("diz a quem governa até quando vai o automático e quando as decisões voltam", () => {
    expect(frozenNotice("2015-12-31", words)).toEqual({
      title: `Você governa o país: ${words.theEntity} segue ${words.alone} com o último plano até 31/12/2015.`,
      detail: "As decisões voltam em 01/01/2016.",
    });
  });
});
