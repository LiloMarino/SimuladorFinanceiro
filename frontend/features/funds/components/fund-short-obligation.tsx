import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { SHORT_OBLIGATION } from "@/shared/lib/fund-metrics";
import { displayMoney } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type FundShortObligationProps = { obligation: FundDetails["fees"]["short_obligation"] };

/** O valor de hoje das ações vendidas a descoberto; some quando não há venda aberta. */
export function FundShortObligation({ obligation }: FundShortObligationProps) {
  if (Number(obligation) <= 0) return null;
  return <KeyValueRow label={<MetricLabel metric={SHORT_OBLIGATION} />} value={`−${displayMoney(obligation)}`} />;
}
