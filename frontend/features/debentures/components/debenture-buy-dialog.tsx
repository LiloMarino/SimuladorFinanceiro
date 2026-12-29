import { useState } from "react";
import { ShieldOff } from "lucide-react";
import { toast } from "sonner";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { PurchaseDialog } from "@/shared/components/purchase-dialog";
import { normalizeNumberString } from "@/shared/lib/utils";
import { formatMoney } from "@/shared/lib/utils/format";
import { displayIsoDate, displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { DebentureOffer } from "@/types";
import { useBuyDebenture } from "../hooks/mutations/useBuyDebenture";
import { useDebentureProjection } from "../hooks/queries/useDebentureProjection";
import { buyBlockedReason, debentureRateLabel, issuerLabel } from "../lib/debentures";

type DebentureBuyDialogProps = {
  offer: DebentureOffer;
  /** O caixa da conta ativa; sem ele os atalhos valem sobre o que resta da emissão */
  cash: string | undefined;
  onClose: () => void;
};

/** A compra de uma debênture: o valor, a taxa travada e o que ela devolve se a empresa pagar até o vencimento. */
export function DebentureBuyDialog({ offer, cash, onClose }: DebentureBuyDialogProps) {
  const [amountText, setAmountText] = useState(formatMoney("0"));
  const amountString = normalizeNumberString(amountText);
  const amount = Number(amountString) || 0;
  const cashValue = cash === undefined ? undefined : Number(cash);

  const { data: quote } = useDebentureProjection(offer.asset_uuid, amountString);
  const buy = useBuyDebenture(offer.asset_uuid);

  const shown = amount > 0 ? quote : undefined;
  const max = Math.min(Number(offer.available), cashValue ?? Number.POSITIVE_INFINITY);

  const submit = () =>
    buy.mutate(
      { amount: amountString },
      {
        onSuccess: () => {
          toast.success(`${displayMoney(amount)} investidos na ${offer.name}`);
          onClose();
        },
      },
    );

  return (
    <PurchaseDialog
      title={`Investir na ${offer.name}`}
      description={`${issuerLabel(offer.issuer)} · vence em ${displayIsoDate(offer.maturity_date)} · à venda até ${displayIsoDate(offer.offered_until)}`}
      id="debenture-buy-amount"
      kind="debenture-buy"
      value={amountText}
      onChange={setAmountText}
      // Atalhos: as frações valem sobre o caixa, limitadas ao que resta da emissão
      max={Number.isFinite(max) ? max : undefined}
      baseLabel={cashValue === undefined ? "do que resta" : "do caixa"}
      limitLabel={cashValue !== undefined && cashValue < Number(offer.available) ? "caixa" : "restante"}
      note={` Mínimo de ${displayMoney(offer.min_amount)}.`}
      amount={amount}
      blockedReason={buyBlockedReason(amount, offer, cashValue)}
      pending={buy.isPending}
      onSubmit={submit}
      onClose={onClose}
    >
      {/* Taxa travada e a nota de hoje */}
      <div className="flex items-center justify-between gap-3 rounded-lg border border-border px-3.5 py-3">
        <div className="flex items-center gap-3">
          <CreditGradeMark grade={offer.grade} size="sm" />
          <div className="grid gap-0.5">
            <span className="text-xs font-medium text-muted-foreground">Taxa travada na compra</span>
            <span className="text-xs text-muted-foreground">
              pela nota {offer.grade} de hoje
              {offer.effective_annual_rate !== null &&
                ` · equivale a ${displayPercent(offer.effective_annual_rate)} ao ano`}
            </span>
          </div>
        </div>
        <b className="font-mono text-lg font-semibold whitespace-nowrap">
          {debentureRateLabel(offer.rate_index, offer.spread)}
        </b>
      </div>

      {/* Se levar até o vencimento */}
      <div className="grid gap-1 rounded-lg border border-info-border bg-info-soft/50 px-3.5 py-3">
        <b className="text-[13px] font-semibold">Se a empresa pagar até {displayIsoDate(offer.maturity_date)}</b>
        <div>
          <KeyValueRow label="Valor no vencimento" value={shown ? displayMoney(shown.gross) : "—"} />
          <KeyValueRow
            label={
              Number(offer.income_tax_rate_at_maturity) === 0
                ? "IR, isenta"
                : `IR, ${displayPercent(offer.income_tax_rate_at_maturity, 1)} do ganho`
            }
            value={shown ? displayMoney(shown.income_tax) : "—"}
          />
          <KeyValueRow total label="Você recebe" value={shown ? displayMoney(shown.net) : "—"} />
        </div>
      </div>

      <Alert variant="warning">
        <ShieldOff />
        <AlertTitle>Sem FGC</AlertTitle>
        <AlertDescription>
          Se a empresa der calote, você recebe o que o acordo pagar. Dá para vender antes, pelo preço do dia, que cai
          quando a nota piora.
        </AlertDescription>
      </Alert>
    </PurchaseDialog>
  );
}
