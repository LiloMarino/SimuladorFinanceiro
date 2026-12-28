import type { ReactNode } from "react";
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
import { SeriesTooltip, type SeriesTooltipRow } from "@/shared/components/series-tooltip";
import { CHART_TICK } from "@/shared/lib/chart-text";
import { monthlySlots, splitSlot, type MonthlySlot, type MonthlyValue } from "@/shared/lib/monthly-split";
import { cn } from "@/shared/lib/utils";
import {
  displayCompactAmount,
  displayMoney,
  displayMonthShort,
  displayMonthYear,
  displayNumber,
} from "@/shared/lib/utils/display";

/** Um trecho de meses seguidos com o mesmo rótulo, na linha de faixas. */
export type MonthlyBandSpan = {
  /** O índice do primeiro mês do trecho (janeiro é 0) e quantos meses ele cobre */
  start: number;
  length: number;
  text: string;
  title?: string;
};

type SplitLabels = {
  total: string;
  part: string;
  rest: string;
  loss: string;
  /** O nome da parte na legenda, quando difere do da linha de números */
  partLegend?: string;
  /** O que segue o dinheiro na dica: "por cota" */
  unit?: string;
  /** O rótulo da linha do terceiro número; sem ele a linha não aparece */
  extra?: string;
};

type MonthlySplitBarsProps = {
  year: number;
  values: MonthlyValue[];
  labels: SplitLabels;
  band?: { label: string; spans: MonthlyBandSpan[] };
  footnote?: ReactNode;
  /** O eixo e as linhas de números na forma curta ("600", "1,2 mil"): para valores que não cabem por inteiro na coluna */
  shortAmounts?: boolean;
};

/** A largura do eixo do gráfico é a da coluna de rótulos: cada número fica embaixo da barra dele. */
const AXIS_WIDTH = 64;
const COLUMNS = "grid grid-cols-[64px_repeat(12,minmax(0,1fr))] items-center text-xs";

/** O vão entre a parte e o resto na mesma barra */
const STACK_GAP = 2;

// Com o espaço comum no lugar do fixo, "1,2 mil" quebra em duas linhas na coluna estreita
const amount = (value: number | null, short: boolean) => {
  if (value === null) return "—";
  return short ? displayCompactAmount(value).replace(/\s/g, " ") : displayNumber(value, 2);
};

/** As linhas da dica: o total do mês, a parte destacada, o resto dele e o terceiro número. */
function tooltipRows(slot: MonthlySlot, labels: SplitLabels): SeriesTooltipRow[] {
  if (slot.total === null) return [];
  const unit = labels.unit ? ` ${labels.unit}` : "";
  const money = (value: number | null) => (value === null ? "—" : `${displayMoney(value)}${unit}`);
  const rows: SeriesTooltipRow[] = [
    slot.total < 0
      ? { label: labels.loss, value: money(slot.total), swatch: "bg-destructive", tone: "destructive" }
      : { label: labels.total, value: money(slot.total) },
    { label: labels.part, value: money(slot.part), swatch: "bg-chart-1" },
  ];
  if (slot.stackedRest !== null) {
    rows.push({ label: labels.rest, value: money(slot.stackedRest), swatch: "bg-risk-base" });
  }
  if (labels.extra) rows.push({ label: labels.extra, value: money(slot.extra ?? null) });
  return rows;
}

/** Uma linha de números sob o gráfico; o mês sem total fica em branco. */
function NumberRow({
  label,
  slots,
  render,
}: {
  label: string;
  slots: MonthlySlot[];
  render: (slot: MonthlySlot) => ReactNode;
}) {
  return (
    <div className={cn(COLUMNS, "border-t border-muted py-1.25")}>
      <span className="leading-tight text-muted-foreground">{label}</span>
      {slots.map((slot) => (
        <span key={slot.month} className="px-0.5 text-center font-mono leading-tight">
          {slot.total === null && slot.note === undefined ? "" : render(slot)}
        </span>
      ))}
    </div>
  );
}

type SplitChartProps = {
  slots: MonthlySlot[];
  labels: SplitLabels;
  /** A versão curta: menor, com o mês escrito de três em três embaixo das barras */
  compact?: boolean;
  shortAmounts?: boolean;
};

