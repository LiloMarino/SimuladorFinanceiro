import { displayCompactNumber, displayMoney, displaySignedPercent } from "@/shared/lib/utils/display";
import { cn } from "@/shared/lib/utils";
import type { StockCandle } from "@/types";
import { closeChange, type CloseChange } from "../../lib/chart-legend";
import { displayCrosshairDay } from "./chart-helpers";

const CHANGE_TONE: Record<CloseChange["tone"], string> = {
  up: "text-(--candle-up)",
  down: "text-(--candle-down)",
  flat: "text-muted-foreground",
};

type CandleLegendProps = {
  /** O pregão sob a mira; sem mira, o último */
  candle: StockCandle;
  /** O pregão antes dele, de onde vem a variação do fechamento */
  previous: StockCandle | undefined;
};

/** O dia, a abertura, a máxima, a mínima, o fechamento com a variação e o volume do pregão apontado; só a variação leva cor. */
export function CandleLegend({ candle, previous }: CandleLegendProps) {
  const change = closeChange(candle.close, previous?.close);
  const items: [string, string][] = [
    ["Abertura", displayMoney(candle.open)],
    ["Máxima", displayMoney(candle.high)],
    ["Mínima", displayMoney(candle.low)],
  ];

  return (
    <dl className="flex shrink-0 items-baseline gap-3 text-xs whitespace-nowrap">
      <dt className="sr-only">Dia</dt>
      <dd className="min-w-20 font-semibold">{displayCrosshairDay(candle.price_date.slice(0, 10))}</dd>
      {items.map(([name, value]) => (
        <div key={name} className="flex gap-1">
          <dt className="text-muted-foreground">{name}</dt>
          <dd className="font-mono tabular-nums">{value}</dd>
        </div>
      ))}
      <div className="flex gap-1">
        <dt className="text-muted-foreground">Fechamento</dt>
        <dd className="font-mono tabular-nums">{displayMoney(candle.close)}</dd>
        {change && (
          <dd className={cn("font-mono tabular-nums", CHANGE_TONE[change.tone])}>
            {displaySignedPercent(change.share)}
          </dd>
        )}
      </div>
      <div className="flex gap-1">
        <dt className="text-muted-foreground">Volume</dt>
        <dd className="font-mono tabular-nums">{displayCompactNumber(candle.volume)}</dd>
      </div>
    </dl>
  );
}
