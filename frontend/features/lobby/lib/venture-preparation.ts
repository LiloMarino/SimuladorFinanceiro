import { z } from "zod";
import { shareTickerOf, TICKER_LETTERS } from "@/shared/lib/fund-ticker";
import type { BankIdentity, BotTicker, CompanyIdentity, Preparations, SimulationSettings, VentureKind } from "@/types";
import { hasFundConflict } from "./fund-preparation";
import { businessName, capitalField, fieldToShare, shareToPercentField, tickerLetters } from "./percent-field";

/** Os negócios que o jogador funda, na ordem dos cards. */
export const VENTURE_KINDS: VentureKind[] = ["fund", "bank", "company"];

/** Os negócios que levam capital do caixa. */
export type CapitalKind = Exclude<VentureKind, "fund">;

export const VENTURE_WORDS: Record<VentureKind, { type: string; own: string }> = {
  fund: { type: "Gestora", own: "a sua gestora" },
  bank: { type: "Banco", own: "o seu banco" },
  company: { type: "Empresa", own: "a sua empresa" },
};

/** O formulário do banco e o da empresa; o setor só vale para a empresa. */
export const capitalFormSchema = z.object({
  name: businessName,
  letters: tickerLetters,
  capital: capitalField,
  sector: z.enum(["RETAIL", "BUILDER", "EXPORTER", "INDUSTRY"]),
});

export type CapitalForm = z.infer<typeof capitalFormSchema>;

/** O que está salvo vira o formulário: a sigla sem o 3 e o capital em porcentagem; sem nada salvo, metade do caixa. */
export function capitalToForm(saved: BankIdentity | CompanyIdentity | null): CapitalForm {
  if (!saved) return { name: "", letters: "", capital: "50", sector: "INDUSTRY" };
  return {
    name: saved.name,
    letters: saved.ticker.slice(0, TICKER_LETTERS),
    capital: shareToPercentField(saved.capital_share),
    sector: "sector" in saved ? saved.sector : "INDUSTRY",
  };
}

export const bankFromForm = (form: CapitalForm): BankIdentity => ({
  name: form.name.trim(),
  ticker: shareTickerOf(form.letters),
  capital_share: fieldToShare(form.capital),
});

export const companyFromForm = (form: CapitalForm): CompanyIdentity => ({
  ...bankFromForm(form),
  sector: form.sector,
});

type Rules = Pick<SimulationSettings["simulation"], "game_type" | "funds_enabled" | "bank_enabled" | "company_enabled">;

/** Por que as regras deixam o negócio de fora da partida: o rótulo do card e a frase; nulo quando ele entra. */
export function unavailability(kind: VentureKind, rules: Rules): { label: string; reason: string } | null {
  if (kind !== "fund" && rules.game_type === "FUND_TAKEOVER") {
    return {
      label: "Fora da aquisição hostil",
      reason: "Na aquisição hostil, a carteira inteira entra na gestora no 1º dia. Banco e empresa ficam de fora.",
    };
  }
  const off = {
    fund: !rules.funds_enabled && "A expansão Gestoras está desligada nas regras.",
    bank: !rules.bank_enabled && "Os bancos estão desligados nas regras.",
    company: !rules.company_enabled && "As empresas estão desligadas nas regras.",
  }[kind];
  return off ? { label: "Desligada nas regras", reason: off } : null;
}

type Entry = Preparations["funds"][number] & { kind: VentureKind };

/** Os negócios que a sala vai fundar no 1º dia, de todos os tipos. */
const preparedVentures = (preparations: Preparations): Entry[] => [
  ...preparations.funds.map((entry) => ({ ...entry, kind: "fund" as const })),
  ...preparations.banks.map((entry) => ({ ...entry, kind: "bank" as const })),
  ...preparations.companies.map((entry) => ({ ...entry, kind: "company" as const })),
];

/** Os tipos que o jogador vai fundar no 1º dia. */
export const foundingKinds = (preparations: Preparations, nickname: string) =>
  preparedVentures(preparations)
    .filter((entry) => entry.nickname === nickname)
    .map((entry) => entry.kind);

const lettersOf = (ticker: string) => ticker.slice(0, TICKER_LETTERS);

export type TickerHint =
  /** Faltam letras para conferir */
  | { status: "incomplete" }
  | { status: "free" }
  /** As quatro letras já são de ações da partida */
  | { status: "asset"; assets: string[] }
  /** Outro negócio da sala usa as mesmas quatro letras */
  | { status: "taken"; owners: string[] };

/**
 * O que dá para saber da sigla antes de iniciar: ações da partida com as mesmas quatro letras e
 * os outros negócios da sala, os do próprio jogador incluídos. A conferência definitiva é a do
 * servidor, nos conflitos da sala.
 */
export function tickerHint(
  letters: string,
  kind: VentureKind,
  preparations: Preparations,
  nickname: string,
  assets: BotTicker[],
): TickerHint {
  if (letters.length < TICKER_LETTERS) return { status: "incomplete" };
  const sameLetters = assets.map((asset) => asset.ticker).filter((ticker) => ticker.replace(/\d+$/, "") === letters);
  if (sameLetters.length > 0) return { status: "asset", assets: sameLetters };
  const owners = preparedVentures(preparations)
    .filter((entry) => lettersOf(entry.ticker) === letters && !(entry.nickname === nickname && entry.kind === kind))
    .map((entry) =>
      entry.nickname === nickname
        ? VENTURE_WORDS[entry.kind].own
        : `${VENTURE_WORDS[entry.kind].type.toLowerCase()} de ${entry.nickname}`,
    );
  return owners.length > 0 ? { status: "taken", owners } : { status: "free" };
}

/** Se algum negócio do jogador entra em conflito na sala: nome, sigla ou letras de ativo. */
function hasVentureConflict(preparations: Preparations, nickname: string) {
  const all = preparedVentures(preparations);
  const collides = all
    .filter((mine) => mine.nickname === nickname)
    .some((mine) =>
      all.some(
        (other) =>
          !(other.nickname === mine.nickname && other.kind === mine.kind) &&
          lettersOf(other.ticker) === lettersOf(mine.ticker),
      ),
    );
  return (
    collides ||
    hasFundConflict(preparations, nickname) ||
    preparations.venture_conflicts.some((conflict) => conflict.startsWith(`${nickname}:`))
  );
}

export type VenturesBadge = { label: string; variant: "secondary" | "destructive" };

/** O selo da aba Meus negócios: o conflito ou quantos negócios o jogador funda; sem selo quando nenhum. */
export function venturesBadge(preparations: Preparations, nickname: string): VenturesBadge | null {
  if (hasVentureConflict(preparations, nickname)) return { label: "Em conflito", variant: "destructive" };
  const count = foundingKinds(preparations, nickname).length;
  return count > 0 ? { label: String(count), variant: "secondary" } : null;
}
