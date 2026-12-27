import { TriangleAlert } from "lucide-react";
import { Controller, useWatch, type UseFormReturn } from "react-hook-form";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Field, FieldDescription, FieldLabel } from "@/shared/components/ui/field";
import { InfoHint } from "@/shared/components/info-hint";
import { Switch } from "@/shared/components/ui/switch";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { useRoomPlayers } from "@/shared/hooks/queries/useRoomPlayers";
import { EXPANSIONS } from "@/shared/lib/expansions";
import { cn } from "@/shared/lib/utils";
import { BOT_BANK_OPTIONS, botBankWarning } from "../lib/bank-rules";
import type { SimulationFormValues } from "../lib/simulation-form";
import { ExpansionIntro } from "./expansion-intro";

const BANK = EXPANSIONS.bank;

type BankCardProps = {
  form: UseFormReturn<SimulationFormValues>;
  /** Sem edição: convidado ou regras de uma partida salva */
  readOnly: boolean;
  /** Regras de uma partida que já começou: os bots da sala de agora não contam para ela */
  locked: boolean;
  /** Chamado ao desligar a chave, para o tipo de partida que depende dela sair junto */
  onTurnOff: () => void;
};

/** O cartão "Banco": a chave da expansão e quantos bots fundam banco. */
export function BankCard({ form, readOnly, locked, onTurnOff }: BankCardProps) {
  const [enabled, botBanks] = useWatch({ control: form.control, name: ["bankEnabled", "botBanks"] });
  const { data: players } = useRoomPlayers();
  const warning =
    locked || !players ? null : botBankWarning(botBanks, players.filter((player) => player.bot !== null).length);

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

      {/* Regras do banco */}
      {enabled && (
        <div className="grid gap-3.5 border-t px-4 py-3.5">
          <Controller
            control={form.control}
            name="botBanks"
            render={({ field }) => (
              <Field>
                <FieldLabel>
                  Bots fundam bancos
                  <InfoHint label="O que fazem os bancos de bot">
                    <div className="space-y-1 text-left">
                      <p>
                        No segundo mês da partida, bots sorteados abrem um banco com o capital mínimo, a metade do saldo
                        inicial. Quem não tiver o dinheiro tenta de novo no mês seguinte.
                      </p>
                      <p>
                        O banco capta, empresta, entra no ranking e pode quebrar como o de um jogador, e você pode
                        aplicar nos títulos dele. Ele não empresta a jogadores.
                      </p>
                    </div>
                  </InfoHint>
                </FieldLabel>
                <ToggleGroup
                  variant="segmented"
                  aria-label="Bots fundam bancos"
                  value={[String(field.value)]}
                  onValueChange={(values) => values[0] && field.onChange(Number(values[0]))}
                  disabled={readOnly}
                  className="w-full"
                >
                  {BOT_BANK_OPTIONS.map((option) => (
                    <ToggleGroupItem key={option} value={String(option)} className="flex-1">
                      {option === 0 ? "Nenhum" : option}
                    </ToggleGroupItem>
                  ))}
                </ToggleGroup>
                <FieldDescription>Quantos bots da sala viram banqueiros.</FieldDescription>
              </Field>
            )}
          />
          {warning && (
            <Alert variant="warning">
              <TriangleAlert />
              <AlertDescription>{warning}</AlertDescription>
            </Alert>
          )}
        </div>
      )}
    </div>
  );
}
