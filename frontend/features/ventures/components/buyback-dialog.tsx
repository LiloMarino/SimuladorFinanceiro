import type { ReactNode } from "react";
import { ControlNotice } from "@/shared/components/control-notice";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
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
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Spinner } from "@/shared/components/ui/spinner";
import type { MetricInfo } from "@/shared/lib/metric-info";
import { displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import { formatMoney, formatPositiveInteger } from "@/shared/lib/utils/format";
import type { FundBuybackPreview } from "@/types";
import type { CountDraft } from "../hooks/useCountDraft";
import type { PriceDraft } from "../hooks/usePriceDraft";
import { capitalize, type VentureWords } from "../lib/words";

type BuybackDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  words: VentureWords;
  description: string;
  quantity: CountDraft;
  price: PriceDraft;
  totalQuotas: number;
  /** O preço do livro hoje; nulo sem vendedor */
  marketPrice: number | null;
  preview: FundBuybackPreview | undefined;
  /** A prévia na tela ainda é a do que foi pedido antes: o botão espera a de agora */
  stale: boolean;
  /** De que caixa sai o custo */
  costNote: (preview: FundBuybackPreview) => string;
  /** A recompra passa do que quem compra pode gastar, com o aviso que diz por quê */
  blocked: boolean;
  alert?: ReactNode;
  /** Linhas só de quem recompra, depois do patrimônio por parte */
  rows?: ReactNode;
  premiumMetric: MetricInfo;
  pending: boolean;
  onSubmit: (quantity: number, maxPrice: string) => void;
};

/** Recompra: quem comanda compra partes no livro, com o caixa da casa, até o preço máximo, e elas deixam de existir. */
export function BuybackDialog({
  open,
  onOpenChange,
  words,
  description,
  quantity,
  price,
  totalQuotas,
  marketPrice,
  preview,
  stale,
  costNote,
  blocked,
  alert,
  rows,
  premiumMetric,
  pending,
  onSubmit,
}: BuybackDialogProps) {
  const { unit, units, theEntity, ofEntity } = words;
  const valid = quantity.valid && Number(price.value) > 0;
  const tooMany = quantity.value >= totalQuotas && quantity.value > 0;
  const settled =
    preview !== undefined && !stale && quantity.deferred === quantity.value && price.deferred === price.value;
  const ready = valid && settled && !tooMany && !blocked;
  const premium = preview ? Number(preview.premium) : 0;
  // A projeção do controle supõe que quem recompra guarda as suas: vale enquanto elas cabem no total que fica
  const controlKnown = preview !== undefined && Number(preview.share_after) <= 1;

  const submit = () => {
    if (ready && !pending) onSubmit(quantity.value, price.value);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-145">
        <DialogHeader variant="divided">
          <DialogTitle>Recompra de {units}</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>
        <DialogBody>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field data-invalid={tooMany}>
              <FieldLabel htmlFor="buyback-quantity">Quantas {units}</FieldLabel>
              <Input
                id="buyback-quantity"
                autoFocus
                numeric
                inputMode="numeric"
                autoComplete="off"
                placeholder="Ex.: 500"
                value={quantity.text}
                aria-invalid={tooMany}
                onChange={(event) => quantity.setText(formatPositiveInteger(event.target.value))}
              />
              {tooMany ? (
                <FieldError>
                  Recomprar tudo acaba com {theEntity}: deixe ao menos uma {unit}.
                </FieldError>
              ) : (
                <FieldDescription>
                  Existem {displayQuantity(String(totalQuotas))} {units} hoje.
                </FieldDescription>
              )}
            </Field>
            <Field>
              <FieldLabel htmlFor="buyback-price">Preço máximo por {unit}</FieldLabel>
              <Input
                id="buyback-price"
                numeric
                inputMode="decimal"
                autoComplete="off"
                placeholder="R$ 0,00"
                value={price.text}
                onChange={(event) => price.setText(formatMoney(event.target.value))}
                onKeyDown={(event) => event.key === "Enter" && submit()}
              />
              <FieldDescription>
                Hoje o livro vende a {marketPrice === null ? "—" : displayMoney(marketPrice)}. A ordem não paga mais que
                isso por {unit}.
              </FieldDescription>
            </Field>
          </div>
          {valid && preview && !tooMany && (
            <>
              <div>
                <KeyValueRow label="Custa até" value={displayMoney(preview.cost)} note={costNote(preview)} />
                {premium > 0 && (
                  <KeyValueRow
                    label={<MetricLabel metric={premiumMetric} />}
                    value={displayMoney(preview.premium_cost)}
                  />
                )}
                <KeyValueRow label={`Caixa ${ofEntity} depois`} value={displayMoney(preview.cash_after)} />
                <KeyValueRow
                  label={`Patrimônio por ${unit}`}
                  value={`${displayMoney(preview.nav)} → ${displayMoney(preview.nav_after)}`}
                  note={`${premium > 0 ? "Ágio" : "Deságio"} de ${displayPercent(Math.abs(premium), 1)} sobre o patrimônio`}
                />
                {rows}
                {controlKnown && (
                  <KeyValueRow
                    label="Seu controle"
                    value={`${displayPercent(preview.share_now, 1)} → ${displayPercent(preview.share_after, 1)}`}
                    note={`De ${displayQuantity(preview.total_after)} ${units}`}
                  />
                )}
              </div>
              {alert}
              {controlKnown && (
                <ControlNotice
                  keepsControl={preview.keeps_control_after}
                  title={preview.keeps_control_after ? "Você mantém o controle" : "Você perde o controle"}
                >
                  Sem as {units} recompradas, a sua parte vai de {displayPercent(preview.share_now, 1)} para{" "}
                  {displayPercent(preview.share_after, 1)} das {displayQuantity(preview.total_after)} {units}.
                </ControlNotice>
              )}
            </>
          )}
        </DialogBody>
        <DialogFooter variant="divided">
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            Cancelar
          </Button>
          <Button variant={words.tone} disabled={!ready || pending} onClick={submit}>
            {pending && <Spinner />}
            Recomprar{valid ? ` até ${displayQuantity(String(quantity.value))} ${units}` : ""}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

/** O aviso de que a recompra passa do que a casa pode gastar. */
export function BuybackRefusal({
  words,
  title,
  children,
}: {
  words: VentureWords;
  title?: string;
  children: ReactNode;
}) {
  return (
    <Alert variant="destructive">
      <AlertTitle>{title ?? `${capitalize(words.theEntity)} não tem caixa para isso`}</AlertTitle>
      <AlertDescription>{children}</AlertDescription>
    </Alert>
  );
}
