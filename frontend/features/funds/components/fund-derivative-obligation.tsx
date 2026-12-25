import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { DERIVATIVE_OBLIGATION } from "@/shared/lib/fund-metrics";
import { displayMoney } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type FundDerivativeObligationProps = { obligation: FundDetails["fees"]["derivative_obligation"] };

/** O que se deve hoje nas opções vendidas e nos contratos futuros; some quando não há o que dever. */
export function FundDerivativeObligation({ obligation }: FundDerivativeObligationProps) {
  if (Number(obligation) <= 0) return null;
  return <KeyValueRow label={<MetricLabel metric={DERIVATIVE_OBLIGATION} />} value={`−${displayMoney(obligation)}`} />;
}
