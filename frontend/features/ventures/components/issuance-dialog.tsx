import type { ReactNode } from "react";
import { ControlNotice } from "@/shared/components/control-notice";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { QuantityShortcuts } from "@/shared/components/quantity-shortcuts";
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
import { quantityOfShare } from "@/shared/lib/quantity-shortcuts";
import { displayMoney, displayPercent, displayQuantity } from "@/shared/lib/utils/display";
import { formatPositiveInteger } from "@/shared/lib/utils/format";
import type { FundDetails, FundIssuancePreview } from "@/types";
import type { CountDraft } from "../hooks/useCountDraft";
import type { VentureWords } from "../lib/words";

type IssuanceDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  words: VentureWords;
  name: string;
  /** Patrimônio por parte de hoje: o preço fixo da emissão */
  nav: number;
  totalQuotas: number;
  rules: Pick<FundDetails["issuance_rules"], "preference_sessions" | "leftover_sessions">;
  draft: CountDraft;
  /** A prévia do servidor para a quantidade que ela já acompanha */
  preview: Omit<FundIssuancePreview, "estimate"> | undefined;
  /** A prévia na tela ainda é a do que foi pedido antes: o botão espera a de agora */
  stale: boolean;
  /** Linhas só de quem emite, depois do dinheiro que entra */
  rows?: ReactNode;
  commissionMetric: MetricInfo;
  preferenceMetric: MetricInfo;
  pending: boolean;
  onSubmit: (quotas: number) => void;
};

/** Emissão de partes novas: quem comanda escolhe quantas, e o preço fica fixo no patrimônio por parte de hoje. */
export function IssuanceDialog({
  open,
  onOpenChange,
  words,
  name,
  nav,
  totalQuotas,
  rules,
  draft,
  preview,
  stale,
  rows,
  commissionMetric,
  preferenceMetric,
  pending,
  onSubmit,
}: IssuanceDialogProps) {
  const { unit, units, holders, inEntity, holder } = words;
  const { value: quotas, valid } = draft;
  const overLimit = valid && preview !== undefined && quotas > Number(preview.limit);
  const ready = valid && preview !== undefined && !stale && draft.deferred === quotas && !overLimit;

  const submit = () => {
    if (ready && !pending) onSubmit(quotas);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-145">
        <DialogHeader variant="divided">
          <DialogTitle>
            Emitir {units} de {name}
          </DialogTitle>
          <DialogDescription>
            Os {holders} têm {rules.preference_sessions} pregões para comprar primeiro, na proporção do que já têm.
            Depois, {rules.leftover_sessions} pregões de sobra abertos a todos. Só nascem as {units} vendidas, ao preço
            de hoje.
          </DialogDescription>
        </DialogHeader>
        <DialogBody>
          <Field data-invalid={overLimit} data-guided-target="issuance-quotas">
            <FieldLabel htmlFor="issuance-quotas">Quantas {units} novas</FieldLabel>
            <Input
              id="issuance-quotas"
              autoFocus
              numeric
              inputMode="numeric"
              autoComplete="off"
              placeholder="Ex.: 800"
              value={draft.text}
              aria-invalid={overLimit}
              onChange={(event) => draft.setText(formatPositiveInteger(event.target.value))}
              onKeyDown={(event) => event.key === "Enter" && submit()}
            />
            <QuantityShortcuts
              size="sm"
              className="*:flex-1"
              onPick={(share) => draft.setText(quantityOfShare(totalQuotas, share, false))}
            />
            {overLimit ? (
              <FieldError>
                Cada emissão vai até {displayQuantity(preview.limit)} {units}, o total que existe hoje.
              </FieldError>
            ) : (
              <FieldDescription>
                Hoje existem {displayQuantity(String(totalQuotas))} {units} em circulação.
              </FieldDescription>
            )}
          </Field>
          <div>
            <KeyValueRow label={`Preço fixo por ${unit} (patrimônio por ${unit})`} value={displayMoney(nav)} />
            <KeyValueRow
              label="Duração"
              value={`${rules.preference_sessions} pregões de preferência + ${rules.leftover_sessions} de sobra`}
            />
            <KeyValueRow
              label="Se vender tudo, entra no caixa"
              value={valid && preview ? displayMoney(preview.raised) : "—"}
            />
            {rows}
            {valid && preview && Number(preview.commission) > 0 && (
              <KeyValueRow
                label={<MetricLabel metric={commissionMetric} />}
                value={`− ${displayMoney(preview.commission)}`}
              />
            )}
            {valid && preview && Number(preview.manager_rights) > 0 && (
              <KeyValueRow
                label={<MetricLabel metric={preferenceMetric} />}
                value={`${displayQuantity(preview.manager_rights)} ${units} · ${displayMoney(preview.manager_cost)}`}
              />
            )}
          </div>
          {valid && preview && !overLimit && (
            <ControlNotice
              keepsControl={preview.keeps_control_if_skip}
              title={
                preview.keeps_control_if_skip
                  ? "Você mantém o controle"
                  : preview.keeps_control_if_buy
                    ? "Você só mantém o controle usando o seu direito"
                    : "Você perde o controle"
              }
            >
              Se você não comprar, suas {units} serão {displayPercent(preview.share_if_skip, 1)} das{" "}
              {displayQuantity(preview.total_after)} {units} (hoje, {displayPercent(preview.share_now, 1)}). Comprando o
              seu direito, ficam {displayPercent(preview.share_if_buy, 1)}.{" "}
              {preview.keeps_control_if_skip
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
            disabled={!ready || pending}
            onClick={submit}
            data-guided-target="issuance-submit"
          >
            {pending && <Spinner />}
            Anunciar emissão{valid ? ` de ${displayQuantity(String(quotas))} ${units}` : ""}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
