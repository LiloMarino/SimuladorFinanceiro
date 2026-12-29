import { Controller, useWatch, type UseFormReturn } from "react-hook-form";
import { Field, FieldDescription, FieldTitle } from "@/shared/components/ui/field";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { SECTOR_ORDER, SECTORS } from "@/shared/lib/company-sectors";
import type { BotTicker, Preparations } from "@/types";
import { tickerHint, type CapitalForm, type CapitalKind } from "../../lib/venture-preparation";
import { VentureCapitalField } from "./venture-capital-field";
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
          <VentureCapitalField
            id={`prep-${kind}-capital`}
            value={field.value}
            onChange={field.onChange}
            error={fieldState.error?.message}
            capital={capital}
            description="O mínimo é metade. O que você puser vira o caixa do negócio."
          />
        )}
      />
    </>
  );
}
