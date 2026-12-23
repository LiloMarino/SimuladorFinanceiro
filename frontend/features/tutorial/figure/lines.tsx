import { useId } from "react";
import { cn } from "@/shared/lib/utils";
import { LINE_TONES, type LineTone } from "./tones";
import { useElementSize } from "./use-element-size";

interface LineSeries {
  id: string;
  /** Um valor por ponto do eixo; `null` onde a série ainda não existe. */
  values: readonly (number | null)[];
  tone: LineTone;
  /** Até onde o traço já foi desenhado, de 0 a 1 do eixo. */
  reveal: number;
  dashed?: boolean;
  /** Apagada, a linha fica ao fundo enquanto outra está em cena. */
  lit?: boolean;
}

interface LineRef {
  value: number;
  label: string;
  lit: boolean;
  /** Hachura a zona de um lado da linha: a faixa de preço em que a regra dispara. */
  hatch?: "below" | "above";
  /** Cor do traço e do rótulo; por padrão, a de alerta. */
  tone?: LineTone;
}

interface LineMark {
  /** Identidade do ponto quando o rótulo muda com ele em cena. */
  id?: string;
  /** Índice do ponto no eixo. */
  x: number;
  value: number;
  label: string;
  lit: boolean;
  /** Lado do ponto em que o rótulo se apoia; por padrão ele se ajusta à posição do ponto no eixo. */
  anchor?: "start" | "middle" | "end" | undefined;
  /** Quanto o rótulo sobe acima do ponto, em px do desenho. */
  lift?: number | undefined;
  /** O rótulo fica abaixo do ponto, livre de uma referência que passe logo acima. */
  below?: boolean | undefined;
}

const RIGHT = 16;

/** Gráfico de linhas que preenche o espaço do pai (a altura vem do pai, que é flex ou tem altura própria) e só desenha depois da primeira medida: eixo, escala e uma linha por série, desenhada da esquerda para a direita conforme `reveal`. */
export function Lines({
  series,
  points,
  xLabels,
  yMin,
  yMax,
  yTicks,
  formatY,
  refs = [],
  marks = [],
  left = 56,
  cursor,
}: {
  series: readonly LineSeries[];
  /** Quantos pontos tem o eixo. */
  points: number;
  xLabels?: readonly string[];
  yMin: number;
  yMax: number;
  yTicks: readonly number[];
  formatY: (value: number) => string;
  refs?: readonly LineRef[];
  marks?: readonly LineMark[];
  /** Espaço da escala à esquerda. */
  left?: number;
  /** Traço vertical sobre um ponto do eixo (índice, inteiro ou não): o valor em leitura. */
  cursor?: number | undefined;
}) {
  const id = useId().replace(/:/g, "");
  const [setBox, { width, height }] = useElementSize<HTMLDivElement>();
  const top = marks.length > 0 || refs.length > 0 ? 16 : 6;
  const bottom = xLabels ? 28 : 10;
  const plotW = Math.max(width - left - RIGHT, 0);
  const plotH = Math.max(height - top - bottom, 0);
  const measured = width > 0 && height > 0;
  const x = (index: number) => left + (index / (points - 1)) * plotW;
  const y = (value: number) => top + (1 - (value - yMin) / (yMax - yMin)) * plotH;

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
          {xLabels?.map((label, index) => (
            <text
              key={label}
              x={x(index)}
              y={height - 8}
              textAnchor="middle"
              className="fill-muted-foreground font-mono text-xs"
            >
              {label}
            </text>
          ))}

          {/* Referências */}
          <defs>
            <pattern
              id={`${id}-hatch`}
              width={8}
              height={8}
              patternUnits="userSpaceOnUse"
              patternTransform="rotate(45)"
            >
              <line x1={0} y1={0} x2={0} y2={8} strokeWidth={2} className="stroke-destructive/30" />
            </pattern>
          </defs>
          {refs.map((ref) => (
            <g
              key={ref.label}
              className={cn("transition-opacity duration-300 motion-reduce:transition-none", !ref.lit && "opacity-0")}
            >
              {ref.hatch && (
                <rect
                  x={left}
                  width={Math.max(plotW, 0)}
                  y={ref.hatch === "below" ? y(ref.value) : y(yMax)}
                  height={Math.max(ref.hatch === "below" ? y(yMin) - y(ref.value) : y(ref.value) - y(yMax), 0)}
                  fill={`url(#${id}-hatch)`}
                />
              )}
              <line
                x1={left}
                x2={left + plotW}
                y1={y(ref.value)}
                y2={y(ref.value)}
                strokeDasharray="5 4"
                strokeWidth={1.6}
                className={LINE_TONES[ref.tone ?? "danger"].stroke}
              />
              <text
                x={left + 8}
                y={y(ref.value) - 6}
                textAnchor="start"
                className={cn("font-mono text-xs font-semibold", LINE_TONES[ref.tone ?? "danger"].fill)}
              >
                {ref.label}
              </text>
            </g>
          ))}

          {/* Séries */}
          {series.map((item) => {
            const drawn = item.values.flatMap((value, index) => (value === null ? [] : [`${x(index)} ${y(value)}`]));
            return (
              <g
                key={item.id}
                clipPath={`url(#${id}-${item.id})`}
                className={cn(
                  "transition-opacity duration-300 motion-reduce:transition-none",
                  item.lit === false && "opacity-30",
                )}
              >
                <clipPath id={`${id}-${item.id}`}>
                  <rect
                    x={0}
                    y={0}
                    height={height}
                    className="transition-[width] duration-1000 ease-out motion-reduce:transition-none"
                    style={{ width: left + item.reveal * plotW + 2 }}
                  />
                </clipPath>
                <polyline
                  points={drawn.join(" ")}
                  fill="none"
                  strokeWidth={2.2}
                  strokeLinejoin="round"
                  strokeLinecap="round"
                  strokeDasharray={item.dashed ? "6 5" : undefined}
                  className={LINE_TONES[item.tone].stroke}
                />
              </g>
            );
          })}

          {cursor !== undefined && (
            <line
              x1={x(cursor)}
              x2={x(cursor)}
              y1={top}
              y2={top + plotH}
              strokeWidth={1.5}
              className="stroke-foreground"
            />
          )}

          {/* Pontos em destaque */}
          {marks.map((mark) => (
            <g
              key={mark.id ?? mark.label}
              className={cn("transition-opacity duration-300 motion-reduce:transition-none", !mark.lit && "opacity-0")}
            >
              <circle
                cx={x(mark.x)}
                cy={y(mark.value)}
                r={5.5}
                strokeWidth={2.2}
                className="fill-background stroke-foreground"
              />
              <text
                x={x(mark.x)}
                y={mark.below ? y(mark.value) + 22 : y(mark.value) - (mark.lift ?? 12)}
                textAnchor={
                  mark.anchor ??
                  (mark.x > (points - 1) * 0.8 ? "end" : mark.x < (points - 1) * 0.1 ? "start" : "middle")
                }
                strokeWidth={4}
                paintOrder="stroke"
                className="fill-foreground stroke-background font-mono text-xs font-semibold"
              >
                {mark.label}
              </text>
            </g>
          ))}
        </svg>
      )}
    </div>
  );
}
