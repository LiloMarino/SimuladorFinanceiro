import { Badge } from "@/shared/components/ui/badge";
import { RadioGroup, RadioGroupItem } from "@/shared/components/ui/radio-group";
import { FieldLabel, Field, FieldContent, FieldDescription, FieldTitle } from "@/shared/components/ui/field";
import { displayMoney, displayPercent } from "@/shared/lib/utils/display";
import type { LoanQuote } from "@/types";

const HOUSE = "house";

type LenderOptionsProps = {
  offers: LoanQuote["offers"];
  /** O banco escolhido; nulo no crédito comum */
  selected: number | null;
  onSelect: (bankId: number | null) => void;
};

/** As ofertas lado a lado: o crédito comum e o de cada banco da sala, com o custo deste pedido. */
export function LenderOptions({ offers, selected, onSelect }: LenderOptionsProps) {
  return (
    <div className="grid gap-2">
      <span id="loan-lender" className="text-sm font-medium">
        Quem empresta
      </span>
      <RadioGroup
        aria-labelledby="loan-lender"
        className="grid-cols-[repeat(auto-fill,minmax(190px,1fr))]"
        value={selected === null ? HOUSE : String(selected)}
        onValueChange={(value) => onSelect(value === HOUSE ? null : Number(value))}
      >
        {offers.map((offer) => {
          const value = offer.bank_id === null ? HOUSE : String(offer.bank_id);
          // Sem limite nenhum a oferta está fechada para esta conta
          const closed = Number(offer.max_amount) <= 0;
          return (
            <FieldLabel key={value} htmlFor={`loan-lender-${value}`}>
              <Field orientation="horizontal" data-disabled={closed || undefined}>
                <FieldContent>
                  <FieldTitle>
                    {offer.lender ?? "Crédito comum"}
                    {offer.cheapest && (
                      <Badge variant="success" size="tag">
                        Mais barata
                      </Badge>
                    )}
                  </FieldTitle>
                  <span className="font-mono text-sm font-semibold">{displayPercent(offer.annual_rate)} ao ano</span>
                  {!closed && (
                    <>
                      <FieldDescription>Você devolve {displayMoney(offer.total_paid)}</FieldDescription>
                      <FieldDescription>Até {displayMoney(offer.max_amount)}</FieldDescription>
                    </>
                  )}
                  {offer.unavailable && <span className="text-xs font-medium text-warning">{offer.unavailable}</span>}
                </FieldContent>
                <RadioGroupItem id={`loan-lender-${value}`} value={value} disabled={closed} />
              </Field>
            </FieldLabel>
          );
        })}
      </RadioGroup>
    </div>
  );
}
