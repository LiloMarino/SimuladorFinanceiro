import { describe, expect, it } from "vitest";
import { issuanceRefusal, purchaseRoom } from "./purchase-room";

describe("o que ainda cabe aplicar", () => {
  it("o que resta da emissão do banco limita a boleta", () => {
    expect(purchaseRoom({ player_cap: null, available: "1500.00" }, 0)).toEqual({ room: 1500, limitedBy: "issuance" });
    expect(purchaseRoom({ player_cap: "10000", available: "1500.00" }, 2000)).toEqual({
      room: 1500,
      limitedBy: "issuance",
    });
    expect(issuanceRefusal(1500)).toContain("aplique até esse valor");
    expect(issuanceRefusal(0)).toContain("esgotou");
  });

  it("o teto por jogador continua valendo quando é o menor", () => {
    expect(purchaseRoom({ player_cap: "1000", available: "5000" }, 400)).toEqual({ room: 600, limitedBy: "cap" });
  });

  it("título comum não tem limite", () => {
    expect(purchaseRoom({ player_cap: null, available: null }, 400)).toEqual({ room: Infinity, limitedBy: null });
  });
});
