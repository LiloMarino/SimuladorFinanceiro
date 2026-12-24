import type { CandlePatternCode } from "@/types";
import { PATTERN_INFO, type PatternSide } from "@/shared/lib/candle-patterns";

/** As seções da grade, na ordem em que aparecem. */
export const CATALOG_SECTIONS: readonly { side: PatternSide; title: string }[] = [
  { side: "up", title: "Sugerem alta" },
  { side: "down", title: "Sugerem baixa" },
  { side: "neutral", title: "Indecisão" },
];

const CODES = Object.keys(PATTERN_INFO) as CandlePatternCode[];

export const sectionPatterns = (side: PatternSide) => CODES.filter((code) => PATTERN_INFO[code].side === side);

/** A ordem do catálogo: seção por seção, cada uma na ordem das fichas. */
export const CATALOG_ORDER: readonly CandlePatternCode[] = CATALOG_SECTIONS.flatMap(({ side }) =>
  sectionPatterns(side),
);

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
