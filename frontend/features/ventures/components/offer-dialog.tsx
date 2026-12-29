import type { ReactNode } from "react";
import { ControlNotice } from "@/shared/components/control-notice";
import { KeyValueRow } from "@/shared/components/key-value-row";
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
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Spinner } from "@/shared/components/ui/spinner";
import { plural } from "@/shared/lib/strategy-orders";
import { displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import { formatPositiveInteger } from "@/shared/lib/utils/format";
import type { CountDraft } from "../hooks/useCountDraft";
import type { VentureWords } from "../lib/words";

type OfferDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  words: VentureWords;
  title: string;
  description: string;
  draft: CountDraft;
  totalQuotas: number;
  /** Patrimônio por parte de hoje: o preço fixo da oferta */
  nav: number;
  sessions: number;
  /** O que entra se a oferta vender tudo, já formatado; nulo sem quantidade */
  raised: string | null;
  /** Linhas só de quem abre a oferta */
  rows?: ReactNode;
  note?: ReactNode;
  /** A parte de quem comanda se a sala comprar tudo; nulo sem quantidade */
  control: { mine: number; total: number; share: number | string; keeps: boolean } | null;
  pending: boolean;
  onSubmit: (quotas: number) => void;
};

/** Oferta pública: quem comanda escolhe quantas partes novas a sala pode comprar ao patrimônio por parte. */
export function OfferDialog({
  open,
  onOpenChange,
  words,
  title,
  description,
  draft,
  totalQuotas,
  nav,
  sessions,
  raised,
  rows,
  note,
  control,
  pending,
  onSubmit,
}: OfferDialogProps) {
  const { unit, units, holder, inEntity } = words;
  const { value: quotas, valid } = draft;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-145">
        <DialogHeader variant="divided">
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>
        <DialogBody>
          <Field data-guided-target="offer-quotas">
            <FieldLabel htmlFor="offer-quotas">Quantas {units}</FieldLabel>
            <Input
              id="offer-quotas"
              numeric
              inputMode="numeric"
              autoComplete="off"
              placeholder="Ex.: 800"
              value={draft.text}
              onChange={(event) => draft.setText(formatPositiveInteger(event.target.value))}
            />
            <FieldDescription>
              Hoje existem {displayQuantity(String(totalQuotas))} {units} em circulação.
            </FieldDescription>
          </Field>
          <div>
            <KeyValueRow label={`Preço fixo por ${unit} (patrimônio por ${unit})`} value={displayMoney(nav)} />
            <KeyValueRow label="Duração" value={plural(sessions, "pregão", "pregões")} />
            <KeyValueRow label="Se vender tudo, entra" value={raised ?? "—"} />
            {rows}
          </div>
          {note}
          {control && (
            <ControlNotice
              keepsControl={control.keeps}
              title={control.keeps ? "Você mantém o controle" : "Você perde o controle"}
            >
              Se a sala comprar tudo, suas {displayQuantity(String(control.mine))} {units} serão{" "}
              {displayPercent(control.share, 1)} das {displayQuantity(String(control.total))} {units}.{" "}
              {control.keeps
                ? `Passa dos 50%: você segue mandando ${inEntity}.`
                : `Abaixo de 50%, outro ${holder} pode passar à frente de você.`}
            </ControlNotice>
          )}
        </DialogBody>
        <DialogFooter variant="divided">
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            Cancelar
          </Button>
          <Button
            variant={words.tone}
            disabled={!valid || pending}
            onClick={() => onSubmit(quotas)}
            data-guided-target="offer-submit"
          >
            {pending && <Spinner />}
            Abrir a oferta{valid ? ` de ${displayQuantity(String(quotas))} ${units}` : ""}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
