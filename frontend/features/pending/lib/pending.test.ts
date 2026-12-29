import { describe, expect, it } from "vitest";
import type { Pending } from "@/types";
import { bornSince, menuDotSeverity, pendingTarget, severeCount, severeLabel } from "./pending";

function pending(overrides: Partial<Pending>): Pending {
  return {
    key: "CASH_SHORT",
    type: "CASH_SHORT",
    severity: "WARNING",
    title: "Caixa não cobre a próxima parcela",
    detail: "Faltam R$ 920,00 até 05/04",
    resolves: "Some quando o caixa cobre; no vencimento, vira atraso",
    loan_id: null,
    fund_id: null,
    ...overrides,
  };
}

describe("pendingTarget", () => {
  it("leva o pagamento do atraso ao empréstimo da pendência", () => {
    const item = pending({ type: "OVERDUE_INSTALLMENT", loan_id: "abc" });

    expect(pendingTarget(item)).toEqual({ label: "Pagar", to: "/credit?pagar=abc" });
  });

  it("abre o diálogo de hoje na página da eleição", () => {
    expect(pendingTarget(pending({ type: "VICE_INVITE" }))).toEqual({
      label: "Responder",
      to: "/election",
      state: { dialog: "vice" },
    });
    expect(pendingTarget(pending({ type: "CAMPAIGN_OPEN" })).state).toEqual({ dialog: "campaign" });
    expect(pendingTarget(pending({ type: "FEDERATION_PROPOSAL" })).state).toEqual({ dialog: "federation-answer" });
  });

  it("leva a chamada de margem à página do ativo chamado", () => {
    const item = pending({ type: "MARGIN_CALL", key: "MARGIN_CALL:ABCD3" });

    expect(pendingTarget(item)).toEqual({ label: "Ver ativo", to: "/variable-income/ABCD3" });
  });

  it("leva a chamada de margem da gestora à carteira dela", () => {
    const item = pending({ type: "MARGIN_CALL", key: "MARGIN_CALL:ABCD3:7", fund_id: 7 });

    expect(pendingTarget(item)).toEqual({ label: "Ver carteira da gestora", to: "/funds/7?tab=portfolio" });
  });

  it("leva o convite da assembleia à página da gestora", () => {
    const item = pending({ type: "FUND_ASSEMBLY_INVITE", key: "FUND_ASSEMBLY_INVITE:7" });

    expect(pendingTarget(item)).toEqual({ label: "Responder", to: "/funds/7" });
  });

  it("leva a votação aberta à aba Assembleia da gestora", () => {
    const item = pending({ type: "FUND_ASSEMBLY_VOTE", key: "FUND_ASSEMBLY_VOTE:7:FEE_INCREASE", fund_id: 7 });

    expect(pendingTarget(item)).toEqual({ label: "Votar", to: "/funds/7?tab=assembly" });
  });

  it("leva a proposta de contrato à aba Contratos da empresa que recebeu", () => {
    const item = pending({ type: "SUPPLY_PROPOSAL", key: "SUPPLY_PROPOSAL:3:22" });

    expect(pendingTarget(item)).toEqual({ label: "Responder", to: "/companies/3?tab=contracts" });
  });

  it("leva o convite e a votação da empresa à aba Assembleia dela", () => {
    const invite = pending({ type: "COMPANY_ASSEMBLY_INVITE", key: "COMPANY_ASSEMBLY_INVITE:3" });
    const vote = pending({ type: "COMPANY_ASSEMBLY_VOTE", key: "COMPANY_ASSEMBLY_VOTE:3" });

    expect(pendingTarget(invite)).toEqual({ label: "Responder", to: "/companies/3?tab=assembly" });
    expect(pendingTarget(vote)).toEqual({ label: "Votar", to: "/companies/3?tab=assembly" });
  });

  it("leva o convite de co-gestor à página da gestora", () => {
    const item = pending({ type: "COMANAGER_INVITE", key: "COMANAGER_INVITE:4" });

    expect(pendingTarget(item)).toEqual({ label: "Responder", to: "/funds/4" });
  });
});

