import { useId, type ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { clamp, lerp } from "../figure/scene-math";
import { Bounce } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { inView, signedChange, type ChartScale, type Series, valueAt } from "./signal-scale";

/** A grade dos preços e os dias do eixo. Os dias de `pills` têm placa própria e cedem o lugar do número. */
export function ChartGrid({
  scale,
  lastDay,
  pills,
  compact = false,
}: {
  scale: ChartScale;
  lastDay: number;
  pills: readonly number[];
  compact?: boolean;
}) {
  const { box, cam, X, Y } = scale;
  const span = cam.y1 - cam.y0;
  const step = span > 9 ? 5 : span > 4.5 ? 2 : 1;
  const first = Math.ceil(cam.y0 / step) * step;
  const prices = Array.from({ length: Math.floor((cam.y1 - first) / step) + 1 }, (_, i) => first + i * step).filter(
    (value) => Y(value) > box.top - 2,
  );
  const dayStep = cam.x1 - cam.x0 > 14 ? 5 : 1;
  const start = Math.max(1, Math.ceil(cam.x0));
  const days = Array.from(
    { length: Math.max(0, Math.floor(Math.min(lastDay, cam.x1)) - start + 1) },
    (_, i) => start + i,
  ).filter(
    (day) =>
      (day % dayStep === 0 || (day === 1 && !compact)) &&
      X(day) >= box.left - 1 &&
      !pills.some((pill) => Math.abs(X(pill) - X(day)) < 20),
  );

  return (
    <g>
      {prices.map((value) => (
        <g key={value}>
          <line x1={box.left} x2={box.right} y1={Y(value)} y2={Y(value)} className="stroke-border" />
          <SvgText x={box.left - 7} y={Y(value) + 4} textAnchor="end">
            {value}
          </SvgText>
        </g>
      ))}
      <line x1={box.left} x2={box.right} y1={box.bottom} y2={box.bottom} className="stroke-input" />
      {days.map((day) => (
        <SvgText key={day} x={X(day)} y={box.bottom + 17} textAnchor="middle">
          {day}
        </SvgText>
      ))}
    </g>
  );
}

/** Corta nas bordas do gráfico o que a câmera deixou de fora. */
export function PlotClip({ scale, children }: { scale: ChartScale; children: ReactNode }) {
  const id = useId();
  const { left, right, top, bottom } = scale.box;

  return (
    <>
      <defs>
        <clipPath id={id}>
          <rect x={left - 2} y={top - 20} width={right - left + 8} height={bottom - top + 20} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>{children}</g>
    </>
  );
}

/** A linha da série do dia `from` ao dia `to`, que pode parar entre dois pregões. */
export function SeriesLine({
  scale,
  values,
  from = 1,
  to,
  width = 2.4,
  className,
}: {
  scale: ChartScale;
  values: Series;
  from?: number;
  to: number;
  width?: number;
  className: string;
}) {
  const points: [number, number][] = [];
  for (let day = Math.max(from, 1); day <= Math.floor(to); day++) {
    const value = values[day - 1];
    if (value != null) points.push([day, value]);
  }
  if (to % 1 && to > from) {
    const value = valueAt(values, to);
    if (value !== null) points.push([to, value]);
  }
  if (points.length < 2) return null;

  return (
    <path
      d={`M${points.map(([day, value]) => `${scale.X(day).toFixed(1)},${scale.Y(value).toFixed(1)}`).join("L")}`}
      className={cn("fill-none", className)}
      strokeWidth={width}
      strokeLinejoin="round"
      strokeLinecap="round"
    />
  );
}

/** O dia citado: a linha do preço até o eixo, que desce com `progress`, e o número do dia numa placa escura. */
export function DayDrop({
  scale,
  day,
  value,
  progress = 1,
  compact = false,
  opacity = 1,
}: {
  scale: ChartScale;
  day: number;
  value: number;
  progress?: number;
  compact?: boolean;
  opacity?: number;
}) {
  if (opacity <= 0 || !inView(scale, day, value)) return null;
  const x = scale.X(day);
  const from = scale.Y(value) + 6;
  const { bottom } = scale.box;
  const width = compact ? 17 : 24;

  return (
    <g opacity={opacity}>
      <line
        x1={x}
        x2={x}
        y1={from}
        y2={lerp(from, bottom, progress)}
        className="stroke-foreground"
        strokeWidth={1.3}
        strokeDasharray="3 3"
      />
      {progress >= 1 ? (
        <>
          <rect x={x - width / 2} y={bottom + 4} width={width} height={18} rx={5} className="fill-foreground" />
          <SvgText className="fill-background font-semibold" x={x} y={bottom + 17} textAnchor="middle">
            {day}
          </SvgText>
        </>
      ) : null}
    </g>
  );
}

/** O sinal no preço do dia: compra é a seta para cima no círculo cheio; venda, a seta para baixo no vazado. */
export function SignalMark({
  scale,
  day,
  value,
  side,
  size = 1,
}: {
  scale: ChartScale;
  day: number;
  value: number;
  side: "buy" | "sell";
  size?: number;
}) {
  if (size <= 0 || !inView(scale, day, value)) return null;
  const buy = side === "buy";

  return (
    <g transform={`translate(${scale.X(day)},${scale.Y(value)}) scale(${size})`}>
      <circle r={8} className={cn("stroke-foreground", buy ? "fill-foreground" : "fill-card")} strokeWidth={2} />
      <path
        d={buy ? "M0 4V-4M-3.2 -1L0 -4.2L3.2 -1" : "M0 -4V4M-3.2 1L0 4.2L3.2 1"}
        className={cn("fill-none", buy ? "stroke-background" : "stroke-foreground")}
        strokeWidth={1.9}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </g>
  );
}

/** O resultado de um trecho: a variação em destaque, verde no ganho e vermelha na perda, e a conta embaixo. */
export function StretchResult({
  x,
  y,
  change,
  note,
  scale,
  opacity,
}: {
  x: number;
  y: number;
  change: number;
  note: string;
  scale: number;
  opacity: number;
}) {
  if (opacity <= 0) return null;

  return (
    <g opacity={clamp(opacity)}>
      <Bounce x={x} y={y} scale={scale} kind="total" className={change < 0 ? "fill-destructive" : "fill-success"}>
        {signedChange(change)}
      </Bounce>
      <SvgText kind="label" x={x} y={y + 21} textAnchor="middle">
        {note}
      </SvgText>
    </g>
  );
}
