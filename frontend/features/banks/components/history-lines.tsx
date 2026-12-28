import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceArea,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { SeriesLegend, type SeriesLegendItem } from "@/shared/components/series-legend";
import { CHART_TICK } from "@/shared/lib/chart-text";
import { displayMonthShort, displayMonthSlashYear, displayMonthYear } from "@/shared/lib/utils/display";

type HistoryLine = {
  key: string;
  label: string;
  /** A cor do traço, como valor CSS */
  color: string;
  /** A cor da amostra na legenda */
  swatch: string;
};

type HistoryLinesProps = {
  data: ({ month: string } & Record<string, string | number | null>)[];
  lines: HistoryLine[];
  format: (value: number) => string;
  /** O valor no eixo, mais curto que na dica */
  tick: (value: number) => string;
  /** Marcas horizontais tracejadas, com o nome na legenda */
  marks?: { value: number; label: string; color: string; swatch: string }[];
  /** Faixas de fundo, de `from` até `to` */
  bands?: { from: number; to: number; color: string }[];
};

/** Linhas mês a mês de uma ou mais séries do banco. */
export function HistoryLines({ data, lines, format, tick, marks = [], bands = [] }: HistoryLinesProps) {
  // Até um ano o eixo diz o mês; acima, o mês com o ano
  const short = data.length <= 12;
  const legend: SeriesLegendItem[] = [
    ...lines.map(({ label, swatch }) => ({ label, swatch, line: "solid" as const })),
    ...marks.map(({ label, swatch }) => ({ label, swatch, line: "dashed" as const })),
  ];

  return (
    <div className="grid gap-2">
      <ResponsiveContainer width="100%" height={150}>
        <LineChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
          <CartesianGrid vertical={false} stroke="var(--border)" />
          {bands.map((band) => (
            <ReferenceArea key={band.from} y1={band.from} y2={band.to} fill={band.color} fillOpacity={0.08} />
          ))}
          <XAxis
            dataKey="month"
            tickFormatter={short ? displayMonthShort : displayMonthSlashYear}
            tick={CHART_TICK}
            axisLine={false}
            tickLine={false}
            minTickGap={16}
          />
          <YAxis
            width={72}
            domain={[0, "auto"]}
            tickFormatter={tick}
            tick={CHART_TICK}
            axisLine={false}
            tickLine={false}
          />
          {marks.map((mark) => (
            <ReferenceLine
              key={mark.label}
              y={mark.value}
              ifOverflow="extendDomain"
              stroke={mark.color}
              strokeDasharray="4 4"
            />
          ))}
          <Tooltip
            content={({ active, payload }) => {
              const item = payload[0]?.payload as HistoryLinesProps["data"][number] | undefined;
              if (!active || !item) return null;
              return (
                <div className="grid gap-0.5 rounded-lg border bg-popover px-2.5 py-1.5 text-xs shadow-md">
                  <span className="text-muted-foreground">{displayMonthYear(item.month)}</span>
                  {lines.map((line) => (
                    <span key={line.key} className="font-mono font-semibold">
                      {line.label} {item[line.key] === null ? "—" : format(Number(item[line.key]))}
                    </span>
                  ))}
                </div>
              );
            }}
          />
          {lines.map((line) => (
            <Line
              key={line.key}
              dataKey={line.key}
              stroke={line.color}
              strokeWidth={2}
              dot={data.length === 1}
              isAnimationActive={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
      <SeriesLegend items={legend} />
    </div>
  );
}
