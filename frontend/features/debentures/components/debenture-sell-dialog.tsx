import { useState } from "react";
import { toast } from "sonner";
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
import { DisabledHint } from "@/shared/components/disabled-hint";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricHint } from "@/shared/components/metric-hint";
import { TradeLockNotice } from "@/shared/components/trade-lock-notice";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useFixedIncomeLock } from "@/shared/hooks/useTradeLock";
import { CURVE_VALUE, DAY_PRICE } from "@/shared/lib/debenture-metrics";
import { normalizeNumberString } from "@/shared/lib/utils";
import { formatMoney } from "@/shared/lib/utils/format";
import { shareToField } from "@/shared/lib/utils/money-field";
import { displayIsoDate, displayMoney } from "@/shared/lib/utils/display";
import { displayGain } from "@/features/treasury/lib/treasury";
import type { DebentureHolding } from "@/types";
import { useSellDebenture } from "../hooks/mutations/useSellDebenture";
import { useDebentureSalePreview } from "../hooks/queries/useDebentureSalePreview";
import { gradeChangeSentence } from "../lib/debentures";

type DebentureSellDialogProps = {
  holding: DebentureHolding;
  onClose: () => void;
};

/** A venda de uma debênture pelo preço do dia, inteira ou em parte, com o que a nota fez com o preço. */
export function DebentureSellDialog({ holding, onClose }: DebentureSellDialogProps) {
  // `all` marca o título inteiro: o campo mostra o preço do dia da posição
  const [all, setAll] = useState(true);
  const [partText, setPartText] = useState(formatMoney("0"));
  const amountText = all ? shareToField(holding.market_value, 1) : partText;
  const partString = normalizeNumberString(partText);

  // Vender tudo vai sem valor, na prévia e na venda: o servidor usa o preço do dia
  const amount = all ? null : partString;
  const { preview: latestPreview, refused, stale } = useDebentureSalePreview(holding.asset_uuid, amount);
  const sell = useSellDebenture(holding.asset_uuid);
  const tradeLock = useFixedIncomeLock();
  const { fund } = useActiveAccount();

  const max = Number(holding.market_value);
  const partAmount = Number(partString) || 0;
  const empty = !all && partAmount <= 0;
  const overMax = !all && partAmount > max;
  const preview = empty ? undefined : latestPreview;
  // O motivo do servidor vale para o pedido que está na tela
  const refusal = stale || empty ? null : refused;
  const blockedReason = empty
    ? "Digite quanto quer vender."
    : overMax
      ? `Você tem ${displayMoney(max)} nela.`
      : refusal;
  const canSubmit = tradeLock === null && blockedReason === null && preview !== undefined && !stale && !sell.isPending;
  const mark = preview ? Number(preview.market_value) - Number(preview.curve_value) : null;

  const submit = () =>
    sell.mutate(
      { amount },
      {
        onSuccess: () => {
          toast.success(`${holding.name} vendida`);
          onClose();
        },
      },
    );

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-130">
        <DialogHeader variant="divided">
          <DialogTitle>Vender a {holding.name}</DialogTitle>
          <DialogDescription>
            {holding.issuer.name} · vence em {displayIsoDate(holding.maturity_date)}
          </DialogDescription>
        </DialogHeader>

        <DialogBody>
          {tradeLock ? <TradeLockNotice lock={tradeLock} /> : <AccountOriginNotice />}

          <form
            id="debenture-sell-form"
            onSubmit={(event) => {
              event.preventDefault();
              if (canSubmit) submit();
            }}
          >
            <Field data-invalid={overMax || refusal !== null}>
              <FieldLabel htmlFor="debenture-sell-amount">Quanto vender, pelo preço do dia</FieldLabel>
              <Input
                id="debenture-sell-amount"
                fieldSize="xl"
                numeric
                inputMode="decimal"
                aria-invalid={overMax}
                value={amountText}
                onChange={(event) => {
                  setAll(false);
                  setPartText(formatMoney(event.target.value));
                }}
              />
              {/* Atalhos: as frações valem sobre o preço do dia do título; Tudo vende o título inteiro */}
              <AmountShortcuts
                kind="debenture-sell"
                defaultMode="percent"
                value={amountText}
                onChange={(text, meta) => {
                  setAll(meta.max);
                  setPartText(text);
                }}
                max={max}
                baseLabel="do título"
                limitLabel="título"
                fixed={[1000, 5000, 10000]}
                disabled={tradeLock !== null}
                error={overMax ? blockedReason : refusal}
              />
            </Field>
          </form>

          <p className="rounded-lg bg-subtle px-2.5 py-2 text-xs leading-normal text-muted-foreground">
            {gradeChangeSentence(holding)}
          </p>

          {/* Vender hoje */}
          <div className="grid gap-1 rounded-lg border border-info-border bg-info-soft/50 px-3.5 py-3">
            <b className="text-[13px] font-semibold">Vender hoje</b>
            <div>
              <KeyValueRow
                label={
                  <span className="inline-flex items-center gap-1">
                    Valor na curva <MetricHint metric={CURVE_VALUE} />
                  </span>
                }
                value={preview ? displayMoney(preview.curve_value) : "—"}
              />
              <KeyValueRow
                label={
                  <span className="inline-flex items-center gap-1">
                    Preço do dia <MetricHint metric={DAY_PRICE} />
                  </span>
                }
                value={preview ? displayMoney(preview.market_value) : "—"}
                note={mark !== null && mark !== 0 ? `${displayGain(mark)} pela nota` : undefined}
              />
              <KeyValueRow label="IR sobre o ganho" value={preview ? displayMoney(preview.income_tax) : "—"} />
              <KeyValueRow total label="Você recebe" value={preview ? displayMoney(preview.net) : "—"} />
            </div>
          </div>
          <span className="text-xs text-muted-foreground">
            Se esperar o vencimento e a empresa pagar, você recebe a curva inteira: a diferença do preço do dia volta.
          </span>
        </DialogBody>

        <DialogFooter variant="divided" className="sm:justify-end">
          <Button variant="outline" onClick={onClose}>
            Cancelar
          </Button>
          <DisabledHint reason={blockedReason}>
            <Button type="submit" form="debenture-sell-form" variant={fund ? "fund" : "dark"} disabled={!canSubmit}>
              {sell.isPending && <Spinner />}
              {preview ? `Vender por ${displayMoney(preview.net)}` : "Vender"}
            </Button>
          </DisabledHint>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
