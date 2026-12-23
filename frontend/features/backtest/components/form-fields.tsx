import { Controller, type UseFormReturn } from "react-hook-form";
import { InfoHint } from "@/shared/components/info-hint";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { NAME_MAX_LENGTH } from "@/shared/lib/name-limit";
import { PRICE_IMPACT_MODE_LABELS } from "@/shared/lib/price-impact";
import { formatMoney } from "@/shared/lib/utils/format";
import type { BacktestPriceImpact } from "@/types";
import type { BacktestFormValues } from "../lib/form";

type FormProps = { form: UseFormReturn<BacktestFormValues> };

/** O nome da rodada ou do backtest, como aparece nas simulações salvas. */
export function NameField({ form }: FormProps) {
  return (
    <Controller
      control={form.control}
      name="name"
      render={({ field, fieldState }) => (
        <Field data-invalid={fieldState.invalid} className="min-w-0">
          <FieldLabel htmlFor="backtest-name">Nome</FieldLabel>
          <Input
            {...field}
            id="backtest-name"
            maxLength={NAME_MAX_LENGTH}
            autoComplete="off"
            aria-invalid={fieldState.invalid}
          />
          <FieldError errors={[fieldState.error]} />
        </Field>
      )}
    />
  );
}

/** Saldo inicial e aporte mensal: os mesmos para todas as estratégias. */
export function MoneyFields({ form }: FormProps) {
  return (
    <>
      {(
        [
          ["startingCash", "Saldo inicial"],
          ["monthlyContribution", "Aporte mensal"],
        ] as const
      ).map(([fieldName, label]) => (
        <Controller
          key={fieldName}
          control={form.control}
          name={fieldName}
          render={({ field, fieldState }) => (
            <Field data-invalid={fieldState.invalid} className="min-w-0">
              <FieldLabel htmlFor={`backtest-${fieldName}`}>{label}</FieldLabel>
              <Input
                {...field}
                id={`backtest-${fieldName}`}
                inputMode="decimal"
                numeric
                aria-invalid={fieldState.invalid}
                onChange={(event) => field.onChange(formatMoney(event.target.value))}
              />
              <FieldError errors={[fieldState.error]} />
            </Field>
          )}
        />
      ))}
    </>
  );
}

type ImpactFieldProps = FormProps & {
  levels: BacktestPriceImpact[];
  /** A linha de baixo que resume o efeito; fica de fora no layout largo */
  showDescription: boolean;
};

/** O impacto de preço das ordens grandes, entre os níveis que o modo aceita. */
export function ImpactField({ form, levels, showDescription }: ImpactFieldProps) {
  return (
    <Controller
      control={form.control}
      name="priceImpact"
      render={({ field }) => (
        <Field>
          <div className="flex items-center gap-1.5">
            <FieldLabel>Impacto de preço</FieldLabel>
            <InfoHint label="O que é o impacto de preço">
              Ordem grande move o preço dos pregões seguintes: comprar muito encarece a próxima compra, e o efeito some
              aos poucos. Realista e Forte são os mesmos ajustes prontos das regras da partida.
            </InfoHint>
          </div>
          <ToggleGroup
            variant="segmented"
            aria-label="Impacto de preço"
            value={[field.value]}
            onValueChange={(values) => values[0] && field.onChange(values[0])}
            className="w-full"
          >
            {levels.map((level) => (
              <ToggleGroupItem key={level} value={level} className="flex-1">
                {PRICE_IMPACT_MODE_LABELS[level]}
              </ToggleGroupItem>
            ))}
          </ToggleGroup>
          {showDescription && (
            <FieldDescription>Ordem grande encarece as compras dos pregões seguintes.</FieldDescription>
          )}
        </Field>
      )}
    />
  );
}
