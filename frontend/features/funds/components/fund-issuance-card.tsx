import { IssuanceCard } from "@/features/ventures/components/issuance-card";
import { PREFERENCE_RIGHT } from "@/shared/lib/fund-metrics";
import { displayIsoDate } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { FUND_WORDS } from "../lib/fund-words";
import { IssuanceEstimate } from "./issuance-estimate";

type FundIssuanceCardProps = {
  fund: FundDetails;
  /** Abre o diálogo de compra da preferência */
  onBuyPreference: () => void;
};

/** A emissão da gestora, com a captação estimada. */
export function FundIssuanceCard({ fund, onBuyPreference }: FundIssuanceCardProps) {
  const issuance = fund.issuance;
  if (issuance === null) return null;

  return (
    <IssuanceCard
      words={FUND_WORDS}
      issuance={issuance}
      preferenceMetric={PREFERENCE_RIGHT}
      onBuyPreference={onBuyPreference}
      footer={
        issuance.estimate && (
          <div className="border-t pt-3 text-[13px]">
            <IssuanceEstimate
              estimate={issuance.estimate}
              decidesAt={`no último pregão da sobra, em ${displayIsoDate(issuance.ends_on)}`}
            />
          </div>
        )
      }
    />
  );
}
