import {
  PreferenceDialogShell,
  PreferenceForm,
  PreferenceUnavailable,
} from "@/features/ventures/components/preference-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { preferenceLeftOf } from "@/features/ventures/lib/preference";
import type { BankShares } from "@/types";
import { useSubscribeBankIssuance } from "../../hooks/mutations/useSubscribeBankIssuance";
import { useBankSubscriptionPreview } from "../../hooks/queries/useBankSubscriptionPreview";
import { BANK_PREFERENCE_RIGHT } from "../../lib/bank-share-metrics";
import { BANK_WORDS } from "../../lib/bank-words";

type BankPreferenceFormProps = {
  shares: BankShares;
  issuance: NonNullable<BankShares["issuance"]>;
  rightsLeft: number;
  onClose: () => void;
};

function BankPreferenceForm({ shares, issuance, rightsLeft, onClose }: BankPreferenceFormProps) {
  const draft = useCountDraft();
  const { preview, refused, isPlaceholderData } = useBankSubscriptionPreview(shares.id, Math.max(draft.deferred, 1));
  const subscribe = useSubscribeBankIssuance(shares.id);

  return (
    <PreferenceForm
      words={BANK_WORDS}
      entityLabel="Banco"
      name={shares.name}
      issuance={issuance}
      rightsLeft={rightsLeft}
      draft={draft}
      preview={preview}
      stale={isPlaceholderData}
      refused={refused}
      preferenceMetric={BANK_PREFERENCE_RIGHT}
      pending={subscribe.isPending}
      onSubmit={(quotas) => subscribe.mutate({ quotas }, { onSuccess: onClose })}
      onClose={onClose}
    />
  );
}

type BankPreferenceDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  shares: BankShares;
};

/** A compra da preferência numa emissão do banco. */
export function BankPreferenceDialog({ open, onOpenChange, shares }: BankPreferenceDialogProps) {
  const rightsLeft = preferenceLeftOf(shares.issuance);
  const close = () => onOpenChange(false);

  return (
    <PreferenceDialogShell words={BANK_WORDS} open={open} onOpenChange={onOpenChange}>
      {shares.issuance === null || rightsLeft === 0 ? (
        <PreferenceUnavailable name={shares.name} onClose={close} />
      ) : (
        <BankPreferenceForm shares={shares} issuance={shares.issuance} rightsLeft={rightsLeft} onClose={close} />
      )}
    </PreferenceDialogShell>
  );
}
