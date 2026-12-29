import { Field, FieldDescription, FieldTitle } from "@/shared/components/ui/field";
import { Slider } from "@/shared/components/ui/slider";
import { displayRatePercent } from "@/shared/lib/financial-independence";
import { displayMoney } from "@/shared/lib/utils/display";
import type { VentureKind } from "@/types";
import { MINIMUM_CAPITAL_POINTS } from "../../lib/percent-field";

type VentureCapitalFieldProps = {
  kind: VentureKind;
  /** A parte do caixa inicial, em porcentagem */
  value: number;
  onChange: (value: number) => void;
  /** O capital em reais que vale nesta sala */
  capital: number;
  description: string;
};

/** O capital do negócio como parte do caixa inicial, do mínimo do tipo ao caixa inteiro, com o valor em reais na sala. */
export function VentureCapitalField({ kind, value, onChange, capital, description }: VentureCapitalFieldProps) {
  const minimum = MINIMUM_CAPITAL_POINTS[kind];

  return (
    <Field>
      <div className="flex items-baseline justify-between gap-3">
        <FieldTitle>Capital</FieldTitle>
        <span className="text-[13px] text-muted-foreground">
          <b className="font-mono font-semibold text-foreground">{displayRatePercent(value / 100)}</b> do caixa inicial:{" "}
          <b className="font-mono font-semibold text-foreground">{displayMoney(capital)}</b>
        </span>
      </div>
      <Slider aria-label="Capital" min={minimum} max={100} step={1} value={value} onValueChange={onChange} />
      <div className="flex justify-between font-mono text-xs text-muted-foreground">
        <span>{minimum}%</span>
        <span>100%</span>
      </div>
      <FieldDescription>{description}</FieldDescription>
    </Field>
  );
}
