import { IssuanceDialog } from "@/features/ventures/components/issuance-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { BankShares } from "@/types";
import { useAnnounceBankIssuance } from "../../hooks/mutations/useAnnounceBankIssuance";
import { useBankIssuancePreview } from "../../hooks/queries/useBankIssuancePreview";
import { BANK_INVESTOR_MONEY, BANK_OFFER_COMMISSION, BANK_PREFERENCE_RIGHT } from "../../lib/bank-share-metrics";
import { baselText } from "../../lib/bank-shares-display";
import { BANK_WORDS } from "../../lib/bank-words";

type BankIssuanceDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  shares: BankShares;
};

/** A emissão de ações do banco, com a Basileia depois e a procura de fora. */
export function BankIssuanceDialog({ open, onOpenChange, shares }: BankIssuanceDialogProps) {
  const draft = useCountDraft();
  const { preview, refused, isPlaceholderData } = useBankIssuancePreview(shares.id, draft.deferred);
  const announce = useAnnounceBankIssuance(shares.id);
  const shown = draft.valid ? preview : undefined;

  return (
    <IssuanceDialog
      open={open}
      onOpenChange={onOpenChange}
      words={BANK_WORDS}
      name={shares.name}
      nav={Number(shares.nav ?? 0)}
      totalQuotas={Number(shares.quotas)}
      rules={shares.rules}
      draft={draft}
      preview={preview}
      stale={isPlaceholderData}
      rows={
        <>
          <KeyValueRow
            label={<MetricLabel metric={BASEL} />}
            value={
              shown?.basel ? `${baselText(shown.basel)} → ${baselText(shown.basel_after)}` : baselText(shares.basel)
            }
          />
          {shown && (
            <KeyValueRow
              label="Se a sala não comprar, o público de fora leva"
              value={`${displayQuantity(shown.public_quotas)} ações`}
            />
          )}
          <KeyValueRow
            label={<MetricLabel metric={BANK_INVESTOR_MONEY} />}
            value={`${displayMoney(shares.investor_money.free)} livres`}
          />
          {refused !== null && (
            <Alert variant="destructive">
              <AlertDescription>{refused}</AlertDescription>
            </Alert>
          )}
        </>
      }
      commissionMetric={BANK_OFFER_COMMISSION}
      preferenceMetric={BANK_PREFERENCE_RIGHT}
      pending={announce.isPending}
      onSubmit={(quotas) => announce.mutate({ quotas }, { onSuccess: () => onOpenChange(false) })}
    />
  );
}
