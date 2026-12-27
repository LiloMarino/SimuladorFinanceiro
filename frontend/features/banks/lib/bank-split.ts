import { normalizeNumberString } from "@/shared/lib/utils";
import { displayQuantity } from "@/shared/lib/utils/display";

/** A divisão como os campos mostram: o percentual de cada parte, em texto. */
export type Split = Record<string, string>;

// A conta é feita em centésimos de ponto, inteiros: 100% são 10.000 e a soma fecha sem sobra de ponto flutuante
const WHOLE = 10_000;
const unitsOf = (text: string) => Math.round((Number(normalizeNumberString(text)) || 0) * 100);
const unitsIn = (split: Split) => Object.values(split).reduce((total, text) => total + unitsOf(text), 0);

/** A fração do servidor ("0.2500") como o campo mostra ("25"). */
export const shareToPercent = (share: string) => String(Math.round(Number(share) * WHOLE) / 100).replace(".", ",");

/** O percentual do campo como a fração do servidor ("25" vira "0.2500"). */
export const percentToShare = (text: string) => (unitsOf(text) / WHOLE).toFixed(4);

export const splitFromPlan = (shares: Record<string, string>): Split =>
  Object.fromEntries(Object.entries(shares).map(([key, share]) => [key, shareToPercent(share)]));

export const splitToBody = (split: Split) =>
  Object.fromEntries(Object.entries(split).map(([key, text]) => [key, percentToShare(text)]));

/** A soma das partes, em pontos percentuais. */
export const splitTotal = (split: Split) => unitsIn(split) / 100;

/** Por que a divisão ainda não pode ser salva; nulo quando ela soma 100%. */
export function splitReason(split: Split, name: string): string | null {
  const units = unitsIn(split);
  if (units === WHOLE) return null;
  const gap = Math.abs(WHOLE - units) / 100;
  const points = `${displayQuantity(String(gap))} ${gap === 1 ? "ponto" : "pontos"}`;
  return `A divisão ${name} soma ${displayQuantity(String(units / 100))}%: ${units < WHOLE ? "faltam" : "sobram"} ${points}.`;
}
