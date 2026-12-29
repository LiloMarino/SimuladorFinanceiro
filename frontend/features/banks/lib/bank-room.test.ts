import { describe, expect, it } from "vitest";
import type { Pending } from "@/types";
import { bankPendingCount, bankStage } from "./bank-room";

const pending = (key: string, type: Pending["type"]) => ({ key, type }) as Pending;

describe("bancos da sala", () => {
  it("diz a etapa do capital", () => {
    expect(bankStage({ offer_quotas: null, listed_on: null })).toBe("closed");
    expect(bankStage({ offer_quotas: "100", listed_on: null })).toBe("offer");
    expect(bankStage({ offer_quotas: null, listed_on: "2013-05-10" })).toBe("listed");
  });

  it("conta só as decisões do banco pedido", () => {
    const items = [
      pending("BANK_ASSEMBLY_VOTE:1", "BANK_ASSEMBLY_VOTE"),
      pending("BANK_ASSEMBLY_INVITE:1", "BANK_ASSEMBLY_INVITE"),
      pending("BANK_ASSEMBLY_VOTE:11", "BANK_ASSEMBLY_VOTE"),
      pending("FUND_ASSEMBLY_VOTE:1", "FUND_ASSEMBLY_VOTE"),
    ];
    expect(bankPendingCount(items, 1)).toBe(2);
    expect(bankPendingCount(items, 2)).toBe(0);
  });
});