describe("pendências de gestora", () => {
  it("leva a oferta de cotas novas à página da gestora", () => {
    const item = pending({ type: "DIRECTED_ISSUANCE_OFFER", key: "DIRECTED_ISSUANCE_OFFER:9", fund_id: 9 });

    expect(pendingTarget(item)).toEqual({ label: "Responder", to: "/funds/9" });
  });

  it("leva o atraso e o caixa curto do crédito da gestora à página dela", () => {
    expect(pendingTarget(pending({ type: "OVERDUE_INSTALLMENT", loan_id: "abc", fund_id: 4 })).to).toBe("/funds/4");
    expect(pendingTarget(pending({ type: "CASH_SHORT", fund_id: 4 })).to).toBe("/funds/4");
  });

  it("mantém o crédito pessoal na página de Crédito", () => {
    expect(pendingTarget(pending({ type: "CASH_SHORT" })).to).toBe("/credit");
  });
});

describe("severeCount", () => {
  it("conta só as graves", () => {
    const items = [
      pending({ key: "a", severity: "SEVERE" }),
      pending({ key: "b", severity: "WARNING" }),
      pending({ key: "c", severity: "SEVERE" }),
    ];

    expect(severeCount(items)).toBe(2);
    expect(severeLabel(2)).toBe("2 graves");
    expect(severeLabel(1)).toBe("1 grave");
  });
});

describe("bornSince", () => {
  it("devolve as chaves que a leitura anterior não tinha", () => {
    const items = [pending({ key: "a" }), pending({ key: "b" })];

    expect(bornSince(new Set(["a"]), items).map((item) => item.key)).toEqual(["b"]);
  });
});

describe("convites acumulados", () => {
  it("duas pendências do mesmo tipo, de chapas diferentes, têm chaves distintas e levam ao mesmo diálogo", () => {
    const items = [
      pending({ key: "VICE_INVITE:1", type: "VICE_INVITE" }),
      pending({ key: "VICE_INVITE:2", type: "VICE_INVITE" }),
    ];

    expect(new Set(items.map((item) => item.key)).size).toBe(2);
    expect(items.map((item) => pendingTarget(item).state)).toEqual([{ dialog: "vice" }, { dialog: "vice" }]);
    expect(bornSince(new Set(["VICE_INVITE:1"]), items).map((item) => item.key)).toEqual(["VICE_INVITE:2"]);
  });
});

describe("menuDotSeverity", () => {
  it("some quando nenhuma pendência leva à página do item", () => {
    const items = [pending({ type: "VICE_INVITE" })];

    expect(menuDotSeverity(items, "/strategies")).toBeUndefined();
    expect(menuDotSeverity(undefined, "/election")).toBeUndefined();
  });

  it("é âmbar quando só há avisos e vermelho quando alguma é grave", () => {
    const warning = pending({ type: "SELIC_MEETING", severity: "WARNING" });
    const severe = pending({ type: "IMPEACHMENT_RISK", severity: "SEVERE" });

    expect(menuDotSeverity([warning], "/government")).toBe("WARNING");
    expect(menuDotSeverity([warning, severe], "/government")).toBe("SEVERE");
  });

  it("a votação aberta num banco acende a linha dele", () => {
    const items = [pending({ type: "BANK_ASSEMBLY_VOTE", key: "BANK_ASSEMBLY_VOTE:3" })];

    expect(menuDotSeverity(items, "/banks/3")).toBe("WARNING");
    expect(menuDotSeverity(items, "/banks/4")).toBeUndefined();
  });

  it("a parcela em atraso acende Crédito na conta pessoal e a gestora na conta dela", () => {
    const personal = [pending({ type: "OVERDUE_INSTALLMENT", severity: "SEVERE", loan_id: "abc" })];
    const managed = [pending({ type: "OVERDUE_INSTALLMENT", severity: "SEVERE", loan_id: "abc", fund_id: 4 })];

    expect(menuDotSeverity(personal, "/credit")).toBe("SEVERE");
    expect(menuDotSeverity(managed, "/credit")).toBeUndefined();
    expect(menuDotSeverity(managed, "/funds/4")).toBe("SEVERE");
  });
});
