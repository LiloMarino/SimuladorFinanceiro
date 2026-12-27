import { describe, expect, it } from "vitest";
import { DOWNGRADED_HOLDING, VALE_OFFER } from "../test/fixtures";
import {
  availableShare,
  buyBlockedReason,
  debentureRateLabel,
  gradeChangeSentence,
  gradeReading,
  issuerLabel,
  markOf,
  recoveryLabel,
} from "./debentures";

// O real formatado separa "R$" do número com espaço que não quebra; o teste compara com espaço comum
const plain = (text: string | null) => text?.replaceAll("\u00a0", " ");

describe("textos da debênture", () => {
  it("escreve a taxa como o índice mais o adicional", () => {
    expect(debentureRateLabel("CDI", "0.015")).toBe("CDI + 1,5%");
    expect(debentureRateLabel("IPCA", "0.0634")).toBe("IPCA + 6,34%");
  });

  it("põe o código da ação ao lado da empresa da bolsa, e só o nome na de jogador", () => {
    expect(issuerLabel(VALE_OFFER.issuer)).toBe("Vale · VALE3");
    expect(issuerLabel({ name: "Padaria do Zé", ticker: null, company_id: 3 })).toBe("Padaria do Zé");
  });

  it("lê a nota da ação pelas duas partes da conta", () => {
    expect(gradeReading({ grade: "A", volatility: "0.30", drawdown: "0.15" })).toBe(
      "A ação oscila 30% ao ano e está 15% abaixo do pico de 12 meses: 30 + 15 = 45, nota A.",
    );
    expect(gradeReading({ grade: "AAA", volatility: "0.22", drawdown: "0" })).toBe(
      "A ação oscila 22% ao ano e está no pico de 12 meses: 22 + 0 = 22, nota AAA.",
    );
  });

  it("sem nota não há leitura", () => {
    expect(gradeReading({ grade: null, volatility: null, drawdown: null })).toBeNull();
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
    expect(plain(recoveryLabel(null, null))).toBe("o que a liquidação da empresa render");
  });

  it("mede quanto da emissão ainda está à venda", () => {
    expect(availableShare(VALE_OFFER)).toBeCloseTo(0.4167, 3);
    expect(availableShare({ available: "0", volume: "0" })).toBe(0);
  });
});

describe("o que trava a compra", () => {
  it("pede um valor, o mínimo da emissão, o que resta e o caixa, nessa ordem", () => {
    expect(plain(buyBlockedReason(0, VALE_OFFER, 50000))).toBe("Digite quanto quer investir.");
    expect(plain(buyBlockedReason(500, VALE_OFFER, 50000))).toBe("O mínimo desta emissão é R$ 1.000,00.");
    expect(plain(buyBlockedReason(2_000_000, VALE_OFFER, 5_000_000))).toBe("Restam R$ 1.250.000,00 desta emissão.");
    expect(plain(buyBlockedReason(60000, VALE_OFFER, 50000))).toBe("Você tem R$ 50.000,00 em caixa.");
    expect(buyBlockedReason(20000, VALE_OFFER, 50000)).toBeNull();
  });
});
