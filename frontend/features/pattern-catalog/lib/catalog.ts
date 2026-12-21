import type { CandlePatternCode } from "@/types";
import { PATTERN_INFO, type PatternSide } from "@/shared/lib/candle-patterns";

/**
 * A ordem do catálogo: os de alta e os de baixa em pares espelhados, cada um em cima do seu par na
 * grade (o martelo sobre o enforcado, o engolfo de alta sobre o de baixa), e o doji por último.
 */
export const CATALOG_ORDER: readonly CandlePatternCode[] = [
  "hammer",
  "inverted_hammer",
  "bullish_engulfing",
  "morning_star",
  "three_white_soldiers",
  "hanging_man",
  "shooting_star",
  "bearish_engulfing",
  "evening_star",
  "three_black_crows",
  "doji",
];

/** As seções da grade, na ordem em que aparecem. */
export const CATALOG_SECTIONS: readonly { side: PatternSide; title: string }[] = [
  { side: "up", title: "Sugerem alta" },
  { side: "down", title: "Sugerem baixa" },
  { side: "neutral", title: "Indecisão" },
];

export const sectionPatterns = (side: PatternSide) => CATALOG_ORDER.filter((code) => PATTERN_INFO[code].side === side);

/** O número da carta no catálogo, com dois dígitos ("Nº 01"). */
export const cardNumber = (code: CandlePatternCode) => String(CATALOG_ORDER.indexOf(code) + 1).padStart(2, "0");

/** O padrão antes e depois no catálogo; nas pontas, não há. */
export function neighbors(code: CandlePatternCode) {
  const index = CATALOG_ORDER.indexOf(code);
  return { previous: CATALOG_ORDER[index - 1] ?? null, next: CATALOG_ORDER[index + 1] ?? null };
}

/** "1 vela", "3 velas". */
export function candleCount(code: CandlePatternCode) {
  const count = PATTERN_INFO[code].candles.length;
  return `${count} ${count === 1 ? "vela" : "velas"}`;
}
