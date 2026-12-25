import { Area, ComposedChart, Line, ReferenceDot, ReferenceLine, ResponsiveContainer, XAxis, YAxis } from "recharts";
import { CHART_FONT_SIZE, CHART_TICK } from "@/shared/lib/chart-text";
import { displayNumber } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";
import { payoffSeries } from "../../lib/option-payoff";

type Payoff = NonNullable<OptionPreview["payoff"]>;

type PayoffChartProps = {
  payoff: Payoff;
  /** O resultado só das ações, para comparar com a proteção ou a venda coberta */
  sharesOnly: Payoff | null;
  spot: string;
  /** Como o eixo escreve cada preço */
  priceLabel: (price: number) => string;
};

/** O resultado no vencimento conforme o preço da ação: verde o que se ganha, vermelho o que se perde. */
export function PayoffChart({ payoff, sharesOnly, spot, priceLabel }: PayoffChartProps) {
  const data = payoffSeries(payoff.line, sharesOnly?.line ?? null);

  return (
    <ResponsiveContainer width="100%" height={220}>
      <ComposedChart data={data} margin={{ top: 20, right: 8, bottom: 0, left: 8 }}>
        <XAxis
          dataKey="price"
          type="number"
          domain={["dataMin", "dataMax"]}
          ticks={payoff.outcomes.map((point) => Number(point.price))}
          tickFormatter={priceLabel}
          tick={CHART_TICK}
          axisLine={false}
          tickLine={false}
          padding={{ left: 24, right: 24 }}
        />
        <YAxis hide domain={["dataMin", "dataMax"]} />
        <Area dataKey="gain" stroke="none" fill="var(--success)" fillOpacity={0.12} isAnimationActive={false} />
        <Area dataKey="loss" stroke="none" fill="var(--destructive)" fillOpacity={0.12} isAnimationActive={false} />
        <ReferenceLine y={0} stroke="var(--border)" />
        <ReferenceLine
          x={Number(spot)}
          stroke="var(--faint-foreground)"
          strokeDasharray="2 3"
          label={{
            value: `hoje ${displayNumber(spot)}`,
            position: "top",
            fontSize: CHART_FONT_SIZE,
            fill: "var(--faint-foreground)",
          }}
        />
        {sharesOnly && (
          <Line
            dataKey="shares"
            stroke="var(--faint-foreground)"
            strokeDasharray="6 4"
            strokeWidth={2}
            dot={false}
            isAnimationActive={false}
          />
        )}
        <Line dataKey="result" stroke="var(--primary)" strokeWidth={2} dot={false} isAnimationActive={false} />
        {payoff.break_even !== null && (
          <ReferenceDot
            x={Number(payoff.break_even)}
            y={0}
            r={4}
            fill="var(--card)"
            stroke="var(--foreground)"
            strokeWidth={2}
          />
        )}
      </ComposedChart>
    </ResponsiveContainer>
  );
}
