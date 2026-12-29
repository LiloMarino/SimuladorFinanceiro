import { describe, expect, it } from "vitest";
import type { FundRoomItem, Pending } from "@/types";
import { isHeldBy, operates, roomLostFund, roomNetWorth, roomPendingCount, roomShareOf } from "./fund-room";

const ME = 7;

const fund = (over: Partial<FundRoomItem>): FundRoomItem =>
  ({
    id: 1,
    manager_player_id: 1,
    founder_player_id: 1,
    leave_manager_player_id: null,
    frozen_until: null,
    automatic: false,
    manager_since: null,
    i_comanage: false,
    my_quotas: "0",
    quotas: "1000",
    nav: "100",
    ...over,
  }) as FundRoomItem;

describe("isHeldBy", () => {
  it("vale para quem gere e para quem está em licença, não para os outros", () => {
    expect(isHeldBy(fund({ manager_player_id: ME }), ME)).toBe(true);
    expect(isHeldBy(fund({ leave_manager_player_id: ME }), ME)).toBe(true);
    expect(isHeldBy(fund({}), ME)).toBe(false);
  });
});

describe("patrimônio e parte", () => {
  it("o patrimônio é o patrimônio por cota vezes as cotas, e nulo sem patrimônio por cota", () => {
    expect(roomNetWorth(fund({ nav: "110.44", quotas: "1000" }))).toBeCloseTo(110440);
    expect(roomNetWorth(fund({ nav: null }))).toBeNull();
  });

  it("a parte do jogador é a fração das cotas, e zero sem cotas em circulação", () => {
    expect(roomShareOf(fund({ my_quotas: "250", quotas: "1000" }))).toBe(0.25);
    expect(roomShareOf(fund({ my_quotas: "0", quotas: "0" }))).toBe(0);
  });
});

describe("co-gestor", () => {
  it("opera a gestora, sem que isso conte como ter gestora para fundar", () => {
    const comanaged = fund({ id: 1, i_comanage: true, my_quotas: "10" });

    expect(operates(comanaged, ME)).toBe(true);
    expect(isHeldBy(comanaged, ME)).toBe(false);
  });
});

describe("roomLostFund", () => {
  it("é a gestora fundada pelo jogador que ele não gere, enquanto ele não tem outra", () => {
    const lost = fund({ id: 1, founder_player_id: ME, manager_player_id: 3 });

    expect(roomLostFund([lost], ME)?.id).toBe(1);
    expect(roomLostFund([lost, fund({ id: 2, manager_player_id: ME, founder_player_id: ME })], ME)).toBeUndefined();
    expect(roomLostFund([lost], 99)).toBeUndefined();
  });

  it("a gestora em licença não está perdida: ela volta", () => {
    expect(
      roomLostFund([fund({ founder_player_id: ME, manager_player_id: 3, leave_manager_player_id: ME })], ME),
    ).toBeUndefined();
  });
});

describe("roomPendingCount", () => {
  const item = (over: Partial<Pending>): Pending => ({ fund_id: 1, type: "FUND_ASSEMBLY_VOTE", ...over }) as Pending;

  it("conta as decisões da gestora e ignora as de outras e as que não são decisão", () => {
    const pending = [
      item({}),
      item({ type: "DIRECTED_ISSUANCE_OFFER" }),
      item({ fund_id: 2 }),
      item({ type: "NEGATIVE_CASH" }),
    ];

    expect(roomPendingCount(pending, 1)).toBe(2);
  });
});
