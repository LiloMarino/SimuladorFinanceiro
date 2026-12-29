import { describe, expect, it } from "vitest";
import { Wallet } from "lucide-react";
import type { NavItem } from "@/types";
import { isNavItemVisible } from "./nav-visibility";

const base = { label: "Item", endpoint: "/item", icon: Wallet, group: "Vida e profissão" } as const;
const lifePage: NavItem = { ...base, key: "life", expansion: "life", outsideIndependence: true };
const profession: NavItem = { ...base, key: "profession", professionsOnly: true };

const match = {
  game_type: "CLASSIC",
  salary_mode: "PROFESSIONS",
  life_enabled: true,
  government_enabled: false,
  funds_enabled: false,
  bank_enabled: false,
  company_enabled: false,
  derivatives_enabled: false,
} as const;

const visible = (item: NavItem, over: Partial<Parameters<typeof isNavItemVisible>[1]> = {}) =>
  isNavItemVisible(item, { ...match, ...over }, false);

describe("menu da vida financeira", () => {
  it("mostra a página própria nos tipos com a expansão ligada", () => {
    expect(visible(lifePage)).toBe(true);
    expect(visible(lifePage, { game_type: "GOAL_RACE" })).toBe(true);
    expect(visible(lifePage, { life_enabled: false })).toBe(false);
  });

  it("no viver de renda a vida financeira mora na Meta", () => {
    expect(visible(lifePage, { game_type: "FINANCIAL_INDEPENDENCE" })).toBe(false);
    expect(visible(profession, { game_type: "FINANCIAL_INDEPENDENCE" })).toBe(true);
  });

  it("mostra a profissão só com a expansão e uma profissão por jogador", () => {
    expect(visible(profession)).toBe(true);
    expect(visible(profession, { salary_mode: "EQUAL" })).toBe(false);
    expect(visible(profession, { life_enabled: false })).toBe(false);
  });
});

describe("menu de Ofertas públicas", () => {
  const offers: NavItem = { ...base, key: "offers", expansion: ["funds", "bank", "company"] };

  it("aparece com qualquer uma das expansões que vendem ligada", () => {
    expect(visible(offers)).toBe(false);
    expect(visible(offers, { funds_enabled: true })).toBe(true);
    expect(visible(offers, { bank_enabled: true })).toBe(true);
    expect(visible(offers, { company_enabled: true })).toBe(true);
  });
});

describe("menu dos contratos futuros", () => {
  const futures: NavItem = { ...base, key: "futures", derivativesOnly: true };

  it("aparece só com a regra de opções e futuros ligada", () => {
    expect(visible(futures)).toBe(false);
    expect(visible(futures, { derivatives_enabled: true })).toBe(true);
  });
});

describe("menu do banco", () => {
  const bank: NavItem = { ...base, key: "banks", expansion: "bank" };

  it("aparece só com a Expansão Banco ligada", () => {
    expect(visible(bank)).toBe(false);
    expect(visible(bank, { bank_enabled: true })).toBe(true);
    expect(isNavItemVisible(bank, null, false)).toBe(false);
  });
});

describe("menu das empresas", () => {
  const companies: NavItem = { ...base, key: "companies", expansion: "company" };

  it("aparece só com a Expansão Empresas ligada", () => {
    expect(visible(companies)).toBe(false);
    expect(visible(companies, { company_enabled: true })).toBe(true);
    expect(isNavItemVisible(companies, null, false)).toBe(false);
  });
});
