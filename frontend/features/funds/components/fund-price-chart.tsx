import { Area, CartesianGrid, ComposedChart, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { FundSection } from "@/shared/components/fund-section";
import { SeriesLegend } from "@/shared/components/series-legend";
import { CHART_TICK } from "@/shared/lib/chart-text";
import { MARKET_PRICE } from "@/shared/lib/fund-metrics";
import { cn } from "@/shared/lib/utils";
import {
  displayMoney,
  displayNumber,
  displayShortDate,
  displayShortMonthYear,
  parseLocalDate,
} from "@/shared/lib/utils/display";
import type { ClosedFund, FundDetails } from "@/types";

/** O preço de ranking fica 30% acima ou abaixo do patrimônio por cota. */
const RANKING_BAND_FRACTION = 0.3;

type Row = {
  time: number;
  day: string;
  price: number | null;
  nav: number;
  ranking: number | null;
  band: [number, number];
};

function toRows(series: FundDetails["series"]): Row[] {
  return series.map((point) => {
    const nav = Number(point.nav);
    return {
      time: parseLocalDate(point.day).getTime(),
      day: point.day,
      price: point.close === null ? null : Number(point.close),
      nav,
      ranking: point.ranking_price === null ? null : Number(point.ranking_price),
      band: [nav * (1 - RANKING_BAND_FRACTION), nav * (1 + RANKING_BAND_FRACTION)],
    };
  });
}

function LegendDot({ color, label }: { color: string; label: string }) {
  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-muted-foreground">
      <span className={cn("size-2.5 rounded-full", color)} />
      {label}
    </span>
  );
}

type PriceChartProps = {
  rows: Row[];
  /** Com o preço de ranking e a faixa dele */
  ranking?: boolean;
};

/** O preço no mercado e o patrimônio por cota, dia a dia. */
function PriceChart({ rows, ranking = false }: PriceChartProps) {
  if (rows.length < 2) {
    return (
      <p className="py-10 text-center text-[13px] text-muted-foreground">
        O gráfico aparece depois dos primeiros pregões da gestora.
      </p>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={260}>
      <ComposedChart data={rows} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke="var(--border)" />
        <XAxis
          dataKey="time"
          type="number"
          scale="time"
          domain={["dataMin", "dataMax"]}
          tickFormatter={(time: number) => displayShortMonthYear(new Date(time))}
          tick={CHART_TICK}
          axisLine={false}
          tickLine={false}
        />
        <YAxis
          domain={["auto", "auto"]}
          tickFormatter={(value: number) => displayNumber(value, 0)}
          tick={CHART_TICK}
          axisLine={false}
          tickLine={false}
          width={44}
        />
        <Tooltip
          cursor={{ stroke: "var(--foreground)", strokeOpacity: 0.4 }}
          content={({ active, payload }) => {
            const row = payload[0]?.payload as Row | undefined;
            if (!active || !row) return null;
            return (
              <div className="grid gap-0.5 rounded-lg border bg-popover px-2.5 py-1.5 text-xs shadow-md">
                <span className="text-muted-foreground">{displayShortDate(row.day)}</span>
                <span className="font-mono font-semibold">
                  {MARKET_PRICE.label}: {row.price === null ? "sem negócio" : displayMoney(row.price)}
                </span>
                <span className="font-mono text-muted-foreground">Patrimônio por cota: {displayMoney(row.nav)}</span>
                {ranking && (
                  <span className="font-mono text-muted-foreground">
                    Preço de ranking: {row.ranking === null ? "—" : displayMoney(row.ranking)}
                  </span>
                )}
              </div>
            );
          }}
        />
        {ranking && (
          <Area
            dataKey="band"
            type="linear"
            stroke="none"
            fill="var(--fund)"
            fillOpacity={0.08}
            isAnimationActive={false}
          />
        )}
        <Line
          dataKey="nav"
          type="linear"
          stroke="var(--fund)"
          strokeWidth={2}
          strokeDasharray={ranking ? "0" : "5 4"}
          dot={false}
          isAnimationActive={false}
        />
        {ranking && (
          <Line
            dataKey="ranking"
            type="linear"
            stroke="var(--fund)"
            strokeWidth={1.5}
            strokeDasharray="4 3"
            dot={false}
            connectNulls
            isAnimationActive={false}
          />
        )}
        <Line
          dataKey="price"
          type="linear"
          stroke="var(--chart-1)"
          strokeWidth={2}
          dot={false}
          connectNulls
          isAnimationActive={false}
        />
      </ComposedChart>
    </ResponsiveContainer>
  );
}

function ChartLegend() {
  return (
    <div className="flex flex-wrap gap-4">
      <LegendDot color="bg-chart-1" label="Preço no mercado" />
      <LegendDot color="bg-fund" label="Patrimônio por cota" />
      <LegendDot color="bg-fund/60" label="Preço de ranking" />
      <LegendDot color="bg-fund/10" label="Faixa de ±30%" />
    </div>
  );
}

/** O histórico da cota que saiu do mercado, com os 12 meses até o fim dela. */
export function FundHistoryChart({ series }: { series: ClosedFund["series"] }) {
  return (
    <FundSection title="Histórico da cota">
      <div className="grid gap-4">
        <PriceChart rows={toRows(series)} ranking />
        <ChartLegend />
      </div>
    </FundSection>
  );
}

/** O preço no mercado contra o patrimônio por cota nos últimos 12 meses. */
export function FundNavPriceCard({ fund }: { fund: FundDetails }) {
  const all = toRows(fund.series);
  const last = all.at(-1);
  // Antes do primeiro mês fechado o card fica fora: ainda não há história para comparar
  if (!last || fund.last_report === null) return null;
  const cutoff = parseLocalDate(last.day);
  cutoff.setFullYear(cutoff.getFullYear() - 1);

  return (
    <FundSection
      title="Preço e patrimônio por cota"
      description="Com o preço acima da linha tracejada, quem compra paga mais do que a cota tem de patrimônio."
    >
      <div className="grid gap-4">
        <PriceChart rows={all.filter((row) => row.time >= cutoff.getTime())} />
        <SeriesLegend
          items={[
            { label: "Preço da cota", swatch: "border-chart-1", line: "solid" },
            { label: "Patrimônio por cota", swatch: "border-fund", line: "dashed" },
          ]}
        />
      </div>
    </FundSection>
  );
}
