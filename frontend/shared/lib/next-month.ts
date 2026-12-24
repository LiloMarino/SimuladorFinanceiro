import { displayDayMonth } from "@/shared/lib/utils/display";

/** O dia 1º do mês seguinte a `today`. */
export function nextMonthStart(today: string) {
  const [year = 0, month = 1] = today.split("-").map(Number);
  const next = new Date(year, month, 1);
  return `${next.getFullYear()}-${String(next.getMonth() + 1).padStart(2, "0")}-01`;
}

/** O dia 1º do mês seguinte como o jogador lê: "01 out". */
export function nextMonthLabel(today: string) {
  return displayDayMonth(nextMonthStart(today));
}
