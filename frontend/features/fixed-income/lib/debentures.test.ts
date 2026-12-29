import { describe, expect, it } from "vitest";
import { DOWNGRADED_HOLDING, VALE_OFFER } from "../test/fixtures";
import {
  buyBlockedReason,
  debentureRateLabel,
  defaultRiskSentence,
  gradeChangeSentence,
  markOf,
  recoveryLabel,
} from "./debentures";

// O formato de reais usa espaço que não quebra a linha; aqui ele vira espaço comum
const plain = (text: string | null) => text?.replace(/\u00a0/g, " ");

describe("textos da debênture", () => {
  it("escreve a taxa como o índice mais o adicional", () => {
    expect(debentureRateLabel("CDI", "0.015")).toBe("CDI + 1,5%");
    expect(debentureRateLabel("IPCA", "0.0634")).toBe("IPCA + 6,34%");
  });

  it("diz o que a nota fez com o preço desde a compra", () => {
    expect(gradeChangeSentence(DOWNGRADED_HOLDING)).toContain("caiu de A para CCC");
    expect(gradeChangeSentence({ grade_at_purchase: "BB", grade: "BBB" })).toContain("subiu de BB para BBB");
    expect(gradeChangeSentence({ grade_at_purchase: "A", grade: "A" })).toContain("está na curva");
  });

  it("a perda pela nota é o preço do dia menos a curva", () => {
    expect(markOf(DOWNGRADED_HOLDING)).toBeCloseTo(-831.03, 2);
  });

  it("o calote de empresa de jogador paga o que a liquidação render", () => {
    expect(plain(recoveryLabel("1000", "7000"))).toBe("entre R$ 1.000,00 e R$ 7.000,00");
    expect(recoveryLabel(null, null)).toBe("o que a liquidação da empresa render");
  });
});

describe("o risco de calote em palavras", () => {
  it("só a nota CCC dá calote, e a empresa de jogador quebra pelo caixa dela", () => {
    expect(defaultRiskSentence({ credit_grade: "AA", ticker: "VALE3" })).toContain("nenhuma empresa dá calote");
    expect(defaultRiskSentence({ credit_grade: "CCC", ticker: "GOLL4" })).toContain("de cada 100 empresas");
    expect(defaultRiskSentence({ credit_grade: "A", ticker: null })).toContain("empresa de um jogador");
  });
});

describe("o que trava a compra", () => {
  it("pede um valor, o mínimo da emissão, o que resta e o caixa, nessa ordem", () => {
    expect(buyBlockedReason(0, VALE_OFFER, 50000)).toBe("Digite quanto quer investir.");
    expect(plain(buyBlockedReason(500, VALE_OFFER, 50000))).toBe("O mínimo desta emissão é R$ 1.000,00.");
    expect(plain(buyBlockedReason(2_000_000, VALE_OFFER, 5_000_000))).toBe("Restam R$ 1.250.000,00 desta emissão.");
    expect(plain(buyBlockedReason(60000, VALE_OFFER, 50000))).toBe("Você tem R$ 50.000,00 em caixa.");
    expect(buyBlockedReason(20000, VALE_OFFER, 50000)).toBeNull();
  });
});
