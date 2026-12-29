import { describe, expect, it } from "vitest";
import type { MyVentures } from "@/types";
import { activeMenuPage } from "./active-menu-page";

const ventures: MyVentures["ventures"] = [{ kind: "bank", id: 3, name: "Banco Aura", role: "manager" }];

describe("activeMenuPage", () => {
  it("acende a linha do negócio do jogador", () => {
    expect(activeMenuPage("banks/3", ventures)).toBe("banks/3");
  });

  it("acende Negócios da sala no negócio de outro", () => {
    expect(activeMenuPage("banks/4", ventures)).toBe("ventures");
    expect(activeMenuPage("funds/3", ventures)).toBe("ventures");
  });

  it("acende Fundar negócio no formulário de fundar", () => {
    expect(activeMenuPage("companies/new", ventures)).toBe("ventures/new");
    expect(activeMenuPage("ventures/new", ventures)).toBe("ventures/new");
  });

  it("deixa as outras páginas como estão", () => {
    expect(activeMenuPage("variable-income/PETR4", ventures)).toBe("variable-income/PETR4");
  });
});
