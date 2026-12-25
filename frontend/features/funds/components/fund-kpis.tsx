import type { ReactNode } from "react";
import { Kpi } from "@/shared/components/kpi";
import { MetricHint, MetricLabel } from "@/shared/components/metric-hint";
import { Card } from "@/shared/components/ui/card";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useFundReturns } from "@/shared/hooks/queries/useFundReturns";
import { FUND_FEES, INCOME_12M, NAV_PER_QUOTA, TOTAL_RETURN } from "@/shared/lib/fund-metrics";
import { premium } from "@/shared/lib/fund-quota";
import { fundStage } from "@/shared/lib/fund-view";
import { displayMoney, displayMonthName, displayPercent, displaySignedPercent } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

const EMPTY = "—";
const CELL = "px-4 py-3.5 nth-[2n]:border-l xl:not-first:border-l";

/** O ágio de hoje em conta: preço no mercado sobre patrimônio por cota. */
function PremiumToday({ price, nav }: { price: number; nav: number }) {
  return (
    <p>
      Com o preço acima do patrimônio por cota há ágio, e abaixo há deságio. Hoje: {displayMoney(price)} ÷{" "}
      {displayMoney(nav)} − 1 = {displaySignedPercent(premium(price, nav), 1)}.
    </p>
  );
}

/** O patrimônio por cota e o quanto o preço está dele. */
function NavKpi({ fund }: { fund: FundDetails }) {
  const nav = fund.nav === null ? null : Number(fund.nav);
  const price = fund.price === null ? null : Number(fund.price);
  const traded = fundStage(fund) === "listed" && nav !== null && price !== null;
  const gap = traded ? premium(price, nav) : null;

  return (
    <Kpi
      className={CELL}
      label={
        <span className="inline-flex items-center gap-1">
          {NAV_PER_QUOTA.label}
          <MetricHint metric={NAV_PER_QUOTA} extra={traded ? <PremiumToday price={price} nav={nav} /> : undefined} />
        </span>
      }
      value={nav === null ? EMPTY : displayMoney(nav)}
      note={
        gap === null
          ? "o que cada cota tem"
          : `o preço está ${displayPercent(Math.abs(gap), 1)} ${gap < 0 ? "abaixo" : "acima"}`
      }
    />
  );
}

/** O que cada cota recebeu e o que a gestora rendeu contra o CDI, nos meses fechados. */
function ResultKpis({ fund }: { fund: FundDetails }) {
  const { data: returns, error } = useFundReturns(fund);
  const period = returns?.twelve_months ?? null;
  const price = Number(fund.price ?? fund.nav ?? 0);
  const gain = period === null ? null : Number(period.fund_return);
  const cdi = period === null ? null : Number(period.cdi_return);
  const young = returns !== undefined && returns.months.length < 12;

  const loading = !returns && !error;
  const value = (content: ReactNode) => (loading ? <Skeleton className="h-7 w-24" /> : content);

  const incomeNote = () => {
    if (!returns) return undefined;
    if (period !== null) {
      return price > 0 ? `${displayPercent(Number(returns.paid_per_quota) / price, 1)} do preço da cota` : undefined;
    }
    return fundStage(fund) === "closed"
      ? "depois da oferta pública"
      : `o primeiro sai em ${displayMonthName(fund.distribution.cum_date_on, 1)}`;
  };

  const returnNote = () => {
    if (!returns) return undefined;
    if (cdi === null) return "sem mês fechado";
    return young
      ? `desde a abertura, contra ${displayPercent(cdi, 1)} do CDI`
      : `CDI no período: ${displayPercent(cdi, 1)}`;
  };

  return (
    <>
      <Kpi
        className={CELL}
        label={<MetricLabel metric={INCOME_12M} />}
        value={value(returns && period !== null ? displayMoney(returns.paid_per_quota) : EMPTY)}
        note={incomeNote()}
      />
      <Kpi
        className={CELL}
        label={<MetricLabel metric={TOTAL_RETURN} />}
        value={value(gain === null ? EMPTY : displayPercent(gain, 1))}
        tone={gain === null || cdi === null ? "default" : gain >= cdi ? "success" : "destructive"}
        note={returnNote()}
      />
    </>
  );
}

/** Os quatro números do topo da gestora, iguais para quem gere e para quem olha. */
export function FundKpis({ fund }: { fund: FundDetails }) {
  return (
    <Card size="flush">
      <div className="grid grid-cols-2 xl:grid-cols-4">
        <NavKpi fund={fund} />
        <ResultKpis fund={fund} />
        <Kpi
          className={CELL}
          label={<MetricLabel metric={FUND_FEES} />}
          value={`${displayPercent(fund.management_fee, 1, { trim: true })} + ${displayPercent(fund.performance_fee, 1, { trim: true })}`}
          note="do patrimônio ao ano, e do que passar do CDI"
        />
      </div>
    </Card>
  );
}
