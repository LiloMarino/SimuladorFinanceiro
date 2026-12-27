import { Controller, useWatch, type UseFormReturn } from "react-hook-form";
import { Switch } from "@/shared/components/ui/switch";
import { EXPANSIONS } from "@/shared/lib/expansions";
import { cn } from "@/shared/lib/utils";
import type { SimulationFormValues } from "../lib/simulation-form";
import { ExpansionIntro } from "./expansion-intro";

const BANK = EXPANSIONS.bank;

type BankCardProps = {
  form: UseFormReturn<SimulationFormValues>;
  /** Sem edição: convidado ou regras de uma partida salva */
  readOnly: boolean;
  /** Chamado ao desligar a chave, para o tipo de partida que depende dela sair junto */
  onTurnOff: () => void;
};

/** O cartão "Banco": a chave da expansão. */
export function BankCard({ form, readOnly, onTurnOff }: BankCardProps) {
  const enabled = useWatch({ control: form.control, name: "bankEnabled" });

  return (
    <div className={cn("self-start overflow-hidden rounded-xl border bg-card", enabled && "border-2 border-primary")}>
      <ExpansionIntro expansion="bank" enabled={enabled}>
        <Controller
          control={form.control}
          name="bankEnabled"
          render={({ field }) => (
            <Switch
              aria-label={`Ligar ${BANK.label}`}
              checked={field.value}
              disabled={readOnly}
              onCheckedChange={(checked) => {
                field.onChange(checked);
                if (!checked) onTurnOff();
              }}
            />
          )}
        />
      </ExpansionIntro>
    </div>
  );
}
