import { FundSection } from "@/shared/components/fund-section";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricHint } from "@/shared/components/metric-hint";
import { FUND_AUDIENCES } from "@/shared/lib/fund-metrics";
import { displayPercent } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { AUDIENCE_LABELS, attractedText, audienceReason } from "../lib/fund-audiences";

/** O card dos públicos da sobra: quem a gestora mais atrai, o que afasta o outro e a divisão do dinheiro de hoje. */
export function FundAudiencesCard({ fund }: { fund: FundDetails }) {
  const { audiences } = fund;
  if (!audiences) return null;
  const reason = audienceReason({ ...fund, audiences });

  return (
    <FundSection title={FUND_AUDIENCES.label} action={<MetricHint metric={FUND_AUDIENCES} />}>
      <div>
        <KeyValueRow
          label="Mais atraído por esta gestora"
          value={attractedText(audiences)}
          note={reason ?? undefined}
        />
        {/* Divisão do dinheiro */}
        <KeyValueRow
          label={`${AUDIENCE_LABELS.income}: parte do dinheiro hoje`}
          value={displayPercent(audiences.income_share, 0)}
        />
        <KeyValueRow
          label={`${AUDIENCE_LABELS.growth}: parte do dinheiro hoje`}
          value={displayPercent(1 - audiences.income_share, 0)}
        />
      </div>
    </FundSection>
  );
}
