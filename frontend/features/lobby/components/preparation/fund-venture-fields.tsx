import { Controller, useWatch, type UseFormReturn } from "react-hook-form";
import { InfoHint } from "@/shared/components/info-hint";
import { Field, FieldDescription, FieldError, FieldLabel, FieldTitle } from "@/shared/components/ui/field";
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/shared/components/ui/input-group";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group";
import { useFundLeverageRules } from "@/shared/hooks/queries/useFundLeverageRules";
import { displayRatePercent } from "@/shared/lib/financial-independence";
import { feeToPoints, managementPerMonth } from "@/shared/lib/fund-fees";
import { incomeReachText, RISK_TYPE_LABEL } from "@/shared/lib/fund-risk";
import { displayDecimal, displayMoney, displayPercent } from "@/shared/lib/utils/display";
import { FIRST_QUOTA_PRICE } from "@/shared/lib/venture-capital";
import type { BotTicker, FundRiskType, Preparations, SimulationSettings } from "@/types";
import { nameOwners, rivalFunds, type FundForm } from "../../lib/fund-preparation";
import { cleanPercent, fieldToPoints } from "../../lib/percent-field";
import { tickerHint } from "../../lib/venture-preparation";
import { VentureCapitalField } from "./venture-capital-field";
import { VentureIdentityFields } from "./venture-identity-fields";

/** O patrimônio do exemplo da taxa de administração. */
const EXAMPLE_NET_WORTH = 100_000;

type FundVentureFieldsProps = {
  form: UseFormReturn<FundForm>;
  preparations: Preparations;
  assets: BotTicker[];
  nickname: string;
  rules: SimulationSettings["simulation"];
  /** O capital em reais que vale nesta sala */
  capital: number;
};

/** Nome, sigla, capital, as duas taxas e o tipo de risco da gestora. */
export function FundVentureFields({ form, preparations, assets, nickname, rules, capital }: FundVentureFieldsProps) {
  const draft = useWatch({ control: form.control });
  const name = draft.name ?? "";
  const letters = draft.letters ?? "";
  const nameClash = nameOwners(name, rivalFunds(preparations, nickname));

  // A taxa acima do teto da sala entra no teto
  const managementCap = feeToPoints(rules.fund_max_management_fee);
  const performanceCap = feeToPoints(rules.fund_max_performance_fee);
  const managementPoints = fieldToPoints(draft.management ?? "") || 0;
  const performancePoints = fieldToPoints(draft.performance ?? "") || 0;
  const monthly = managementPerMonth(EXAMPLE_NET_WORTH, Math.min(managementPoints, managementCap));
  const performanceApplied = Math.min(performancePoints, performanceCap);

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
                kind="fund"
                name={field.value}
                onName={field.onChange}
                nameError={
                  fieldState.error?.message ??
                  (nameClash.length > 0
                    ? `“${name.trim()}”: ${nameClash.join(" e ")} preparou uma gestora com o mesmo nome.`
                    : undefined)
                }
                letters={lettersField.value}
                onLetters={lettersField.onChange}
                hint={tickerHint(letters, "fund", preparations, nickname, assets)}
              />
            )}
          />
        )}
      />

      {/* Capital: na aquisição hostil quem entra na gestora é a carteira inteira */}
      {rules.game_type !== "FUND_TAKEOVER" && (
        <Controller
          control={form.control}
          name="capital"
          render={({ field, fieldState }) => (
            <VentureCapitalField
              id="prep-fund-capital"
              value={field.value}
              onChange={field.onChange}
              error={fieldState.error?.message}
              capital={capital}
              description={
                capital === 0 && fieldToPoints(field.value) > 0
                  ? `Não chega a uma cota, que custa ${displayMoney(FIRST_QUOTA_PRICE)}: a gestora nasce vazia.`
                  : `Pode ser zero. O que você puser vira cotas suas, a ${displayMoney(FIRST_QUOTA_PRICE)} cada.`
              }
            />
          )}
        />
      )}

      <div className="grid grid-cols-2 items-start gap-4">
        <Controller
          control={form.control}
          name="management"
          render={({ field, fieldState }) => (
            <FeeField
              id="prep-fund-management"
              label="Taxa de administração"
              value={field.value}
              onChange={field.onChange}
              error={fieldState.error?.message}
              explanation="Uma parte do patrimônio da gestora que vai para você todo mês, ganhe ou perca."
              over={
                managementPoints > managementCap
                  ? `Acima do teto desta sala: a gestora nasce com ${displayRatePercent(rules.fund_max_management_fee)} ao ano.`
                  : null
              }
              hint={`Ao ano, até ${displayRatePercent(rules.fund_max_management_fee)} nesta sala. Com R$ 100 mil na gestora, ${displayMoney(monthly)} por mês para você.`}
            />
          )}
        />
        <Controller
          control={form.control}
          name="performance"
          render={({ field, fieldState }) => (
            <FeeField
              id="prep-fund-performance"
              label="Taxa de performance"
              value={field.value}
              onChange={field.onChange}
              error={fieldState.error?.message}
              explanation={`A cota de R$ 100 foi a R$ 110 e o CDI, a taxa que os bancos pagam entre si, foi a R$ 104: dos R$ 6 a mais, ${displayDecimal(performanceApplied)}% (${displayMoney((6 * performanceApplied) / 100)}) ficam com você.`}
              over={
                performancePoints > performanceCap
                  ? `Acima do teto desta sala: a gestora nasce com ${displayRatePercent(rules.fund_max_performance_fee)}.`
                  : null
              }
              hint={`Até ${displayRatePercent(rules.fund_max_performance_fee)} nesta sala, só sobre o que passar do CDI.`}
            />
          )}
        />
      </div>

      <Controller
        control={form.control}
        name="risk_type"
        render={({ field }) => <RiskTypeField value={field.value} onChange={field.onChange} />}
      />
    </>
  );
}

