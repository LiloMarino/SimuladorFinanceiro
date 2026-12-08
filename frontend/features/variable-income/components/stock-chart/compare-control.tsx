import { useMemo } from "react";
import { OptionSelect, type SelectOption } from "@/shared/components/option-select";
import { useBotTickers } from "@/shared/hooks/queries/useBotTickers";
import { tickerOption } from "@/shared/lib/strategy-params";
import { IBOVESPA_TARGET } from "../../lib/chart-compare";

const NONE = "__none__";

type CompareControlProps = {
  ticker: string;
  /** O ativo ou o Ibovespa comparado; `null` sem comparação */
  target: string | null;
  onChange: (target: string | null) => void;
  failed: boolean;
  size?: "field" | "field-sm";
};

/** Escolhe com o que o preço é comparado: outro ativo ou o Ibovespa. */
export function CompareControl({ ticker, target, onChange, failed, size = "field" }: CompareControlProps) {
  const { data: tickers } = useBotTickers();
  const options = useMemo<SelectOption[]>(
    () => [
      { value: NONE, label: "Sem comparação", triggerLabel: "Nenhuma" },
      { value: IBOVESPA_TARGET, label: "Ibovespa", description: "Índice da bolsa" },
      ...(tickers ?? [])
        .filter((option) => option.ticker !== ticker)
        .map((option) => ({ ...tickerOption(option), group: "Ações" })),
    ],
    [tickers, ticker],
  );

  return (
    <div className="flex items-center gap-2">
      <OptionSelect
        aria-label="Comparar com"
        prefix="Comparar com"
        size={size}
        options={options}
        value={target ?? NONE}
        onChange={(value) => onChange(value === NONE ? null : value)}
        searchPlaceholder="Buscar ação por código ou nome"
      />
      {failed && <span className="text-xs text-destructive">Não deu para carregar a comparação.</span>}
    </div>
  );
}
