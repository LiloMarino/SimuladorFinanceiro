import {
  PreferenceDialogShell,
  PreferenceForm,
  PreferenceUnavailable,
} from "@/features/ventures/components/preference-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { preferenceLeftOf } from "@/features/ventures/lib/preference";
import type { CompanyShares } from "@/types";
import { useSubscribeCompanyIssuance } from "../../hooks/mutations/useSubscribeCompanyIssuance";
import { useCompanySubscriptionPreview } from "../../hooks/queries/useCompanySubscriptionPreview";
import { COMPANY_PREFERENCE_RIGHT } from "../../lib/company-share-metrics";
import { COMPANY_WORDS } from "../../lib/company-words";

type CompanyPreferenceFormProps = {
  shares: CompanyShares;
  issuance: NonNullable<CompanyShares["issuance"]>;
  rightsLeft: number;
  onClose: () => void;
};

function CompanyPreferenceForm({ shares, issuance, rightsLeft, onClose }: CompanyPreferenceFormProps) {
  const draft = useCountDraft();
  const { preview, refused, isPlaceholderData } = useCompanySubscriptionPreview(shares.id, Math.max(draft.deferred, 1));
  const subscribe = useSubscribeCompanyIssuance(shares.id);

  return (
    <PreferenceForm
      words={COMPANY_WORDS}
      entityLabel="Empresa"
      name={shares.name}
      issuance={issuance}
      rightsLeft={rightsLeft}
      draft={draft}
      preview={preview}
      stale={isPlaceholderData}
      refused={refused}
      preferenceMetric={COMPANY_PREFERENCE_RIGHT}
      pending={subscribe.isPending}
      onSubmit={(quotas) => subscribe.mutate({ quotas }, { onSuccess: onClose })}
      onClose={onClose}
    />
  );
}

type CompanyPreferenceDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  shares: CompanyShares;
};

/** A compra da preferência numa emissão da empresa. */
export function CompanyPreferenceDialog({ open, onOpenChange, shares }: CompanyPreferenceDialogProps) {
  const rightsLeft = preferenceLeftOf(shares.issuance);
  const close = () => onOpenChange(false);

  return (
    <PreferenceDialogShell words={COMPANY_WORDS} open={open} onOpenChange={onOpenChange}>
      {shares.issuance === null || rightsLeft === 0 ? (
        <PreferenceUnavailable name={shares.name} onClose={close} />
      ) : (
        <CompanyPreferenceForm shares={shares} issuance={shares.issuance} rightsLeft={rightsLeft} onClose={close} />
      )}
    </PreferenceDialogShell>
  );
}
