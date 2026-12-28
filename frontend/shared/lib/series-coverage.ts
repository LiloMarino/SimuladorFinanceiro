import { differenceInBusinessDays } from "date-fns";
import { parseLocalDate } from "@/shared/lib/utils/display";
import type { SeriesCoverage } from "@/types";

const STALE_AFTER_BUSINESS_DAYS = 2;

/** Ação cujo último preço tem mais de 2 dias úteis: o pregão de anteontem já devia estar lá, e o fim de semana não conta. */
export function isOutdatedStock(series: SeriesCoverage): boolean {
  if (series.kind !== "STOCK") return false;
  if (!series.real_end) return true;
  return differenceInBusinessDays(new Date(), parseLocalDate(series.real_end)) > STALE_AFTER_BUSINESS_DAYS;
}
