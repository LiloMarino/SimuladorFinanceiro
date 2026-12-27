import { describe, expect, it } from "vitest";
import { participation, voteShares, type AssemblyTally } from "./assembly";

const tally = (over: Partial<AssemblyTally> = {}): AssemblyTally => ({
  in_favor: "200",
  against: "300",
  abstention: "500",
  total: "1000",
  missing_to_win: "101",
  ...over,
});

describe("placar", () => {
  it("o peso de cada lado é entre as cotas que votaram", () => {
    expect(voteShares(tally())).toEqual({ favor: 0.4, against: 0.6 });
  });

  it("sem voto nenhum, nenhum lado pesa", () => {
    expect(voteShares(tally({ in_favor: "0", against: "0" }))).toEqual({ favor: 0, against: 0 });
  });

  it("a participação desconta quem não vota do total", () => {
    expect(participation(tally(), "200")).toEqual({ voted: 500, eligible: 800, share: 0.625 });
    expect(participation(tally({ total: "0" }), "0").share).toBe(0);
  });
});
