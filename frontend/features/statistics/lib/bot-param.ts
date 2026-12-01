import { targetList, targetsSummary, tickerList } from "@/shared/lib/strategy-params";
import type { BotParam } from "@/types";

/** Quantas ações aparecem por extenso antes do "+N". */
const VISIBLE_TICKERS = 5;

/** O valor do parâmetro como o cartão do bot o lê: "50 dias", "20%", "PETR4, VALE3 +8". */
export function displayBotParam({ value, unit }: BotParam) {
  if (Array.isArray(value)) {
    const targets = targetList(value);
    if (targets.length > 0) return targetsSummary(targets);
    const tickers = tickerList(value);
    const rest = tickers.length - VISIBLE_TICKERS;
    return rest > 0 ? `${tickers.slice(0, VISIBLE_TICKERS).join(", ")} +${rest}` : tickers.join(", ");
  }
  const text = typeof value === "number" ? value.toLocaleString("pt-BR") : value;
  if (!unit) return text;
  return unit === "%" ? `${text}%` : `${text} ${unit}`;
}
