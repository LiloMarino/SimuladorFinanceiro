import { OfferDialog } from "@/features/ventures/components/offer-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import type { BankShares } from "@/types";
import { useOpenBankOffer } from "../../hooks/mutations/useOpenBankOffer";
import { useBankOfferPreview } from "../../hooks/queries/useBankOfferPreview";
import { BANK_INVESTOR_MONEY, BANK_OFFER_COMMISSION } from "../../lib/bank-share-metrics";
import { baselText } from "../../lib/bank-shares-display";
import { BANK_WORDS } from "../../lib/bank-words";

type BankOfferDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  shares: BankShares;
};

/** A abertura de capital do banco: a oferta de ações novas, com a Basileia depois. */
export function BankOfferDialog({ open, onOpenChange, shares }: BankOfferDialogProps) {
  const draft = useCountDraft();
  const { preview, refused } = useBankOfferPreview(shares.id, draft.deferred);
  const openOffer = useOpenBankOffer(shares.id);
  const shown = draft.valid ? preview : undefined;

  return (
    <OfferDialog
      open={open}
      onOpenChange={onOpenChange}
      words={BANK_WORDS}
      title={`Oferta pública do ${shares.name}`}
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
              label={<MetricLabel metric={BANK_OFFER_COMMISSION} />}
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
            label={<MetricLabel metric={BASEL} />}
            value={
              shown?.basel
                ? `${baselText(shown.basel)} → ${baselText(shown.basel_on_opening)} na abertura → ${baselText(shown.basel_after)}`
                : baselText(shares.basel)
            }
          />
          <KeyValueRow
            label={<MetricLabel metric={BANK_INVESTOR_MONEY} />}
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
