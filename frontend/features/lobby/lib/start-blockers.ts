import type { z } from "zod";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import type { Preparations } from "@/types";
import type { CoverageCheck } from "./coverage";
import { joinNames } from "./join-names";
import type { SimulationFormValues } from "./simulation-form";
import type { TeamsCheck } from "./teams-check";

// Cada campo das regras com o rótulo que ele tem na tela
const FIELD_LABELS: Record<keyof SimulationFormValues, string> = {
  name: "Nome",
  startDate: "Início",
  endDate: "Fim",
  startingCash: "Saldo inicial",
  monthlyContribution: "Aporte mensal",
  priceImpactEnabled: "Impacto de preço",
  priceImpactK: "Intensidade (k)",
  priceImpactDecayDays: "Volta ao histórico",
  victoryCriterion: "Quem vence",
  gameType: "Tipo de partida",
  goalNetWorth: "Meta de patrimônio",
  monthlySalary: "Salário mensal",
  monthlyExpense: "Despesa mensal",
  unexpectedPerYear: "Imprevistos",
  lifeEvents: "Tipos de imprevisto",
  lifeFrequencies: "Imprevistos",
  withdrawalRate: "Taxa de retirada",
  inflationAdjusted: "Meta e inflação",
  salaryMode: "Salário",
  playerGrouping: "Modo de jogo",
  teamNaming: "Nome das equipes",
  showEquivalentRate: "Assistências",
  showMaturityProjection: "Assistências",
  showChartHints: "Assistências",
  shortRentalRate: "Aluguel da venda a descoberto",
  lendingIncomeRate: "Ganho de quem empresta",
  marginSpread: "Acréscimo da compra com margem",
  derivativesEnabled: "Opções e futuros",
  governmentEnabled: "Governo & Política",
  fundsEnabled: "Gestoras",
  lifeEnabled: "Vida e profissão",
  bankEnabled: "Banco",
  botBanks: "Bots fundam bancos",
  companyEnabled: "Empresas",
  botCompanies: "Bots fundam empresas",
  fundMaxManagementFee: "Taxa de administração máx.",
  fundMaxPerformanceFee: "Taxa de performance máx.",
  fundGraceMonths: "Carência",
  fundMinMarketShare: "Mínimo de cotas no mercado",
  fundInvestorPoolEnabled: "Dinheiro dos investidores",
  firstElection: "Primeira eleição",
  computerDifficulty: "Dificuldade do computador",
  pollMargin: "Margem de erro na pesquisa",
  rumorsEnabled: "Rumores",
  initialAccount: "Conta inicial do governo",
  selicControl: "Quem decide a Selic",
  governmentIntensity: "Intensidade do governo",
};

export type ContinueConditions = {
  backtestRunning: boolean;
  /** As equipes da sala; nulo quando a partida não pede equipe */
  teams: TeamsCheck | null;
};

export type StartConditions = ContinueConditions & {
  missingAtStart: CoverageCheck["missingAtStart"];
  preparations: Pick<Preparations, "conflicts" | "fund_conflicts" | "venture_conflicts"> | undefined;
  governmentEnabled: boolean;
  fundsEnabled: boolean;
  /** O que o schema das regras recusa */
  issues: Pick<z.core.$ZodIssue, "path">[];
  /** O valor que a meta precisa passar por causa do Herdeiro; nulo quando a meta já passa */
  goalFloor: number | null;
};

/** Por que a partida salva não continua agora, uma frase por motivo; vazia quando o botão está liberado. */
export function continueBlockers({ backtestRunning, teams }: ContinueConditions): string[] {
  const reasons: string[] = [];
  if (backtestRunning) reasons.push("Há um backtest em andamento: espere ele terminar.");
  if (teams && !teams.ready) {
    reasons.push(teams.single ? "Todos estão na mesma equipe." : "Falta gente escolher equipe.");
  }
  return reasons;
}

/** Por que a partida nova não inicia, uma frase por motivo; vazia quando o botão está liberado. */
export function startBlockers(conditions: StartConditions): string[] {
  const { missingAtStart, preparations, governmentEnabled, fundsEnabled, issues, goalFloor } = conditions;
  const reasons = continueBlockers(conditions);

  if (missingAtStart.length > 0) {
    const keys = joinNames(missingAtStart.map((series) => series.key));
    reasons.push(`${keys} não ${missingAtStart.length > 1 ? "têm" : "tem"} dado na data de início.`);
  }
  // Cada expansão só trava o início com os conflitos dela estando ligada
  if (governmentEnabled) reasons.push(...(preparations?.conflicts ?? []));
  if (fundsEnabled) reasons.push(...(preparations?.fund_conflicts ?? []));
  // O servidor já devolve só os conflitos do que as regras deixam fundar
  reasons.push(...(preparations?.venture_conflicts ?? []));
  if (goalFloor !== null) reasons.push(`A meta precisa passar de ${displayMoneyWhole(goalFloor)}.`);

  // A meta abaixo do piso do Herdeiro já tem a frase dela
  const invalid = issues
    .map((issue) => issue.path[0] as keyof SimulationFormValues)
    .filter((field) => !(field === "goalNetWorth" && goalFloor !== null))
    .map((field) => FIELD_LABELS[field]);
  if (invalid.length > 0) reasons.push(`Corrija nas regras: ${joinNames([...new Set(invalid)])}.`);

  return reasons;
}
