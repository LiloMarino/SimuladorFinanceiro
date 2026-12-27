import { Button } from "@/shared/components/ui/button";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { displayMoney } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import { amountOf, moneyToField } from "@/shared/lib/utils/money-field";

type CashFieldProps = {
  id: string;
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
export function CashField({ id, label, value, onChange, cash, error, note, disabled }: CashFieldProps) {
  const refusal = amountOf(value) > Number(cash) ? "Passa do seu caixa." : error;

  return (
    <Field data-invalid={!!refusal}>
      <FieldLabel htmlFor={id}>{label}</FieldLabel>
      <div className="flex gap-2">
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
        <Button type="button" variant="outline" disabled={disabled} onClick={() => onChange(moneyToField(cash))}>
          Tudo
        </Button>
      </div>
      {refusal ? (
        <FieldError>{refusal}</FieldError>
      ) : (
        <FieldDescription>
          Seu caixa pessoal: {displayMoney(cash)}.{note && ` ${note}`}
        </FieldDescription>
      )}
    </Field>
  );
}
