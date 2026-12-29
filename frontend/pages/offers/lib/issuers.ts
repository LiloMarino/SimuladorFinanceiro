import { BANK_WORDS } from "@/features/banks/lib/bank-words";
import { COMPANY_WORDS } from "@/features/companies/lib/company-words";
import { FUND_WORDS } from "@/features/funds/lib/fund-words";
import type { VentureWords } from "@/features/ventures/lib/words";
import { VENTURE_KIND, type VentureKindInfo } from "@/shared/lib/venture-kinds";
import type { VentureOffers } from "@/types";

/** Quem vende numa oferta pública: a gestora, o banco ou a empresa. */
export type IssuerKind = VentureOffers["open"][number]["issuer_kind"];

type Issuer = VentureKindInfo & {
  words: VentureWords;
  /** "uma gestora", "um banco" */
  one: string;
  /** "pela própria gestora", "pelo próprio banco" */
  byItself: string;
  /** O artigo antes do nome: "da Aura", "do Banco Aurora" */
  of: "do" | "da";
  /** "gerida por", "comandado por" */
  managedBy: string;
};

export const ISSUERS: Record<IssuerKind, Issuer> = {
  fund: {
    ...VENTURE_KIND.fund,
    words: FUND_WORDS,
    one: "uma gestora",
    byItself: "pela própria gestora",
    of: "da",
    managedBy: "gerida por",
  },
  bank: {
    ...VENTURE_KIND.bank,
    words: BANK_WORDS,
    one: "um banco",
    byItself: "pelo próprio banco",
    of: "do",
    managedBy: "comandado por",
  },
  company: {
    ...VENTURE_KIND.company,
    words: COMPANY_WORDS,
    one: "uma empresa",
    byItself: "pela própria empresa",
    of: "da",
    managedBy: "comandada por",
  },
};

/** "a", "a ou b", "a, b ou c" */
function joinOr(items: string[]): string {
  if (items.length <= 1) return items.join("");
  return `${items.slice(0, -1).join(", ")} ou ${items[items.length - 1]}`;
}

const distinct = (items: string[]): string[] => [...new Set(items)];

/** "cotista", "acionista" ou "cotista ou acionista" */
export const holderLabel = (kinds: IssuerKind[]): string => joinOr(distinct(kinds.map((k) => ISSUERS[k].words.holder)));

/** "cotistas", "acionistas" ou "cotistas ou acionistas" */
export const holdersLabel = (kinds: IssuerKind[]): string =>
  joinOr(distinct(kinds.map((k) => ISSUERS[k].words.holders)));

/** "uma gestora, um banco ou uma empresa" */
export const oneIssuerLabel = (kinds: IssuerKind[]): string => joinOr(kinds.map((k) => ISSUERS[k].one));

/** O cabeçalho da página, nas palavras dos tipos à vista. */
export function offersDescription(kinds: IssuerKind[]): string {
  const units = distinct(kinds.map((k) => ISSUERS[k].words.units)).join(" e ");
  const sellers = joinOr(kinds.map((k) => ISSUERS[k].byItself));
  return `${units.charAt(0).toUpperCase()}${units.slice(1)} novas vendidas ${sellers}, a preço fixo e por tempo limitado. A compra sai pelo detalhe ${paperLabel(kinds, "de")}, na renda variável.`;
}

/** O que se negocia: "a cota", "a ação" ou "o papel"; com `de`, "da cota", "da ação" ou "do papel". */
export function paperLabel(kinds: IssuerKind[], preposition?: "de"): string {
  const units = distinct(kinds.map((k) => ISSUERS[k].words.unit));
  if (units.length !== 1) return preposition ? "do papel" : "o papel";
  return `${preposition ? "da" : "a"} ${units[0]}`;
}
