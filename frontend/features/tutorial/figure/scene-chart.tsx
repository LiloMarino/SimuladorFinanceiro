import { candleColor } from "@/shared/lib/pattern-geometry";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { CHAR_WIDTH, clamp, type PriceScale } from "./scene-math";
import { SvgText } from "./svg-text";

// Peças do gráfico de preço desenhado quadro a quadro dentro do SVG de uma cena

/** Uma linha por preço, com o valor à esquerda da caixa. */
export function PriceGrid({ scale, ticks }: { scale: PriceScale; ticks: readonly number[] }) {
  const { x, w } = scale.box;
  return (
    <>
      {ticks.map((tick) => (
        <g key={tick}>
          <line x1={x} x2={x + w} y1={scale.y(tick)} y2={scale.y(tick)} className="stroke-border" />
          <SvgText textAnchor="end" x={x - 6} y={scale.y(tick) + 4}>
            {displayMoneyWhole(tick)}
          </SvgText>
        </g>
      ))}
    </>
  );
}

/** Uma linha de preço que atravessa o gráfico. */
export function PriceLevel({
  scale,
  price,
  opacity = 1,
  className,
  width = 2,
  dash,
}: {
  scale: PriceScale;
  price: number;
  opacity?: number;
  className: string;
  width?: number;
  dash?: string;
}) {
  return (
    <line
      x1={scale.box.x}
      x2={scale.box.x + scale.box.w}
      y1={scale.y(price)}
      y2={scale.y(price)}
      strokeWidth={width}
      strokeDasharray={dash}
      opacity={opacity}
      className={className}
    />
  );
}

/** A vela do pregão na posição `at`, no formato [abertura, máxima, mínima, fechamento]. */
export function SceneCandle({
  scale,
  at,
  candle: [open, high, low, close],
  opacity = 1,
  maxWidth = 16,
  color = candleColor(close >= open),
}: {
  scale: Pick<PriceScale, "x" | "y" | "slot">;
  at: number;
  candle: readonly [number, number, number, number];
  opacity?: number;
  maxWidth?: number;
  color?: string;
}) {
  if (opacity <= 0) return null;
  const width = Math.min(maxWidth, scale.slot * 0.62);
  return (
    <g opacity={opacity} stroke={color} fill={color}>
      <line x1={scale.x(at)} x2={scale.x(at)} y1={scale.y(high)} y2={scale.y(low)} strokeWidth={1.5} />
      <rect
        x={scale.x(at) - width / 2}
        y={scale.y(Math.max(open, close))}
        width={width}
        height={Math.max(2, scale.y(Math.min(open, close)) - scale.y(Math.max(open, close)))}
        rx={1.5}
        stroke="none"
      />
    </g>
  );
}

/** A linha dos preços a partir da posição `from`, com os `progress` primeiros trechos já desenhados. */
export function ScenePath({
  scale,
  values,
  from = 0,
  progress,
  className = "stroke-foreground",
  dash,
  width = 2.5,
}: {
  scale: PriceScale;
  values: readonly number[];
  from?: number;
  progress: number;
  className?: string;
  dash?: string;
  width?: number;
}) {
  const drawn = clamp(progress, 0, values.length - 1);
  if (drawn <= 0) return null;
  const whole = Math.floor(drawn);
  const points = values.slice(0, whole + 1).map((value, index) => [scale.x(from + index), scale.y(value)] as const);
  if (drawn > whole) {
    const last = values[whole]!;
    const head = last + (values[whole + 1]! - last) * (drawn - whole);
    points.push([scale.x(from + drawn), scale.y(head)]);
  }
  return (
    <polyline
      points={points.map(([x, y]) => `${x},${y}`).join(" ")}
      fill="none"
      strokeWidth={width}
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeDasharray={dash}
      className={className}
    />
  );
}

/** Ponto com aro branco, que marca um preço. */
export function SceneDot({
  x,
  y,
  scale = 1,
  r = 6,
  className,
}: {
  x: number;
  y: number;
  scale?: number;
  r?: number;
  className: string;
}) {
  if (scale <= 0) return null;
  return <circle cx={x} cy={y} r={r * scale} strokeWidth={2} className={cn("stroke-card", className)} />;
}

const PILL_TONES = {
  good: { pill: "fill-success-soft stroke-success/30", text: "fill-success" },
  bad: { pill: "fill-destructive-soft stroke-destructive/30", text: "fill-destructive" },
  info: { pill: "fill-info-soft stroke-info-border", text: "fill-info" },
  plain: { pill: "fill-card stroke-input", text: "fill-foreground" },
  dark: { pill: "fill-foreground stroke-foreground", text: "fill-background" },
  split: { pill: "fill-split-soft stroke-split/30", text: "fill-split" },
} as const;

export type PillTone = keyof typeof PILL_TONES;

/** Etiqueta arredondada com texto corrido, centrada ou presa a uma das pontas. */
export function ScenePill({
  x,
  y,
  tone,
  scale = 1,
  anchor = "middle",
  size = 12.5,
  opacity = 1,
  children,
}: {
  x: number;
  y: number;
  tone: PillTone;
  scale?: number;
  anchor?: "start" | "middle" | "end";
  size?: number;
  opacity?: number;
  children: string;
}) {
  if (scale <= 0 || opacity <= 0) return null;
  const width = (children.length * CHAR_WIDTH.sans * size) / 12 + 16;
  const height = size + 11;
  const left = anchor === "middle" ? -width / 2 : anchor === "end" ? -width : 0;
  return (
    <g transform={`translate(${x},${y}) scale(${scale})`} opacity={opacity}>
      <rect x={left} y={-height / 2} width={width} height={height} rx={height / 2} className={PILL_TONES[tone].pill} />
      <text
        x={left + width / 2}
        y={size * 0.35}
        textAnchor="middle"
        style={{ fontSize: size }}
        className={cn("font-semibold", PILL_TONES[tone].text)}
      >
        {children}
      </text>
    </g>
  );
}
