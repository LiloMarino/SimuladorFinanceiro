import { candleColor } from "@/shared/lib/pattern-geometry";
import { cn } from "@/shared/lib/utils";
import { useElementSize } from "./use-element-size";

interface DrawnCandle {
  open: number;
  high: number;
  low: number;
  close: number;
}

interface CandleNote {
  /** Índice da vela. */
  x: number;
  /** O preço onde o rótulo se apoia. */
  value: number;
  label: string;
  lit: boolean;
  below?: boolean;
}

const RIGHT = 16;

/** Velas que preenchem o espaço do pai, aparecendo uma a uma até `shown`; as de `lit` ficam acesas. */
export function Candles({
  candles,
  shown,
  lit,
  yMin,
  yMax,
  yTicks,
  formatY,
  notes = [],
  left = 56,
}: {
  candles: readonly DrawnCandle[];
  /** Quantas velas já apareceram. */
  shown: number;
  /** As velas acesas; as outras ficam ao fundo. Sem ela, todas acesas. */
  lit?: ((index: number) => boolean) | undefined;
  yMin: number;
  yMax: number;
  yTicks: readonly number[];
  formatY: (value: number) => string;
  notes?: readonly CandleNote[];
  left?: number;
}) {
  const [setBox, { width, height }] = useElementSize<HTMLDivElement>();
  const top = 18;
  const bottom = 18;
  const plotW = Math.max(width - left - RIGHT, 0);
  const plotH = Math.max(height - top - bottom, 0);
  const measured = width > 0 && height > 0;
  const slot = plotW / candles.length;
  const x = (index: number) => left + slot * (index + 0.5);
  const y = (value: number) => top + (1 - (value - yMin) / (yMax - yMin)) * plotH;
  const bodyW = Math.min(slot * 0.6, 22);

  return (
    <div ref={setBox} className="relative h-full min-h-0 w-full flex-1">
      {measured && (
        <svg viewBox={`0 0 ${width} ${height}`} className="absolute inset-0 size-full overflow-visible" role="img">
          {/* Grade e escala */}
          {yTicks.map((tick) => (
            <g key={tick}>
              <line x1={left} x2={left + plotW} y1={y(tick)} y2={y(tick)} className="stroke-border" />
              <text
                x={left - 8}
                y={y(tick)}
                textAnchor="end"
                dominantBaseline="middle"
                className="fill-muted-foreground font-mono text-xs"
              >
                {formatY(tick)}
              </text>
            </g>
          ))}

          {/* Velas */}
          {candles.map((candle, index) => {
            const bullish = candle.close >= candle.open;
            const bodyTop = y(Math.max(candle.open, candle.close));
            const bodyBottom = y(Math.min(candle.open, candle.close));
            return (
              <g
                key={index}
                stroke={candleColor(bullish)}
                fill={candleColor(bullish)}
                className={cn(
                  "transition-opacity duration-300 motion-reduce:transition-none",
                  index >= shown && "opacity-0",
                  index < shown && lit && !lit(index) && "opacity-30",
                )}
              >
                <line x1={x(index)} x2={x(index)} y1={y(candle.high)} y2={y(candle.low)} strokeWidth={1.8} />
                <rect
                  x={x(index) - bodyW / 2}
                  y={bodyTop}
                  width={bodyW}
                  height={Math.max(bodyBottom - bodyTop, 1.5)}
                  rx={1.5}
                />
              </g>
            );
          })}

          {/* Rótulos */}
          {notes.map((note) => (
            <text
              key={note.label}
              x={x(note.x)}
              y={note.below ? y(note.value) + 16 : y(note.value) - 8}
              textAnchor="middle"
              strokeWidth={4}
              paintOrder="stroke"
              className={cn(
                "fill-foreground stroke-background font-mono text-xs font-semibold transition-opacity duration-300 motion-reduce:transition-none",
                !note.lit && "opacity-0",
              )}
            >
              {note.label}
            </text>
          ))}
        </svg>
      )}
    </div>
  );
}
