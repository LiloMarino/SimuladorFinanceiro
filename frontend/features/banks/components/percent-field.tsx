import type { ReactNode } from "react";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";

type PercentFieldProps = {
  id: string;
  label: ReactNode;
  value: string;
  onChange: (value: string) => void;
  unit?: string;
  note?: ReactNode;
  invalid?: boolean;
  disabled?: boolean;
};

/** Um percentual digitado, com vírgula. */
export function PercentField({ id, label, value, onChange, unit = "%", note, invalid, disabled }: PercentFieldProps) {
  return (
    <Field data-invalid={invalid} data-disabled={disabled}>
      <FieldLabel htmlFor={id}>{label}</FieldLabel>
      <InputGroup>
        <InputGroupInput
          id={id}
          numeric
          inputMode="decimal"
          value={value}
          disabled={disabled}
          aria-invalid={invalid}
          onChange={(event) => onChange(event.target.value.replace(/[^\d,]/g, ""))}
        />
        <InputGroupAddon align="inline-end">
          <InputGroupText>{unit}</InputGroupText>
        </InputGroupAddon>
      </InputGroup>
      {note && <FieldDescription>{note}</FieldDescription>}
    </Field>
  );
}
