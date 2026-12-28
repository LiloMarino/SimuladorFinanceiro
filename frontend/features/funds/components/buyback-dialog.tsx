import { BuybackDialog as VentureBuybackDialog, BuybackRefusal } from "@/features/ventures/components/buyback-dialog";
import { useCountDraft } from "@/features/ventures/hooks/useCountDraft";
import { usePriceDraft } from "@/features/ventures/hooks/usePriceDraft";
import { BUYBACK_PREMIUM_COST } from "@/shared/lib/fund-metrics";
import { displayMoney } from "@/shared/lib/utils/display";
import type { FundDetails } from "@/types";
import { useOpenFundBuyback } from "../hooks/mutations/useOpenFundBuyback";
import { useFundBuybackPreview } from "../hooks/queries/useFundBuybackPreview";
import { FUND_WORDS } from "../lib/fund-words";

type BuybackDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  fund: FundDetails;
};

/** A recompra de cotas da gestora, com o caixa dela. */
export function BuybackDialog({ open, onOpenChange, fund }: BuybackDialogProps) {
  const quantity = useCountDraft();
  const price = usePriceDraft();
  const { preview, isPlaceholderData } = useFundBuybackPreview(fund.id, quantity.deferred, price.deferred);
  const openBuyback = useOpenFundBuyback(fund.id);
  const cashNow = Number(fund.composition.find((item) => item.asset_class === "cash")?.value ?? 0);
  const noCash = quantity.valid && Number(price.value) > 0 && preview !== undefined && !preview.cash_enough;

  return (
    <VentureBuybackDialog
      open={open}
      onOpenChange={onOpenChange}
      words={FUND_WORDS}
      description={`A gestora compra ${fund.ticker} no livro com o caixa dela, e as cotas compradas deixam de existir.`}
      quantity={quantity}
      price={price}
      totalQuotas={Number(fund.quotas)}
      marketPrice={fund.price === null ? null : Number(fund.price)}
      preview={preview}
      stale={isPlaceholderData}
      costNote={() => `Do caixa da gestora, de ${displayMoney(cashNow)}`}
      blocked={noCash}
      alert={
        noCash && (
          <BuybackRefusal words={FUND_WORDS}>
            Faltam {displayMoney(-Number(preview.cash_after))} no caixa para pagar tudo ao preço máximo.
          </BuybackRefusal>
        )
      }
      premiumMetric={BUYBACK_PREMIUM_COST}
      pending={openBuyback.isPending}
      onSubmit={(count, maxPrice) =>
        openBuyback.mutate({ quantity: count, max_price: maxPrice }, { onSuccess: () => onOpenChange(false) })
      }
    />
  );
}
