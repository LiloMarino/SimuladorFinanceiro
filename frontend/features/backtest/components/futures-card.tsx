import { Controller, useWatch, type UseFormReturn } from "react-hook-form";
import { Info } from "lucide-react";
import { InfoHint } from "@/shared/components/info-hint";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Field, FieldDescription, FieldError, FieldLabel } from "@/shared/components/ui/field";
import { Input } from "@/shared/components/ui/input";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { cn } from "@/shared/lib/utils";
import type { BacktestPriceImpact, MonteCarloSetup } from "@/types";
import type { BacktestFormValues } from "../lib/form";
import { FUTURE_COUNT_SHORTCUTS, marginOfError } from "../lib/futures";
import { ImpactField, MoneyFields, NameField } from "./form-fields";
import { ProcessesField } from "./processes-field";

const IMPACT_LEVELS: BacktestPriceImpact[] = ["OFF", "REALISTIC"];

type FuturesCardProps = {
  form: UseFormReturn<BacktestFormValues>;
  futures: MonteCarloSetup;
  /** `side` empilha os campos numa coluna estreita; `wide` os põe em linhas largas */
  layout: "side" | "wide";
};

/** Anos de cada futuro, quantos futuros e o dinheiro: iguais para todas as estratégias. */
export function FuturesCard({ form, futures, layout }: FuturesCardProps) {
  const wide = layout === "wide";
  const futureCount = useWatch({ control: form.control, name: "futureCount" });
  const count = Number(futureCount);
  const countValid = Number.isInteger(count) && count >= futures.min_futures && count <= futures.max_futures;

  const yearsField = (
    <Controller
      control={form.control}
      name="years"
      render={({ field, fieldState }) => (
        <Field data-invalid={fieldState.invalid} className="min-w-0">
          <FieldLabel htmlFor="futures-years" className="whitespace-nowrap">
            Anos de cada futuro
          </FieldLabel>
          <Input
            {...field}
            id="futures-years"
            inputMode="numeric"
            numeric
            maxLength={2}
            aria-invalid={fieldState.invalid}
            onChange={(event) => field.onChange(event.target.value.replace(/\D/g, ""))}
          />
          {fieldState.invalid ? (
            <FieldError errors={[fieldState.error]} />
          ) : (
            <FieldDescription>De 1 a {futures.max_years} anos, até onde o gerador cobre.</FieldDescription>
          )}
        </Field>
      )}
    />
  );

  const futureCountField = (
    <Controller
      control={form.control}
      name="futureCount"
      render={({ field, fieldState }) => (
        <Field data-invalid={fieldState.invalid} className="min-w-0">
          <div className="flex items-center gap-1.5">
            <FieldLabel htmlFor="futures-count">Quantos futuros</FieldLabel>
            <InfoHint label="O que é a margem de erro">
              Com poucos futuros, o resultado depende da sorte dos sorteados. Exemplo: com 20 futuros, uma estratégia
              que ganhou do CDI em 70% deles pode estar, na verdade, em algo entre 48% e 92%; com 100 futuros, entre 60%
              e 80%. Quanto mais futuros, menor a margem, mas a rodada demora na mesma proporção.
            </InfoHint>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Input
              {...field}
              id="futures-count"
              inputMode="numeric"
              numeric
              maxLength={3}
              aria-invalid={fieldState.invalid}
              className="w-24"
              onChange={(event) => field.onChange(event.target.value.replace(/\D/g, ""))}
            />
            {FUTURE_COUNT_SHORTCUTS.map((shortcut) => (
              <Button
                key={shortcut}
                type="button"
                variant="outline"
                size="sm"
                onClick={() => field.onChange(String(shortcut))}
              >
                {shortcut}
              </Button>
            ))}
          </div>
          {fieldState.invalid ? (
            <FieldError errors={[fieldState.error]} />
          ) : (
            <FieldDescription>
              De {futures.min_futures} a {futures.max_futures}.{" "}
              {countValid && (
                <>
                  Com {count} futuros, o percentual de vitórias erra até{" "}
                  <b className="font-mono">±{marginOfError(count)}</b> pontos só pela sorte.
                </>
              )}
            </FieldDescription>
          )}
        </Field>
      )}
    />
  );

  const seedsField = (
    <Controller
      control={form.control}
      name="newFutures"
      render={({ field }) => (
        <Field>
          <div className="flex items-center gap-1.5">
            <FieldLabel>Quais futuros</FieldLabel>
            <InfoHint label="Futuros padrão e futuros novos">
              Os futuros padrão são sempre os mesmos: rodar de novo, ou rodar outra estratégia, compara no mesmo chão.
              Os futuros novos nunca foram usados em nenhuma rodada salva: servem para conferir se o resultado aguenta
              futuros que você ainda não viu.
            </InfoHint>
          </div>
          <ToggleGroup
            variant="segmented"
            aria-label="Quais futuros"
            value={[field.value ? "new" : "default"]}
            onValueChange={(values) => values[0] && field.onChange(values[0] === "new")}
            className="w-full"
          >
            <ToggleGroupItem value="default" className="flex-1">
              Futuros padrão
            </ToggleGroupItem>
            <ToggleGroupItem value="new" className="flex-1">
              Futuros novos
            </ToggleGroupItem>
          </ToggleGroup>
          <FieldDescription>
            {field.value
              ? "Futuros que nenhuma rodada salva usou."
              : "Os mesmos futuros de sempre, para comparar rodadas."}
          </FieldDescription>
        </Field>
      )}
    />
  );

  const rulesNote = (
    <p className="flex items-start gap-2 rounded-lg bg-subtle px-3 py-2.5 text-[13px] text-muted-foreground">
      <Info className="mt-0.5 size-4 shrink-0" />
      Cada futuro começa no dia útil seguinte ao último dado do gerador. Todas as estratégias jogam o mesmo futuro, ao
      lado do 100% CDI, e rodar de novo os mesmos futuros dá o mesmo resultado.
    </p>
  );

  return (
    <Card className={cn(!wide && "self-start")}>
      {/* Cabeçalho */}
      <CardHeader>
        <CardTitle>Futuros e dinheiro</CardTitle>
        {!wide && <CardDescription>Iguais para todas as estratégias.</CardDescription>}
      </CardHeader>

      <CardContent>
        <div className="grid gap-4">
          {wide ? (
            <>
              <div className="grid grid-cols-[1.4fr_170px_170px_auto] items-start gap-3">
                <NameField form={form} />
                <MoneyFields form={form} />
                <ImpactField form={form} levels={IMPACT_LEVELS} showDescription={false} />
              </div>
              <div className="grid grid-cols-[170px_minmax(0,1fr)_minmax(0,1fr)] items-start gap-3">
                {yearsField}
                {futureCountField}
                {seedsField}
              </div>
              <ProcessesField form={form} futures={futures} />
              {rulesNote}
            </>
          ) : (
            <>
              <NameField form={form} />
              <div className="grid grid-cols-[160px_minmax(0,1fr)] items-start gap-2.5">
                {yearsField}
                {futureCountField}
              </div>
              {seedsField}
              <ProcessesField form={form} futures={futures} />
              <div className="grid grid-cols-2 gap-2.5">
                <MoneyFields form={form} />
              </div>
              <ImpactField form={form} levels={IMPACT_LEVELS} showDescription />
              {rulesNote}
            </>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
