import { PRICE_IMPACT_MODE_LABELS } from "@/shared/lib/price-impact";
import { displayDate, displayMoney } from "@/shared/lib/utils/display";
import type { MonteCarloRun } from "@/types";
import { displayYears } from "../lib/futures";

/** Os fatos de uma rodada salva numa linha: quando rodou, o prazo, os futuros e o dinheiro. */
export function runFacts(run: MonteCarloRun) {
  return [
    displayDate(run.created_at),
    `${displayYears(run.years)} por futuro`,
    `${run.future_count} futuros ${run.new_futures ? "novos" : "padrão"}`,
    `saldo ${displayMoney(run.starting_cash)} e aporte ${displayMoney(run.monthly_contribution)}`,
    `impacto de preço ${PRICE_IMPACT_MODE_LABELS[run.price_impact].toLowerCase()}`,
  ].join(" · ");
}
