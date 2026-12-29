import { describe, expect, it } from "vitest";
import type { Preparations } from "@/types";
import {
  bankFromForm,
  capitalToForm,
  companyFromForm,
  tickerHint,
  unavailability,
  venturesBadge,
} from "./venture-preparation";

const assets = [
  { ticker: "PETR3", name: "Petrobras ON" },
  { ticker: "PETR4", name: "Petrobras PN" },
];

const base = (entries: Partial<Pick<Preparations, "funds" | "banks" | "companies" | "venture_conflicts">> = {}) =>
  ({
    funds: [],
    banks: [],
    companies: [],
    venture_conflicts: [],
    fund_conflicts: [],
    ...entries,
  }) as unknown as Preparations;

const fund = { nickname: "Ana", name: "Aurora Gestão", ticker: "AURO11" };
const bank = { nickname: "Ana", name: "Banco Ipê", ticker: "IPEB3" };
const rival = { nickname: "Bia", name: "Lojas Bia", ticker: "BIAL3" };

const rules = { game_type: "CLASSIC", funds_enabled: true, bank_enabled: true, company_enabled: true } as const;

describe("formulário do banco e da empresa", () => {
  it("sem nada salvo começa com metade do caixa", () => {
    expect(capitalToForm(null)).toEqual({ name: "", letters: "", capital: "50", sector: "INDUSTRY" });
  });

  it("o salvo vira o formulário e volta como identidade", () => {
    const saved = { name: "Lojas Ipê", ticker: "IPEL3", capital_share: "0.7500", sector: "RETAIL" } as const;
    const form = capitalToForm(saved);
    expect(form).toEqual({ name: "Lojas Ipê", letters: "IPEL", capital: "75", sector: "RETAIL" });
    expect(companyFromForm(form)).toEqual(saved);
    expect(bankFromForm(form)).toEqual({ name: "Lojas Ipê", ticker: "IPEL3", capital_share: "0.7500" });
  });
});

describe("conferência da sigla", () => {
  it("falta letra: ainda não confere", () => {
    expect(tickerHint("AUR", "bank", base(), "Ana", assets)).toEqual({ status: "incomplete" });
  });

  it("as letras de uma ação da partida acusam todas as séries dela", () => {
    expect(tickerHint("PETR", "bank", base(), "Ana", assets)).toEqual({ status: "asset", assets: ["PETR3", "PETR4"] });
  });

  it("acusa o outro negócio do próprio jogador e o de outro jogador", () => {
    const preparations = base({ funds: [fund], companies: [rival] });
    expect(tickerHint("AURO", "bank", preparations, "Ana", assets)).toEqual({
      status: "taken",
      owners: ["a sua gestora"],
    });
    expect(tickerHint("BIAL", "bank", preparations, "Ana", assets)).toEqual({
      status: "taken",
      owners: ["empresa de Bia"],
    });
  });

  it("o próprio negócio não acusa a si mesmo", () => {
    expect(tickerHint("AURO", "fund", base({ funds: [fund] }), "Ana", assets)).toEqual({ status: "free" });
  });
});

describe("o que as regras deixam de fora", () => {
  it("a aquisição hostil deixa só a gestora", () => {
    const takeover = { ...rules, game_type: "FUND_TAKEOVER" } as const;
    expect(unavailability("fund", takeover)).toBeNull();
    expect(unavailability("bank", takeover)?.label).toBe("Fora da aquisição hostil");
    expect(unavailability("company", takeover)?.label).toBe("Fora da aquisição hostil");
  });

  it("a expansão desligada deixa o tipo dela de fora", () => {
    expect(unavailability("bank", { ...rules, bank_enabled: false })?.label).toBe("Desligada nas regras");
    expect(unavailability("company", { ...rules, bank_enabled: false })).toBeNull();
  });
});

describe("selo da aba", () => {
  it("conta os negócios que o jogador funda, e some sem nenhum", () => {
    const preparations = base({ funds: [fund], banks: [bank], companies: [rival] });
    expect(venturesBadge(preparations, "Ana")).toEqual({ label: "2", variant: "secondary" });
    expect(venturesBadge(base({ companies: [rival] }), "Ana")).toBeNull();
  });

  it("sigla repetida ou conflito do servidor viram Em conflito", () => {
    const conflict = { label: "Em conflito", variant: "destructive" };
    expect(venturesBadge(base({ funds: [fund], banks: [{ ...bank, ticker: "AURO3" }] }), "Ana")).toEqual(conflict);
    expect(venturesBadge(base({ banks: [bank], venture_conflicts: ["Ana: sigla de um ativo."] }), "Ana")).toEqual(
      conflict,
    );
  });
});
