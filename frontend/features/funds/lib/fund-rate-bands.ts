import { displayPercent } from "@/shared/lib/utils/display";
import type { FundYear } from "@/types";

/** Os trechos do ano em que a parte distribuída foi a mesma, na coluna do mês (janeiro é 0). */
export function rateBands(months: FundYear["months"]) {
  const runs: { start: number; length: number; rate: string }[] = [];
  for (const { month, rate } of months) {
    const start = Number(month.slice(5, 7)) - 1;
    const last = runs.at(-1);
    if (last && last.rate === rate && last.start + last.length === start) last.length += 1;
    else runs.push({ start, length: 1, rate });
  }

  return runs.map(({ start, length, rate }) => {
    const percent = displayPercent(rate, 0);
    const full = `${percent} do lucro vira rendimento`;
    const text = length > 3 ? full : length > 1 ? `${percent} do lucro` : percent;
    return { start, length, text, title: full };
  });
}