/** As barras: cada uma com o total do mês dividido entre a parte destacada e o resto; o negativo desce em vermelho. */
function SplitChart({ slots, labels, compact = false, shortAmounts = false }: SplitChartProps) {
  const barSize = compact ? 14 : 22;

  return (
    <ResponsiveContainer width="100%" height={compact ? 130 : 190}>
      <BarChart data={slots} stackOffset="sign" margin={{ top: 8, right: 0, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke="var(--border)" />
        <XAxis
          dataKey="month"
          hide={!compact}
          interval={2}
          tickFormatter={displayMonthShort}
          tick={CHART_TICK}
          axisLine={false}
          tickLine={false}
          height={20}
        />
        <YAxis
          width={compact ? 40 : AXIS_WIDTH}
          tick={CHART_TICK}
          axisLine={false}
          tickLine={false}
          tickFormatter={(value: number) => amount(value, shortAmounts)}
        />
        <ReferenceLine y={0} stroke="var(--input)" />
        <Tooltip
          cursor={{ fill: "var(--muted)", fillOpacity: 0.6 }}
          content={({ active, payload }) => {
            const slot = payload[0]?.payload as MonthlySlot | undefined;
            if (!active || !slot || (slot.total === null && slot.note === undefined)) return null;
            return (
              <SeriesTooltip title={displayMonthYear(slot.month)} rows={tooltipRows(slot, labels)}>
                {slot.note && <span className="whitespace-pre-line text-muted-foreground">{slot.note}</span>}
              </SeriesTooltip>
            );
          }}
        />
        <Bar
          dataKey="stackedPart"
          stackId="month"
          fill="var(--chart-1)"
          barSize={barSize}
          radius={3}
          isAnimationActive={false}
        />
        <Bar
          dataKey="stackedRest"
          stackId="month"
          fill="var(--risk-base)"
          barSize={barSize}
          isAnimationActive={false}
          shape={(props: RectangleProps) => (
            <Rectangle {...props} radius={3} height={Math.max((props.height ?? 0) - STACK_GAP, 0)} />
          )}
        />
        <Bar
          dataKey="stackedLoss"
          stackId="month"
          fill="var(--destructive)"
          barSize={barSize}
          radius={3}
          isAnimationActive={false}
        />
      </BarChart>
    </ResponsiveContainer>
  );
}

/** Uma sequência qualquer de meses só em barras, sem os números nem a legenda. */
export function RecentSplitBars({ values, labels }: { values: MonthlyValue[]; labels: SplitLabels }) {
  return <SplitChart slots={values.map(splitSlot)} labels={labels} compact />;
}

/**
 * Um ano em doze barras, com os números e as faixas alinhados embaixo delas.
 */
export function MonthlySplitBars({
  year,
  values,
  labels,
  band,
  footnote,
  shortAmounts = false,
}: MonthlySplitBarsProps) {
  const slots = monthlySlots(year, values);
  const legend = [
    { color: "bg-chart-1", label: labels.partLegend ?? labels.part },
    { color: "bg-risk-base", label: labels.rest },
    ...(slots.some((slot) => slot.stackedLoss !== null) ? [{ color: "bg-destructive", label: labels.loss }] : []),
  ];

  return (
    <div className="grid gap-3">
      <div>
        {/* Barras */}
        <SplitChart slots={slots} labels={labels} shortAmounts={shortAmounts} />

        {/* Meses e números */}
        <div className={cn(COLUMNS, "py-1.25 text-muted-foreground")}>
          <span />
          {slots.map((slot) => (
            <span key={slot.month} className="text-center">
              {displayMonthShort(slot.month)}
            </span>
          ))}
        </div>
        <NumberRow
          label={labels.total}
          slots={slots}
          render={(slot) => (
            <span className={cn(slot.total !== null && slot.total < 0 && "font-bold text-destructive")}>
              {amount(slot.total, shortAmounts)}
            </span>
          )}
        />
        <NumberRow label={labels.part} slots={slots} render={(slot) => amount(slot.part, shortAmounts)} />
        {labels.extra && (
          <NumberRow label={labels.extra} slots={slots} render={(slot) => amount(slot.extra ?? null, shortAmounts)} />
        )}

        {/* Faixas */}
        {band && (
          <div className={cn(COLUMNS, "border-t border-muted pt-1")}>
            <span className="text-muted-foreground">{band.label}</span>
            {band.spans.map((span) => (
              <span
                key={span.start}
                title={span.title}
                className="mx-0.5 truncate rounded-[5px] bg-secondary px-1 py-1 text-center font-medium text-secondary-foreground"
                style={{ gridColumn: `${span.start + 2} / span ${span.length}`, gridRow: 1 }}
              >
                {span.text}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Legenda */}
      <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2 text-xs text-muted-foreground">
        <div className="flex flex-wrap gap-4">
          {legend.map((item) => (
            <span key={item.label} className="inline-flex items-center gap-1.5">
              <i className={cn("size-2.5 rounded-[3px]", item.color)} />
              {item.label}
            </span>
          ))}
        </div>
        {footnote && <span>{footnote}</span>}
      </div>
    </div>
  );
}
