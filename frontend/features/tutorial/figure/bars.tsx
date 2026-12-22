import { candleColor } from "@/shared/lib/pattern-geometry";
import { cn } from "@/shared/lib/utils";
import { useElementSize } from "./use-element-size";

interface BarMark {
  /** Índice da barra. */
  x: number;
  label: string;
  lit: boolean;
}

const RIGHT = 16;

/**
 * Barras do volume que preenchem o espaço do pai: uma por pregão, verde no dia de alta e vermelha no de
 * baixa, aparecendo da esquerda para a direita conforme `reveal`. O eixo bate com o do `Lines` de mesmo `left`.
 */
export function Bars({
  values,
  up,
  max,
  ticks,
  formatY,
  reveal,
  lit,
  marks = [],
  left = 56,
}: {
  values: readonly number[];
  /** Se o pregão de cada barra foi de alta. */
  up: readonly boolean[];
  max: number;
  ticks: readonly number[];
  formatY: (value: number) => string;
  /** Até onde as barras já apareceram, de 0 a 1 do eixo. */
  reveal: number;
  /** As barras acesas; as outras ficam ao fundo. Sem ela, todas acesas. */
  lit?: ((index: number) => boolean) | undefined;
  marks?: readonly BarMark[];
  left?: number;
}) {
  const [setBox, { width, height }] = useElementSize<HTMLDivElement>();
  const top = marks.length > 0 ? 18 : 6;
  const bottom = 10;
  const plotW = Math.max(width - left - RIGHT, 0);
  const plotH = Math.max(height - top - bottom, 0);
  const measured = width > 0 && height > 0;
  const points = values.length;
  const x = (index: number) => left + (index / (points - 1)) * plotW;
  const y = (value: number) => top + (1 - value / max) * plotH;
  const barW = Math.max((plotW / points) * 0.7, 1);
  const shown = Math.round(reveal * (points - 1));

  return (
    <div ref={setBox} className="relative h-full min-h-0 w-full flex-1">
      {measured && (
        <svg viewBox={`0 0 ${width} ${height}`} className="absolute inset-0 size-full overflow-visible" role="img">
          {/* Grade e escala */}
          {ticks.map((tick) => (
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

          {/* Barras */}
          {values.map((value, index) => (
            <rect
              key={index}
              x={x(index) - barW / 2}
              y={y(value)}
              width={barW}
              height={Math.max(y(0) - y(value), 0)}
              fill={candleColor(up[index] ?? true)}
              className={cn(
                "transition-opacity duration-300 motion-reduce:transition-none",
                index > shown && "opacity-0",
                index <= shown && lit && !lit(index) && "opacity-30",
              )}
            />
          ))}

          {/* Rótulos */}
          {marks.map((mark) => (
            <text
              key={mark.label}
              x={x(mark.x)}
              y={y(values[mark.x] ?? 0) - 6}
              textAnchor={mark.x > (points - 1) * 0.8 ? "end" : "middle"}
              strokeWidth={4}
              paintOrder="stroke"
              className={cn(
                "fill-foreground stroke-background font-mono text-xs font-semibold transition-opacity duration-300 motion-reduce:transition-none",
                !mark.lit && "opacity-0",
              )}
            >
              {mark.label}
            </text>
          ))}
        </svg>
      )}
    </div>
  );
}
