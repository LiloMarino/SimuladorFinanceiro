import { describe, expect, it } from "vitest";
import { tabFrom, visibleTabs } from "./company-tabs";

describe("abas da empresa", () => {
  it("o dono vê as seis", () => {
    expect(visibleTabs(true, "RETAIL")).toEqual(["actions", "result", "contracts", "capture", "holders", "assembly"]);
  });

  it("o visitante vê só as públicas", () => {
    expect(visibleTabs(false, "INDUSTRY")).toEqual(["actions", "holders", "assembly"]);
  });

  it("a exportadora fica sem Contratos", () => {
    expect(visibleTabs(true, "EXPORTER")).toEqual(["actions", "result", "capture", "holders", "assembly"]);
  });

  it("a aba que não existe para o jogador cai em Suas ações", () => {
    expect(tabFrom("capture", visibleTabs(true, "RETAIL"))).toBe("capture");
    expect(tabFrom("capture", visibleTabs(false, "RETAIL"))).toBe("actions");
    expect(tabFrom("shares", visibleTabs(true, "RETAIL"))).toBe("actions");
    expect(tabFrom(null, visibleTabs(true, "RETAIL"))).toBe("actions");
  });
});
