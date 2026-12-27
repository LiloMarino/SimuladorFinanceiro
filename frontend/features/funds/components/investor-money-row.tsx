import { MetricLabel } from "@/shared/components/metric-hint";
import { StackedBar } from "@/shared/components/stacked-bar";
import { INVESTOR_MONEY } from "@/shared/lib/fund-metrics";
import { RISK_TYPE_LABEL } from "@/shared/lib/fund-risk";
import { displayMoneyCompact } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { INVESTOR_MONEY_COLORS, investorMoneyAccount } from "../lib/fund-audiences";

type InvestorMoneyRowProps = {
  money: NonNullable<FundDetails["investor_money"]>;
  riskType: FundDetails["leverage"]["risk_type"];
};

/** O dinheiro dos investidores: o livre para esta gestora, e para onde vai o resto. */
export function InvestorMoneyRow({ money, riskType }: InvestorMoneyRowProps) {
  const { total, free, invested, refused } = investorMoneyAccount(money);
  const elsewhere = [
    ...(invested > 0
      ? [
          `${displayMoneyCompact(invested)} já em ${money.bank_shares ? "cotas de gestoras e ações de bancos" : "cotas de gestoras"}`,
        ]
      : []),
    ...(refused > 0 ? [`${displayMoneyCompact(refused)} de quem não aceita ${RISK_TYPE_LABEL[riskType]}`] : []),
  ];
  const fraction = (value: number) => (total > 0 ? value / total : 0);

  return (
    <div className="grid gap-1.5 border-t border-muted py-1.75 text-[13px]">
      <div className="flex justify-between gap-3">
        <span className="text-muted-foreground">
          <MetricLabel metric={INVESTOR_MONEY} />
        </span>
        <span className="text-right font-mono">
          <b className="font-semibold">{displayMoneyCompact(free)} livres</b> de {displayMoneyCompact(total)}
        </span>
      </div>
      <StackedBar
        size="lg"
        segments={[
          { key: "free", fraction: fraction(free), fill: INVESTOR_MONEY_COLORS.growth },
          { key: "invested", fraction: fraction(invested), fill: INVESTOR_MONEY_COLORS.invested },
          { key: "refused", fraction: fraction(refused), fill: INVESTOR_MONEY_COLORS.refused },
        ]}
      />
      {elsewhere.length > 0 && <p className="text-xs text-muted-foreground">{elsewhere.join(" · ")}</p>}
    </div>
  );
}
