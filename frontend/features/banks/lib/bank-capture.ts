import { displayPercent } from "@/shared/lib/utils/display";
import { moneyToBody, moneyToField } from "@/shared/lib/utils/money-field";
import type { BankCaptureRequest, BankPanel, BankPlan } from "@/types";
import { PRODUCT_LABEL } from "./bank-labels";
import { percentToShare, shareToPercent } from "./bank-split";

export type CaptureDraft = Record<string, { enabled: boolean; rate: string; volume: string }>;

export const captureDraft = (plan: BankPlan): CaptureDraft =>
  Object.fromEntries(
    Object.entries(plan.capture).map(([product, capture]) => [
      product,
      {
        enabled: capture.enabled,
        rate: shareToPercent(capture.rate),
        volume: moneyToField(capture.monthly_volume),
      },
    ]),
  );

/** A taxa digitada como fração do CDI; nula quando está vazia, zerada ou acima do teto do título. */
export function typedRate(text: string, cap: string): number | null {
  const rate = Number(percentToShare(text));
  return rate > 0 && rate <= Number(cap) ? rate : null;
}

/** Por que a captação ainda não pode ser salva; nulo quando pode. */
export function captureReason(draft: CaptureDraft, products: BankPanel["products"]): string | null {
  const over = products.find(
    ({ product, rate_cap: cap }) => Number(percentToShare(draft[product]?.rate ?? "")) > Number(cap),
  );
  if (!over) return null;
  return `${PRODUCT_LABEL[over.product]} paga no máximo ${displayPercent(over.rate_cap, 0)} do CDI.`;
}

export const captureBody = (draft: CaptureDraft) =>
  ({
    capture: Object.fromEntries(
      Object.entries(draft).map(([product, { enabled, rate, volume }]) => [
        product,
        { enabled, rate: percentToShare(rate), monthly_volume: moneyToBody(volume) },
      ]),
    ),
  }) as BankCaptureRequest;
