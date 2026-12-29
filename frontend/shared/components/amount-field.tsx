import type { ComponentProps } from "react";
import { AmountShortcuts } from "@/shared/components/amount-shortcuts";
import { Field, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { formatMoney } from "@/shared/lib/utils/format";

/** Os valores que somam no modo R$ das boletas. */
const FIXED_AMOUNTS = [1000, 5000, 10000] as const;

export type AmountFieldProps = Omit<ComponentProps<typeof AmountShortcuts>, "fixed" | "moneyEnd"> & {
  id: string;
  label: string;
  /** O bloco inteiro em vermelho */
  invalid: boolean;
  /** A caixa de valor em vermelho, quando há recusa que não é do valor digitado */
  inputInvalid?: boolean;
  /** A caixa de valor apagada; `disabled` apaga os atalhos */
  inputDisabled?: boolean;
  autoFocus?: boolean;
  guidedTarget?: string;
};

/** O campo de valor de uma boleta, com os atalhos e a mensagem de erro. Digitar chega a `onChange` com `max` falso. */
export function AmountField({
  id,
  label,
  invalid,
  inputInvalid = invalid,
  inputDisabled,
  autoFocus,
  guidedTarget,
  ...shortcuts
}: AmountFieldProps) {
  const { value, onChange } = shortcuts;

  return (
    <Field data-invalid={invalid} data-guided-target={guidedTarget}>
      <FieldLabel htmlFor={id}>{label}</FieldLabel>
      <Input
        id={id}
        autoFocus={autoFocus}
        fieldSize="xl"
        numeric
        inputMode="decimal"
        disabled={inputDisabled}
        value={value}
        aria-invalid={inputInvalid}
        onChange={(event) => onChange(formatMoney(event.target.value), { max: false })}
      />
      <AmountShortcuts {...shortcuts} fixed={FIXED_AMOUNTS} />
    </Field>
  );
}
