import { displayPercent } from "@/shared/lib/utils/display";
import type { FundLeverage, FundRiskType } from "@/types";

export const RISK_TYPE_LABEL: Record<FundRiskType, string> = {
  CONSERVATIVE: "Conservadora",
  STOCK: "Ações",
  MULTIMARKET: "Multimercado",
};

/** O que o tipo decide: que parte do dinheiro de quem busca renda a gestora alcança. */
export function incomeReachText(reach: number): string {
  if (reach >= 1) return "Alcança todo o dinheiro de quem busca renda";
  if (reach === 0.5) return "Alcança metade de quem busca renda";
  return `Alcança ${displayPercent(reach, 0)} de quem busca renda`;
}

/** O quanto do patrimônio a gestora tem preso em operações, ordens pendentes inclusive, contra o limite do tipo. */
export function leverageUsage({ used, pending, net_worth, limit }: FundLeverage): string {
  const worth = Number(net_worth);
  const share = worth > 0 ? (Number(used) + Number(pending)) / worth : 0;
  return `${displayPercent(share, 0)} do patrimônio, de até ${displayPercent(limit, 0)}`;
}
