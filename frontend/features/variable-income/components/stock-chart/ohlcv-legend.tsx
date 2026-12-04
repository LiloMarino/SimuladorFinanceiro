import { displayCompactNumber, displayMoney } from "@/shared/lib/utils/display";
import type { StockCandle } from "@/types";

type OhlcvLegendProps = {
  /** O pregão sob a mira; sem mira, o último */
  candle: StockCandle | undefined;
};

/** Abertura, máxima, mínima, fechamento e volume do pregão apontado, na cor da alta ou da queda do dia. */
export function OhlcvLegend({ candle }: OhlcvLegendProps) {
  if (!candle) return null;
  const color = candle.close >= candle.open ? "var(--candle-up)" : "var(--candle-down)";
  const items: [string, string][] = [
    ["Abertura", displayMoney(candle.open)],
    ["Máxima", displayMoney(candle.high)],
    ["Mínima", displayMoney(candle.low)],
    ["Fechamento", displayMoney(candle.close)],
    ["Volume", displayCompactNumber(candle.volume)],
  ];

  return (
    <dl className="flex flex-wrap gap-x-3 gap-y-0.5 text-xs">
      {items.map(([name, value]) => (
        <div key={name} className="flex gap-1">
          <dt className="text-muted-foreground">{name}</dt>
          <dd className="font-mono tabular-nums" style={{ color }}>
            {value}
          </dd>
        </div>
      ))}
    </dl>
  );
}
