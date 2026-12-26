import {
  Area,
  ComposedChart,
  DefaultZIndexes,
  Line,
  ReferenceArea,
  ReferenceDot,
  ReferenceLine,
  ResponsiveContainer,
  usePlotArea,
  useXAxisInverseScale,
  useXAxisScale,
  useYAxisScale,
  XAxis,
  YAxis,
  ZIndexLayer,
} from "recharts";
import { niceScale } from "@/shared/lib/chart-scale";
import { CHART_FONT_SIZE, CHART_TICK } from "@/shared/lib/chart-text";
import { displayMoney, displayResult } from "@/shared/lib/utils/display";
import type { OptionPreview } from "@/types";
import { payoffSeries, snapToOutcome } from "../../lib/option-payoff";
import { shortMoney } from "../../lib/option-ticket-text";

type Payoff = NonNullable<OptionPreview["payoff"]>;

type PayoffChartProps = {
  payoff: Payoff;
  /** A linha das ações sozinhas, para comparar com a proteção ou a venda coberta */
  sharesOnly: Payoff["line"] | null;
  spot: string;
  /** O que o eixo deitado mede: "Preço de PETR4 em 19 fev" */
  priceTitle: string;
  /** O final apontado: o preço e o resultado nele */
  pointed: { price: number; result: number };
  onPoint: (price: number) => void;
};

const HEIGHT = 316;
const MARGIN = { top: 26, right: 40, bottom: 0, left: 0 };
const X_AXIS_HEIGHT = 50;
// A largura média de um caractere na letra dos gráficos, para reservar o espaço dos valores do eixo
const CHAR_WIDTH = 7.2;
// A distância até a etiqueta azul em que a marca do eixo sai para dar lugar a ela
const PRICE_TAG_REACH = 64;
const AMOUNT_TAG_REACH = 18;
// A altura a partir da qual o nome da zona ("Você ganha") cabe nela
const ZONE_LABEL_HEIGHT = 34;

const amountLabel = (value: number) => (value === 0 ? "R$ 0" : displayResult(value, { whole: Math.abs(value) >= 10 }));

