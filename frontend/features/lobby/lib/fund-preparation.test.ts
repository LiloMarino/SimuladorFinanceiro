import { describe, expect, it } from "vitest";
import type { MyPreparation, Preparations } from "@/types";
import {
  fundChoice,
  fundFormSchema,
  fundFromForm,
  fundToForm,
  groupLocks,
  hasFundConflict,
  nameOwners,
  rivalFunds,
} from "./fund-preparation";

const base = (funds: Preparations["funds"], fundConflicts: string[] = []): Preparations =>
  ({
    funds,
    banks: [],
    companies: [],
    venture_conflicts: [],
    conflicts: [],
    fund_conflicts: fundConflicts,
    fund_locked_reason: null,
    locked_reason: null,
  }) as unknown as Preparations;

const aurora = { nickname: "Ana", name: "Aurora Gestão", ticker: "AURO11" };
const bia = { nickname: "Bia", name: "Bia Investimentos", ticker: "BIAI11" };

const identity = {
  name: "Aurora Gestão",
  ticker: "AURO11",
  risk_type: "STOCK",
  management_fee: "0.0150",
  performance_fee: "0.2000",
  capital_share: "0.3000",
} as const;

const form = {
  name: "Aurora Gestão",
  letters: "AURO",
  risk_type: "CONSERVATIVE",
  management: "1",
  performance: "10",
  capital: "0",
} as const;

describe("formulário da gestora", () => {
  it("a sigla salva vira as quatro letras, as taxas e o capital viram porcentagem e voltam como fração", () => {
    const fields = fundToForm(identity);
    expect(fields).toEqual({
      name: "Aurora Gestão",
      letters: "AURO",
      risk_type: "STOCK",
      management: "1,5",
      performance: "20",
      capital: "30",
    });
    expect(fundFromForm({ ...fields, name: "  Aurora Gestão " })).toEqual(identity);
  });

  it("sem gestora salva o formulário nasce em branco, conservador, com as taxas padrão e sem capital", () => {
    expect(fundToForm(null)).toEqual({ ...form, name: "", letters: "" });
  });

  it("a taxa vai de zero a cem", () => {
    const parse = (management: string) => fundFormSchema.safeParse({ ...form, management }).success;
    expect(parse("0")).toBe(true);
    expect(parse("2,5")).toBe(true);
    expect(parse("")).toBe(false);
    expect(parse("101")).toBe(false);
  });

  it("o nome tem de 3 a 40 letras, sem contar as bordas", () => {
    const parse = (name: string) => fundFormSchema.safeParse({ ...form, name }).success;
    expect(parse("ab")).toBe(false);
    expect(parse("  ab  ")).toBe(false);
    expect(parse("abc")).toBe(true);
    expect(parse("a".repeat(40))).toBe(true);
    expect(parse("a".repeat(41))).toBe(false);
  });

  it("a sigla são exatamente quatro letras maiúsculas", () => {
    const parse = (letters: string) => fundFormSchema.safeParse({ ...form, letters }).success;
    expect(parse("AURO")).toBe(true);
    expect(parse("AUR")).toBe(false);
    expect(parse("AURO1")).toBe(false);
    expect(parse("auro")).toBe(false);
  });
});

describe("conferência do nome", () => {
  it("o nome igual ao de outra gestora acusa o dono, sem diferenciar maiúsculas", () => {
    expect(nameOwners("  BIA investimentos", [bia])).toEqual(["Bia"]);
    expect(nameOwners("Aurora Gestão", [bia])).toEqual([]);
    expect(nameOwners("  ", [bia])).toEqual([]);
  });

  it("os rivais são as gestoras dos outros jogadores", () => {
    expect(rivalFunds(base([aurora, bia]), "Ana")).toEqual([bia]);
  });
});

describe("conflitos da sala", () => {
  const asset = "Ana: as letras PETR da sigla PETR11 já são de um ativo.";

  it("nome repetido entre dois jogadores é conflito para os dois", () => {
    const funds = [aurora, { ...bia, name: "aurora gestão" }];
    expect(hasFundConflict(base(funds), "Ana")).toBe(true);
    expect(hasFundConflict(base(funds), "Bia")).toBe(true);
  });

  it("sigla repetida entre dois jogadores é conflito para os dois", () => {
    const funds = [aurora, { ...bia, ticker: "AURO11" }];
    expect(hasFundConflict(base(funds), "Ana")).toBe(true);
    expect(hasFundConflict(base(funds), "Bia")).toBe(true);
  });

  it("letras de ativo só pesam para quem escolheu a sigla", () => {
    const funds = [aurora, bia];
    const preparations = base(funds, [asset]);
    expect(hasFundConflict(preparations, "Ana")).toBe(true);
    expect(hasFundConflict(preparations, "Bia")).toBe(false);
  });

  it("quem não preparou gestora não tem conflito", () => {
    expect(hasFundConflict(base([bia]), "Ana")).toBe(false);
  });
});

describe("escolha da gestora", () => {
  it("quem preparou uma gestora a funda, e quem não preparou fica sem ela", () => {
    expect(fundChoice(base([bia]), "Ana")).toBe("NONE");
    expect(fundChoice(base([aurora]), "Ana")).toBe("FOUND");
  });
});

describe("travas de grupo na aquisição hostil em equipes", () => {
  const teams = { game_type: "FUND_TAKEOVER", player_grouping: "TEAMS" } as const;
  const noInvites = { fund_comanager_invites: [] } as unknown as MyPreparation;
  const accepted = {
    fund_comanager_invites: [{ owner: "Ana", fund_name: "Aurora Gestão", share: "0.2", accepted: true }],
  } as unknown as MyPreparation;
  const pending = {
    fund_comanager_invites: [{ owner: "Ana", fund_name: "Aurora Gestão", share: "0.2", accepted: false }],
  } as unknown as MyPreparation;

  it("quem é co-gestor aceito não funda nem aceita outro convite", () => {
    const locks = groupLocks(teams, base([aurora]), accepted, "Bia");
    expect(locks.found).toBe("Você já é co-gestor de uma gestora: quem está num grupo não funda outra.");
    expect(locks.accept).toBe("Você já é co-gestor de uma gestora: quem está num grupo não aceita outro convite.");
  });

  it("quem funda não aceita convite, e fundar segue valendo para ele", () => {
    const locks = groupLocks(teams, base([aurora, bia]), pending, "Bia");
    expect(locks.found).toBeNull();
    expect(locks.accept).toBe("Você funda uma gestora: quem está num grupo não aceita outro convite.");
  });

  it("quem está sem grupo, com ou sem convite pendente, fica livre", () => {
    expect(groupLocks(teams, base([aurora]), pending, "Bia")).toEqual({ found: null, accept: null });
    expect(groupLocks(teams, base([aurora]), noInvites, "Bia")).toEqual({ found: null, accept: null });
  });

  it("fora da aquisição hostil em equipes nada trava", () => {
    const individual = { game_type: "FUND_TAKEOVER", player_grouping: "INDIVIDUAL" } as const;
    expect(groupLocks(individual, base([aurora]), accepted, "Bia")).toEqual({ found: null, accept: null });
    expect(groupLocks({ game_type: "CLASSIC", player_grouping: "TEAMS" }, base([aurora]), accepted, "Bia")).toEqual({
      found: null,
      accept: null,
    });
  });
});
