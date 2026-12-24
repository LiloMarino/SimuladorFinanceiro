import { describe, expect, it } from "vitest";
import type { FundIssuanceEstimate } from "@/types";
import { estimateNote, estimateRaisedText, estimateReason, isEmptyEstimate } from "./fund-issuance-estimate";

// O dinheiro formatado separa "R$" do valor com espaço não separável
const plain = (text: string) => text.replaceAll(" ", " ");

const estimate = (overrides: Partial<FundIssuanceEstimate> = {}): FundIssuanceEstimate => ({
  quotas_min: "115",
  quotas_max: "130",
  raised_min: "11470",
  raised_max: "12940",
  commission_min: "30",
  commission_max: "60",
  performance: 0.02,
  pool_limited: false,
  ...overrides,
});

const empty = (overrides: Partial<FundIssuanceEstimate> = {}) =>
  estimate({
    quotas_min: "0",
    quotas_max: "0",
    raised_min: "0",
    raised_max: "0",
    commission_min: "0",
    commission_max: "0",
    ...overrides,
  });

describe("isEmptyEstimate", () => {
  it("é vazia só quando nenhum extremo compra cota", () => {
    expect(isEmptyEstimate(empty())).toBe(true);
    expect(isEmptyEstimate(estimate({ quotas_min: "0" }))).toBe(false);
  });
});

describe("estimateRaisedText", () => {
  it("mostra do menor ao maior valor", () => {
    expect(plain(estimateRaisedText(estimate()))).toBe("R$ 11.470,00 a R$ 12.940,00");
  });

  it("mostra um valor só quando os extremos coincidem", () => {
    expect(plain(estimateRaisedText(estimate({ raised_max: "11470" })))).toBe("R$ 11.470,00");
  });
});

describe("estimateNote", () => {
  it("diz as cotas e a comissão que já saiu do dinheiro", () => {
    expect(plain(estimateNote(estimate()))).toBe(
      "115 a 130 cotas, já com a comissão dos banqueiros (R$ 30,00 a R$ 60,00) descontada",
    );
  });

  it("sem comissão diz só as cotas", () => {
    expect(estimateNote(estimate({ commission_min: "0", commission_max: "0", quotas_max: "115" }))).toBe("115 cotas");
  });
});

describe("estimateReason", () => {
  it("gestora abaixo do CDI: diz o desempenho", () => {
    expect(estimateReason(empty({ performance: -0.02 }))).toBe(
      "Nenhum bot acha o preço justo, e o formador de mercado só compra de gestora que rende acima do CDI: a gestora rende 2 pontos abaixo do CDI.",
    );
  });

  it("desempenho igual ao CDI", () => {
    expect(estimateReason(empty({ performance: 0 }))).toContain("rende o mesmo que o CDI");
  });

  it("acima do CDI e sem compra, a parte do formador de mercado não chega a uma cota", () => {
    expect(estimateReason(empty({ performance: 0.03 }))).toContain("não chega a uma cota inteira");
  });

  it("faixa cheia sem limite não tem o que explicar", () => {
    expect(estimateReason(estimate())).toBeNull();
  });

  it("faixa limitada pelo dinheiro dos investidores diz a causa", () => {
    expect(estimateReason(estimate({ pool_limited: true }))).toContain("dinheiro dos investidores");
  });

  it("faixa vazia pelo limite não culpa o desempenho", () => {
    expect(estimateReason(empty({ pool_limited: true }))).toContain("não paga nenhuma cota");
  });
});
