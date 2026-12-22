import { Badge } from "@/shared/components/ui/badge";
import { ReceiptText } from "lucide-react";
import { cn } from "@/shared/lib/utils";
import { displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { monthLabel, signedMoney, signedNumber } from "../figure/format";
import { useTweenNumber } from "../figure/motion-core";
import { useElementSize } from "../figure/use-element-size";
import { ECONOMY_LINKS, ECONOMY_TIMELINE, economyAt, economyStocks, economyYearGrowth } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { cut, gdpPercent } = ECONOMY_LINKS;
const YEAR = 2027;

type Node = "tax" | "growth" | "gdp" | "stocks" | "unemployment" | "ipca" | "debt" | "premium";

/** Posição de cada nó na grade de 3 por 3: coluna e linha. */
const NODES: Record<Node, { name: string; column: 0 | 1 | 2; row: 0 | 1 | 2 }> = {
  tax: { name: "Imposto", column: 0, row: 0 },
  unemployment: { name: "Desemprego", column: 1, row: 0 },
  ipca: { name: "IPCA (inflação)", column: 2, row: 0 },
  debt: { name: "Dívida", column: 0, row: 1 },
  growth: { name: "Crescimento", column: 1, row: 1 },
  gdp: { name: "PIB", column: 2, row: 1 },
  premium: { name: "Prêmio de risco", column: 0, row: 2 },
  stocks: { name: "Bolsa", column: 1, row: 2 },
};

type Place = "middle" | "over" | "under" | "right" | "end";

/** As setas na ordem em que acendem, com o passo, a regra que carregam e onde a regra fica. */
const EDGES: readonly {
  from: Node;
  to: Node;
  step: number;
  tone: "strong" | "market" | "bot" | "danger";
  rule: string;
  place: Place;
  at?: number;
}[] = [
  { from: "tax", to: "growth", step: 0, tone: "strong", rule: "+0,5 por 1% do PIB, por 12 meses", place: "middle" },
  { from: "growth", to: "gdp", step: 1, tone: "market", rule: "soma mês a mês", place: "over" },
  { from: "gdp", to: "stocks", step: 1, tone: "market", rule: "+2,5% por 1% de PIB", place: "middle" },
  {
    from: "growth",
    to: "unemployment",
    step: 2,
    tone: "bot",
    rule: "−0,5 por ponto ao ano",
    place: "right",
    at: 0.36,
  },
  { from: "unemployment", to: "ipca", step: 2, tone: "bot", rule: "+0,35 por ponto abaixo", place: "end" },
  { from: "tax", to: "debt", step: 3, tone: "danger", rule: "o corte vira dívida", place: "middle" },
  { from: "debt", to: "premium", step: 3, tone: "danger", rule: "sobe acima de 50% do PIB", place: "middle" },
  { from: "premium", to: "growth", step: 3, tone: "danger", rule: "−0,75 por ponto", place: "right" },
  { from: "premium", to: "stocks", step: 3, tone: "danger", rule: "−2,9% por ponto", place: "under" },
];

const TONES = {
  strong: { stroke: "stroke-primary", fill: "fill-primary", rule: "info-outline" },
  market: { stroke: "stroke-chart-2", fill: "fill-chart-2", rule: "info-outline" },
  bot: { stroke: "stroke-chart-4", fill: "fill-chart-4", rule: "info-outline" },
  danger: { stroke: "stroke-destructive", fill: "fill-destructive", rule: "destructive-outline" },
} as const;

/** Quanto cada nó aparece em cada passo; fora da lista ele fica em segundo plano. */
const LIT: readonly Partial<Record<Node | "split", number>>[] = [
  { tax: 1, growth: 1 },
  { growth: 0.7, gdp: 1, stocks: 1 },
  { growth: 0.7, unemployment: 1, ipca: 1 },
  { tax: 1, debt: 1, premium: 1, growth: 1, stocks: 1, split: 1 },
];
const BACKGROUND = 0.62;

const toneOf = (value: number, slack = 0.005) =>
  value > slack ? "text-success" : value < -slack ? "text-destructive" : "";
const points = (value: number) => `${signedNumber(value)} ponto`;
const billions = (percent: number) => `${signedMoney(percent * gdpPercent)} bi`;

function readings(month: number): Record<Node, { value: string; note: string; tone: string }> {
  const now = economyAt(month);
  const stocks = economyStocks(now);
  return {
    tax: { value: `−R$ ${cut * gdpPercent} bi`, note: `por ano, ${displayPercent(cut / 100, 0)} do PIB`, tone: "" },
    growth: { value: points(now.growth), note: `${billions(now.growth)} por ano`, tone: toneOf(now.growth) },
    gdp: { value: billions(now.gdp), note: "acima da história", tone: toneOf(now.gdp) },
    stocks: { value: signedMoney(stocks), note: "em cada R$ 10 mil", tone: toneOf(stocks, 0.5) },
    unemployment: {
      value: points(now.unemployment),
      note:
        now.unemployment < -0.005
          ? "abaixo da história"
          : now.unemployment > 0.005
            ? "acima da história"
            : "na história",
      tone: "",
    },
    ipca: { value: points(now.inflation), note: `${signedMoney(now.inflation * 100)} em R$ 10 mil`, tone: "" },
    debt: { value: billions(now.debt), note: `${displayNumber(now.debt, 1)} pontos do PIB`, tone: toneOf(-now.debt) },
    premium: { value: points(now.premium), note: "que o governo paga", tone: toneOf(-now.premium) },
  };
}

/** O mapa das ligações: um corte de imposto percorre o painel da economia, número a número. */
export default function EconomyLinksIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = ECONOMY_TIMELINE[beat] ?? ECONOMY_TIMELINE[0];
  const [setBox, size] = useElementSize<HTMLDivElement>();
  const month = useTweenNumber(now.month, now.move);
  const drawn = useTweenNumber(now.drawn, now.move);

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Cause icon={ReceiptText} label="Corte de imposto" lit={(LIT[now.step]?.tax ?? BACKGROUND) === 1}>
          −R$ {cut * gdpPercent} bi por ano
        </Figure.Cause>
        <Figure.DateChip>{monthLabel(month, YEAR)}</Figure.DateChip>
      </div>
      <div ref={setBox} className="relative min-h-0 flex-1">
        {size.width > 0 && <LinksMap {...size} step={now.step} month={month} drawn={drawn} />}
      </div>
      <Years step={now.step} month={month} ended={now.ended} />
    </div>
  );
}

