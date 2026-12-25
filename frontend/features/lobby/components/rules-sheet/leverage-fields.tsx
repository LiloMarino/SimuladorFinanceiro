import { Controller, type UseFormReturn } from "react-hook-form";
import {
  Field,
  FieldContent,
  FieldDescription,
  FieldError,
  FieldLabel,
  FieldLegend,
  FieldSet,
  FieldTitle,
} from "@/shared/components/ui/field";
import { InfoHint } from "@/shared/components/info-hint";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { Switch } from "@/shared/components/ui/switch";
import type { SimulationFormValues } from "../../lib/simulation-form";

type LeverageFieldsProps = {
  form: UseFormReturn<SimulationFormValues>;
  readOnly: boolean;
};

type RateFieldProps = LeverageFieldsProps & {
  name: "shortRentalRate" | "lendingIncomeRate" | "marginSpread";
  label: string;
  unit: string;
  hint: { label: string; text: string };
  description: string;
};

function RateField({ form, readOnly, name, label, unit, hint, description }: RateFieldProps) {
  return (
    <Controller
      control={form.control}
      name={name}
      render={({ field, fieldState }) => (
        <Field data-invalid={fieldState.invalid}>
          <FieldLabel htmlFor={`rules-${name}`}>
            {label}
            <InfoHint label={hint.label}>{hint.text}</InfoHint>
          </FieldLabel>
          <InputGroup>
            <InputGroupInput
              {...field}
              id={`rules-${name}`}
              inputMode="decimal"
              numeric
              disabled={readOnly}
              aria-invalid={fieldState.invalid}
              onChange={(e) => field.onChange(e.target.value.replace(/[^\d,]/g, ""))}
            />
            <InputGroupAddon align="inline-end">
              <InputGroupText>{unit}</InputGroupText>
            </InputGroupAddon>
          </InputGroup>
          <FieldDescription>{description}</FieldDescription>
          <FieldError errors={[fieldState.error]} />
        </Field>
      )}
    />
  );
}

/** As três taxas das operações alavancadas (aluguel do vendido, ganho de quem empresta e acréscimo da margem) e a chave das opções e dos futuros. */
export function LeverageFields({ form, readOnly }: LeverageFieldsProps) {
  return (
    <FieldSet disabled={readOnly}>
      <FieldLegend variant="caption">Alavancagem · venda a descoberto e compra com margem</FieldLegend>
      <div className="grid gap-3.5">
        <RateField
          form={form}
          readOnly={readOnly}
          name="shortRentalRate"
          label="Aluguel da venda a descoberto"
          unit="% ao ano"
          hint={{
            label: "O que é o aluguel da venda a descoberto",
            text: "É o que quem vende a descoberto paga por ano sobre o valor vendido, descontado por pregão. Ex.: 3% ao ano sobre R$ 10.000 vendidos custam cerca de R$ 25 em 21 pregões.",
          }}
          description="Sobre o valor vendido, por pregão que passar."
        />
        <RateField
          form={form}
          readOnly={readOnly}
          name="lendingIncomeRate"
          label="Ganho de quem empresta"
          unit="% ao ano"
          hint={{
            label: "O que é o ganho de quem empresta",
            text: "É o que recebe por ano quem empresta as ações de uma posição, sobre o valor das ações emprestadas. Fica no máximo no aluguel pago pelo vendido. Ex.: 1% ao ano sobre R$ 10.000 rendem cerca de R$ 8 em 21 pregões.",
          }}
          description="No máximo o aluguel que o vendido paga."
        />
        <RateField
          form={form}
          readOnly={readOnly}
          name="marginSpread"
          label="Acréscimo da compra com margem"
          unit="pontos ao ano"
          hint={{
            label: "O que é o acréscimo da compra com margem",
            text: "É o que se soma à Selic do dia no juro do empréstimo da compra com margem. Ex.: com a Selic a 10% e acréscimo de 4 pontos, o empréstimo custa 14% ao ano.",
          }}
          description="Somado à Selic do dia, por pregão que passar."
        />

        {/* Opções e futuros */}
        <Controller
          control={form.control}
          name="derivativesEnabled"
          render={({ field }) => (
            <FieldLabel htmlFor="rules-derivatives">
              <Field orientation="horizontal">
                <FieldContent>
                  <FieldTitle>Opções e futuros</FieldTitle>
                  <FieldDescription>
                    Libera opções na página de cada ação e contratos futuros da bolsa e do dólar.
                  </FieldDescription>
                </FieldContent>
                <Switch
                  id="rules-derivatives"
                  checked={field.value}
                  onCheckedChange={field.onChange}
                  disabled={readOnly}
                />
              </Field>
            </FieldLabel>
          )}
        />
      </div>
    </FieldSet>
  );
}