/** O resultado no vencimento conforme o preço da ação, com um final apontado que o mouse move. */
export function PayoffChart({ payoff, sharesOnly, spot, priceTitle, pointed, onPoint }: PayoffChartProps) {
  const data = payoffSeries(payoff.line, sharesOnly);
  const first = data[0]!;
  const last = data[data.length - 1]!;
  const values = data.flatMap((point) => [point.result, point.shares ?? 0]);
  const amounts = niceScale(Math.min(0, ...values), Math.max(0, ...values));
  const prices = niceScale(first.price, last.price).ticks.filter(
    (price) => price >= first.price && price <= last.price,
  );
  const labels = [...amounts.ticks, ...values].map((value) => amountLabel(value).length);

  return (
    <ResponsiveContainer width="100%" height={HEIGHT}>
      <ComposedChart data={data} margin={MARGIN} className="cursor-ew-resize">
        <ReferenceArea y1={0} y2={amounts.ceiling} fill="var(--success)" fillOpacity={0.05} />
        <ReferenceArea y1={amounts.floor} y2={0} fill="var(--destructive)" fillOpacity={0.05} />
        <XAxis
          dataKey="price"
          type="number"
          domain={["dataMin", "dataMax"]}
          ticks={prices}
          interval={0}
          height={X_AXIS_HEIGHT}
          axisLine={{ stroke: "var(--faint-foreground)" }}
          tickLine={{ stroke: "var(--faint-foreground)" }}
          padding={{ left: 14, right: 14 }}
          tick={(props) => <PriceTick {...props} pointed={pointed.price} />}
        />
        <YAxis
          type="number"
          domain={[amounts.floor, amounts.ceiling]}
          ticks={amounts.ticks}
          interval={0}
          width={Math.max(...labels) * CHAR_WIDTH + 18}
          axisLine={false}
          tickLine={false}
          tick={(props) => <AmountTick {...props} pointed={pointed.result} />}
        />
        {amounts.ticks.map((amount) => (
          <ReferenceLine key={amount} y={amount} stroke={amount === 0 ? "var(--faint-foreground)" : "var(--border)"} />
        ))}
        <Area
          dataKey="gain"
          stroke="none"
          fill="var(--success)"
          fillOpacity={0.12}
          activeDot={false}
          isAnimationActive={false}
        />
        <Area
          dataKey="loss"
          stroke="none"
          fill="var(--destructive)"
          fillOpacity={0.12}
          activeDot={false}
          isAnimationActive={false}
        />
        <ReferenceLine x={Number(spot)} stroke="var(--faint-foreground)" strokeDasharray="2 3" />
        {payoff.break_even !== null && (
          <ReferenceLine x={Number(payoff.break_even)} stroke="var(--faint-foreground)" strokeDasharray="2 3" />
        )}
        {sharesOnly && (
          <Line
            dataKey="shares"
            stroke="var(--faint-foreground)"
            strokeDasharray="6 4"
            strokeWidth={2}
            dot={false}
            activeDot={false}
            isAnimationActive={false}
          />
        )}
        <Line
          dataKey="result"
          stroke="var(--primary)"
          strokeWidth={2.5}
          dot={false}
          activeDot={false}
          isAnimationActive={false}
        />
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
        <ZIndexLayer zIndex={DefaultZIndexes.label}>
          <AxisNames priceTitle={priceTitle} />
          <ZoneNames lowEnd={[first.result, first.shares ?? 0]} />
          <PriceMarks spot={Number(spot)} breakEven={payoff.break_even === null ? null : Number(payoff.break_even)} />
          <PointedOutcome pointed={pointed} />
          <PointerArea onPoint={(price) => onPoint(snapToOutcome(payoff, price))} />
        </ZIndexLayer>
      </ComposedChart>
    </ResponsiveContainer>
  );
}

type TickProps = { x: number | string; y: number | string; payload: { value: number }; pointed: number };

function PriceTick({ x, y, payload, pointed }: TickProps) {
  const scale = useXAxisScale();
  if (Math.abs(Number(x) - Number(scale?.(pointed))) < PRICE_TAG_REACH) return null;
  return (
    <text x={x} y={y} dy="0.9em" textAnchor="middle" {...CHART_TICK}>
      {shortMoney(payload.value)}
    </text>
  );
}

function AmountTick({ x, y, payload, pointed }: TickProps) {
  const scale = useYAxisScale();
  if (Math.abs(Number(y) - Number(scale?.(pointed))) < AMOUNT_TAG_REACH) return null;
  return (
    <text x={x} y={y} dy="0.35em" textAnchor="end" {...CHART_TICK}>
      {amountLabel(payload.value)}
    </text>
  );
}

/** O que o eixo deitado mede e para que lado a ação fica mais cara. */
function AxisNames({ priceTitle }: { priceTitle: string }) {
  const plot = usePlotArea();
  if (!plot) return null;
  const y = plot.y + plot.height + X_AXIS_HEIGHT - 4;
  const right = plot.x + plot.width;
  return (
    <g fontSize={CHART_FONT_SIZE} fill="var(--muted-foreground)">
      <text x={plot.x} y={y}>
        ← mais barata
      </text>
      <text x={plot.x + plot.width / 2} y={y} textAnchor="middle" fontWeight={600} fill="var(--foreground)">
        {priceTitle}
      </text>
      <text x={right} y={y} textAnchor="end">
        mais cara →
      </text>
    </g>
  );
}

