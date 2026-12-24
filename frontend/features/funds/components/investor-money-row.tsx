import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { INVESTOR_MONEY } from "@/shared/lib/fund-metrics";
import { displayMoney } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type InvestorMoneyRowProps = {
  money: NonNullable<FundDetails["investor_money"]>;
};

/** O dinheiro dos investidores: o que está livre e o total. */
export function InvestorMoneyRow({ money }: InvestorMoneyRowProps) {
  return (
    <KeyValueRow
      label={<MetricLabel metric={INVESTOR_MONEY} />}
      value={`${displayMoney(money.free)} livres de ${displayMoney(money.total)}`}
    />
  );
}
