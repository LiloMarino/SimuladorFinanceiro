import { useState } from "react";
import { useSettledValue } from "@/shared/hooks/useSettledValue";
import { CreditGradeChange } from "@/shared/components/credit-grade-change";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { DisabledHint } from "@/shared/components/disabled-hint";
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
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Spinner } from "@/shared/components/ui/spinner";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { displayMoney } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import { amountOf, moneyToBody, moneyToField } from "@/shared/lib/utils/money-field";
import type { CompanyDebt } from "@/types";
import { useIssueCompanyDebentures } from "../../hooks/mutations/useIssueCompanyDebentures";
import { useCompanyDebtPreview } from "../../hooks/queries/useCompanyDebtPreview";
import { DEBT_TERMS, type DebtTerm, issueRefusal, spreadLabel } from "../../lib/company-debt";

const PREVIEW_DEBOUNCE_MS = 400;

type IssueDebtFormProps = { companyId: number; debt: CompanyDebt; onClose: () => void };

/** O formulário nasce a cada abertura, com o valor vazio e o prazo de 3 anos. */
function IssueDebtForm({ companyId, debt, onClose }: IssueDebtFormProps) {
  const [text, setText] = useState("");
  const [term, setTerm] = useState<DebtTerm>(36);
  const issue = useIssueCompanyDebentures(companyId);
  const volume = amountOf(text);
  const settled = useSettledValue(
    volume > 0 && issueRefusal(volume, debt) === null ? moneyToBody(text) : null,
    PREVIEW_DEBOUNCE_MS,
  );
  const { preview, refused } = useCompanyDebtPreview(companyId, settled, term);
  const shown = settled === null ? undefined : preview;
  // A recusa que só o servidor sabe aparece no mesmo lugar do limite
  const refusal = issueRefusal(volume, debt, shown?.grade_after) ?? (settled === null ? null : refused);
  const block = volume <= 0 ? "Diga quanto emitir" : refusal;

  return (
    <>
      <DialogBody>
        <div className="grid gap-4">
          <Field data-invalid={!!refusal}>
            <FieldLabel htmlFor="company-debenture-volume">Quanto emitir</FieldLabel>
            <div className="flex gap-2">
              <Input
                id="company-debenture-volume"
                numeric
                inputMode="decimal"
                placeholder="R$ 0,00"
                value={text}
                aria-invalid={!!refusal}
                onChange={(event) => setText(formatMoney(event.target.value))}
              />
              <Button
                type="button"
                variant="outline"
                disabled={Number(debt.available) <= 0}
                onClick={() => setText(moneyToField(debt.available))}
              >
                Tudo
              </Button>
            </div>
            {refusal ? (
              <FieldError>{refusal}</FieldError>
            ) : (
              <FieldDescription>A empresa ainda pode emitir até {displayMoney(debt.available)}.</FieldDescription>
            )}
          </Field>

          <Field>
            <FieldLabel>Prazo</FieldLabel>
            <ToggleGroup
              variant="segmented"
              aria-label="Prazo"
              value={[String(term)]}
              onValueChange={(values) => values[0] && setTerm(Number(values[0]) as DebtTerm)}
              className="w-full"
            >
              {DEBT_TERMS.map((months) => (
                <ToggleGroupItem key={months} value={String(months)} className="flex-1">
                  {months / 12} anos
                </ToggleGroupItem>
              ))}
            </ToggleGroup>
            <FieldDescription>
              No vencimento, a empresa devolve o valor emitido e todo o juro somado até lá.
            </FieldDescription>
          </Field>

          <div>
            <KeyValueRow label="Taxa de hoje" value={spreadLabel(shown?.spread ?? debt.spread)} />
            <KeyValueRow
              label="Nota depois da emissão"
              value={
                shown ? (
                  <CreditGradeChange before={debt.grade} after={shown.grade_after} />
                ) : (
                  <CreditGradeMark grade={debt.grade} size="sm" />
                )
              }
            />
            <KeyValueRow label="Juro somado por mês" value={shown ? displayMoney(shown.monthly_interest) : "—"} total />
          </div>
        </div>
      </DialogBody>
      <DialogFooter variant="divided">
        <Button variant="outline" onClick={onClose}>
          Cancelar
        </Button>
        <DisabledHint reason={block}>
          <Button
            variant="company"
            disabled={block !== null || issue.isPending}
            onClick={() => issue.mutate({ volume: moneyToBody(text), term_months: term }, { onSuccess: onClose })}
          >
            {issue.isPending && <Spinner />}
            Emitir debêntures
          </Button>
        </DisabledHint>
      </DialogFooter>
    </>
  );
}

type IssueDebtDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  companyId: number;
  companyName: string;
  debt: CompanyDebt;
};

/** A emissão de debêntures: quanto, por quanto tempo, e o que ela faz com a nota e o juro do mês. */
export function IssueDebtDialog({ open, onOpenChange, companyId, companyName, debt }: IssueDebtDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-120">
        <DialogHeader variant="divided">
          <DialogTitle>Emitir debêntures da {companyName}</DialogTitle>
          <DialogDescription>
            A empresa pega dinheiro emprestado de quem compra os títulos e paga um juro fixo sobre o CDI até o
            vencimento. Você continua com todo o lucro e com o comando.
          </DialogDescription>
        </DialogHeader>
        {open && <IssueDebtForm companyId={companyId} debt={debt} onClose={() => onOpenChange(false)} />}
      </DialogContent>
    </Dialog>
  );
}