function LinksMap({
  width,
  height,
  step,
  month,
  drawn,
}: {
  width: number;
  height: number;
  step: number;
  month: number;
  drawn: number;
}) {
  const column = width / 3;
  const columns = [column / 2, width / 2, width - column / 2] as const;
  const nodeWidth = Math.min(140, column - 32);
  const nodeHeight = 66;
  const first = 4 + nodeHeight / 2;
  const last = height - 30 - nodeHeight / 2;
  const rows = [first, (first + last) / 2, last] as const;
  const center = (node: Node) => ({ x: columns[NODES[node].column], y: rows[NODES[node].row] });
  const values = readings(month);
  const stocks = economyAt(month);
  const split = [economyStocks({ ...stocks, premium: 0 }), economyStocks({ ...stocks, gdp: 0 })] as const;
  const opacity = (node: Node | "split") => LIT[step]?.[node] ?? BACKGROUND;

  // A seta sai da borda de um nó e chega na borda do outro
  const edges = EDGES.map((edge, index) => {
    const a = center(edge.from);
    const z = center(edge.to);
    const dx = z.x - a.x;
    const dy = z.y - a.y;
    const part = Math.min(
      dx ? (nodeWidth / 2 + 4) / Math.abs(dx) : Infinity,
      dy ? (nodeHeight / 2 + 4) / Math.abs(dy) : Infinity,
    );
    const from = { x: a.x + dx * part, y: a.y + dy * part };
    const to = { x: z.x - dx * part, y: z.y - dy * part };
    return { ...edge, start: from, end: to, progress: Math.min(1, Math.max(0, drawn - index)) };
  });

  return (
    <>
      <svg className="absolute inset-0 size-full overflow-visible">
        {edges.map((edge) => {
          const { start, end, progress } = edge;
          const active = edge.step === step;
          const done = edge.step < step;
          const head = { x: start.x + (end.x - start.x) * progress, y: start.y + (end.y - start.y) * progress };
          const angle = Math.atan2(end.y - start.y, end.x - start.x);
          const wing = (turn: number) => `${end.x - 8 * Math.cos(angle + turn)},${end.y - 8 * Math.sin(angle + turn)}`;
          const rest = done ? "stroke-risk-base" : "stroke-input";
          return (
            <g key={`${edge.from}-${edge.to}`}>
              <line
                x1={start.x}
                y1={start.y}
                x2={end.x}
                y2={end.y}
                strokeWidth={1.5}
                strokeDasharray={done ? undefined : "4 4"}
                className={rest}
              />
              {active && progress > 0 && (
                <line
                  x1={start.x}
                  y1={start.y}
                  x2={head.x}
                  y2={head.y}
                  strokeWidth={2.5}
                  strokeLinecap="round"
                  className={TONES[edge.tone].stroke}
                />
              )}
              {active && progress > 0 && progress < 1 && (
                <circle
                  cx={head.x}
                  cy={head.y}
                  r={5.5}
                  strokeWidth={2}
                  className={`${TONES[edge.tone].fill} stroke-card`}
                />
              )}
              <path
                d={`M${wing(0.5)} L${end.x},${end.y} L${wing(-0.5)}`}
                fill="none"
                strokeWidth={2}
                strokeLinecap="round"
                strokeLinejoin="round"
                className={active && progress >= 1 ? TONES[edge.tone].stroke : rest}
              />
            </g>
          );
        })}
      </svg>
      {(Object.keys(NODES) as Node[]).map((node) => {
        const { x, y } = center(node);
        const reading = values[node];
        return (
          <div
            key={node}
            className={cn(
              "absolute flex flex-col justify-center rounded-lg border bg-card px-2 transition-[opacity,box-shadow] duration-300 motion-reduce:transition-none",
              opacity(node) === 1 && "border-primary ring-3 ring-primary/15",
            )}
            style={{
              left: x - nodeWidth / 2,
              top: y - nodeHeight / 2,
              width: nodeWidth,
              height: nodeHeight,
              opacity: opacity(node),
            }}
          >
            <span className="text-xs font-semibold text-secondary-foreground">{NODES[node].name}</span>
            <b className={cn("font-mono text-[15px] font-semibold whitespace-nowrap", reading.tone)}>{reading.value}</b>
            <span className="text-xs leading-tight whitespace-nowrap text-muted-foreground">{reading.note}</span>
          </div>
        );
      })}
      <div
        className={cn(
          "absolute flex flex-col justify-center gap-0.5 rounded-lg border bg-card px-2 transition-opacity duration-300",
          opacity("split") === 1 && "border-primary ring-3 ring-primary/15",
        )}
        style={{
          left: width - column + 7,
          top: last - nodeHeight / 2 - 5,
          width: column - 14,
          height: nodeHeight + 10,
          opacity: opacity("split"),
        }}
      >
        <span className="text-xs font-semibold whitespace-nowrap text-secondary-foreground">A bolsa em R$ 10 mil</span>
        {["pelo PIB", "pelo prêmio"].map((label, index) => (
          <span key={label} className="flex items-baseline justify-between gap-1 text-xs whitespace-nowrap">
            {label}
            <b className={cn("font-mono text-[13px] font-semibold", toneOf(split[index]!, 0.5))}>
              {signedMoney(split[index]!)}
            </b>
          </span>
        ))}
      </div>
      {edges.map((edge) => {
        const { start, end, place } = edge;
        const at = edge.at ?? 0.5;
        const x = start.x + (end.x - start.x) * at;
        const y = start.y + (end.y - start.y) * at;
        const position = {
          middle: { left: x, top: y, transform: "translate(-50%, -50%)" },
          over: { left: x, top: y - nodeHeight / 2 - 6, transform: "translate(-50%, -100%)" },
          under: { left: x, top: y + nodeHeight / 2 + 5, transform: "translate(-50%, 0)" },
          right: { left: x + 8, top: y, transform: "translate(0, -50%)" },
          end: { left: center(edge.to).x, top: y + nodeHeight / 2 + 5, transform: "translate(-50%, 0)" },
        }[place];
        return (
          <div key={edge.rule} className="absolute w-max max-w-28" style={position}>
            <Figure.Reveal show={edge.step === step && edge.progress > 0} enter="pop">
              <Badge variant={TONES[edge.tone].rule} size="note-tight">
                {edge.rule}
              </Badge>
            </Figure.Reveal>
          </div>
        );
      })}
    </>
  );
}

