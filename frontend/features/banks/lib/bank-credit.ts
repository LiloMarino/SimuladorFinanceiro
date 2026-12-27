import { displayPercent } from "@/shared/lib/utils/display";
import type { BankCreditRequest, BankPlan } from "@/types";
import { percentToShare, shareToPercent, splitFromPlan, splitReason, splitToBody, type Split } from "./bank-split";

export type CreditDraft = { grades: Split; lines: Split; targetBasel: string; cashReserve: string };

export const creditDraft = (plan: BankPlan): CreditDraft => ({
  grades: splitFromPlan(plan.grades),
  lines: splitFromPlan(plan.lines),
  targetBasel: shareToPercent(plan.target_basel),
  cashReserve: shareToPercent(plan.cash_reserve),
});

/** Por que o crédito ainda não pode ser salvo; nulo quando pode. */
export function creditReason(draft: CreditDraft, minimumBasel: string): string | null {
  const split = splitReason(draft.grades, "por nota") ?? splitReason(draft.lines, "por linha");
  if (split) return split;
  const target = Number(percentToShare(draft.targetBasel));
  if (target < Number(minimumBasel) || target > 1) {
    return `A Basileia alvo vai de ${displayPercent(minimumBasel, 1, { trim: true })} a 100%.`;
  }
  if (Number(percentToShare(draft.cashReserve)) > 1) return "O caixa guardado vai até 100%.";
  return null;
}

export const creditBody = (draft: CreditDraft) =>
  ({
    grades: splitToBody(draft.grades),
    lines: splitToBody(draft.lines),
    target_basel: percentToShare(draft.targetBasel),
    cash_reserve: percentToShare(draft.cashReserve),
  }) as BankCreditRequest;
