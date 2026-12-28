import { TICKER_LETTERS } from "@/shared/lib/fund-ticker";
import type { FundTickerCheck } from "@/types";

/** As quatro letras ganham o 3 das ações: "AURA" vira "AURA3". */
export const shareTickerOf = (letters: string) => `${letters}3`;

export type TickerFeedback = { tone: "neutral" | "success" | "error"; message: string };

/** A resposta sobre a sigla enquanto o jogador digita: letras incompletas, conferindo ou o veredito do servidor. */
export function shareTickerFeedback(
  letters: string,
  check: FundTickerCheck | undefined,
  checking: boolean,
): TickerFeedback {
  if (letters.length < TICKER_LETTERS) return { tone: "neutral", message: `Use ${TICKER_LETTERS} letras` };
  const ticker = shareTickerOf(letters);
  if (checking || !check || check.ticker !== ticker) return { tone: "neutral", message: `Conferindo ${ticker}...` };
  if (check.status === "free") return { tone: "success", message: `${ticker} está livre` };
  if (check.status === "format") return { tone: "error", message: `Use ${TICKER_LETTERS} letras` };
  return {
    tone: "error",
    message: `${letters} já é de um ativo da partida. As quatro letras são de uma empresa só: escolha outras.`,
  };
}
