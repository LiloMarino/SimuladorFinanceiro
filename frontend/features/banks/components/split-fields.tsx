import { displayQuantity } from "@/shared/lib/utils/display";
import { splitReason, splitTotal, type Split } from "../lib/bank-split";
import { PercentField } from "./percent-field";

type SplitFieldsProps = {
  id: string;
  title: string;
  /** Como a divisão é chamada no motivo: "por nota" */
  name: string;
  split: Split;
  labels?: Record<string, string>;
  onChange: (split: Split) => void;
  disabled: boolean;
  className: string;
};

/** As partes de uma divisão do crédito novo, com a soma à vista. */
export function SplitFields({ id, title, name, split, labels, onChange, disabled, className }: SplitFieldsProps) {
  const reason = splitReason(split, name);

  return (
    <fieldset className="grid gap-2">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <legend className="text-[13px] font-semibold">{title}</legend>
        <span
          className={`font-mono text-xs font-semibold ${reason === null ? "text-success" : "text-destructive"}`}
          data-testid={`${id}-total`}
        >
          Soma {displayQuantity(String(splitTotal(split)))}%
        </span>
      </div>
      <div className={className}>
        {Object.entries(split).map(([key, value]) => (
          <PercentField
            key={key}
            id={`${id}-${key}`}
            label={labels?.[key] ?? key}
            value={value}
            disabled={disabled}
            onChange={(next) => onChange({ ...split, [key]: next })}
          />
        ))}
      </div>
    </fieldset>
  );
}
