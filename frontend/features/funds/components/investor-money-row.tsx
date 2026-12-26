import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { INVESTOR_MONEY } from "@/shared/lib/fund-metrics";
import { displayMoney, displayMoneyCompact } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

type InvestorMoneyRowProps = {
  money: NonNullable<FundDetails["investor_money"]>;
};

/** O dinheiro dos investidores que dá para usar; a dica do rótulo mostra de onde ele sai. */
export function InvestorMoneyRow({ money }: InvestorMoneyRowProps) {
  return (
    <KeyValueRow
      label={<MetricLabel metric={INVESTOR_MONEY} extra={<InvestorMoneyNow money={money} />} />}
      value={`${displayMoneyCompact(money.free)} livres`}
    />
  );
}

/** A conta de agora: o total, menos o que já foi para as gestoras, é o livre. */
function InvestorMoneyNow({ money }: InvestorMoneyRowProps) {
  const applied = Number(money.total) - Number(money.free);

  return (
    <p className="border-t pt-1">
      Agora: {displayMoney(money.total)} dos investidores do jogo − {displayMoney(applied)} já aplicados em gestoras ={" "}
      {displayMoney(money.free)} livres.
    </p>
  );
}
