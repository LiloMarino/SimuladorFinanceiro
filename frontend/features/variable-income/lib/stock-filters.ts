import { ASSET_CLASSES } from "@/shared/lib/asset-class";
import { ASSET_ORIGINS } from "@/shared/lib/asset-origin";
import type { AssetClass, AssetOrigin, MarketQuote } from "@/types";

export const ALL_SECTORS = "__all__";
export const NO_SECTOR = "__none__";

export type StockFilters = {
  search: string;
  assetClass: "ALL" | AssetClass;
  // Nenhuma origem marcada mostra todas
  origins: AssetOrigin[];
  onlyHeld: boolean;
  sector: string;
};

export const NO_FILTERS: StockFilters = {
  search: "",
  assetClass: "ALL",
  origins: [],
  onlyHeld: false,
  sector: ALL_SECTORS,
};

/** Os ativos que passam por todos os filtros; `holdings` tem o ticker de cada posição do jogador. */
export function applyStockFilters(
  quotes: readonly MarketQuote[],
  filters: StockFilters,
  holdings: ReadonlyMap<string, unknown>,
) {
  const term = filters.search.trim().toLowerCase();
  return quotes.filter(
    (q) =>
      (!term || q.ticker.toLowerCase().includes(term) || q.name.toLowerCase().includes(term)) &&
      (filters.assetClass === "ALL" || q.asset_class === filters.assetClass) &&
      (filters.origins.length === 0 || filters.origins.includes(q.origin)) &&
      (!filters.onlyHeld || holdings.has(q.ticker)) &&
      (filters.sector === ALL_SECTORS || (filters.sector === NO_SECTOR ? !q.sector : q.sector === filters.sector)),
  );
}

/** Quantos filtros estão ligados: a busca, o tipo, o grupo de origens, "Na carteira" e o setor valem um cada. */
export function activeFilterCount(filters: StockFilters) {
  return [
    filters.search.trim() !== "",
    filters.assetClass !== "ALL",
    filters.origins.length > 0,
    filters.onlyHeld,
    filters.sector !== ALL_SECTORS,
  ].filter(Boolean).length;
}

/** Os tipos presentes na base, na ordem das telas, cada um com a contagem da base inteira. */
export function assetClassCounts(quotes: readonly MarketQuote[]) {
  return ASSET_CLASSES.map((value) => ({ value, count: quotes.filter((q) => q.asset_class === value).length })).filter(
    (entry) => entry.count > 0,
  );
}

/** As origens presentes na base, na ordem das telas, cada uma com a contagem da base inteira. */
export function originCounts(quotes: readonly MarketQuote[]) {
  return ASSET_ORIGINS.map((value) => ({ value, count: quotes.filter((q) => q.origin === value).length })).filter(
    (entry) => entry.count > 0,
  );
}
