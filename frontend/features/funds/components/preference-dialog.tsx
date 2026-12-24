import { useDeferredValue, useState } from "react";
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
import { useFund } from "@/shared/hooks/queries/useFund";
import { PREFERENCE_RIGHT } from "@/shared/lib/fund-metrics";
import { quantityOfShare } from "@/shared/lib/quantity-shortcuts";
import { displayIsoDate, displayMoney, displayQuantity } from "@/shared/lib/utils/display";
import { formatPositiveInteger } from "@/shared/lib/utils/format";
import type { FundDetails } from "@/types";
import { useSubscribeFundIssuance } from "../hooks/mutations/useSubscribeFundIssuance";
import { useFundSubscriptionPreview } from "../hooks/queries/useFundSubscriptionPreview";
import { preferenceLeftOf } from "../lib/fund-pending";
import { preferenceShareNote } from "../lib/fund-preference";

type PreferenceFormProps = {
  fundId: number;
  fundName: FundDetails["name"];
  issuance: NonNullable<FundDetails["issuance"]>;
  /** Direito que ainda resta ao jogador; maior que zero */
  rightsLeft: number;
  onClose: () => void;
};

/** Compra do direito de preferência: a quantidade vai até o que resta do direito, e a prévia diz o total e o teto que o caixa paga. */
function PreferenceForm({ fundId, fundName, issuance, rightsLeft, onClose }: PreferenceFormProps) {
  const [quotasText, setQuotasText] = useState("");
  const quotas = Number(quotasText);
  const deferredQuotas = useDeferredValue(quotas);
  // A prévia de 1 cota já traz o teto (`max_quotas`), que os atalhos de porcentagem usam
  const { preview } = useFundSubscriptionPreview(fundId, Math.max(deferredQuotas, 1));
  const subscribe = useSubscribeFundIssuance(fundId);

  const valid = Number.isInteger(quotas) && quotas > 0;
  const overRights = valid && quotas > rightsLeft;
  const noCash = valid && preview !== undefined && !preview.cash_enough;
  // A prévia vale para a quantidade digitada quando o valor adiado já a alcançou
  const settled = preview !== undefined && deferredQuotas === quotas;
  const ready = valid && settled && !overRights && !noCash && !subscribe.isPending;

  const submit = () => {
    if (ready) subscribe.mutate({ quotas }, { onSuccess: onClose });
  };

  return (
    <>
      <DialogBody>
        {/* Quantidade */}
        <Field data-invalid={overRights}>
          <FieldLabel htmlFor="preference-quotas">Quantas cotas comprar</FieldLabel>
          <InputGroup>
            <InputGroupInput
              id="preference-quotas"
              autoFocus
              numeric
              inputMode="numeric"
              autoComplete="off"
              placeholder={`Até ${displayQuantity(String(rightsLeft))}`}
              value={quotasText}
              aria-invalid={overRights}
              onChange={(event) => setQuotasText(formatPositiveInteger(event.target.value))}
              onKeyDown={(event) => event.key === "Enter" && submit()}
            />
            <InputGroupAddon align="inline-end">
              <InputGroupText>cotas</InputGroupText>
            </InputGroupAddon>
          </InputGroup>
          <QuantityShortcuts
            size="sm"
            className="*:flex-1"
            disabled={preview === undefined || Number(preview.max_quotas) <= 0}
            onPick={(share) => preview && setQuotasText(quantityOfShare(preview.max_quotas, share, false))}
          />
          {overRights ? (
            <FieldError>Seu direito restante é de {displayQuantity(String(rightsLeft))} cotas.</FieldError>
          ) : (
            <FieldDescription>
              {preview
                ? `Até ${displayQuantity(preview.max_quotas)} cotas: o menor entre o seu direito restante e o que o seu caixa paga.`
                : "Quantas cotas você compra do seu direito restante."}
            </FieldDescription>
          )}
        </Field>

        {/* Preço, total e prazo */}
        <div>
          <KeyValueRow label="Gestora" value={fundName} valueClassName="font-sans" />
          <KeyValueRow
            label={<MetricLabel metric={PREFERENCE_RIGHT} />}
            value={`${displayQuantity(String(rightsLeft))} cotas`}
          />
          <KeyValueRow label="Preço por cota" value={displayMoney(issuance.price)} />
          <KeyValueRow label="Total" value={valid && settled && !overRights ? displayMoney(preview.cost) : "—"} total />
          <KeyValueRow
            label="Prazo da preferência"
            value={`até ${displayIsoDate(issuance.preference_ends_on)}`}
            valueClassName="font-sans"
          />
        </div>

        {/* Participação */}
        <p className="text-[13px] text-muted-foreground">{preferenceShareNote(issuance)}</p>

        {noCash && (
          <Alert variant="destructive">
            <AlertTitle>O seu caixa pessoal não cobre</AlertTitle>
            <AlertDescription>
              {displayMoney(preview.cost)} é mais do que o seu caixa tem. Ele paga até{" "}
              {displayQuantity(preview.max_quotas)} cotas.
            </AlertDescription>
          </Alert>
        )}
      </DialogBody>
      <DialogFooter variant="divided">
        <Button variant="outline" onClick={onClose}>
          Cancelar
        </Button>
        <Button variant="fund" disabled={!ready} onClick={submit}>
          {subscribe.isPending && <Spinner />}
          {valid ? `Comprar ${displayQuantity(String(quotas))} cotas` : "Comprar"}
        </Button>
      </DialogFooter>
    </>
  );
}

type PreferenceResolverProps = { fundId: number; onClose: () => void };

/** Resolve a emissão da gestora e entrega o formulário com ela pronta; sem direito a comprar, só avisa. */
function PreferenceResolver({ fundId, onClose }: PreferenceResolverProps) {
  const { data: fund } = useFund(fundId);

  if (!fund) {
    return (
      <DialogBody aria-busy="true" aria-label="Carregando a emissão">
        <Skeleton className="h-10" />
        <Skeleton className="h-32" />
      </DialogBody>
    );
  }

  const rightsLeft = fund.status === "open" ? preferenceLeftOf(fund.issuance) : 0;
  if (fund.status !== "open" || fund.issuance === null || rightsLeft === 0) {
    return (
      <>
        <DialogBody>
          <p className="text-[13px] text-muted-foreground">
            Não há preferência para comprar agora na {fund.name}: ela já terminou ou você usou todo o seu direito.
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

  return (
    <PreferenceForm
      fundId={fundId}
      fundName={fund.name}
      issuance={fund.issuance}
      rightsLeft={rightsLeft}
      onClose={onClose}
    />
  );
}

type PreferenceDialogProps = {
  fundId: number;
  open: boolean;
  onOpenChange: (open: boolean) => void;
};

/** Compra da preferência na emissão: fora do livro, ao preço fixo do anúncio, paga do caixa pessoal. */
export function PreferenceDialog({ fundId, open, onOpenChange }: PreferenceDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="flex max-h-[calc(100dvh-2rem)] flex-col sm:max-w-145">
        <DialogHeader variant="divided">
          <DialogTitle>Comprar com preferência</DialogTitle>
          <DialogDescription>
            Cotas novas da emissão, compradas direto da gestora ao preço fixo do anúncio e pagas do seu caixa pessoal.
          </DialogDescription>
        </DialogHeader>
        <PreferenceResolver fundId={fundId} onClose={() => onOpenChange(false)} />
      </DialogContent>
    </Dialog>
  );
}
