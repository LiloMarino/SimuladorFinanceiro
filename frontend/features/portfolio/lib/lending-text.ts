import { displayPercent } from "@/shared/lib/utils/display";

/** O que o jogador decide ao emprestar as ações de uma posição: o ganho da sala, os proventos e a devolução. */
export function lendingDescription(incomeRate: string): string {
  return `Rende ${displayPercent(incomeRate, 2, { trim: true })} ao ano a cada pregão e os proventos chegam como sempre. Para vender, você pede a devolução, e as ações voltam no pregão seguinte.`;
}
