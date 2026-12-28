import { BuybackDialog, BuybackRefusal } from "@/features/ventures/components/buyback-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { usePriceDraft } from "@/features/ventures/hooks/usePriceDraft";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { BASEL } from "@/shared/lib/bank-metrics";
import { displayMoney } from "@/shared/lib/utils/display";
import type { BankShares } from "@/types";
import { useOpenBankBuyback } from "../../hooks/mutations/useOpenBankBuyback";
import { useBankBuybackPreview } from "../../hooks/queries/useBankBuybackPreview";
import { BANK_BUYBACK_PREMIUM } from "../../lib/bank-share-metrics";
import { baselText, noBuybackRoom } from "../../lib/bank-shares-display";
import { BANK_WORDS } from "../../lib/bank-words";

type BankBuybackDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  shares: BankShares;
};

/** A recompra de ações do banco, com o caixa dele, sem passar do que mantém a Basileia mínima. */
export function BankBuybackDialog({ open, onOpenChange, shares }: BankBuybackDialogProps) {
  const quantity = useCountDraft();
  const price = usePriceDraft();
  const { preview, refused, isPlaceholderData } = useBankBuybackPreview(shares.id, quantity.deferred, price.deferred);
  const openBuyback = useOpenBankBuyback(shares.id);
  const valid = quantity.valid && Number(price.value) > 0;
  const overRoom = valid && preview !== undefined && !preview.within_room;
  const moreRoom = shares.credit_paused
    ? "a folga cresce conforme os empréstimos são pagos"
    : "para abrir mais folga, pause o crédito";
  const roomAdvice =
    Number(shares.buyback_room) <= 0
      ? noBuybackRoom(shares)
      : `O banco gasta até ${displayMoney(shares.buyback_room)} em recompra hoje. Compre menos ações; ${moreRoom}.`;

  return (
    <BuybackDialog
      open={open}
      onOpenChange={onOpenChange}
      words={BANK_WORDS}
      description={`O banco compra ${shares.ticker} no livro com o caixa dele, e as ações compradas deixam de existir.`}
      quantity={quantity}
      price={price}
      totalQuotas={Number(shares.quotas)}
      marketPrice={shares.price === null ? null : Number(shares.price)}
      preview={preview}
      stale={isPlaceholderData}
      costNote={(shown) => `Do caixa do banco, de ${displayMoney(Number(shown.cash_after) + Number(shown.cost))}`}
      blocked={overRoom || refused !== null}
      alert={
        (overRoom || refused !== null) && <BuybackRefusal words={BANK_WORDS}>{refused ?? roomAdvice}</BuybackRefusal>
      }
      rows={
        <>
          <KeyValueRow label="Quanto o banco pode gastar hoje" value={displayMoney(shares.buyback_room)} />
          <KeyValueRow
            label={<MetricLabel metric={BASEL} />}
            value={
              valid && preview?.basel
                ? `${baselText(preview.basel)} → ${baselText(preview.basel_after)}`
                : baselText(shares.basel)
            }
          />
        </>
      }
      premiumMetric={BANK_BUYBACK_PREMIUM}
      pending={openBuyback.isPending}
      onSubmit={(count, maxPrice) =>
        openBuyback.mutate({ quantity: count, max_price: maxPrice }, { onSuccess: () => onOpenChange(false) })
      }
    />
  );
}
