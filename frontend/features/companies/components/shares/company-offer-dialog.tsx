import { OfferDialog } from "@/features/ventures/components/offer-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { CompanyShares } from "@/types";
import { useOpenCompanyOffer } from "../../hooks/mutations/useOpenCompanyOffer";
import { useCompanyOfferPreview } from "../../hooks/queries/useCompanyOfferPreview";
import { COMPANY_INVESTOR_MONEY, COMPANY_OFFER_COMMISSION } from "../../lib/company-share-metrics";
import { COMPANY_WORDS } from "../../lib/company-words";

type CompanyOfferDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  shares: CompanyShares;
};

/** A abertura de capital da empresa: a oferta de ações novas. */
export function CompanyOfferDialog({ open, onOpenChange, shares }: CompanyOfferDialogProps) {
  const draft = useCountDraft();
  const { preview, refused } = useCompanyOfferPreview(shares.id, draft.deferred);
  const openOffer = useOpenCompanyOffer(shares.id);
  const shown = draft.valid ? preview : undefined;

  return (
    <OfferDialog
      open={open}
      onOpenChange={onOpenChange}
      words={COMPANY_WORDS}
      title={`Oferta pública da ${shares.name}`}
      description={`A sala tem ${shares.rules.offer_sessions} pregões para comprar ações novas ao patrimônio por ação de hoje. Só nascem as ações vendidas, e a oferta abre uma vez só.`}
      draft={draft}
      totalQuotas={Number(shares.quotas)}
      nav={Number(shares.nav ?? 0)}
      sessions={shares.rules.offer_sessions}
      raised={shown ? displayMoney(shown.raised) : null}
      rows={
        <>
          {shown && Number(shown.commission) > 0 && (
            <KeyValueRow
              label={<MetricLabel metric={COMPANY_OFFER_COMMISSION} />}
              value={displayMoney(shown.commission)}
            />
          )}
          {shown && (
            <KeyValueRow
              label={`O formador de mercado compra na abertura (${displayQuantity(shown.maker_quotas)} ações)`}
              value={displayMoney(shown.maker_raised)}
            />
          )}
          <KeyValueRow
            label={<MetricLabel metric={COMPANY_INVESTOR_MONEY} />}
            value={`${displayMoney(shares.investor_money.free)} livres`}
          />
        </>
      }
      note={
        refused !== null && (
          <Alert variant="destructive">
            <AlertDescription>{refused}</AlertDescription>
          </Alert>
        )
      }
      control={
        shown
          ? {
              mine: Number(shares.my_quotas),
              total: Number(shown.total_after),
              share: shown.share_after,
              keeps: shown.keeps_control_after,
            }
          : null
      }
      pending={openOffer.isPending}
      onSubmit={(quotas) => openOffer.mutate({ quotas }, { onSuccess: () => onOpenChange(false) })}
    />
  );
}
