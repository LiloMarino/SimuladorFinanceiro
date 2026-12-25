import type { DerivativePositions } from "@/types";

type Settlements = DerivativePositions["futures"][number]["settlements"];

/** Quantos pregões cabem lado a lado com o valor escrito em cada barra */
export const SETTLEMENT_BARS = 10;

/** Os últimos acertos, cada um com o tamanho da barra em fração do maior deles. */
export function settlementBars(settlements: Settlements) {
  const recent = settlements.slice(-SETTLEMENT_BARS);
  const largest = Math.max(...recent.map((item) => Math.abs(Number(item.value))), 0);
  return recent.map(({ session, value }) => ({
    session,
    value: Number(value),
    size: largest === 0 ? 0 : Math.abs(Number(value)) / largest,
  }));
}
