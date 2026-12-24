import { easeInOut, easeOut } from "motion/react";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { CHAR_WIDTH, clamp, lerp, linear, plateWidth } from "./scene-math";
import { SvgText, type SvgTextKind } from "./svg-text";

/** As cores de uma placa: a neutra, a da cor do fundo, sem borda, as cheias, com o texto claro, e a suave. */
const PLATE_TONES = {
  card: { plate: "fill-card stroke-border", text: "" },
  ground: { plate: "fill-background stroke-transparent", text: "" },
  ink: { plate: "fill-foreground stroke-foreground", text: "fill-background" },
  success: { plate: "fill-success stroke-success", text: "fill-primary-foreground" },
  primary: { plate: "fill-primary stroke-primary", text: "fill-primary-foreground" },
  danger: { plate: "fill-destructive stroke-destructive", text: "fill-primary-foreground" },
  dangerSoft: { plate: "fill-destructive-soft stroke-destructive/30", text: "fill-destructive" },
} as const;

export type PlateTone = keyof typeof PLATE_TONES;

/** Rótulo sobre placa própria, centrado ou preso a uma das pontas: linha nenhuma passa por trás das letras. */
export function Plate({
  x,
  y,
  anchor = "middle",
  scale = 1,
  opacity = 1,
  className,
  stroke,
  tone = "card",
  children,
}: {
  x: number;
  y: number;
  anchor?: "start" | "middle" | "end";
  scale?: number;
  opacity?: number;
  className?: string;
  stroke?: string;
  tone?: PlateTone;
  children: string;
}) {
  if (opacity <= 0) return null;
  const width = plateWidth(children);
  const left = anchor === "end" ? x - width : anchor === "middle" ? x - width / 2 : x;
  return (
    <g opacity={opacity} transform={`translate(${left + width / 2},${y - 6}) scale(${scale})`}>
      <rect x={-width / 2} y={-9} width={width} height={18} rx={4} className={cn(PLATE_TONES[tone].plate, stroke)} />
      <SvgText kind="value" textAnchor="middle" y={4} className={cn(PLATE_TONES[tone].text, className)}>
        {children}
      </SvgText>
    </g>
  );
}

/** Número que repica em torno do próprio ponto. */
export function Bounce({
  x,
  y,
  scale = 1,
  anchor = "middle",
  kind = "value",
  halo = false,
  opacity = 1,
  className,
  children,
}: {
  x: number;
  y: number;
  scale?: number;
  anchor?: "start" | "middle" | "end";
  kind?: SvgTextKind;
  halo?: boolean;
  opacity?: number;
  className?: string;
  children: ReactNode;
}) {
  return (
    <g transform={`translate(${x},${y - 4}) scale(${scale})`} opacity={opacity}>
      <SvgText kind={kind} halo={halo} className={className} textAnchor={anchor} y={4}>
        {children}
      </SvgText>
    </g>
  );
}

/** Moeda com o valor escrito, que vai de um ponto a outro num arco entre `at` e `at + duration`. */
export function Coin({
  t,
  at,
  from,
  to,
  duration = 0.8,
  className = "fill-primary",
  children,
}: {
  t: number;
  at: number;
  from: readonly [number, number];
  to: readonly [number, number];
  duration?: number;
  className?: string;
  children: string;
}) {
  const progress = linear(t, at, duration);
  if (progress <= 0 || progress >= 1) return null;
  const eased = easeInOut(progress);
  const x = lerp(from[0], to[0], eased);
  const y = lerp(from[1], to[1], eased) - Math.sin(Math.PI * eased) * 26;
  const width = children.length * CHAR_WIDTH.mono + 16;
  return (
    <g opacity={clamp(Math.min(progress, 1 - progress) * 8)} transform={`translate(${x},${y})`}>
      <rect x={-width / 2} y={-11} width={width} height={22} rx={11} className={className} />
      <SvgText kind="value" textAnchor="middle" y={4} className="fill-primary-foreground">
        {children}
      </SvgText>
    </g>
  );
}

