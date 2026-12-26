import { Area, CartesianGrid, ComposedChart, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { FundSection } from "@/shared/components/fund-section";
import { KeyValueRow } from "@/shared/components/key-value-row";
import { MetricLabel } from "@/shared/components/metric-hint";
import { SeriesLegend, type SeriesLegendItem } from "@/shared/components/series-legend";
import { CHART_TICK } from "@/shared/lib/chart-text";
import { MARKET_PRICE, NAV_PER_QUOTA, RANKING_PRICE } from "@/shared/lib/fund-metrics";
import {
  displayMoney,
  displayNumber,
  displayShortDate,
  displayShortMonthYear,
  parseLocalDate,
} from "@/shared/lib/utils/display";
import type { ClosedFund, FundDetails } from "@/types";

/** O preço no ranking fica até 30% acima ou abaixo do patrimônio por cota. */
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

/** O preço no mercado, o patrimônio por cota e o preço no ranking com a faixa dele, dia a dia. */
function PriceChart({ rows }: { rows: Row[] }) {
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
                <span className="font-mono text-muted-foreground">
                  {NAV_PER_QUOTA.label}: {displayMoney(row.nav)}
                </span>
                <span className="font-mono text-muted-foreground">
                  {RANKING_PRICE.label}: {row.ranking === null ? "—" : displayMoney(row.ranking)}
                </span>
              </div>
            );
          }}
        />
        <Area
          dataKey="band"
          type="linear"
          stroke="none"
          fill="var(--fund)"
          fillOpacity={0.08}
          isAnimationActive={false}
        />
        <Line
          dataKey="nav"
          type="linear"
          stroke="var(--fund)"
          strokeWidth={2}
          strokeDasharray="5 4"
          dot={false}
          isAnimationActive={false}
        />
        <Line
          dataKey="ranking"
          type="linear"
          stroke="var(--chart-5)"
          strokeWidth={1.5}
          dot={false}
          connectNulls
          isAnimationActive={false}
        />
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

const PRICE_LEGEND: SeriesLegendItem[] = [
  { label: MARKET_PRICE.label, swatch: "border-chart-1", line: "solid" },
  { label: NAV_PER_QUOTA.label, swatch: "border-fund", line: "dashed" },
  { label: RANKING_PRICE.label, swatch: "border-chart-5", line: "solid" },
  { label: "Faixa do ranking (±30% do patrimônio)", swatch: "bg-fund/15" },
];

/** O histórico da cota que saiu do mercado, com os 12 meses até o fim dela. */
export function FundHistoryChart({ series }: { series: ClosedFund["series"] }) {
  return (
    <FundSection title="Histórico da cota">
      <div className="grid gap-4">
        <PriceChart rows={toRows(series)} />
        <SeriesLegend items={PRICE_LEGEND} />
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
      description="Com o preço no mercado acima da linha tracejada, quem compra paga mais do que a cota tem de patrimônio."
    >
      <div className="grid gap-4">
        <KeyValueRow
          label={<MetricLabel metric={RANKING_PRICE} />}
          note={RANKING_PRICE.description}
          value={fund.ranking_price === null ? "—" : displayMoney(fund.ranking_price)}
        />
        <PriceChart rows={all.filter((row) => row.time >= cutoff.getTime())} />
        <SeriesLegend items={PRICE_LEGEND} />
      </div>
    </FundSection>
  );
}
