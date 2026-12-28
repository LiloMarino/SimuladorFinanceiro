import { AmountShortcuts } from "@/shared/components/amount-shortcuts";
import { Field, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import type { AmountFieldKind } from "@/shared/lib/amount-mode-preference";
import { formatMoney } from "@/shared/lib/utils/format";
import { amountOf } from "@/shared/lib/utils/money-field";

type CashFieldProps = {
  id: string;
  /** O tipo do campo para os atalhos: cada um lembra o próprio modo */
  kind: AmountFieldKind;
  label: string;
  value: string;
  onChange: (value: string) => void;
  /** O caixa pessoal, de onde o dinheiro sai */
  cash: string;
  /** Uma recusa além de passar do caixa */
  error?: string | null | undefined;
  note?: string | undefined;
  disabled?: boolean;
};

/** Dinheiro da carteira pessoal que vai para o banco ou a empresa. */
export function CashField({ id, kind, label, value, onChange, cash, error, note, disabled }: CashFieldProps) {
  const refusal = amountOf(value) > Number(cash) ? "Passa do seu caixa." : error;

  return (
    <Field data-invalid={!!refusal}>
      <FieldLabel htmlFor={id}>{label}</FieldLabel>
      <Input
        id={id}
        numeric
        inputMode="decimal"
        placeholder="R$ 0,00"
        value={value}
        disabled={disabled}
        aria-invalid={!!refusal}
        onChange={(event) => onChange(formatMoney(event.target.value))}
      />
      <AmountShortcuts
        kind={kind}
        defaultMode="money"
        value={value}
        onChange={onChange}
        max={Number(cash)}
        baseLabel="do caixa"
        limitLabel="caixa"
        fixed={[1000, 5000, 10_000]}
        maxLabel="Máx"
        {...(disabled === undefined ? {} : { disabled })}
        error={refusal || undefined}
        note={note && `. ${note}`}
      />
    </Field>
  );
}
