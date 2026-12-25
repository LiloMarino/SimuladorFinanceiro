import { Controller, useFormState, useWatch, type UseFormReturn } from "react-hook-form";
import { Sun } from "lucide-react";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Field, FieldDescription, FieldError, FieldLabel, FieldLegend, FieldSet } from "@/shared/components/ui/field";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { MetricLabel } from "@/shared/components/metric-hint";
import {
  displayAnnualExpenseMultiple,
  displayAnnualMultiple,
  displayRatePercent,
  WITHDRAWAL_RATE_RANGE,
} from "@/shared/lib/financial-independence";
import { WITHDRAWAL_RATE } from "@/shared/lib/life-metrics";
import { normalizeNumberString } from "@/shared/lib/utils";
import { displayMoney, displayMoneyCompact, displayMoneyWhole } from "@/shared/lib/utils/display";
import { useRoomHeir } from "../../hooks/useRoomHeir";
import { calculatedGoal, withdrawalRateFraction } from "../../lib/life-rules";
import { blockingHeirFloor } from "../../lib/minimum-goal";
import type { SimulationFormValues } from "../../lib/simulation-form";
import { GoalFloorNotice } from "./goal-floor-notice";

type IndependenceFieldsProps = {
  form: UseFormReturn<SimulationFormValues>;
  readOnly: boolean;
};

/** A meta do viver de renda: a taxa de retirada e o patrimônio que sai dela e da despesa. */
export function IndependenceFields({ form, readOnly }: IndependenceFieldsProps) {
  const [expense, rate] = useWatch({ control: form.control, name: ["monthlyExpense", "withdrawalRate"] });
  // A meta calculada que não passa do saldo inicial é erro da despesa, que se digita na aba Expansões
  const { errors } = useFormState({ control: form.control, name: "monthlyExpense" });
  // O aviso da meta mínima é de quem edita as regras
  const heir = useRoomHeir();
  const values = useWatch({ control: form.control }) as SimulationFormValues;
  const heirFloor = readOnly ? null : blockingHeirFloor(heir, values);
  const expenseAmount = Number(normalizeNumberString(expense));
  const rateFraction = withdrawalRateFraction(rate);
  const goal = calculatedGoal(expense, rate);

  // Uma taxa a menos mostra o quanto a meta cresce quando se retira menos
  const lowerRate = rateFraction - 0.01;
  const showLowerRate = goal !== null && lowerRate >= WITHDRAWAL_RATE_RANGE.min - 1e-9;

  return (
    <FieldSet disabled={readOnly}>
      <FieldLegend variant="caption">Viver de renda</FieldLegend>
      <FieldDescription>Salário e despesa ficam na aba Expansões, em Vida e profissão.</FieldDescription>

      {/* Taxa de retirada e a regra dos 4% */}
      <div className="grid grid-cols-[150px_1fr] items-start gap-3">
        <Controller
          control={form.control}
          name="withdrawalRate"
          render={({ field, fieldState }) => (
            <Field data-invalid={fieldState.invalid}>
              <FieldLabel htmlFor="rules-withdrawalRate">
                <MetricLabel metric={WITHDRAWAL_RATE} />
              </FieldLabel>
              <InputGroup>
                <InputGroupInput
                  {...field}
                  id="rules-withdrawalRate"
                  inputMode="decimal"
                  numeric
                  aria-invalid={fieldState.invalid}
                  onChange={(e) => field.onChange(e.target.value.replace(/[^\d,]/g, ""))}
                />
                <InputGroupAddon align="inline-end">
                  <InputGroupText>% ao ano</InputGroupText>
                </InputGroupAddon>
              </InputGroup>
              <FieldError errors={[fieldState.error]} />
            </Field>
          )}
        />
        <Alert variant="info">
          <AlertDescription>
            {goal === null ? (
              "Informe a despesa e uma taxa entre 1% e 10% para ver a meta."
            ) : (
              <>
                <b>Regra dos 4%:</b> com <b className="font-mono">{displayMoneyCompact(goal)}</b>, retirar{" "}
                {displayRatePercent(rateFraction)} ao ano dá{" "}
                <b className="font-mono">{displayMoneyCompact(expenseAmount * 12)}</b>, os{" "}
                {displayMoneyWhole(expenseAmount)} por mês da sua despesa. O estudo Trinity (dados dos EUA) viu essa
                retirada, corrigida pela inflação, durar 30 anos na maior parte dos períodos.
                {showLowerRate && (
                  <>
                    {" "}
                    Taxa menor deixa a meta maior e mais segura: {displayRatePercent(lowerRate)} pede{" "}
                    {displayAnnualMultiple(lowerRate)} a despesa anual.
                  </>
                )}
              </>
            )}
          </AlertDescription>
        </Alert>
      </div>

      {/* Meta calculada, só leitura */}
      <div className="flex items-center justify-between gap-3 rounded-[10px] bg-sidebar px-3.5 py-3 text-sidebar-foreground">
        <span className="flex min-w-0 items-center gap-2.5">
          <Sun className="size-4 shrink-0 text-sidebar-primary" />
          <span className="grid min-w-0">
            <span className="text-xs">Meta de independência financeira</span>
            <span className="text-xs text-sidebar-muted">
              {goal === null
                ? "Preencha a despesa e a taxa"
                : `${displayAnnualExpenseMultiple(rateFraction)} (${displayMoneyCompact(expenseAmount * 12)}) · vence quem chegar primeiro`}
            </span>
          </span>
        </span>
        <span className="font-mono text-xl font-semibold text-white">{goal === null ? "—" : displayMoney(goal)}</span>
      </div>
      <FieldError errors={[errors.monthlyExpense]} />

      {/* Meta abaixo do capital do Herdeiro */}
      {heir && heirFloor !== null && <GoalFloorNotice heir={heir} expense={expense} rate={rate} />}
    </FieldSet>
  );
}
