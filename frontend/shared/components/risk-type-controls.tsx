import { Field, FieldContent, FieldDescription, FieldLabel, FieldTitle } from "@/shared/components/ui/field";
import { RadioGroup, RadioGroupItem } from "@/shared/components/ui/radio-group";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { useFundLeverageRules } from "@/shared/hooks/queries/useFundLeverageRules";
import { incomeAppealText, RISK_TYPE_LABEL } from "@/shared/lib/fund-risk";
import { displayPercent } from "@/shared/lib/utils/display";
import type { FundRiskType } from "@/types";

type RiskTypeControlsProps = {
  value: FundRiskType;
  onChange: (value: FundRiskType) => void;
  idPrefix: string;
  disabled?: boolean;
};

/** A escolha do tipo de risco da gestora, com o quanto cada um deixa alavancar e o quanto afasta quem busca renda. */
export function RiskTypeControls({ value, onChange, idPrefix, disabled }: RiskTypeControlsProps) {
  const { data: rules } = useFundLeverageRules();
  if (rules === undefined) return <Skeleton className="h-40 w-full" />;

  return (
    <div className="grid gap-3">
      <RadioGroup
        value={value}
        onValueChange={(next) => onChange(next as FundRiskType)}
        disabled={disabled}
        aria-label="Tipo de risco"
      >
        {rules.types.map(({ risk_type, limit, income_appeal }) => (
          <FieldLabel key={risk_type} variant="fund" htmlFor={`${idPrefix}-risk-${risk_type}`}>
            <Field orientation="horizontal">
              <RadioGroupItem variant="fund" value={risk_type} id={`${idPrefix}-risk-${risk_type}`} />
              <FieldContent>
                <FieldTitle>
                  <b className="font-bold">{RISK_TYPE_LABEL[risk_type]}</b>
                </FieldTitle>
                <FieldDescription>
                  Até {displayPercent(limit, 0)} do patrimônio em dinheiro da gestora preso em operações
                </FieldDescription>
                <FieldDescription>{incomeAppealText(income_appeal)}</FieldDescription>
              </FieldContent>
            </Field>
          </FieldLabel>
        ))}
      </RadioGroup>
      <p className="text-xs text-muted-foreground">
        O limite vale para venda a descoberto e compra com margem, que o gestor e os co-gestores só abrem com pelo menos{" "}
        {displayPercent(rules.operators_min_share, 0)} das cotas entre eles.
      </p>
      <p className="text-xs text-muted-foreground">
        Quem busca renda são os investidores e os bots que querem um rendimento estável. Agradar menos a eles faz a
        gestora vender menos cotas nas emissões, e os bots desse perfil pagam menos pela cota.
      </p>
    </div>
  );
}
