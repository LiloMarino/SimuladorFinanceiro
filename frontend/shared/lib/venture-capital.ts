/** O capital em reais que vale na sala: a parte do caixa inicial, e pelo menos o mínimo dela. */
export function capitalOf(share: number, startingCash: string, minimumCapital: string) {
  if (!Number.isFinite(share)) return Number(minimumCapital);
  const chosen = Math.ceil(Math.round(share * Number(startingCash) * 1000) / 10) / 100;
  return Math.max(chosen, Number(minimumCapital));
}
