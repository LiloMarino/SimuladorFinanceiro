import type { FixedIncomeOffer } from "@/types";
import { displayPercent, displayRateIndex, displayRateLabel } from "./utils/display";

export const isDebenture = (asset: Pick<FixedIncomeOffer, "investment_type">) =>
  asset.investment_type === "Debênture" || asset.investment_type === "Debênture incentivada";

/** A rentabilidade como o mercado escreve: a debênture soma um adicional ao índice ("CDI + 1,5%"), o título de banco rende uma parte dele ("110,00% do CDI"). */
export const assetRateLabel = (asset: Pick<FixedIncomeOffer, "investment_type" | "rate_index" | "interest_rate">) =>
  isDebenture(asset)
    ? `${displayRateIndex(asset.rate_index)} + ${displayPercent(asset.interest_rate, 2, { trim: true })}`
    : displayRateLabel(asset.rate_index, asset.interest_rate);
