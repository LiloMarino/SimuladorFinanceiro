import { useId } from "react";
import { Switch } from "@/shared/components/ui/switch";

export type FoundSwitchProps = {
  checked: boolean;
  disabled: boolean;
  onChange: (checked: boolean) => void;
  /** O que acontece com o caixa do jogador, ou por que o negócio fica de fora */
  description: string;
  /** O que falta para ligar; nulo quando dá */
  blocker: string | null;
};

/** A chave "Fundar no 1º dia" do negócio escolhido. */
export function FoundSwitch({ checked, disabled, onChange, description, blocker }: FoundSwitchProps) {
  const id = useId();
  return (
    <div className="flex items-center justify-between gap-4">
      <div className="grid min-w-0 gap-0.5">
        <b className="text-sm font-semibold">Fundar no 1º dia</b>
        <span id={id} className="text-[13px] text-muted-foreground">
          {description}
        </span>
        {blocker && <span className="text-xs font-medium text-warning">{blocker}</span>}
      </div>
      <Switch
        checked={checked}
        disabled={disabled}
        onCheckedChange={onChange}
        aria-label="Fundar no 1º dia"
        aria-describedby={id}
      />
    </div>
  );
}
