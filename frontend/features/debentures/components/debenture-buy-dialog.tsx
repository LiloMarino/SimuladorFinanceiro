import { useState } from "react";
import { ShieldOff } from "lucide-react";
import { toast } from "sonner";
import { Alert, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import {
  Dialog,
  DialogBody,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/shared/components/ui/dialog";
import { Field, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Spinner } from "@/shared/components/ui/spinner";
import { AccountOriginNotice } from "@/shared/components/account-origin-notice";
import { AmountShortcuts } from "@/shared/components/amount-shortcuts";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { TradeLockNotice } from "@/shared/components/trade-lock-notice";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useFixedIncomeLock } from "@/shared/hooks/useTradeLock";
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
  const [touched, setTouched] = useState(false);
  const amountString = normalizeNumberString(amountText);
  const amount = Number(amountString) || 0;
  const cashValue = cash === undefined ? undefined : Number(cash);

  const { data: quote } = useDebentureProjection(offer.asset_uuid, amountString);
  const buy = useBuyDebenture(offer.asset_uuid);
  const tradeLock = useFixedIncomeLock();
  const locked = tradeLock !== null;
  // Com uma gestora ativa a compra sai do caixa dela
  const { fund } = useActiveAccount();

  const blockedReason = buyBlockedReason(amount, offer, cashValue);
  const showError = touched && blockedReason !== null;
  const canSubmit = !locked && blockedReason === null && !buy.isPending;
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
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-130">
        <DialogHeader variant="divided">
          <DialogTitle>Investir na {offer.name}</DialogTitle>
          <DialogDescription>
            {issuerLabel(offer.issuer)} · vence em {displayIsoDate(offer.maturity_date)} · à venda até{" "}
            {displayIsoDate(offer.offered_until)}
          </DialogDescription>
        </DialogHeader>

        <DialogBody>
          {tradeLock ? <TradeLockNotice lock={tradeLock} /> : <AccountOriginNotice />}

          <form
            id="debenture-buy-form"
            onSubmit={(event) => {
              event.preventDefault();
              if (canSubmit) submit();
            }}
          >
            <Field data-invalid={showError}>
              <FieldLabel htmlFor="debenture-buy-amount">Quanto investir</FieldLabel>
              <Input
                id="debenture-buy-amount"
                fieldSize="xl"
                numeric
                inputMode="decimal"
                disabled={locked}
                value={amountText}
                aria-invalid={showError}
                onChange={(event) => {
                  setTouched(true);
                  setAmountText(formatMoney(event.target.value));
                }}
              />
              {/* Atalhos: as frações valem sobre o caixa, limitadas ao que resta da emissão */}
              <AmountShortcuts
                kind="debenture-buy"
                defaultMode="percent"
                value={amountText}
                onChange={(text) => {
                  setTouched(true);
                  setAmountText(text);
                }}
                max={Number.isFinite(max) ? max : undefined}
                baseLabel={cashValue === undefined ? "do que resta" : "do caixa"}
                limitLabel={cashValue !== undefined && cashValue < Number(offer.available) ? "caixa" : "restante"}
                fixed={[1000, 5000, 10000]}
                disabled={locked}
                error={showError && blockedReason}
                note={` Mínimo de ${displayMoney(offer.min_amount)}.`}
              />
            </Field>
          </form>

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
            <b className="text-[13px] font-semibold">
              Se a empresa pagar até {displayIsoDate(offer.maturity_date)}
            </b>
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
              Se a empresa der calote, você recebe o que o acordo pagar. Dá para vender antes, pelo preço do dia, que
              cai quando a nota piora.
            </AlertDescription>
          </Alert>
        </DialogBody>

        <DialogFooter variant="divided" className="sm:justify-end">
          <Button variant="outline" onClick={onClose}>
            Cancelar
          </Button>
          <DisabledHint reason={locked ? null : blockedReason}>
            <Button type="submit" form="debenture-buy-form" variant={fund ? "fund" : "default"} disabled={!canSubmit}>
              {buy.isPending && <Spinner />}
              {blockedReason === null ? `Investir ${displayMoney(amount)}` : "Investir"}
            </Button>
          </DisabledHint>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
