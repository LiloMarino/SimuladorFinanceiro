import { BuybackDialog, BuybackRefusal } from "@/features/ventures/components/buyback-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { usePriceDraft } from "@/features/ventures/hooks/usePriceDraft";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { displayMoney } from "@/shared/lib/utils/display";
import type { CompanyShares } from "@/types";
import { useOpenCompanyBuyback } from "../../hooks/mutations/useOpenCompanyBuyback";
import { useCompanyBuybackPreview } from "../../hooks/queries/useCompanyBuybackPreview";
import { COMPANY_BUYBACK_PREMIUM } from "../../lib/company-share-metrics";
import { COMPANY_WORDS } from "../../lib/company-words";

type CompanyBuybackDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  shares: CompanyShares;
};

/** A recompra de ações da empresa, com o caixa dela, sem passar do que ela pode gastar hoje. */
export function CompanyBuybackDialog({ open, onOpenChange, shares }: CompanyBuybackDialogProps) {
  const quantity = useCountDraft();
  const price = usePriceDraft();
  const { preview, refused, isPlaceholderData } = useCompanyBuybackPreview(
    shares.id,
    quantity.deferred,
    price.deferred,
  );
  const openBuyback = useOpenCompanyBuyback(shares.id);
  const valid = quantity.valid && Number(price.value) > 0;
  const overRoom = valid && preview !== undefined && !preview.within_room;

  return (
    <BuybackDialog
      open={open}
      onOpenChange={onOpenChange}
      words={COMPANY_WORDS}
      description={`A empresa compra ${shares.ticker} no livro com o caixa dela, e as ações compradas deixam de existir.`}
      quantity={quantity}
      price={price}
      totalQuotas={Number(shares.quotas)}
      marketPrice={shares.price === null ? null : Number(shares.price)}
      preview={preview}
      stale={isPlaceholderData}
      costNote={(shown) => `Do caixa da empresa, de ${displayMoney(Number(shown.cash_after) + Number(shown.cost))}`}
      blocked={overRoom || refused !== null}
      alert={
        (overRoom || refused !== null) && (
          <BuybackRefusal words={COMPANY_WORDS}>
            {refused ??
              `A empresa gasta até ${displayMoney(shares.buyback_room)} em recompra hoje. Acima disso, o caixa da empresa não cobre a recompra.`}
          </BuybackRefusal>
        )
      }
      rows={<KeyValueRow label="Quanto a empresa pode gastar hoje" value={displayMoney(shares.buyback_room)} />}
      premiumMetric={COMPANY_BUYBACK_PREMIUM}
      pending={openBuyback.isPending}
      onSubmit={(count, maxPrice) =>
        openBuyback.mutate({ quantity: count, max_price: maxPrice }, { onSuccess: () => onOpenChange(false) })
      }
    />
  );
}
