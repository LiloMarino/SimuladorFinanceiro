import { useId, useState } from "react";
import { toast } from "sonner";
import { AccountOriginNotice } from "@/shared/components/account-origin-notice";
import { AmountField } from "@/shared/components/amount-field";
import { DisabledHint } from "@/shared/components/disabled-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { TradeLockNotice } from "@/shared/components/trade-lock-notice";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Spinner } from "@/shared/components/ui/spinner";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useFixedIncomeLock } from "@/shared/hooks/useTradeLock";
import { normalizeNumberString } from "@/shared/lib/utils";
import { formatMoney } from "@/shared/lib/utils/format";
import { displayDate, displayMoney, displayPercent, parseLocalDate } from "@/shared/lib/utils/display";
import type { FixedIncomeOffer } from "@/types";
import { useBuyDebenture } from "../hooks/mutations/useBuyDebenture";
import { useDebentureProjection } from "../hooks/queries/useDebentureProjection";
import { buyBlockedReason } from "../lib/debentures";

type DebentureBuyCardProps = {
  offer: FixedIncomeOffer;
  /** O caixa da conta ativa; sem ele os atalhos valem sobre o que resta da emissão */
  cash: string | undefined;
};

/** A compra de uma debênture: o valor e o que ela devolve se a empresa pagar até o vencimento. */
export function DebentureBuyCard({ offer, cash }: DebentureBuyCardProps) {
  const formId = useId();
  const [amountText, setAmountText] = useState(formatMoney("0"));
  const [touched, setTouched] = useState(false);
  const amountString = normalizeNumberString(amountText);
  const amount = Number(amountString) || 0;
  const cashValue = cash === undefined ? undefined : Number(cash);
  const available = offer.available === null ? Number.POSITIVE_INFINITY : Number(offer.available);
  const max = Math.min(available, cashValue ?? Number.POSITIVE_INFINITY);

  const { data: quote } = useDebentureProjection(offer.asset_uuid, amountString);
  const buy = useBuyDebenture(offer.asset_uuid);
  const tradeLock = useFixedIncomeLock();
  const locked = tradeLock !== null;
  // Com uma gestora ativa a compra sai do caixa dela
  const { fund } = useActiveAccount();

  const shown = amount > 0 ? quote : undefined;
  const blockedReason = buyBlockedReason(amount, offer, cashValue);
  const showError = touched && blockedReason !== null;
  const canSubmit = !locked && blockedReason === null && !buy.isPending;

  const submit = () =>
    buy.mutate(
      { amount: amountString },
      {
        onSuccess: () => {
          toast.success(`${displayMoney(amount)} investidos na ${offer.name}`);
          setAmountText(formatMoney("0"));
          setTouched(false);
        },
      },
    );

  return (
    <Card>
      <CardHeader>
        <CardTitle>Investir</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">
          {tradeLock ? <TradeLockNotice lock={tradeLock} /> : <AccountOriginNotice />}

          {/* Valor */}
          <form
            id={formId}
            onSubmit={(event) => {
              event.preventDefault();
              if (canSubmit) submit();
            }}
          >
            {/* Atalhos: as frações valem sobre o caixa, limitadas ao que resta da emissão */}
            <AmountField
              id="debenture-buy-amount"
              kind="debenture-buy"
              label="Quanto investir"
              defaultMode="percent"
              value={amountText}
              onChange={(text) => {
                setTouched(true);
                setAmountText(text);
              }}
              max={Number.isFinite(max) ? max : undefined}
              baseLabel={cashValue !== undefined && cashValue < available ? "do caixa" : "do que resta"}
              limitLabel={cashValue !== undefined && cashValue < available ? "caixa" : "restante"}
              note={offer.min_amount === null ? undefined : `. Mínimo de ${displayMoney(offer.min_amount)}.`}
              invalid={showError}
              error={showError && blockedReason}
              disabled={locked}
              inputDisabled={locked}
            />
          </form>

          {/* Se levar até o vencimento */}
          <div className="grid gap-1">
            <b className="text-[13px] font-semibold">
              Se a empresa pagar até {displayDate(parseLocalDate(offer.maturity_date))}
            </b>
            <div>
              <KeyValueRow label="Valor no vencimento" value={shown ? displayMoney(shown.gross) : "—"} />
              <KeyValueRow
                label={
                  offer.tax_exempt
                    ? "IR, isenta"
                    : `IR, ${displayPercent(offer.income_tax_rate_at_maturity, 1)} do ganho`
                }
                value={shown ? displayMoney(shown.income_tax) : "—"}
              />
              <KeyValueRow total label="Você recebe" value={shown ? displayMoney(shown.net) : "—"} />
            </div>
          </div>

          <DisabledHint reason={locked ? null : blockedReason} className="flex *:flex-1">
            <Button type="submit" form={formId} size="lg" variant={fund ? "fund" : "default"} disabled={!canSubmit}>
              {buy.isPending && <Spinner />}
              {blockedReason === null ? `Investir ${displayMoney(amount)}` : "Investir"}
            </Button>
          </DisabledHint>
        </div>
      </CardContent>
    </Card>
  );
}
