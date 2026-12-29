import { z } from "zod";
import { TICKER_LETTERS, tickerOf } from "@/shared/lib/fund-ticker";
import type { FundIdentity, FundPreparationKind, MyPreparation, Preparations, SimulationSettings } from "@/types";
import {
  businessName,
  fieldToShare,
  pointsToShare,
  rateField,
  shareToPercentField,
  shareToPoints,
  tickerLetters,
} from "./percent-field";

/** Uma gestora que um jogador da sala vai fundar no 1º dia. */
export type PreparedFund = Preparations["funds"][number];

/** As taxas de quem ainda não salvou as suas, em fração: as mesmas com que o servidor lê um perfil sem elas. */
const STANDARD_FEES = { management_fee: "0.01", performance_fee: "0.1" };

/** O formulário guarda as quatro letras da sigla (o sufixo 11 é fixo) as porcentagens das taxas como texto e a do capital como número. */
export const fundFormSchema = z.object({
  name: businessName,
  letters: tickerLetters,
  risk_type: z.enum(["CONSERVATIVE", "STOCK", "MULTIMARKET"]),
  management: rateField,
  performance: rateField,
  capital: z.number(),
});

export type FundForm = z.infer<typeof fundFormSchema>;

const BLANK_FUND_FORM: FundForm = {
  name: "",
  letters: "",
  risk_type: "CONSERVATIVE",
  management: shareToPercentField(STANDARD_FEES.management_fee),
  performance: shareToPercentField(STANDARD_FEES.performance_fee),
  capital: 0,
};

/** A sigla salva ("AURO11") vira as quatro letras do campo, e as taxas e o capital viram porcentagem. */
export function fundToForm(saved: FundIdentity | null): FundForm {
  return saved
    ? {
        name: saved.name,
        letters: saved.ticker.slice(0, TICKER_LETTERS),
        risk_type: saved.risk_type,
        management: shareToPercentField(saved.management_fee),
        performance: shareToPercentField(saved.performance_fee),
        capital: shareToPoints(saved.capital_share),
      }
    : BLANK_FUND_FORM;
}

/** O formulário completo vira a identidade da API: nome sem bordas, sigla com o 11, taxas e capital em fração. */
export function fundFromForm(form: FundForm): FundIdentity {
  return {
    name: form.name.trim(),
    ticker: tickerOf(form.letters),
    risk_type: form.risk_type,
    management_fee: fieldToShare(form.management),
    performance_fee: fieldToShare(form.performance),
    capital_share: pointsToShare(form.capital),
  };
}

const sameName = (a: string, b: string) => a.trim().toLowerCase() === b.trim().toLowerCase();

/** As gestoras dos outros jogadores da sala: contra elas o nome e a sigla são conferidos. */
export const rivalFunds = (preparations: Preparations, nickname: string) =>
  preparations.funds.filter((fund) => fund.nickname !== nickname);

/** Os jogadores que já preparam uma gestora com o mesmo nome (sem diferenciar maiúsculas). */
export const nameOwners = (name: string, rivals: PreparedFund[]) =>
  name.trim() === "" ? [] : rivals.filter((fund) => sameName(fund.name, name)).map((fund) => fund.nickname);

/** Se a gestora que o jogador preparou entra em algum conflito da sala: nome, sigla ou letras de ativo. */
export function hasFundConflict(preparations: Preparations, nickname: string) {
  const mine = preparations.funds.find((fund) => fund.nickname === nickname);
  if (!mine) return false;
  const rivals = rivalFunds(preparations, nickname);
  return (
    nameOwners(mine.name, rivals).length > 0 ||
    rivals.some((fund) => fund.ticker === mine.ticker) ||
    preparations.fund_conflicts.some((conflict) => conflict.startsWith(`${nickname}:`))
  );
}

/** A escolha que o servidor guarda para o jogador. */
export const fundChoice = (preparations: Preparations, nickname: string): FundPreparationKind =>
  preparations.funds.some((fund) => fund.nickname === nickname) ? "FOUND" : "NONE";

type GroupRules = Pick<SimulationSettings["simulation"], "game_type" | "player_grouping">;

/** Na aquisição hostil em equipes a equipe é a gestora: cada jogador fica em um grupo só. */
export const hasExclusiveGroups = (rules: GroupRules) =>
  rules.game_type === "FUND_TAKEOVER" && rules.player_grouping === "TEAMS";

/** Por que a gestora trava "Fundar" e "Aceitar" para quem já está num grupo; nulo onde a ação vale. */
export type GroupLocks = { found: string | null; accept: string | null };

/**
 * Na aquisição hostil em equipes todo jogador está em exatamente um grupo: funda uma gestora ou é
 * co-gestor aceito de uma. Os motivos repetem as mensagens do servidor.
 */
export function groupLocks(
  rules: GroupRules,
  preparations: Preparations,
  mine: MyPreparation,
  nickname: string,
): GroupLocks {
  if (!hasExclusiveGroups(rules)) return { found: null, accept: null };
  const founds = fundChoice(preparations, nickname) === "FOUND";
  const comanages = mine.fund_comanager_invites.some((invite) => invite.accepted);
  return {
    found: !founds && comanages ? "Você já é co-gestor de uma gestora: quem está num grupo não funda outra." : null,
    accept: founds
      ? "Você funda uma gestora: quem está num grupo não aceita outro convite."
      : comanages
        ? "Você já é co-gestor de uma gestora: quem está num grupo não aceita outro convite."
        : null,
  };
}
