import { describe, expect, it } from "vitest";
import type { GovernmentNotice } from "@/types";
import { endorsementToast } from "./runoff-toast";

describe("endorsementToast", () => {
  const notice = (overrides: Partial<GovernmentNotice>) =>
    ({ kind: "ENDORSEMENT", actor: "Rafa", party_abbr: "MRC", rival_abbr: "PRL", ...overrides }) as GovernmentNotice;

  it("conta o apoio a um finalista", () => {
    expect(endorsementToast(notice({})).title).toBe("Rafa (MRC) declarou apoio ao PRL");
  });

  it("conta a neutralidade quando não há finalista", () => {
    const toast = endorsementToast(notice({ rival_abbr: null }));
    expect(toast.title).toBe("Rafa (MRC) declarou neutralidade");
  });
});
