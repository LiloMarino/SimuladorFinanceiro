import { Controller, useWatch, type UseFormReturn } from "react-hook-form";
import { Field, FieldDescription, FieldError, FieldLabel, FieldTitle } from "@/shared/components/ui/field";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { SECTOR_ORDER, SECTORS } from "@/shared/lib/company-sectors";
import { displayMoney } from "@/shared/lib/utils/display";
import type { BotTicker, Preparations } from "@/types";
import { cleanPercent } from "../../lib/percent-field";
import { tickerHint, type CapitalForm, type CapitalKind } from "../../lib/venture-preparation";
import { VentureIdentityFields } from "./venture-identity-fields";

type CapitalVentureFieldsProps = {
  kind: CapitalKind;
  form: UseFormReturn<CapitalForm>;
  preparations: Preparations;
  assets: BotTicker[];
  nickname: string;
  /** O capital em reais que vale nesta sala */
  capital: number;
};

/** Nome, sigla, setor (só a empresa) e capital do banco ou da empresa. */
export function CapitalVentureFields({
  kind,
  form,
  preparations,
  assets,
  nickname,
  capital,
}: CapitalVentureFieldsProps) {
  const draft = useWatch({ control: form.control });
  const letters = draft.letters ?? "";

  return (
    <>
      <Controller
        control={form.control}
        name="name"
        render={({ field, fieldState }) => (
          <Controller
            control={form.control}
            name="letters"
            render={({ field: lettersField }) => (
              <VentureIdentityFields
                kind={kind}
                name={field.value}
                onName={field.onChange}
                nameError={fieldState.error?.message}
                letters={lettersField.value}
                onLetters={lettersField.onChange}
                hint={tickerHint(letters, kind, preparations, nickname, assets)}
              />
            )}
          />
        )}
      />

      {kind === "company" && (
        <Controller
          control={form.control}
          name="sector"
          render={({ field }) => (
            <Field>
              <FieldTitle>Setor</FieldTitle>
              <ToggleGroup
                variant="ballot"
                aria-label="Setor da empresa"
                value={[field.value]}
                onValueChange={(values) => values[0] && field.onChange(values[0])}
              >
                {SECTOR_ORDER.map((sector) => (
                  <ToggleGroupItem key={sector} value={sector}>
                    {SECTORS[sector].label}
                  </ToggleGroupItem>
                ))}
              </ToggleGroup>
              <FieldDescription>{SECTORS[field.value].moves}</FieldDescription>
            </Field>
          )}
        />
      )}

      <Controller
        control={form.control}
        name="capital"
        render={({ field, fieldState }) => (
          <Field data-invalid={fieldState.invalid}>
            <FieldLabel htmlFor={`prep-${kind}-capital`}>Capital</FieldLabel>
            <div className="flex flex-wrap items-center gap-2.5">
              <InputGroup size="lg" className="w-24">
                <InputGroupInput
                  id={`prep-${kind}-capital`}
                  numeric
                  inputMode="decimal"
                  autoComplete="off"
                  value={field.value}
                  aria-invalid={fieldState.invalid}
                  onChange={(event) => field.onChange(cleanPercent(event.target.value))}
                />
                <InputGroupAddon align="inline-end">
                  <InputGroupText>%</InputGroupText>
                </InputGroupAddon>
              </InputGroup>
              <span className="text-[13px] text-muted-foreground">
                do caixa inicial: nesta sala,{" "}
                <b className="font-mono font-semibold text-foreground">{displayMoney(capital)}</b>
              </span>
            </div>
            {fieldState.error ? (
              <FieldError errors={[fieldState.error]} />
            ) : (
              <FieldDescription>O mínimo é metade. O que você puser vira o caixa do negócio.</FieldDescription>
            )}
          </Field>
        )}
      />
    </>
  );
}
