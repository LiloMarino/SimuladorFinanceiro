import { displayIsoDate, parseLocalDate } from "@/shared/lib/utils/display";
import type { StatementRow } from "@/types";

export type StatementDay = { date: string; rows: StatementRow[] };

/** Agrupa as linhas por pregão, na ordem em que cada data aparece: uma data é uma faixa só, antes dos lançamentos dela. */
export function groupByDay(rows: readonly StatementRow[]): StatementDay[] {
  const days = new Map<string, StatementDay>();
  for (const row of rows) {
    const day = days.get(row.date);
    if (day) day.rows.push(row);
    else days.set(row.date, { date: row.date, rows: [row] });
  }
  return [...days.values()];
}

/** "2026-03-15" → "15/03/2026 · quarta", a faixa de data que abre cada pregão. */
export function dayLabel(isoDate: string) {
  const weekday = new Intl.DateTimeFormat("pt-BR", { weekday: "long" }).format(parseLocalDate(isoDate));
  return `${displayIsoDate(isoDate)} · ${weekday.split("-")[0]}`;
}
