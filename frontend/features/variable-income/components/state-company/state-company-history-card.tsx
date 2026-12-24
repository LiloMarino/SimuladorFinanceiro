import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Button } from "@/shared/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { Empty, EmptyContent, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";
import { Skeleton } from "@/shared/components/ui/skeleton";
import { CHART_TICK } from "@/shared/lib/chart-text";
import { displayMoney, displayMonthYear, displayNumber } from "@/shared/lib/utils/display";
import type { StatePricePoint } from "@/types";
import { useStateCompanyHistory } from "../../hooks/queries/useStateCompanyHistory";
import { yearTicks } from "../../lib/state-company";

const toNumber = (value: string | null) => (value === null ? null : Number(value));

type Point = { month: string; price: number | null; fairValue: number | null };

/** O preço no fim de cada mês contra o valor justo, em reais por ação. */
function HistoryChart({ points }: { points: StatePricePoint[] }) {
  const rows: Point[] = points.map((item) => ({
    month: item.month,
    price: toNumber(item.price),
    fairValue: toNumber(item.fair_value),
  }));

  return (
    <div className="grid gap-2">
      <ResponsiveContainer width="100%" height={220}>
        <LineChart data={rows} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
          <CartesianGrid vertical={false} stroke="var(--border)" />
          <XAxis
            dataKey="month"
            ticks={yearTicks(rows.map((row) => row.month))}
            tickFormatter={(month: string) => month.slice(0, 4)}
            interval={0}
            tick={CHART_TICK}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            domain={["auto", "auto"]}
            tick={CHART_TICK}
            axisLine={false}
            tickLine={false}
            width={44}
            tickFormatter={(value: number) => displayNumber(value, 0)}
          />
          <Tooltip
            cursor={{ stroke: "var(--foreground)", strokeOpacity: 0.4 }}
            content={({ active, payload }) => {
              const row = payload[0]?.payload as Point | undefined;
              if (!active || !row) return null;
              return (
                <div className="grid gap-0.5 rounded-lg border bg-popover px-2.5 py-1.5 text-xs shadow-md">
                  <span className="text-muted-foreground">{displayMonthYear(row.month)}</span>
                  <span className="font-mono font-semibold">
                    Preço: {row.price === null ? "sem negócio" : displayMoney(row.price)}
                  </span>
                  <span className="font-mono text-muted-foreground">
                    Valor justo: {row.fairValue === null ? "—" : displayMoney(row.fairValue)}
                  </span>
                </div>
              );
            }}
          />
          <Line
            dataKey="fairValue"
            type="linear"
            stroke="var(--expansion-government)"
            strokeWidth={2}
            strokeDasharray="5 4"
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
        </LineChart>
      </ResponsiveContainer>

      {/* Legenda */}
      <div className="flex flex-wrap gap-4 text-xs text-muted-foreground">
        <span className="inline-flex items-center gap-1.5">
          <i className="w-4 border-t-2 border-chart-1" />
          Preço no fim do mês
        </span>
        <span className="inline-flex items-center gap-1.5">
          <i className="w-4 border-t-2 border-dashed border-expansion-government" />
          Valor justo
        </span>
      </div>
    </div>
  );
}

/** O preço e o valor justo desde a fundação; a linha começa quando há dois meses para ligar. */
export function StateCompanyHistoryCard({ ticker }: { ticker: string }) {
  const { data, error, refetch } = useStateCompanyHistory(ticker);

  if (data && data.length < 2) return null;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Preço e valor justo, desde a fundação</CardTitle>
        <CardDescription>
          Com o preço abaixo da linha tracejada, a ação está barata pelo lucro que se espera dela.
        </CardDescription>
      </CardHeader>
      <CardContent>
        {data ? (
          <HistoryChart points={data} />
        ) : error ? (
          <Empty variant="dashed">
            <EmptyHeader>
              <EmptyTitle>Não deu para carregar a história do preço</EmptyTitle>
            </EmptyHeader>
            <EmptyContent>
              <Button variant="outline" size="sm" onClick={() => void refetch()}>
                Tentar de novo
              </Button>
            </EmptyContent>
          </Empty>
        ) : (
          <Skeleton className="h-60" />
        )}
      </CardContent>
    </Card>
  );
}
