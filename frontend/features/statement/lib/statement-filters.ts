import type { CashflowEventType, StatementDirection } from "@/types";
import { isIsoDate } from "@/shared/lib/utils/date-field";

/** Os filtros da tela; as datas guardam o texto em digitação e só valem completas. */
export type StatementFilters = {
  startDate: string;
  endDate: string;
  direction: StatementDirection;
  types: CashflowEventType[];
  tickers: string[];
  withoutAsset: boolean;
};

export const NO_FILTERS: StatementFilters = {
  startDate: "",
  endDate: "",
  direction: "all",
  types: [],
  tickers: [],
  withoutAsset: false,
};

/** Os filtros que a consulta usa: data incompleta não filtra. */
export function effectiveFilters(filters: StatementFilters): StatementFilters {
  return {
    ...filters,
    startDate: isIsoDate(filters.startDate) ? filters.startDate : "",
    endDate: isIsoDate(filters.endDate) ? filters.endDate : "",
  };
}

export function statementParams(filters: StatementFilters): URLSearchParams {
  const { startDate, endDate, direction, types, tickers, withoutAsset } = effectiveFilters(filters);
  const params = new URLSearchParams({ direction });
  if (startDate) params.set("start_date", startDate);
  if (endDate) params.set("end_date", endDate);
  for (const type of types) params.append("types", type);
  for (const ticker of tickers) params.append("tickers", ticker);
  if (withoutAsset) params.set("without_asset", "true");
  return params;
}

export function isFiltering(filters: StatementFilters) {
  const effective = effectiveFilters(filters);
  return (
    effective.startDate !== "" ||
    effective.endDate !== "" ||
    effective.direction !== "all" ||
    effective.types.length > 0 ||
    effective.tickers.length > 0 ||
    effective.withoutAsset
  );
}

/** "3 lançamentos novos" para a barra que pede a releitura. */
export function newEntriesLabel(count: number) {
  return `${count} ${count === 1 ? "lançamento novo" : "lançamentos novos"}`;
}

/** O primeiro e o último dia do mês de "2026-03-15". */
export function monthBounds(isoDate: string) {
  const [year = 0, month = 1] = isoDate.split("-").map(Number);
  const last = new Date(year, month, 0).getDate();
  const pad = (value: number) => String(value).padStart(2, "0");
  return { start: `${year}-${pad(month)}-01`, end: `${year}-${pad(month)}-${pad(last)}` };
}

/** Os meses (ISO do dia 1) de `first` a `last`, do mais novo ao mais antigo. */
export function monthsBetween(first: string, last: string): string[] {
  const [firstYear = 0, firstMonth = 1] = first.split("-").map(Number);
  const [lastYear = 0, lastMonth = 1] = last.split("-").map(Number);
  const months: string[] = [];
  for (let index = lastYear * 12 + lastMonth - 1; index >= firstYear * 12 + firstMonth - 1; index--) {
    months.push(`${Math.floor(index / 12)}-${String((index % 12) + 1).padStart(2, "0")}-01`);
  }
  return months;
}
