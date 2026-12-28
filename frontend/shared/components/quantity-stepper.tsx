import { Minus, Plus } from "lucide-react";
import { Button } from "@/shared/components/ui/button";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/shared/components/ui/tooltip";
import { useHeldKey } from "@/shared/hooks/useHeldKey";
import { stepMultiplier, steppedQuantity } from "@/shared/lib/quantity-step";
import { cn } from "@/shared/lib/utils";
import { displayQuantity } from "@/shared/lib/utils/display";

type QuantityStepperProps = {
  value: number;
  /** Quanto cada toque soma ou tira; sem `min`, também é o mínimo */
  step: number;
  min?: number;
  max?: number;
  /** A quantidade como o jogador a lê: "400 opções", "1 contrato" */
  label: string;
  disabled?: boolean;
  /** `sm`: botões baixos e valor de largura fixa, para dentro de tabela */
  size?: "default" | "sm";
  /** O que os botões mudam, para os leitores de tela: "a parte da nota A" */
  name?: string;
  onChange: (value: number) => void;
};

/** Quantidade em passos fixos, como o lote de opções e o contrato futuro; Shift e Ctrl (Cmd) multiplicam o passo. */
export function QuantityStepper({
  value,
  step,
  min = step,
  max = Number.POSITIVE_INFINITY,
  label,
  disabled = false,
  size = "default",
  name = "a quantidade",
  onChange,
}: QuantityStepperProps) {
  const shift = useHeldKey("Shift");
  const control = useHeldKey("Control");
  const command = useHeldKey("Meta");
  const held = stepMultiplier({ shift, ctrl: control || command });

  return (
    <div className={cn("flex items-center", size === "sm" ? "gap-1" : "gap-2")}>
      <StepButton
        direction={-1}
        size={size}
        name={name}
        jump={held > 1 ? displayQuantity(String(held * step)) : null}
        disabled={disabled || value <= min}
        onStep={(steps) => onChange(steppedQuantity(value, step, -steps, { min, max }))}
      />
      <output
        className={cn(
          "text-center font-mono tabular-nums",
          size === "sm" ? "w-11 text-[13px] font-semibold" : "flex-1 text-[15px]",
        )}
      >
        {label}
      </output>
      <StepButton
        direction={1}
        size={size}
        name={name}
        jump={held > 1 ? displayQuantity(String(held * step)) : null}
        disabled={disabled || value >= max}
        onStep={(steps) => onChange(steppedQuantity(value, step, steps, { min, max }))}
      />
    </div>
  );
}

type StepButtonProps = {
  direction: 1 | -1;
  size: "default" | "sm";
  name: string;
  /** O tamanho do salto com as teclas seguradas; `null` no passo simples */
  jump: string | null;
  disabled: boolean;
  onStep: (steps: number) => void;
};

/** O − ou o + da quantidade; o clique lê as teclas do próprio evento. */
function StepButton({ direction, size, name, jump, disabled, onStep }: StepButtonProps) {
  const Icon = direction > 0 ? Plus : Minus;
  const sign = direction > 0 ? "+" : "−";

  return (
    <Tooltip>
      <TooltipTrigger
        render={
          <Button
            type="button"
            variant="outline"
            size={size === "sm" ? "stepper-sm" : "stepper"}
            aria-label={`${direction > 0 ? "Aumentar" : "Diminuir"} ${name}`}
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
