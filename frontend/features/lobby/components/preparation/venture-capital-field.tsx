import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { displayMoney } from "@/shared/lib/utils/display";
import { cleanPercent } from "../../lib/percent-field";

type VentureCapitalFieldProps = {
  id: string;
  value: string;
  onChange: (value: string) => void;
  error: string | undefined;
  /** O capital em reais que vale nesta sala */
  capital: number;
  description: string;
};

/** O capital do negócio como parte do caixa inicial, com o valor em reais na sala. */
export function VentureCapitalField({ id, value, onChange, error, capital, description }: VentureCapitalFieldProps) {
  return (
    <Field data-invalid={!!error}>
      <FieldLabel htmlFor={id}>Capital</FieldLabel>
      <div className="flex flex-wrap items-center gap-2.5">
        <InputGroup size="lg" className="w-24">
          <InputGroupInput
            id={id}
            numeric
            inputMode="decimal"
            autoComplete="off"
            value={value}
            aria-invalid={!!error}
            onChange={(event) => onChange(cleanPercent(event.target.value))}
          />
          <InputGroupAddon align="inline-end">
            <InputGroupText>%</InputGroupText>
          </InputGroupAddon>
        </InputGroup>
        <span className="text-[13px] text-muted-foreground">
          do caixa inicial: nesta sala,{" "}
          <b className="font-mono font-semibold text-foreground">{displayMoney(capital)}</b>
        </span>
      </div>
      {error ? <FieldError errors={[{ message: error }]} /> : <FieldDescription>{description}</FieldDescription>}
    </Field>
  );
}
