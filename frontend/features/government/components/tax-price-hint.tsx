import { InfoHint } from "@/shared/components/info-hint";
import type { TaxPrice } from "../lib/government-metrics";

type TaxPriceHintProps = { label: string; price: TaxPrice };

/** O que o imposto cobra, com um exemplo e como ler. */
export function TaxPriceHint({ label, price }: TaxPriceHintProps) {
  return (
    <InfoHint label={`O que ${label} cobra`} topic="taxes-spending">
      <div className="space-y-1 text-left">
        <p>{price.definition}</p>
        <p>{price.example}</p>
        <p>{price.reading}</p>
      </div>
    </InfoHint>
  );
}