/** "Você ganha" acima do zero e "Você perde" abaixo, cada um no lado em que a linha não passa. */
function ZoneNames({ lowEnd }: { lowEnd: number[] }) {
  const plot = usePlotArea();
  const zero = Number(useYAxisScale()?.(0));
  if (!plot || Number.isNaN(zero)) return null;

  const bottom = plot.y + plot.height;
  const placeAt = (busy: boolean) =>
    busy
      ? ({ x: plot.x + plot.width - 10, textAnchor: "end" } as const)
      : ({ x: plot.x + 12, textAnchor: "start" } as const);
  // O contorno na cor do card mantém o texto legível sobre as linhas
  const text = { fontSize: 14, fontWeight: 600, paintOrder: "stroke", stroke: "var(--card)", strokeWidth: 5 } as const;
  return (
    <>
      {zero - plot.y > ZONE_LABEL_HEIGHT && (
        <text {...text} {...placeAt(lowEnd.some((value) => value > 0))} y={plot.y + 19} fill="var(--success)">
          Você ganha
        </text>
      )}
      {bottom - zero > ZONE_LABEL_HEIGHT && (
        <text {...text} {...placeAt(lowEnd.some((value) => value < 0))} y={bottom - 10} fill="var(--destructive)">
          Você perde
        </text>
      )}
    </>
  );
}

/** Os rótulos do preço de hoje e do empate, um para cada lado, para não se encontrarem. */
function PriceMarks({ spot, breakEven }: { spot: number; breakEven: number | null }) {
  const plot = usePlotArea();
  const scale = useXAxisScale();
  if (!plot || !scale) return null;

  const mark = (price: number, text: string, toRight: boolean) => {
    const x = Number(scale(price));
    // Perto da borda direita o rótulo vira para dentro
    const fits = plot.x + plot.width + MARGIN.right - x > text.length * CHAR_WIDTH;
    return (
      <text
        x={x}
        y={plot.y - 9}
        textAnchor={toRight && fits ? "start" : "end"}
        fontSize={CHART_FONT_SIZE}
        fontWeight={600}
        fill="var(--foreground)"
      >
        {text}
      </text>
    );
  };

  return (
    <>
      {mark(spot, `hoje ${displayMoney(spot)}`, breakEven !== null && spot > breakEven)}
      {breakEven !== null && mark(breakEven, `empata em ${displayMoney(breakEven)}`, breakEven >= spot)}
    </>
  );
}

/** O ponto apontado, ligado por tracejados ao preço embaixo e ao resultado à esquerda. */
function PointedOutcome({ pointed }: { pointed: PayoffChartProps["pointed"] }) {
  const plot = usePlotArea();
  const x = Number(useXAxisScale()?.(pointed.price));
  const y = Number(useYAxisScale()?.(pointed.result));
  if (!plot || Number.isNaN(x) || Number.isNaN(y)) return null;

  const bottom = plot.y + plot.height;
  const text = { fontSize: CHART_FONT_SIZE, fontWeight: 600, fill: "var(--primary-foreground)", dy: "0.35em" } as const;
  return (
    <g>
      <path d={`M${plot.x} ${y}H${x}V${bottom}`} fill="none" stroke="var(--primary)" strokeDasharray="4 3" />
      <circle cx={x} cy={y} r={6.5} fill="var(--primary)" stroke="var(--card)" strokeWidth={2} />
      <rect x={0} y={y - 11} width={plot.x - 4} height={22} rx={5} fill="var(--primary)" />
      <text x={plot.x - 10} y={y} textAnchor="end" {...text}>
        {amountLabel(pointed.result)}
      </text>
      <rect x={x - 38} y={bottom + 5} width={76} height={22} rx={5} fill="var(--primary)" />
      <text x={x} y={bottom + 16} textAnchor="middle" {...text}>
        {displayMoney(pointed.price)}
      </text>
    </g>
  );
}

/** A área que lê o preço sob o mouse. */
function PointerArea({ onPoint }: { onPoint: (price: number) => void }) {
  const plot = usePlotArea();
  const priceAt = useXAxisInverseScale();
  if (!plot || !priceAt) return null;
  return (
    <rect
      {...plot}
      fill="transparent"
      onMouseMove={(event) => {
        const box = event.currentTarget.getBoundingClientRect();
        onPoint(Number(priceAt(plot.x + event.clientX - box.left)));
      }}
    />
  );
}
