import type { ReactNode } from "react";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { QuantityShortcuts } from "@/shared/components/quantity-shortcuts";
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
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { Spinner } from "@/shared/components/ui/spinner";
import type { MetricInfo } from "@/shared/lib/metric-info";
import { quantityOfShare } from "@/shared/lib/quantity-shortcuts";
import { displayIsoDate, displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import { formatPositiveInteger } from "@/shared/lib/utils/format";
import type { FundDetails, FundIssuanceSubscriptionPreview } from "@/types";
import type { CountDraft } from "../hooks/useCountDraft";
import { preferenceShareNote } from "../lib/preference";
import { capitalize, type VentureWords } from "../lib/words";

type PreferenceFormProps = {
  words: VentureWords;
  /** O nome da linha que diz de quem são as partes: "Gestora" ou "Banco" */
  entityLabel: string;
  name: string;
  issuance: NonNullable<FundDetails["issuance"]>;
  /** Direito que ainda resta ao jogador; maior que zero */
  rightsLeft: number;
  draft: CountDraft;
  /** A prévia de 1 parte já traz o teto (`max_quotas`), que os atalhos de porcentagem usam */
  preview: FundIssuanceSubscriptionPreview | undefined;
  /** A prévia na tela ainda é a do que foi pedido antes: o botão espera a de agora */
  stale: boolean;
  /** Por que o servidor recusa a compra; nulo quando ela sai */
  refused: string | null;
  preferenceMetric: MetricInfo;
  pending: boolean;
  onSubmit: (quotas: number) => void;
  onClose: () => void;
};

/** Compra do direito de preferência: a quantidade vai até o que resta do direito, e a prévia diz o total e o teto que o caixa paga. */
export function PreferenceForm({
  words,
  entityLabel,
  name,
  issuance,
  rightsLeft,
  draft,
  preview,
  stale,
  refused,
  preferenceMetric,
  pending,
  onSubmit,
  onClose,
}: PreferenceFormProps) {
  const { unit, units } = words;
  const { value: quotas, valid } = draft;
  const overRights = valid && quotas > rightsLeft;
  const noCash = valid && preview !== undefined && !preview.cash_enough;
  // A prévia vale para a quantidade digitada quando o valor adiado já a alcançou e ela chegou
  const settled = preview !== undefined && !stale && draft.deferred === quotas;
  const ready = valid && settled && !overRights && !noCash && !pending;

  const submit = () => {
    if (ready) onSubmit(quotas);
  };

  return (
    <>
      <DialogBody>
        {/* Quantidade */}
        <Field data-invalid={overRights}>
          <FieldLabel htmlFor="preference-quotas">Quantas {units} comprar</FieldLabel>
          <InputGroup>
            <InputGroupInput
              id="preference-quotas"
              autoFocus
              numeric
              inputMode="numeric"
              autoComplete="off"
              placeholder={`Até ${displayQuantity(String(rightsLeft))}`}
              value={draft.text}
              aria-invalid={overRights}
              onChange={(event) => draft.setText(formatPositiveInteger(event.target.value))}
              onKeyDown={(event) => event.key === "Enter" && submit()}
            />
            <InputGroupAddon align="inline-end">
              <InputGroupText>{units}</InputGroupText>
            </InputGroupAddon>
          </InputGroup>
          <QuantityShortcuts
            size="sm"
            className="*:flex-1"
            disabled={preview === undefined || Number(preview.max_quotas) <= 0}
            onPick={(share) => preview && draft.setText(quantityOfShare(preview.max_quotas, share, false))}
          />
          {overRights ? (
            <FieldError>
              Seu direito restante é de {displayQuantity(String(rightsLeft))} {units}.
            </FieldError>
          ) : (
            <FieldDescription>
              {preview
                ? `Até ${displayQuantity(preview.max_quotas)} ${units}: o menor entre o seu direito restante e o que o seu caixa paga.`
                : `Quantas ${units} você compra do seu direito restante.`}
            </FieldDescription>
          )}
        </Field>

        {/* Preço, total e prazo */}
        <div>
          <KeyValueRow label={entityLabel} value={name} valueClassName="font-sans" />
          <KeyValueRow
            label={<MetricLabel metric={preferenceMetric} />}
            value={`${displayQuantity(String(rightsLeft))} ${units}`}
          />
          <KeyValueRow label={`Preço por ${unit}`} value={displayMoney(issuance.price)} />
          <KeyValueRow label="Total" value={valid && settled && !overRights ? displayMoney(preview.cost) : "—"} total />
          <KeyValueRow
            label="Prazo da preferência"
            value={`até ${displayIsoDate(issuance.preference_ends_on)}`}
            valueClassName="font-sans"
          />
        </div>

        {/* Participação */}
        <p className="text-[13px] text-muted-foreground">{preferenceShareNote(issuance, units)}</p>

        {refused !== null && !overRights && (
          <Alert variant="destructive">
            <AlertDescription>{refused}</AlertDescription>
          </Alert>
        )}
        {noCash && (
          <Alert variant="destructive">
            <AlertTitle>O seu caixa pessoal não cobre</AlertTitle>
            <AlertDescription>
              {displayMoney(preview.cost)} é mais do que o seu caixa tem. Ele paga até{" "}
              {displayQuantity(preview.max_quotas)} {units}.
            </AlertDescription>
          </Alert>
        )}
      </DialogBody>
      <DialogFooter variant="divided">
        <Button variant="outline" onClick={onClose}>
          Cancelar
        </Button>
        <Button variant={words.tone} disabled={!ready} onClick={submit}>
          {pending && <Spinner />}
          {valid ? `Comprar ${displayQuantity(String(quotas))} ${units}` : "Comprar"}
        </Button>
      </DialogFooter>
    </>
  );
}

export function PreferenceLoading() {
  return (
    <DialogBody aria-busy="true" aria-label="Carregando a emissão">
      <Skeleton className="h-10" />
      <Skeleton className="h-32" />
    </DialogBody>
  );
}

export function PreferenceUnavailable({ name, onClose }: { name: string; onClose: () => void }) {
  return (
    <>
      <DialogBody>
        <p className="text-[13px] text-muted-foreground">
          Não há preferência para comprar agora na {name}: ela já terminou ou você usou todo o seu direito.
        </p>
      </DialogBody>
      <DialogFooter variant="divided">
        <Button variant="outline" onClick={onClose}>
          Fechar
        </Button>
      </DialogFooter>
    </>
  );
}

type PreferenceDialogShellProps = {
  words: VentureWords;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  children: ReactNode;
};

/** Compra da preferência na emissão: fora do livro, ao preço fixo do anúncio, paga do caixa pessoal. */
export function PreferenceDialogShell({ words, open, onOpenChange, children }: PreferenceDialogShellProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-145">
        <DialogHeader variant="divided">
          <DialogTitle>Comprar com preferência</DialogTitle>
          <DialogDescription>
            {capitalize(words.units)} novas da emissão, compradas direto {words.ofEntity} ao preço fixo do anúncio e
            pagas do seu caixa pessoal.
          </DialogDescription>
        </DialogHeader>
        {children}
      </DialogContent>
    </Dialog>
  );
}
