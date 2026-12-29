import { describe, expect, it } from "vitest";
import type { RoomPlayer, SeriesCoverage } from "@/types";
import { checkCoverage } from "./coverage";
import { settings } from "./settings.fixture";
import { createSimulationFormSchema, toFormValues } from "./simulation-form";
import { continueBlockers, startBlockers, type StartConditions } from "./start-blockers";
import { checkTeams } from "./teams-check";

const released: StartConditions = {
  backtestRunning: false,
  teams: null,
  missingAtStart: [],
  preparations: { conflicts: [], fund_conflicts: [], venture_conflicts: [] },
  governmentEnabled: true,
  fundsEnabled: true,
  issues: [],
  goalFloor: null,
};

const player = (nickname: string, team: number | null) => ({ nickname, team }) as RoomPlayer;

const issuesOf = (change: Partial<ReturnType<typeof toFormValues>>) =>
  createSimulationFormSchema(null).safeParse({ ...toFormValues(settings), ...change }).error?.issues ?? [];

describe("motivos do Iniciar", () => {
  it("sem motivo, o botão está liberado", () => {
    expect(startBlockers(released)).toEqual([]);
    expect(startBlockers({ ...released, issues: issuesOf({}) })).toEqual([]);
    expect(continueBlockers(released)).toEqual([]);
  });

  it("diz o backtest em andamento, ao iniciar e ao continuar", () => {
    const reason = ["Há um backtest em andamento: espere ele terminar."];
    expect(startBlockers({ ...released, backtestRunning: true })).toEqual(reason);
    expect(continueBlockers({ backtestRunning: true, teams: null })).toEqual(reason);
  });

  it("diz o que falta nas equipes", () => {
    const missing = checkTeams([player("Ana", 1), player("Caio", null)], [], "COLOR");
    const single = checkTeams([player("Ana", 1), player("Caio", 1)], [], "COLOR");
    const ready = checkTeams([player("Ana", 1), player("Caio", 2)], [], "COLOR");

    expect(startBlockers({ ...released, teams: missing })).toEqual(["Falta gente escolher equipe."]);
    expect(continueBlockers({ backtestRunning: false, teams: single })).toEqual(["Todos estão na mesma equipe."]);
    expect(startBlockers({ ...released, teams: ready })).toEqual([]);
  });

  it("diz os indexadores sem dado no início", () => {
    const series = (key: string) =>
      ({ key, kind: "INDICATOR", start: null, real_end: null, generated_end: null }) as SeriesCoverage;
    const { missingAtStart } = checkCoverage([series("CDI"), series("IPCA")], "2020-01-06", "2021-01-06");

    expect(startBlockers({ ...released, missingAtStart })).toEqual(["CDI e IPCA não têm dado na data de início."]);
  });

  it("repete as frases dos conflitos das expansões ligadas", () => {
    const preparations = {
      conflicts: ["Dois partidos com a mesma sigla."],
      fund_conflicts: ["Gestora sem dono."],
      venture_conflicts: [],
    };

    expect(startBlockers({ ...released, preparations })).toEqual([
      "Dois partidos com a mesma sigla.",
      "Gestora sem dono.",
    ]);
    expect(startBlockers({ ...released, preparations, governmentEnabled: false })).toEqual(["Gestora sem dono."]);
    expect(startBlockers({ ...released, preparations, fundsEnabled: false })).toEqual([
      "Dois partidos com a mesma sigla.",
    ]);
  });

  it("diz o piso da meta uma vez só", () => {
    const reasons = startBlockers({ ...released, goalFloor: 500000, issues: [{ path: ["goalNetWorth"] }] });

    expect(reasons).toHaveLength(1);
    expect(reasons[0]).toMatch(/^A meta precisa passar de R\$\s500\.000\.$/);
  });

  it("diz os campos a corrigir pelo rótulo da tela, cada um uma vez", () => {
    const issues = issuesOf({ name: "", endDate: "" });

    expect(startBlockers({ ...released, issues: [...issues, ...issues] })).toEqual(["Corrija nas regras: Nome e Fim."]);
  });
});
