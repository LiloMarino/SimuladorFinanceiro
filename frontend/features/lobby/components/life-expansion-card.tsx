import { Controller, useWatch, type UseFormReturn } from "react-hook-form";
import { TriangleAlert } from "lucide-react";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import {
  Field,
  FieldContent,
  FieldDescription,
  FieldError,
  FieldLabel,
  FieldSet,
  FieldTitle,
} from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { Switch } from "@/shared/components/ui/switch";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { MetricHint } from "@/shared/components/metric-hint";
import { EXPANSIONS } from "@/shared/lib/expansions";
import { UNEXPECTED_OPTIONS } from "@/shared/lib/financial-independence";
import { hasIndependenceGoal } from "@/shared/lib/game-types";
import { OVERDRAFT } from "@/shared/lib/life-metrics";
import { cn, normalizeNumberString } from "@/shared/lib/utils";
import { displayMoney } from "@/shared/lib/utils/display";
import { formatMoney } from "@/shared/lib/utils/format";
import { isPositiveMoney } from "../lib/life-rules";
import type { SimulationFormValues } from "../lib/simulation-form";
import { ExpansionIntro } from "./expansion-intro";
import { LifeEventsEditor } from "./life-events-editor";
import { SalaryModeFields } from "./salary-mode-fields";

const LIFE = EXPANSIONS.life;

const MONEY_FIELDS = [
  ["monthlySalary", "Salário mensal"],
  ["monthlyExpense", "Despesa mensal"],
] as const;

type LifeExpansionCardProps = {
  form: UseFormReturn<SimulationFormValues>;
  /** Sem edição: convidado ou regras de uma partida salva */
  readOnly: boolean;
  /** Chamado ao desligar a chave, para o tipo de partida que depende dela sair junto */
  onTurnOff: () => void;
};

/** O cartão "Vida e profissão": a chave da expansão, salário, despesa, profissões, imprevistos e a correção pelo IPCA. */
export function LifeExpansionCard({ form, readOnly, onTurnOff }: LifeExpansionCardProps) {
  const [enabled, salary, expense, gameType] = useWatch({
    control: form.control,
    name: ["lifeEnabled", "monthlySalary", "monthlyExpense", "gameType"],
  });
  const leftover = Number(normalizeNumberString(salary)) - Number(normalizeNumberString(expense));
  const budgetValid = isPositiveMoney(salary) && isPositiveMoney(expense);

  return (
    <div className={cn("self-start overflow-hidden rounded-xl border bg-card", enabled && "border-2 border-primary")}>
      <ExpansionIntro expansion="life" enabled={enabled}>
        <Controller
          control={form.control}
          name="lifeEnabled"
          render={({ field }) => (
            <Switch
              aria-label={`Ligar ${LIFE.label}`}
              checked={field.value}
              disabled={readOnly}
              onCheckedChange={(checked) => {
                field.onChange(checked);
                if (!checked) onTurnOff();
                void form.trigger();
              }}
            />
          )}
        />
      </ExpansionIntro>

      {/* Regras da vida e profissão */}
      {enabled && (
        <div className="border-t px-4 py-3.5">
          <FieldSet disabled={readOnly}>
            {/* Salário e despesa */}
            <div className="grid grid-cols-2 gap-3">
              {MONEY_FIELDS.map(([name, label]) => (
                <Controller
                  key={name}
                  control={form.control}
                  name={name}
                  render={({ field, fieldState }) => (
                    <Field data-invalid={fieldState.invalid}>
                      <FieldLabel htmlFor={`rules-${name}`}>{label}</FieldLabel>
                      <Input
                        {...field}
                        id={`rules-${name}`}
                        inputMode="decimal"
                        numeric
                        aria-invalid={fieldState.invalid}
                        onChange={(e) => field.onChange(formatMoney(e.target.value))}
                      />
                      <FieldError errors={[fieldState.error]} />
                    </Field>
                  )}
                />
              ))}
            </div>

            {/* Salário igual ou por profissão */}
            <SalaryModeFields form={form} readOnly={readOnly} />

            {/* O que sobra por mês */}
            {budgetValid &&
              (leftover >= 0 ? (
                <Alert variant="muted">
                  <AlertDescription>
                    Sobram <b className="font-mono text-foreground">{displayMoney(leftover)}</b> por mês para investir.
                    Salário entra e despesa sai no 1º pregão de cada mês, no lugar do aporte.
                  </AlertDescription>
                </Alert>
              ) : (
                <Alert variant="warning">
                  <TriangleAlert />
                  <AlertDescription>
                    A despesa passa o salário: faltam <b className="font-mono">{displayMoney(-leftover)}</b> todo mês. A
                    partida começa assim mesmo, mas o caixa vai encolher e cair no cheque especial se nada render.
                  </AlertDescription>
                </Alert>
              ))}

            {/* Imprevistos */}
            <Controller
              control={form.control}
              name="unexpectedPerYear"
              render={({ field }) => (
                <Field>
                  <FieldLabel>Imprevistos por ano</FieldLabel>
                  <ToggleGroup
                    variant="segmented"
                    aria-label="Imprevistos por ano"
                    value={[String(field.value)]}
                    onValueChange={(values) => values[0] && field.onChange(Number(values[0]))}
                    disabled={readOnly}
                    className="w-full"
                  >
                    {UNEXPECTED_OPTIONS.map((option) => (
                      <ToggleGroupItem key={option.perYear} value={String(option.perYear)} className="flex-1">
                        {option.label}
                        {option.perYear > 0 && ` · ${option.perYear}`}
                      </ToggleGroupItem>
                    ))}
                  </ToggleGroup>
                  <div className="flex items-start gap-1">
                    <FieldDescription>
                      Conserto, saúde ou um mês sem salário. Sorteados iguais para todos, nos mesmos dias. Saem do
                      caixa: caixa negativo paga juros de cheque especial até ser coberto.
                    </FieldDescription>
                    <MetricHint metric={OVERDRAFT} />
                  </div>
                </Field>
              )}
            />

            {/* Tipos de imprevisto */}
            <LifeEventsEditor form={form} readOnly={readOnly} />

            {/* Correção pelo IPCA */}
            <Controller
              control={form.control}
              name="inflationAdjusted"
              render={({ field }) => (
                <FieldLabel htmlFor="rules-inflationAdjusted">
                  <Field orientation="horizontal">
                    <FieldContent>
                      <FieldTitle>Corrigir salário e despesa pelo IPCA</FieldTitle>
                      <FieldDescription>
                        Uma vez por ano, como um reajuste: a despesa sobe pelo IPCA e o salário, pelo IPCA mais metade
                        do crescimento do PIB.{hasIndependenceGoal(gameType) && " A meta sobe junto."} Desligado, tudo
                        fica nos reais de hoje.
                      </FieldDescription>
                    </FieldContent>
                    <Switch
                      id="rules-inflationAdjusted"
                      checked={field.value}
                      onCheckedChange={field.onChange}
                      disabled={readOnly}
                    />
                  </Field>
                </FieldLabel>
              )}
            />
          </FieldSet>
        </div>
      )}
    </div>
  );
}
