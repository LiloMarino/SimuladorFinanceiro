import { format } from "date-fns";
import { ptBR } from "date-fns/locale";

type Choice = { value: string; label: string };

const MONTH_NAMES = Array.from({ length: 12 }, (_, month) => {
  const name = format(new Date(2000, month), "LLLL", { locale: ptBR });
  return name.charAt(0).toUpperCase() + name.slice(1);
});

/** Os meses do ano que a navegação alcança: no primeiro e no último ano, só os que estão dentro dos limites. */
export function monthChoices(year: number, start: Date, end: Date): Choice[] {
  const first = year === start.getFullYear() ? start.getMonth() : 0;
  const last = year === end.getFullYear() ? end.getMonth() : 11;
  return MONTH_NAMES.flatMap((label, month) =>
    month >= first && month <= last ? [{ value: String(month), label }] : [],
  );
}

/** Os anos da navegação, do primeiro ao último. */
export function yearChoices(start: Date, end: Date): Choice[] {
  const years = Array.from({ length: end.getFullYear() - start.getFullYear() + 1 }, (_, i) => start.getFullYear() + i);
  return years.map((year) => ({ value: String(year), label: String(year) }));
}

/** O mês alvo, puxado para dentro dos limites quando trocar só o ano cairia fora deles. */
export function clampMonth(target: Date, start: Date, end: Date): Date {
  if (target < start) return new Date(start.getFullYear(), start.getMonth());
  if (target > end) return new Date(end.getFullYear(), end.getMonth());
  return new Date(target.getFullYear(), target.getMonth());
}

export const monthName = (month: number) => MONTH_NAMES[month] ?? "";
