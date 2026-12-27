import { BuybackCard } from "@/features/ventures/components/buyback-card";
import type { FundDetails } from "@/types";
import { useCancelFundBuyback } from "../hooks/mutations/useCancelFundBuyback";
import { FUND_WORDS } from "../lib/fund-words";

type FundBuybackCardProps = { fund: FundDetails; viewer: boolean };

/** A recompra da gestora; cancelar o resto é do gestor. */
export function FundBuybackCard({ fund, viewer }: FundBuybackCardProps) {
  const cancel = useCancelFundBuyback(fund.id);
  if (fund.buyback === null) return null;

  return (
    <BuybackCard
      words={FUND_WORDS}
      buyback={fund.buyback}
      onCancel={viewer ? undefined : () => cancel.mutate()}
      pending={cancel.isPending}
    />
  );
}
