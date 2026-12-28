import {
  PreferenceDialogShell,
  PreferenceForm,
  PreferenceLoading,
  PreferenceUnavailable,
} from "@/features/ventures/components/preference-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { preferenceLeftOf } from "@/features/ventures/lib/preference";
import { useFund } from "@/shared/hooks/queries/useFund";
import { PREFERENCE_RIGHT } from "@/shared/lib/fund-metrics";
import type { FundDetails } from "@/types";
import { useSubscribeFundIssuance } from "../hooks/mutations/useSubscribeFundIssuance";
import { useFundSubscriptionPreview } from "../hooks/queries/useFundSubscriptionPreview";
import { FUND_WORDS } from "../lib/fund-words";

type FundPreferenceFormProps = {
  fundId: number;
  fundName: FundDetails["name"];
  issuance: NonNullable<FundDetails["issuance"]>;
  rightsLeft: number;
  onClose: () => void;
};

function FundPreferenceForm({ fundId, fundName, issuance, rightsLeft, onClose }: FundPreferenceFormProps) {
  const draft = useCountDraft();
  const { preview, refused, isPlaceholderData } = useFundSubscriptionPreview(fundId, Math.max(draft.deferred, 1));
  const subscribe = useSubscribeFundIssuance(fundId);

  return (
    <PreferenceForm
      words={FUND_WORDS}
      entityLabel="Gestora"
      name={fundName}
      issuance={issuance}
      rightsLeft={rightsLeft}
      draft={draft}
      preview={preview}
      stale={isPlaceholderData}
      refused={refused}
      preferenceMetric={PREFERENCE_RIGHT}
      pending={subscribe.isPending}
      onSubmit={(quotas) => subscribe.mutate({ quotas }, { onSuccess: onClose })}
      onClose={onClose}
    />
  );
}

type PreferenceResolverProps = { fundId: number; onClose: () => void };

/** Resolve a emissão da gestora e entrega o formulário com ela pronta; sem direito a comprar, só avisa. */
function PreferenceResolver({ fundId, onClose }: PreferenceResolverProps) {
  const { data: fund } = useFund(fundId);

  if (!fund) return <PreferenceLoading />;

  const rightsLeft = fund.status === "open" ? preferenceLeftOf(fund.issuance) : 0;
  if (fund.status !== "open" || fund.issuance === null || rightsLeft === 0) {
    return <PreferenceUnavailable name={fund.name} onClose={onClose} />;
  }

  return (
    <FundPreferenceForm
      fundId={fundId}
      fundName={fund.name}
      issuance={fund.issuance}
      rightsLeft={rightsLeft}
      onClose={onClose}
    />
  );
}

type PreferenceDialogProps = {
  fundId: number;
  open: boolean;
  onOpenChange: (open: boolean) => void;
};

/** A compra da preferência numa emissão da gestora. */
export function PreferenceDialog({ fundId, open, onOpenChange }: PreferenceDialogProps) {
  return (
    <PreferenceDialogShell words={FUND_WORDS} open={open} onOpenChange={onOpenChange}>
      <PreferenceResolver fundId={fundId} onClose={() => onOpenChange(false)} />
    </PreferenceDialogShell>
  );
}
