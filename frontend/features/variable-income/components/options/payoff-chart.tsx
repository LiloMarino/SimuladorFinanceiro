import { Area, ComposedChart, Line, ReferenceDot, ReferenceLine, ResponsiveContainer, XAxis, YAxis } from "recharts";
import { CHART_FONT_SIZE, CHART_TICK } from "@/shared/lib/chart-text";
import { displayMoney, displayResult } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";
import { payoffSeries, valueAt } from "../../lib/option-payoff";
import { shortMoney } from "../../lib/option-ticket-text";

type Payoff = NonNullable<OptionPreview["payoff"]>;

type PayoffChartProps = {
  payoff: Payoff;
  /** A linha das ações sozinhas, para comparar com a proteção ou a venda coberta */
  sharesOnly: Payoff["line"] | null;
  spot: string;
  /** O preço combinado */
  strike: string;
  buying: boolean;
  /** O preço do final apontado na tabela */
  highlight: string | null;
};

const HEIGHT = 250;
const MARGIN = { top: 40, right: 16, bottom: 0, left: 0 };
// A altura da área do desenho, para afastar rótulos do eixo vertical que cairiam um sobre o outro
const PLOT_HEIGHT = HEIGHT - MARGIN.top - 30;
const LABEL_GAP = 15;

/** O rótulo de um valor do eixo vertical: "R$ 0", "+R$ 144", "−R$ 56". */
const amountLabel = (value: number) => (value === 0 ? "R$ 0" : displayResult(value, { whole: Math.abs(value) >= 10 }));

/** O resultado no vencimento conforme o preço da ação: verde o que se ganha, vermelho o que se perde. */
export function PayoffChart({ payoff, sharesOnly, spot, strike, buying, highlight }: PayoffChartProps) {
  const data = payoffSeries(payoff.line, sharesOnly);
  const lowest = payoff.outcomes[0]!;
  const highest = payoff.outcomes[payoff.outcomes.length - 1]!;
  const values = data.flatMap((point) => [point.result, point.shares ?? 0]);
  const bottom = Math.min(0, ...values);
  const top = Math.max(0, ...values);
  // O eixo marca o zero e o resultado em cada ponta
  const amounts = [...new Set([0, Number(lowest.result), Number(highest.result)])];

  // De que lado do empate fica o lucro de quem compra ou o prejuízo de quem vende
  const side = Number(highest.result) > Number(lowest.result) === buying ? "acima" : "abaixo";

  const verticalLabel = (value: string, position: "top" | "bottom", offset: number) => ({
    value,
    position,
    offset,
    fontSize: CHART_FONT_SIZE,
    fill: "var(--muted-foreground)",
  });

  return (
    <ResponsiveContainer width="100%" height={HEIGHT}>
      <ComposedChart data={data} margin={MARGIN}>
        <XAxis
          dataKey="price"
          type="number"
          domain={["dataMin", "dataMax"]}
          ticks={[Number(lowest.price), Number(highest.price)]}
          interval={0}
          tickFormatter={(price: number) => displayMoney(price)}
          tick={CHART_TICK}
          axisLine={false}
          tickLine={false}
          padding={{ left: 28, right: 28 }}
        />
        <YAxis
          type="number"
          domain={[bottom, top]}
          ticks={amounts}
          interval={0}
          width={84}
          axisLine={false}
          tickLine={false}
          tick={({ x, y, payload }) => {
            const value = Number(payload.value);
            const distance = (Math.abs(value) / (top - bottom)) * PLOT_HEIGHT;
            const nudge = value === 0 ? 0 : -Math.sign(value) * Math.max(LABEL_GAP - distance, 0);
            return (
              <text x={x} y={Number(y) + nudge} dy="0.35em" textAnchor="end" {...CHART_TICK}>
                {amountLabel(value)}
              </text>
            );
          }}
        />
        <Area dataKey="gain" stroke="none" fill="var(--success)" fillOpacity={0.12} isAnimationActive={false} />
        <Area dataKey="loss" stroke="none" fill="var(--destructive)" fillOpacity={0.12} isAnimationActive={false} />
        <ReferenceLine y={0} stroke="var(--faint-foreground)" />
        {/* Preços marcados: hoje e o empate no alto, o combinado embaixo */}
        <ReferenceLine
          x={Number(spot)}
          stroke="var(--faint-foreground)"
          strokeDasharray="2 3"
          label={verticalLabel(`hoje ${displayMoney(spot)}`, "top", 22)}
        />
        <ReferenceLine
          x={Number(strike)}
          stroke="var(--border)"
          label={verticalLabel(`combinado ${shortMoney(strike)}`, "bottom", 8)}
        />
        {payoff.break_even !== null && (
          <ReferenceLine
            x={Number(payoff.break_even)}
            stroke="var(--foreground)"
            strokeDasharray="2 3"
            label={verticalLabel(
              `${buying ? "lucro" : "prejuízo"} ${side} de ${shortMoney(payoff.break_even)}`,
              "top",
              5,
            )}
          />
        )}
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
        {highlight !== null && (
          <ReferenceDot
            x={Number(highlight)}
            y={valueAt(payoff.line, Number(highlight))}
            r={6}
            fill="var(--primary)"
            stroke="var(--card)"
            strokeWidth={2}
          />
        )}
      </ComposedChart>
    </ResponsiveContainer>
  );
}
