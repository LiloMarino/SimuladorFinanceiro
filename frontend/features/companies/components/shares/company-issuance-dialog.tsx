import { IssuanceDialog } from "@/features/ventures/components/issuance-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { CompanyShares } from "@/types";
import { useAnnounceCompanyIssuance } from "../../hooks/mutations/useAnnounceCompanyIssuance";
import { useCompanyIssuancePreview } from "../../hooks/queries/useCompanyIssuancePreview";
import {
  COMPANY_INVESTOR_MONEY,
  COMPANY_OFFER_COMMISSION,
  COMPANY_PREFERENCE_RIGHT,
} from "../../lib/company-share-metrics";
import { COMPANY_WORDS } from "../../lib/company-words";

type CompanyIssuanceDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  shares: CompanyShares;
};

/** A emissão de ações da empresa, com a procura de fora. */
export function CompanyIssuanceDialog({ open, onOpenChange, shares }: CompanyIssuanceDialogProps) {
  const draft = useCountDraft();
  const { preview, refused, isPlaceholderData } = useCompanyIssuancePreview(shares.id, draft.deferred);
  const announce = useAnnounceCompanyIssuance(shares.id);
  const shown = draft.valid ? preview : undefined;

  return (
    <IssuanceDialog
      open={open}
      onOpenChange={onOpenChange}
      words={COMPANY_WORDS}
      name={shares.name}
      nav={Number(shares.nav ?? 0)}
      totalQuotas={Number(shares.quotas)}
      rules={shares.rules}
      draft={draft}
      preview={preview}
      stale={isPlaceholderData}
      rows={
        <>
          {shown && (
            <KeyValueRow
              label="Se a sala não comprar, o público de fora leva"
              value={`${displayQuantity(shown.public_quotas)} ações`}
            />
          )}
          <KeyValueRow
            label={<MetricLabel metric={COMPANY_INVESTOR_MONEY} />}
            value={`${displayMoney(shares.investor_money.free)} livres`}
          />
          {refused !== null && (
            <Alert variant="destructive">
              <AlertDescription>{refused}</AlertDescription>
            </Alert>
          )}
        </>
      }
      commissionMetric={COMPANY_OFFER_COMMISSION}
      preferenceMetric={COMPANY_PREFERENCE_RIGHT}
      pending={announce.isPending}
      onSubmit={(quotas) => announce.mutate({ quotas }, { onSuccess: () => onOpenChange(false) })}
    />
  );
}
