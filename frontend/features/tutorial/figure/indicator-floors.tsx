import { ChartGrid, DayPill } from "./signal-chart";
import { clamp, lerp } from "./scene-math";
import { inView, type ChartScale } from "./signal-scale";
import { SvgText } from "./svg-text";

// O painel de um indicador, embaixo do preço: a grade, as faixas e o sinal que sobe dele

/** A grade de um painel: as linhas de referência dele, o nome no canto e, no de baixo, os dias. */
export function PanelGrid({
  panel,
  lastDay,
  pills = [],
  name,
  levels,
  days = true,
}: {
  panel: ChartScale;
  lastDay: number;
  pills?: readonly number[];
  name: string;
  levels: readonly number[];
  days?: boolean;
}) {
  const { box, cam } = panel;

  return (
    <g>
      <ChartGrid
        scale={panel}
        lastDay={lastDay}
        pills={pills}
        ticks={levels.filter((level) => level >= cam.y0 && level <= cam.y1)}
        days={days}
      />
      <SvgText kind="strong" halo x={box.left + 2} y={box.top - 7}>
        {name}
      </SvgText>
    </g>
  );
}

/** A faixa do painel acima ou abaixo de `level`, verde no lado da compra e vermelha no da venda. */
export function PanelZone({
  panel,
  level,
  side,
  tone,
  opacity = 1,
}: {
  panel: ChartScale;
  level: number;
  side: "above" | "below";
  tone: "buy" | "sell";
  opacity?: number;
}) {
  if (opacity <= 0) return null;
  const { left, right, top, bottom } = panel.box;
  const edge = clamp(panel.Y(level), top, bottom);

  return (
    <rect
      x={left}
      y={side === "below" ? edge : top}
      width={right - left}
      height={side === "below" ? bottom - edge : edge - top}
      className={tone === "buy" ? "fill-success-soft" : "fill-destructive-soft"}
      opacity={opacity}
    />
  );
}

/** O sinal nasce no painel e sobe: o ponto no valor do indicador e o tracejado que vai, pelo dia, até o preço. */
export function SignalRise({
  price,
  panel,
  day,
  level,
  value,
  progress,
  foot = panel.box.bottom,
  labelled = true,
}: {
  price: ChartScale;
  panel: ChartScale;
  day: number;
  level: number;
  value: number;
  progress: number;
  foot?: number;
  labelled?: boolean;
}) {
  if (progress <= 0 || !inView(price, day, value)) return null;
  const x = price.X(day);
  const from = panel.Y(level);

  return (
    <g>
      <line
        x1={x}
        x2={x}
        y1={from}
        y2={lerp(from, price.Y(value) + 8, progress)}
        className="stroke-foreground"
        strokeWidth={1.3}
        strokeDasharray="3 3"
      />
      <circle cx={x} cy={from} r={4.5} className="fill-foreground stroke-card" strokeWidth={1.5} />
      {labelled ? <DayPill x={x} y={foot + 4} day={day} /> : null}
    </g>
  );
}
