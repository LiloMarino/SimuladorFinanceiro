import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { CHART_TICK } from "@/shared/lib/chart-text";
import {
  displayMoney,
  displayMonthShort,
  displayMonthYear,
  displayNumber,
  displayShortMonthYear,
} from "@/shared/lib/utils/display";
import type { FundReturns } from "@/types";

type Points = NonNullable<FundReturns["twelve_months"]>["points"];

/** Quanto R$ 100 valem mês a mês na gestora e no CDI. */
export function FundReturnChart({ points, height }: { points: Points; height: number }) {
  const rows = points.map((point) => ({ day: point.day, fund: Number(point.fund), cdi: Number(point.cdi) }));

  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={rows} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke="var(--border)" />
        <XAxis
          dataKey="day"
          // Acima de um ano o mês sozinho se repete, e o eixo escreve o ano junto
          tickFormatter={rows.length > 13 ? displayShortMonthYear : displayMonthShort}
          tick={CHART_TICK}
          axisLine={false}
          tickLine={false}
          minTickGap={16}
        />
        <YAxis
          domain={["auto", "auto"]}
          tickFormatter={(value: number) => displayNumber(value, 0)}
          tick={CHART_TICK}
          axisLine={false}
          tickLine={false}
          width={40}
        />
        <Tooltip
          cursor={{ stroke: "var(--foreground)", strokeOpacity: 0.4 }}
          content={({ active, payload }) => {
            const row = payload[0]?.payload as (typeof rows)[number] | undefined;
            if (!active || !row) return null;
            return (
              <div className="grid gap-0.5 rounded-lg border bg-popover px-2.5 py-1.5 text-xs shadow-md">
                <span className="text-muted-foreground">{displayMonthYear(row.day)}</span>
                <span className="font-mono font-semibold">Gestora {displayMoney(row.fund)}</span>
                <span className="font-mono text-muted-foreground">CDI {displayMoney(row.cdi)}</span>
              </div>
            );
          }}
        />
        <Line
          dataKey="cdi"
          type="linear"
          stroke="var(--chart-9)"
          strokeWidth={2}
          strokeDasharray="5 4"
          dot={false}
          isAnimationActive={false}
        />
        <Line
          dataKey="fund"
          type="linear"
          stroke="var(--fund)"
          strokeWidth={2.5}
          dot={false}
          isAnimationActive={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
