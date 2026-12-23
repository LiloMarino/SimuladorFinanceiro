import { easeInOut } from "motion/react";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { clamp, lerp, linear } from "./scene-math";
import { SvgText } from "./svg-text";

/** Largura do caractere da fonte mono e da fonte do texto, em 12 px. */
const CHAR = { mono: 7.3, sans: 6.4 } as const;

/** Rótulo sobre placa própria, centrado ou preso a uma das pontas: linha nenhuma passa por trás das letras. */
export function Plate({
  x,
  y,
  anchor = "middle",
  scale = 1,
  opacity = 1,
  className,
  stroke = "stroke-border",
  children,
}: {
  x: number;
  y: number;
  anchor?: "start" | "middle" | "end";
  scale?: number;
  opacity?: number;
  className?: string;
  stroke?: string;
  children: string;
}) {
  if (opacity <= 0) return null;
  const width = children.length * CHAR.mono + 10;
  const left = anchor === "end" ? x - width : anchor === "middle" ? x - width / 2 : x;
  return (
    <g opacity={opacity} transform={`translate(${left + width / 2},${y - 6}) scale(${scale})`}>
      <rect x={-width / 2} y={-9} width={width} height={18} rx={4} className={cn("fill-card", stroke)} />
      <SvgText kind="value" textAnchor="middle" y={4} className={className}>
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
  kind?: "axis" | "label" | "strong" | "value";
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
  const width = children.length * CHAR.mono + 16;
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
}: {
  x: number;
  width: number;
  from: number;
  to: number;
  className: string;
}) {
  const height = Math.abs(from - to);
  if (height < 0.3) return null;
  const radius = Math.min(3, width / 2, height);
  const sign = to < from ? 1 : -1;
  return (
    <path
      className={className}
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

/** Listras de uma área em falta ou em sobra; o `id` vai em `url(#id)`. */
export function Hatch({ id, tone }: { id: string; tone: "danger" | "success" }) {
  return (
    <defs>
      <pattern id={id} width={6} height={6} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <rect width={6} height={6} className={tone === "danger" ? "fill-destructive-soft" : "fill-success-soft"} />
        <rect width={2.5} height={6} className={tone === "danger" ? "fill-destructive/75" : "fill-success/75"} />
      </pattern>
    </defs>
  );
}
