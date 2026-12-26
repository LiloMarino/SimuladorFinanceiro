import { displayPercent } from "@/shared/lib/utils/display";
import type { FundLeverage, FundRiskType } from "@/types";

export const RISK_TYPE_LABEL: Record<FundRiskType, string> = {
  CONSERVATIVE: "Conservadora",
  STOCK: "Ações",
  MULTIMARKET: "Multimercado",
};

/** O que o tipo custa: o quanto a gestora agrada menos quem busca renda. */
export function incomeAppealText(incomeAppeal: number): string {
  if (incomeAppeal >= 1) return "É o tipo que mais agrada quem busca renda";
  return `Agrada ${displayPercent(1 - incomeAppeal, 0)} menos quem busca renda`;
}

/** O quanto do patrimônio a gestora tem preso em operações, ordens pendentes inclusive, contra o limite do tipo. */
export function leverageUsage({ used, pending, net_worth, limit }: FundLeverage): string {
  const worth = Number(net_worth);
  const share = worth > 0 ? (Number(used) + Number(pending)) / worth : 0;
  return `${displayPercent(share, 0)} do patrimônio, de até ${displayPercent(limit, 0)}`;
}
