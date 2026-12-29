import { sortNumber } from "@/shared/lib/table-sort";
import { displayRateLabel } from "@/shared/lib/utils/display";
import type { FixedIncomeListing, FixedIncomeOffer } from "@/types";
import { isDollarAccount } from "./daily-liquidity";
import { debentureRateLabel } from "./debentures";

export const isDebenture = (offer: FixedIncomeOffer) =>
  offer.investment_type === "Debênture" || offer.investment_type === "Debênture incentivada";

/** Como o título se chama na lista: quem emitiu; a conta em dólar leva o nome do tipo. */
export const offerTitle = (offer: FixedIncomeOffer) => (isDollarAccount(offer) ? "Conta em dólar" : offer.issuer);

/** A rentabilidade como o mercado escreve: a debênture soma um adicional ao índice. */
export const offerRateLabel = (offer: FixedIncomeOffer) =>
  isDebenture(offer)
    ? debentureRateLabel(offer.rate_index, offer.interest_rate)
    : displayRateLabel(offer.rate_index, offer.interest_rate);

export type TypeFilter = "ALL" | "CDB" | "LCI" | "LCA" | "DEBENTURE" | "DOLLAR";

export const TYPE_FILTERS: { value: TypeFilter; label: string }[] = [
  { value: "ALL", label: "Todos" },
  { value: "CDB", label: "CDB" },
  { value: "LCI", label: "LCI" },
  { value: "LCA", label: "LCA" },
  { value: "DEBENTURE", label: "Debênture" },
  { value: "DOLLAR", label: "Conta em dólar" },
];

export const INDEX_FILTERS = [
  { value: "CDI", label: "CDI" },
  { value: "IPCA", label: "IPCA" },
  { value: "Prefixado", label: "Taxa fixa" },
] as const satisfies { value: FixedIncomeOffer["rate_index"]; label: string }[];

type IndexFilter = (typeof INDEX_FILTERS)[number]["value"];

export const PERK_FILTERS = [
  { value: "fgc", label: "Proteção do FGC", matches: (o: FixedIncomeOffer) => o.fgc_covered },
  { value: "daily", label: "Resgate a qualquer dia", matches: (o: FixedIncomeOffer) => o.daily_liquidity },
  { value: "exempt", label: "Isenção de IR", matches: (o: FixedIncomeOffer) => o.tax_exempt },
] as const;

type PerkFilter = (typeof PERK_FILTERS)[number]["value"];

export type OfferFilters = {
  search: string;
  onlyHeld: boolean;
  type: TypeFilter;
  /** Marcados somam: o título passa se rende por qualquer um deles */
  indexes: IndexFilter[];
  /** Marcados restringem: o título precisa de todos */
  perks: PerkFilter[];
};

export const NO_FILTERS: OfferFilters = { search: "", onlyHeld: false, type: "ALL", indexes: [], perks: [] };

export const matchesType = (offer: FixedIncomeOffer, type: TypeFilter) => {
  if (type === "ALL") return true;
  if (type === "DEBENTURE") return isDebenture(offer);
  if (type === "DOLLAR") return isDollarAccount(offer);
  return offer.investment_type === type;
};

/** A base da lista: a vitrine, ou tudo o que a conta tem, na vitrine ou fora dela. */
export const listingBase = (offers: FixedIncomeListing[], onlyHeld: boolean) =>
  offers.filter((offer) => (onlyHeld ? offer.held_value !== null : offer.in_catalog));

const plain = (text: string) =>
  text
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase();

export function filterOffers(offers: FixedIncomeListing[], filters: OfferFilters) {
  const search = plain(filters.search.trim());
  return listingBase(offers, filters.onlyHeld).filter(
    (offer) =>
      (search === "" || plain(`${offer.name} ${offer.issuer} ${offer.ticker ?? ""}`).includes(search)) &&
      matchesType(offer, filters.type) &&
      (filters.indexes.length === 0 || filters.indexes.some((index) => offer.rate_index === index)) &&
      PERK_FILTERS.every((perk) => !filters.perks.includes(perk.value) || perk.matches(offer)),
  );
}

export const activeFilterCount = (filters: OfferFilters) =>
  Number(filters.search.trim() !== "") +
  Number(filters.onlyHeld) +
  Number(filters.type !== "ALL") +
  filters.indexes.length +
  filters.perks.length;

// Da nota mais segura à pior; o FGC vem antes de todas
const PROTECTION_ORDER = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC", "D"] as const;

export const OFFER_SORT_COLUMNS = {
  name: (o: FixedIncomeListing) => offerTitle(o),
  rate: (o: FixedIncomeListing) => Number(o.interest_rate),
  // A conta em dólar se compara pelo dólar, e fica no fim
  equivalent: (o: FixedIncomeListing) => (isDollarAccount(o) ? null : sortNumber(o.effective_annual_rate)),
  maturity: (o: FixedIncomeListing) => (isDollarAccount(o) ? null : o.maturity_date),
  protection: (o: FixedIncomeListing) => {
    if (o.fgc_covered) return 0;
    return o.credit_grade === null ? null : PROTECTION_ORDER.indexOf(o.credit_grade) + 1;
  },
  tax: (o: FixedIncomeListing) => (o.tax_exempt ? 0 : Number(o.income_tax_rate_at_maturity)),
  held: (o: FixedIncomeListing) => sortNumber(o.held_value),
};
