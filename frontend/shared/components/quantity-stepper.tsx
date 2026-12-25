import { Minus, Plus } from "lucide-react";
import { Button } from "@/shared/components/ui/button";

type QuantityStepperProps = {
  value: number;
  /** Quanto cada toque soma ou tira; também é o mínimo */
  step: number;
  /** A quantidade como o jogador a lê: "400 opções", "1 contrato" */
  label: string;
  disabled?: boolean;
  onChange: (value: number) => void;
};

/** Quantidade em passos fixos, como o lote de opções e o contrato futuro. */
export function QuantityStepper({ value, step, label, disabled = false, onChange }: QuantityStepperProps) {
  return (
    <div className="flex items-center gap-2">
      <Button
        type="button"
        variant="outline"
        size="icon"
        aria-label="Diminuir a quantidade"
        disabled={disabled || value <= step}
        onClick={() => onChange(value - step)}
      >
        <Minus aria-hidden />
      </Button>
      <output className="flex-1 text-center font-mono text-[15px] tabular-nums">{label}</output>
      <Button
        type="button"
        variant="outline"
        size="icon"
        aria-label="Aumentar a quantidade"
        disabled={disabled}
        onClick={() => onChange(value + step)}
      >
        <Plus aria-hidden />
      </Button>
    </div>
  );
}
