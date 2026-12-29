/** A primeira cota nasce a R$ 100,00; dali em diante vale o patrimônio por cota do dia. */
export const FIRST_QUOTA_PRICE = 100;

/** O capital em reais do banco ou da empresa que vale na sala: a parte do caixa inicial, e pelo menos o mínimo dela. */
export function capitalOf(share: number, startingCash: string, minimumCapital: string) {
  if (!Number.isFinite(share)) return Number(minimumCapital);
  const chosen = Math.ceil(Math.round(share * Number(startingCash) * 1000) / 10) / 100;
  return Math.max(chosen, Number(minimumCapital));
}

/** O caixa que o jogador leva para a gestora na sala; o que não chega a uma cota não sai dele. */
export function fundCapitalOf(share: number, startingCash: string) {
  const chosen = capitalOf(share, startingCash, "0");
  return chosen >= FIRST_QUOTA_PRICE ? chosen : 0;
}
