import { premiumMath } from "@/features/ventures/lib/share-rules";
import { FundSection } from "@/shared/components/fund-section";
import { Kpi } from "@/shared/components/kpi";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { BankShares } from "@/types";
import { BANK_INVESTOR_MONEY, SHARE_NAV, SHARE_ROE, sharePremiumMetric } from "../../lib/bank-share-metrics";

const moneyOrDash = (value: string | null) => (value === null ? "—" : displayMoney(value));

/** O preço da ação, o que ela tem por trás e quanto o banco rende. */
export function SharePriceCard({ shares }: { shares: BankShares }) {
  const listed = shares.listed_on !== null;
  const months = shares.roe_months;
  const premium =
    listed && shares.price !== null && shares.nav !== null && Number(shares.nav) > 0
      ? Number(shares.price) / Number(shares.nav) - 1
      : null;

  return (
    <FundSection title="Preço da ação">
      <div className="grid gap-4">
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          <Kpi
            label="Preço na bolsa"
            value={moneyOrDash(shares.price)}
            note={listed ? "último negócio" : "fora da bolsa"}
          />
          <Kpi label={<MetricLabel metric={SHARE_NAV} />} value={moneyOrDash(shares.nav)} note="o que cada ação tem" />
          <Kpi
            label={<MetricLabel metric={sharePremiumMetric(shares.rules)} extra={premiumMath(shares)} />}
            value={premium === null ? "—" : displayPercent(premium, 1)}
          />
          <Kpi
            label={<MetricLabel metric={SHARE_ROE} />}
            value={shares.roe === null ? "—" : SHARE_ROE.format(shares.roe)}
            note={`SELIC ${displayPercent(shares.selic, 2)} · ${months === 1 ? "1 mês fechado" : `${months} meses fechados`}`}
          />
        </div>

        <p className="flex flex-wrap items-center gap-1 text-[13px] text-muted-foreground">
          Dinheiro dos investidores livre: {displayMoney(shares.investor_money.free)} de{" "}
          {displayMoney(shares.investor_money.total)}
          <MetricHint metric={BANK_INVESTOR_MONEY} />
        </p>
      </div>
    </FundSection>
  );
}
