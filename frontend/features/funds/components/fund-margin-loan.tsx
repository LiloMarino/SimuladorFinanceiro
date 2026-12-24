import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { MARGIN_LOAN } from "@/shared/lib/fund-metrics";
import { displayMoney } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type FundMarginLoanProps = { loan: FundDetails["fees"]["margin_loan"] };

/** O que se deve ao mercado na compra com margem; some quando não há dívida. */
export function FundMarginLoan({ loan }: FundMarginLoanProps) {
  if (Number(loan) <= 0) return null;
  return <KeyValueRow label={<MetricLabel metric={MARGIN_LOAN} />} value={`−${displayMoney(loan)}`} />;
}
