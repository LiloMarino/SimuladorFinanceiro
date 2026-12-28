import { describe, expect, it } from "vitest";
import type { BankRoom, Pending } from "@/types";
import { bankBlocks, bankPendingCount, bankStage, roomTotalCredit } from "./bank-room";

const bank = (id: number, owner: number, credit: string) =>
  ({ id, owner_player_id: owner, credit, offer_quotas: null, listed_on: null }) as BankRoom["banks"][number];

const pending = (key: string, type: Pending["type"]) => ({ key, type }) as Pending;

describe("lista de bancos", () => {
  const banks = [bank(1, 7, "100.50"), bank(2, 3, "200"), bank(3, 7, "0")];

  it("separa o banco de quem vê dos outros", () => {
    const { own, others } = bankBlocks(banks, 3);
    expect(own.map((item) => item.id)).toEqual([2]);
    expect(others.map((item) => item.id)).toEqual([1, 3]);
  });

  it("soma o crédito da sala", () => {
    expect(roomTotalCredit(banks)).toBe(300.5);
  });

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
