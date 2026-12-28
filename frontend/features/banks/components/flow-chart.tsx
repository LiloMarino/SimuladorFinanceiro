import {
  Bar,
  BarChart,
  CartesianGrid,
  Rectangle,
  type RectangleProps,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { SeriesLegend } from "@/shared/components/series-legend";
import { CHART_TICK } from "@/shared/lib/chart-text";
import {
  displayMoney,
  displayMonthShort,
  displayMonthSlashYear,
  displayMonthYear,
  displayNumber,
} from "@/shared/lib/utils/display";

export type MonthFlow = {
  month: string;
  raised: number;
  withdrawn: number;
  /** O mês que ainda corre */
  open: boolean;
};

/** A barra de um mês, clara enquanto ele corre. */
function MonthBar(props: RectangleProps & { payload?: MonthFlow }) {
  return <Rectangle {...props} radius={3} fillOpacity={props.payload?.open ? 0.4 : 1} />;
}

/** O que entrou de quem aplicou, para cima, e o que saiu, para baixo, mês a mês. */
export function FlowChart({ flows }: { flows: MonthFlow[] }) {
  const data = flows.map((flow) => ({ ...flow, out: -flow.withdrawn }));
  const short = data.length <= 12;

  return (
    <div className="grid gap-2">
      <ResponsiveContainer width="100%" height={180}>
        <BarChart data={data} stackOffset="sign" margin={{ top: 8, right: 0, left: 0, bottom: 0 }}>
          <CartesianGrid vertical={false} stroke="var(--border)" />
          <XAxis
            dataKey="month"
            tickFormatter={short ? displayMonthShort : displayMonthSlashYear}
            tick={CHART_TICK}
            axisLine={false}
            tickLine={false}
            minTickGap={16}
          />
          <YAxis
            width={52}
            tickFormatter={(value: number) => displayNumber(value / 1000, 0)}
            tick={CHART_TICK}
            axisLine={false}
            tickLine={false}
          />
          <ReferenceLine y={0} stroke="var(--input)" />
          <Tooltip
            cursor={{ fill: "var(--muted)", fillOpacity: 0.6 }}
            content={({ active, payload }) => {
              const flow = payload[0]?.payload as MonthFlow | undefined;
              if (!active || !flow) return null;
              return (
                <div className="grid gap-0.5 rounded-lg border bg-popover px-2.5 py-1.5 text-xs shadow-md">
                  <span className="text-muted-foreground">
                    {displayMonthYear(flow.month)}
                    {flow.open && " (até agora)"}
                  </span>
                  <span className="font-mono font-semibold">Entrou {displayMoney(flow.raised)}</span>
                  <span className="font-mono font-semibold">Saiu {displayMoney(flow.withdrawn)}</span>
                </div>
              );
            }}
          />
          <Bar
            dataKey="raised"
            stackId="month"
            fill="var(--chart-1)"
            maxBarSize={28}
            shape={MonthBar}
            isAnimationActive={false}
          />
          <Bar
            dataKey="out"
            stackId="month"
            fill="var(--risk-base)"
            maxBarSize={28}
            shape={MonthBar}
            isAnimationActive={false}
          />
        </BarChart>
      </ResponsiveContainer>
      <SeriesLegend
        items={[
          { label: "Entrou de quem aplicou", swatch: "bg-chart-1" },
          { label: "Saiu de quem sacou ou recebeu", swatch: "bg-risk-base" },
        ]}
      />
    </div>
  );
}