/** Crescimento a mais em cada ano: a barra de cada um cresce com os meses dele. */
function Years({ step, month, ended }: { step: number; month: number; ended: boolean }) {
  const [setBox, { width, height }] = useElementSize<HTMLDivElement>();
  const left = 132;
  const slot = (width - left - 10) / 4;
  const middle = height / 2 + 2;
  const scale = (height / 2 - 16) / 0.8;

  return (
    <div
      ref={setBox}
      className={cn(
        "relative h-17 shrink-0 rounded-lg border bg-card transition-opacity duration-300",
        step !== 0 && step !== 3 && "opacity-50",
      )}
    >
      {width > 0 && (
        <svg className="absolute inset-0 size-full overflow-visible">
          <Figure.SvgText kind="label" x={10} y={height / 2 - 4}>
            Crescimento a mais
          </Figure.SvgText>
          <Figure.SvgText kind="label" x={10} y={height / 2 + 12}>
            em cada ano
          </Figure.SvgText>
          <line
            x1={left}
            x2={width - 10}
            y1={middle}
            y2={middle}
            strokeDasharray="3 3"
            className="stroke-muted-foreground/70"
          />
          {[0, 1, 2, 3].map((year) => {
            const value = economyYearGrowth(year, month);
            const x = left + slot * year + slot * 0.1;
            const bar = slot * 0.3;
            const size = Math.abs(value) * scale;
            return (
              <g key={year}>
                <rect
                  x={x}
                  y={value >= 0 ? middle - size : middle}
                  width={bar}
                  height={size}
                  rx={2}
                  className={value >= 0 ? "fill-chart-1" : "fill-destructive"}
                />
                {month > 12 * year && (
                  <Figure.SvgText
                    kind="value"
                    x={x + bar + 4}
                    y={middle + (value >= 0 ? -4 : 13)}
                    className={cn("text-xs", value > 0.005 && "fill-primary", value < -0.005 && "fill-destructive")}
                  >
                    {signedNumber(value)}
                  </Figure.SvgText>
                )}
                <Figure.SvgText x={x + bar + 4} y={middle + (value >= 0 ? 14 : -5)}>
                  {YEAR + year}
                </Figure.SvgText>
              </g>
            );
          })}
        </svg>
      )}
      <Figure.Seal show={ended} variant="warning" className="absolute top-1 right-2">
        12 meses: fim do empurrão
      </Figure.Seal>
    </div>
  );
}
