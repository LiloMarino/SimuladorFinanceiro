import { Field, FieldContent, FieldDescription, FieldLabel, FieldTitle } from "@/shared/components/ui/field";
import { RadioGroup, RadioGroupItem } from "@/shared/components/ui/radio-group";
import { displayMoney, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import type { CompanySector, CompanySectorInfo } from "@/types";
import { SECTOR_ORDER, SECTORS } from "@/shared/lib/company-sectors";

type SectorPickerProps = {
  sectors: CompanySectorInfo[];
  value: CompanySector | null;
  onChange: (sector: CompanySector) => void;
};

/** Como a procura do setor está hoje, contra a normal. */
function demandNote(factor: string) {
  const value = Number(factor);
  if (Math.abs(value - 1) < 0.005) return "procura normal";
  return `procura ${value > 1 ? "acima" : "abaixo"} do normal (${displayPercent(value, 0)})`;
}

/** Os quatro setores, cada um com o que mexe com a venda, como está hoje e quanto custa a fábrica. */
export function SectorPicker({ sectors, value, onChange }: SectorPickerProps) {
  const bySector = new Map(sectors.map((sector) => [sector.sector, sector]));

  return (
    <RadioGroup
      value={value ?? ""}
      onValueChange={(next) => onChange(next as CompanySector)}
      aria-label="Setor da empresa"
      className="sm:grid-cols-2"
    >
      {SECTOR_ORDER.map((key) => {
        const info = SECTORS[key];
        const today = bySector.get(key);
        return (
          <FieldLabel key={key} variant="company" htmlFor={`company-sector-${key}`}>
            <Field orientation="horizontal">
              <RadioGroupItem variant="company" value={key} id={`company-sector-${key}`} disabled={!today} />
              <FieldContent>
                <FieldTitle>
                  <b className="font-bold">{info.label}</b>
                </FieldTitle>
                <FieldDescription>{info.moves}</FieldDescription>
                {today && (
                  <span className="mt-1 grid gap-0.5 text-xs font-normal text-muted-foreground">
                    <span>
                      Hoje: {info.driverInline} em {info.formatDriver(today.driver_value)},{" "}
                      {demandNote(today.demand_factor)}.
                    </span>
                    <span>
                      Preço médio {displayMoney(today.average_price)}. Fábrica por {displayMoney(today.factory_cost)},
                      faz {displayNumber(today.factory_capacity, 0)} unidades por mês.
                    </span>
                    <span>Imposto sobre o lucro: {displayPercent(today.tax_rate, 1, { trim: true })}.</span>
                  </span>
                )}
              </FieldContent>
            </Field>
          </FieldLabel>
        );
      })}
    </RadioGroup>
  );
}
