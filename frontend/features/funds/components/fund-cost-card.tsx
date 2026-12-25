import { FundSection } from "@/shared/components/fund-section";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricHint } from "@/shared/components/metric-hint";
import { FUND_FEES } from "@/shared/lib/fund-metrics";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";

/** O card "Quanto custa": as duas taxas e o que elas levaram de cada cota em 12 meses. */
export function FundCostCard({ fund }: { fund: FundDetails }) {
  return (
    <FundSection
      title={
        <span className="flex items-center gap-1.5">
          Quanto custa
          <MetricHint metric={FUND_FEES} />
        </span>
      }
    >
      <div>
        <KeyValueRow
          label="Administração"
          value={displayPercent(fund.management_fee, 1, { trim: true })}
          note="do patrimônio, por ano"
        />
        <KeyValueRow
          label="Performance"
          value={displayPercent(fund.performance_fee, 1, { trim: true })}
          note="do que passar do CDI"
        />
        {fund.last_report !== null && (
          <KeyValueRow
            label="Cobrado em 12 meses"
            value={displayMoney(fund.fees.received_12m_per_quota)}
            note="por cota de hoje, já descontado do lucro"
          />
        )}
      </div>
    </FundSection>
  );
}