/** Coluna do zero em `from` até `to`, com a ponta arredondada. */
export function SvgColumn({
  x,
  width,
  from,
  to,
  className,
  fill,
}: {
  x: number;
  width: number;
  from: number;
  to: number;
  className?: string;
  /** Preenchimento por referência, como as listras de `Hatch`. */
  fill?: string | undefined;
}) {
  const height = Math.abs(from - to);
  if (height < 0.3) return null;
  const radius = Math.min(3, width / 2, height);
  const sign = to < from ? 1 : -1;
  return (
    <path
      className={className}
      fill={fill}
      d={`M${x},${from} V${to + sign * radius} Q${x},${to} ${x + radius},${to} H${x + width - radius} Q${x + width},${to} ${x + width},${to + sign * radius} V${from} Z`}
    />
  );
}

/** Retângulo que some sem tamanho: a peça que ainda vai crescer fica fora do desenho. */
export function Block({
  x,
  y,
  width,
  height,
  radius,
  ...rect
}: {
  x: number;
  y: number;
  width: number;
  height: number;
  radius?: number;
  className?: string;
  opacity?: number;
  fill?: string;
}) {
  if (width <= 0 || height <= 0) return null;
  return <rect x={x} y={y} width={width} height={height} rx={radius} {...rect} />;
}

/** Linha horizontal de grade, de referência ou de nível. */
export function Rule({
  from,
  to,
  y,
  className = "stroke-border",
  opacity,
}: {
  from: number;
  to: number;
  y: number;
  className?: string;
  opacity?: number;
}) {
  return <line x1={from} x2={to} y1={y} y2={y} className={className} opacity={opacity} />;
}

const HATCH_TONES = {
  danger: { ground: "fill-destructive-soft", stripe: "fill-destructive/75" },
  success: { ground: "fill-success-soft", stripe: "fill-success/75" },
  study: { ground: "fill-chart-4/10", stripe: "fill-chart-4/45" },
} as const;

/** Listras de uma área em falta, em sobra ou em estudo; o `id` vai em `url(#id)`. */
export function Hatch({ id, tone }: { id: string; tone: keyof typeof HATCH_TONES }) {
  return (
    <defs>
      <pattern id={id} width={6} height={6} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <rect width={6} height={6} className={HATCH_TONES[tone].ground} />
        <rect width={2.5} height={6} className={HATCH_TONES[tone].stripe} />
      </pattern>
    </defs>
  );
}

/** O anel que se abre e some a partir de um ponto, marcando o instante `at`. */
export function Pulse({
  t,
  at,
  x,
  y,
  className = "stroke-foreground",
}: {
  t: number;
  at: number;
  x: number;
  y: number;
  className?: string;
}) {
  const progress = (t - at) / 0.7;
  if (progress < 0 || progress > 1) return null;
  return (
    <circle
      cx={x}
      cy={y}
      r={5 + 15 * easeOut(progress)}
      opacity={1 - progress}
      className={cn("fill-none stroke-2", className)}
    />
  );
}

/**
 * Calendário em tira dentro do SVG: uma casa por mês ou pregão, cheia até `current`, um marcador no ponto em que o
 * tempo está e o número a cada `every` casas.
 */
export function SessionStrip({
  from,
  to,
  y,
  count,
  current,
  every,
}: {
  from: number;
  to: number;
  y: number;
  count: number;
  current: number;
  every: number;
}) {
  const cell = (to - from) / count;
  const marker = from + clamp(current, 0, count) * cell;
  const marks = Array.from({ length: Math.floor(count / every) + 1 }, (_, i) => i * every);
  return (
    <g>
      {Array.from({ length: count }, (_, i) => (
        <g key={i}>
          <Block
            x={from + i * cell + 1}
            y={y}
            width={Math.max(1, cell - 2)}
            height={10}
            radius={2.5}
            className="fill-card stroke-border"
          />
          <Block
            x={from + i * cell + 1}
            y={y}
            width={Math.max(1, cell - 2) * clamp(current - i)}
            height={10}
            radius={2.5}
            className="fill-info-border"
          />
        </g>
      ))}
      {marks.map((mark) => (
        <SvgText
          key={mark}
          textAnchor="middle"
          x={from + mark * cell}
          y={y - 5}
          className={Math.abs(current - mark) < 0.5 ? "fill-foreground font-semibold" : undefined}
        >
          {mark}
        </SvgText>
      ))}
      <line
        x1={marker}
        y1={y - 3}
        x2={marker}
        y2={y + 13}
        strokeLinecap="round"
        className="stroke-foreground stroke-2"
      />
    </g>
  );
}
