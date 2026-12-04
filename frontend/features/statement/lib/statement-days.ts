import { displayIsoDate, parseLocalDate } from "@/shared/lib/utils/display";
import type { StatementRow } from "@/types";

export type StatementDay = { date: string; rows: StatementRow[] };

/** Agrupa as linhas, já em ordem, por pregão: cada dia abre uma faixa de data antes dos lançamentos. */
export function groupByDay(rows: readonly StatementRow[]): StatementDay[] {
  const days: StatementDay[] = [];
  for (const row of rows) {
    const last = days.at(-1);
    if (last?.date === row.date) last.rows.push(row);
    else days.push({ date: row.date, rows: [row] });
  }
  return days;
}

/** "2026-03-15" → "15/03/2026 · quarta", a faixa de data que abre cada pregão. */
export function dayLabel(isoDate: string) {
  const weekday = new Intl.DateTimeFormat("pt-BR", { weekday: "long" }).format(parseLocalDate(isoDate));
  return `${displayIsoDate(isoDate)} · ${weekday.split("-")[0]}`;
}