type FeeFieldProps = {
  id: string;
  label: string;
  value: string;
  onChange: (value: string) => void;
  error: string | undefined;
  explanation: string;
  /** O aviso de que a sala ajusta a taxa; nulo quando ela vale como está */
  over: string | null;
  hint: string;
};

function FeeField({ id, label, value, onChange, error, explanation, over, hint }: FeeFieldProps) {
  return (
    <Field data-invalid={!!error}>
      <div className="flex items-center gap-1">
        <FieldLabel htmlFor={id}>{label}</FieldLabel>
        <InfoHint label={`Como funciona a ${label.toLowerCase()}`}>{explanation}</InfoHint>
      </div>
      <InputGroup size="lg">
        <InputGroupInput
          id={id}
          numeric
          inputMode="decimal"
          autoComplete="off"
          value={value}
          aria-invalid={!!error}
          onChange={(event) => onChange(cleanPercent(event.target.value))}
        />
        <InputGroupAddon align="inline-end">
          <InputGroupText>%</InputGroupText>
        </InputGroupAddon>
      </InputGroup>
      {error ? <FieldError errors={[{ message: error }]} /> : <FieldDescription>{hint}</FieldDescription>}
      {over && <span className="text-xs font-medium text-warning">{over}</span>}
    </Field>
  );
}

/** O tipo de risco num seletor, com o que o escolhido deixa a gestora fazer. */
function RiskTypeField({ value, onChange }: { value: FundRiskType; onChange: (value: FundRiskType) => void }) {
  const { data: leverage } = useFundLeverageRules();
  if (leverage === undefined) return <Skeleton className="h-16 w-full" />;
  const chosen = leverage.types.find((type) => type.risk_type === value);

  return (
    <Field>
      <FieldTitle>Tipo de risco</FieldTitle>
      <ToggleGroup
        variant="segmented"
        aria-label="Tipo de risco"
        value={[value]}
        onValueChange={(values) => values[0] && onChange(values[0] as FundRiskType)}
      >
        {leverage.types.map(({ risk_type }) => (
          <ToggleGroupItem key={risk_type} value={risk_type}>
            {RISK_TYPE_LABEL[risk_type]}
          </ToggleGroupItem>
        ))}
      </ToggleGroup>
      {chosen && (
        <FieldDescription>
          Até {displayPercent(chosen.limit, 0)} do patrimônio pode ficar preso em venda a descoberto e compra com
          margem. {incomeReachText(chosen.income_reach)}.
        </FieldDescription>
      )}
    </Field>
  );
}
