import { Minus, Plus } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/shared/components/ui/tooltip";
import { useHeldKey } from "@/shared/hooks/useHeldKey";
import { stepMultiplier, steppedQuantity } from "@/shared/lib/quantity-step";
import { displayQuantity } from "@/shared/lib/utils/display";

type QuantityStepperProps = {
  value: number;
  /** Quanto cada toque soma ou tira; também é o mínimo */
  step: number;
  /** A quantidade como o jogador a lê: "400 opções", "1 contrato" */
  label: string;
  disabled?: boolean;
  onChange: (value: number) => void;
};

/** Quantidade em passos fixos, como o lote de opções e o contrato futuro; Shift e Ctrl (Cmd) multiplicam o passo. */
export function QuantityStepper({ value, step, label, disabled = false, onChange }: QuantityStepperProps) {
  const shift = useHeldKey("Shift");
  const control = useHeldKey("Control");
  const command = useHeldKey("Meta");
  const held = stepMultiplier({ shift, ctrl: control || command });

  return (
    <div className="flex items-center gap-2">
      <StepButton
        direction={-1}
        jump={held > 1 ? displayQuantity(String(held * step)) : null}
        disabled={disabled || value <= step}
        onStep={(steps) => onChange(steppedQuantity(value, step, -steps))}
      />
      <output className="flex-1 text-center font-mono text-[15px] tabular-nums">{label}</output>
      <StepButton
        direction={1}
        jump={held > 1 ? displayQuantity(String(held * step)) : null}
        disabled={disabled}
        onStep={(steps) => onChange(steppedQuantity(value, step, steps))}
      />
    </div>
  );
}

type StepButtonProps = {
  direction: 1 | -1;
  /** O tamanho do salto com as teclas seguradas; `null` no passo simples */
  jump: string | null;
  disabled: boolean;
  onStep: (steps: number) => void;
};

/** O − ou o + da quantidade; o clique lê as teclas do próprio evento. */
function StepButton({ direction, jump, disabled, onStep }: StepButtonProps) {
  const Icon = direction > 0 ? Plus : Minus;
  const sign = direction > 0 ? "+" : "−";

  return (
    <Tooltip>
      <TooltipTrigger
        render={
          <Button
            type="button"
            variant="outline"
            size="stepper"
            aria-label={direction > 0 ? "Aumentar a quantidade" : "Diminuir a quantidade"}
            disabled={disabled}
            onClick={(event) => onStep(stepMultiplier({ shift: event.shiftKey, ctrl: event.ctrlKey || event.metaKey }))}
          />
        }
      >
        {jump === null ? <Icon aria-hidden /> : `${sign}${jump}`}
      </TooltipTrigger>
      <TooltipContent>Shift: 5× · Ctrl: 10× · os dois: 100×</TooltipContent>
    </Tooltip>
  );
}
