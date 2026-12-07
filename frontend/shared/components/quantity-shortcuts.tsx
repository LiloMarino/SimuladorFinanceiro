import { Button } from "@/shared/components/ui/button";
import { QUANTITY_SHARES, shareLabel } from "@/shared/lib/quantity-shortcuts";
import { cn } from "@/shared/lib/utils";

type QuantityShortcutsProps = {
  /** Chamado com a fração do limite que o atalho representa (0,25, 0,5 ou 1) */
  onPick: (share: number) => void;
  /** O nome do atalho que pega o limite inteiro */
  maxLabel?: string;
  /** Apaga os atalhos enquanto o limite não é conhecido */
  disabled?: boolean;
  size?: "default" | "sm";
  className?: string;
  /** O atalho que zera a operação alavancada; ocupa a linha inteira abaixo, numa grade de duas colunas */
  close?: { label: string; onPick: () => void };
};

/** A fila de atalhos de um campo de quantidade: 25%, 50% e o total do limite do campo. */
export function QuantityShortcuts({
  onPick,
  maxLabel = "Máx",
  disabled,
  size = "default",
  className,
  close,
}: QuantityShortcutsProps) {
  return (
    <>
      <div className={cn("flex shrink-0 gap-1.5", className)}>
        {QUANTITY_SHARES.map((share) => (
          <Button
            key={share}
            type="button"
            variant="outline"
            size={size}
            disabled={disabled}
            onClick={() => onPick(share)}
          >
            {shareLabel(share, maxLabel)}
          </Button>
        ))}
      </div>
      {close && (
        <Button type="button" variant="outline" size={size} className="col-span-full" onClick={close.onPick}>
          {close.label}
        </Button>
      )}
    </>
  );
}
