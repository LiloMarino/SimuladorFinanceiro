import { describe, expect, it } from "vitest";
import { answersRequest, type PreviewRequest } from "./preview-request";

const request: PreviewRequest = { account: "personal", amount: "5000", termMonths: 24, bankId: null };
const event = { account: null, amount: "5000.00", term_months: 24, bank_id: null };

describe("answersRequest", () => {
  it("aceita o aviso do pedido que está na tela", () => {
    expect(answersRequest(event, request)).toBe(true);
    expect(answersRequest({ ...event, account: 7 }, { ...request, account: 7 })).toBe(true);
  });

  it.each([
    ["outra conta", { account: 7 }],
    ["outro valor", { amount: "6000" }],
    ["outro prazo", { term_months: 12 }],
    ["outro banco", { bank_id: 3 }],
  ])("descarta o aviso de %s", (_name, other) => {
    expect(answersRequest({ ...event, ...other }, request)).toBe(false);
  });

  it("confere só a conta e o valor no pedido sem prazo nem banco", () => {
    expect(answersRequest({ account: null, amount: "0" }, { account: "personal", amount: "0" })).toBe(true);
  });

  it("o total (sem valor) só casa com o total", () => {
    expect(answersRequest({ account: null, amount: null }, { account: "personal", amount: null })).toBe(true);
    expect(answersRequest({ account: null, amount: null }, { account: "personal", amount: "0" })).toBe(false);
    expect(answersRequest({ account: null, amount: "0" }, { account: "personal", amount: null })).toBe(false);
  });
});
