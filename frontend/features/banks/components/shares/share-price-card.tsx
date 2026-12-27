import { Kpi } from "@/shared/components/kpi";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { BankShares } from "@/types";
import {
  BANK_INVESTOR_MONEY,
  REFERENCE_PRICE,
  SELIC_YEAR,
  SHARE_NAV,
  SHARE_ROE,
  sharePremiumMetric,
} from "../../lib/bank-share-metrics";
import { premiumMath } from "../../lib/bank-shares";
import { baselText } from "../../lib/bank-shares-display";

const moneyOrDash = (value: string | null) => (value === null ? "—" : displayMoney(value));

/** O preço da ação e a conta que o forma. */
export function SharePriceCard({ shares }: { shares: BankShares }) {
  const premium = sharePremiumMetric(shares.rules);
  const listed = shares.listed_on !== null;
  const months = shares.roe_months;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Preço da ação</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">
          <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
            <Kpi label="Preço na bolsa" value={moneyOrDash(shares.price)} note={listed ? undefined : "fora da bolsa"} />
            <Kpi label={<MetricLabel metric={REFERENCE_PRICE} />} value={moneyOrDash(shares.reference_price)} />
            <Kpi
              label={<MetricLabel metric={SHARE_NAV} />}
              value={moneyOrDash(shares.nav)}
              note={`${Number(shares.quotas).toLocaleString("pt-BR")} ações`}
            />
            <Kpi label={<MetricLabel metric={BASEL} />} value={baselText(shares.basel)} />
            <Kpi
              label={<MetricLabel metric={SHARE_ROE} />}
              value={shares.roe === null ? "—" : SHARE_ROE.format(shares.roe)}
              note={months === 1 ? "1 mês fechado" : `${months} meses fechados`}
            />
            <Kpi label={<MetricLabel metric={SELIC_YEAR} />} value={SELIC_YEAR.format(shares.selic)} />
            <Kpi label={<MetricLabel metric={premium} />} value={displayPercent(shares.premium)} />
          </div>

          {/* A conta do prêmio */}
          <p className="text-[13px] text-muted-foreground">
            {premiumMath(shares)} O preço de referência é o patrimônio por ação mais o prêmio.
            {Number(shares.premium) <= 0 && " Sem prêmio acima de zero, ninguém de fora da sala compra ações novas."}
          </p>
          <p className="flex flex-wrap items-center gap-1 text-[13px] text-muted-foreground">
            Dinheiro dos investidores livre: {displayMoney(shares.investor_money.free)} de{" "}
            {displayMoney(shares.investor_money.total)}
            <MetricHint metric={BANK_INVESTOR_MONEY} />
          </p>
        </div>
      </CardContent>
    </Card>
  );
}
