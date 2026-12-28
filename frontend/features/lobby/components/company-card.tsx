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
import { BOT_COMPANY_OPTIONS, botCompanyWarning } from "../lib/company-rules";
import type { SimulationFormValues } from "../lib/simulation-form";
import { ExpansionIntro } from "./expansion-intro";

const COMPANY = EXPANSIONS.company;

type CompanyCardProps = {
  form: UseFormReturn<SimulationFormValues>;
  /** Sem edição: convidado ou regras de uma partida salva */
  readOnly: boolean;
  /** Regras de uma partida que já começou: os bots da sala de agora não contam para ela */
  locked: boolean;
  /** Chamado ao desligar a chave, para o tipo de partida que depende dela sair junto */
  onTurnOff: () => void;
};

/** O cartão "Empresas": a chave da expansão e quantos bots fundam empresa. */
export function CompanyCard({ form, readOnly, locked, onTurnOff }: CompanyCardProps) {
  const [enabled, botCompanies] = useWatch({ control: form.control, name: ["companyEnabled", "botCompanies"] });
  const { data: players } = useRoomPlayers();
  const warning =
    locked || !players ? null : botCompanyWarning(botCompanies, players.filter((player) => player.bot !== null).length);

  return (
    <div className={cn("self-start overflow-hidden rounded-xl border bg-card", enabled && "border-2 border-primary")}>
      <ExpansionIntro expansion="company" enabled={enabled}>
        <Controller
          control={form.control}
          name="companyEnabled"
          render={({ field }) => (
            <Switch
              aria-label={`Ligar ${COMPANY.label}`}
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

      {/* Regras das empresas */}
      {enabled && (
        <div className="grid gap-3.5 border-t px-4 py-3.5">
          <Controller
            control={form.control}
            name="botCompanies"
            render={({ field }) => (
              <Field>
                <FieldLabel>
                  Bots fundam empresas
                  <InfoHint label="O que fazem as empresas de bot">
                    <div className="space-y-1 text-left">
                      <p>
                        No segundo mês da partida, bots sorteados fundam uma empresa com o capital mínimo, a metade do
                        saldo inicial, cada um num setor. Eles a tocam sozinhos: o preço, a produção, as fábricas e a
                        dívida.
                      </p>
                      <p>
                        A empresa de bot disputa a fatia do setor, entra no ranking e pode quebrar como a de um jogador.
                        Ela propõe e aceita contratos de fornecimento ao preço de mercado.
                      </p>
                    </div>
                  </InfoHint>
                </FieldLabel>
                <ToggleGroup
                  variant="segmented"
                  aria-label="Bots fundam empresas"
                  value={[String(field.value)]}
                  onValueChange={(values) => values[0] && field.onChange(Number(values[0]))}
                  disabled={readOnly}
                  className="w-full"
                >
                  {BOT_COMPANY_OPTIONS.map((option) => (
                    <ToggleGroupItem key={option} value={String(option)} className="flex-1">
                      {option === 0 ? "Nenhum" : option}
                    </ToggleGroupItem>
                  ))}
                </ToggleGroup>
                <FieldDescription>Quantos bots da sala viram empresários.</FieldDescription>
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
