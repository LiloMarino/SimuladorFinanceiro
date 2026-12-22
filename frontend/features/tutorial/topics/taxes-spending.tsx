import { Landmark, ReceiptText, Wallet, type LucideIcon } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { Figure } from "../figure/figure";
import { monthName, signedMoney } from "../figure/format";
import { useTweenNumber } from "../figure/motion-core";
import { useElementSize } from "../figure/use-element-size";
import {
  clampUnit,
  MEASURES,
  MEASURES_TIMELINE,
  consumptionCost,
  measuresExample,
  welfareCost,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { sent, voted, live, consumption, corporate, welfare } = MEASURES;
const STOCKS = measuresExample().stocks;
const YEAR = 2027;
const LEFT = 46;
const TICKS = [0, 50, 100, 150];

const PAPERS: readonly { icon: LucideIcon; name: string; change: string; revenue: number; pocket: string }[] = [
  {
    icon: ReceiptText,
    name: "Imposto do consumo",
    change: "18% → 20%",
    revenue: consumption,
    pocket: "R$ 10 mil de compras",
  },
  {
    icon: Landmark,
    name: "Imposto das empresas",
    change: "34% → 39%",
    revenue: corporate,
    pocket: "R$ 10 mil em ações",
  },
  {
    icon: Wallet,
    name: "Auxílio às famílias",
    change: "+0,5% do PIB",
    revenue: welfare,
    pocket: "R$ 10 mil de compras",
  },
];

const STAMPS = [
  { variant: "secondary", label: "enviada" },
  { variant: "info", label: "aprovada" },
  { variant: "success", label: "valendo" },
] as const;

/** Três medidas e a fila delas: o carimbo de cada fase e o mês em que o bolso sente. */
export default function TaxesSpendingIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = MEASURES_TIMELINE[beat] ?? MEASURES_TIMELINE[0];
  const [setBox, { width, height }] = useElementSize<HTMLDivElement>();
  const month = useTweenNumber(now.month, now.move);
  const span = useTweenNumber(now.span, now.move);
  const effect = useTweenNumber(now.effect, now.move);
  const run = month - live;
  const pockets = [consumptionCost(run), STOCKS * effect, welfareCost(run)];
  const tones = [
    run > 0.1 ? "text-destructive" : "",
    effect > 0 ? "text-destructive" : "",
    run > 0.5 ? "text-warning" : "",
  ];

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <div className="grid grid-cols-3 gap-2.5">
        {PAPERS.map((paper, index) => (
          <Figure.Reveal key={paper.name} show={now.papers > index} enter="drop" className="flex">
            <div className="flex flex-1 flex-col gap-1 rounded-md border bg-card px-2.5 py-2 shadow-sm">
              <h5 className="flex items-start gap-1 border-b pb-1.5 text-xs leading-tight font-semibold">
                <paper.icon className="size-3.5 shrink-0 text-primary" />
                {paper.name}
              </h5>
              <b className="font-mono text-[15px] font-semibold">{paper.change}</b>
              <span className="text-xs text-secondary-foreground">governo, por ano</span>
              <b
                className={cn(
                  "font-mono text-sm font-semibold",
                  paper.revenue > 0 ? "text-success" : "text-destructive",
                )}
              >
                {signedMoney(paper.revenue)} bi
              </b>
              <span className="text-xs text-secondary-foreground">{paper.pocket}</span>
              <b className={cn("font-mono text-sm font-semibold", tones[index])}>{signedMoney(pockets[index]!)}</b>
              <span className="relative mt-1 h-6.5">
                {STAMPS.map((stamp, stage) => (
                  <Figure.Reveal key={stamp.label} show={now.stamp === stage + 1} enter="pop" className="absolute">
                    <Badge variant={stamp.variant} size="chip">
                      {stamp.label}
                    </Badge>
                  </Figure.Reveal>
                ))}
              </span>
            </div>
          </Figure.Reveal>
        ))}
      </div>
      <div ref={setBox} className="relative min-h-0 flex-1">
        {width > 0 && <Calendar width={width} height={height} month={month} span={span} />}
        <Figure.Seal show={now.seal} variant="info" className="absolute top-1/2 left-1/3">
          nada muda no seu bolso ainda
        </Figure.Seal>
      </div>
    </div>
  );
}

function Calendar({ width, height, month, span }: { width: number; height: number; month: number; span: number }) {
  const bottom = height - 24;
  const top = 54;
  const x = (at: number) => LEFT + (at / span) * (width - LEFT);
  const y = (value: number) => bottom - (value / 150) * (bottom - top);
  const run = month - live;
  // De perto o calendário nomeia as fases; ao se afastar, fica só a data em que a medida vale
  const near = clampUnit((14 - span) / 6);
  const phases = [
    { from: sent, to: voted, label: "na fila", fill: "fill-muted-foreground/20" },
    { from: voted, to: live, label: "90 dias de espera", fill: "fill-primary/15" },
    ...(near > 0.02 ? [{ from: live, to: 6, label: "valendo", fill: "fill-success-soft" }] : []),
  ];
  const marks = [
    { at: sent, label: "10/mar", stroke: "stroke-muted-foreground" },
    { at: voted, label: "31/mar", stroke: "stroke-primary" },
    { at: live, label: "29/jun", stroke: "stroke-success" },
  ];
  const close = span < 12;
  const column = (width - LEFT) / span;
  const axis = Array.from({ length: Math.ceil(span) + 1 }, (_, index) => index).filter(
    (index) => (close || index % 6 === 4) && x(index) < width - 16,
  );

  return (
    <svg className="absolute inset-0 size-full overflow-visible">
      <Figure.SvgText kind="strong" x={0} y={17}>
        R$ 10 mil de compras custam a mais
      </Figure.SvgText>
      <Figure.SvgText kind="value" x={width} y={18} textAnchor="end" className="text-xl">
        {signedMoney(consumptionCost(run) + welfareCost(run))}
      </Figure.SvgText>
      {TICKS.map((tick) => (
        <g key={tick}>
          <line
            x1={LEFT}
            x2={width}
            y1={y(tick)}
            y2={y(tick)}
            className={tick === 0 ? "stroke-risk-base" : "stroke-border"}
          />
          <Figure.SvgText x={LEFT - 7} y={y(tick) + 4} textAnchor="end">
            R$ {tick}
          </Figure.SvgText>
        </g>
      ))}
      {phases.map((phase) => {
        const reached = Math.min(phase.to, Math.max(phase.from, month));
        return (
          <g key={phase.label}>
            <rect
              x={x(phase.from)}
              y={top}
              width={x(phase.to) - x(phase.from)}
              height={bottom - top}
              className="fill-card/55"
            />
            <rect
              x={x(phase.from)}
              y={top}
              width={x(reached) - x(phase.from)}
              height={bottom - top}
              className={phase.fill}
            />
            {near > 0.02 && (
              <Figure.SvgText
                kind="label"
                x={(x(phase.from) + x(phase.to)) / 2}
                y={top + 20}
                textAnchor="middle"
                opacity={near}
                className="text-xs"
              >
                {phase.label}
              </Figure.SvgText>
            )}
          </g>
        );
      })}
      {marks.map((mark) => (
        <g key={mark.label}>
          <line
            x1={x(mark.at)}
            x2={x(mark.at)}
            y1={top - 6}
            y2={bottom}
            strokeWidth={1.5}
            className={month >= mark.at - 0.001 ? mark.stroke : "stroke-input"}
          />
          {near > 0.02 && (
            <Figure.SvgText kind="value" x={x(mark.at)} y={top - 11} textAnchor="middle" opacity={near}>
              {mark.label}
            </Figure.SvgText>
          )}
        </g>
      ))}
      {near < 0.5 && (
        <Figure.SvgText kind="label" halo x={x(live) + 6} y={top + 18} opacity={1 - near}>
          vale desde 29/jun
        </Figure.SvgText>
      )}
      {/* Colunas por mês: o imposto embaixo e o auxílio em cima */}
      {Array.from({ length: Math.min(30, Math.max(0, Math.ceil(run))) }, (_, index) => {
        const at = Math.min(index + 1, run);
        const tax = consumptionCost(at);
        const aid = welfareCost(at);
        return (
          <g key={index}>
            <rect
              x={x(live + index) + 1}
              y={y(tax)}
              width={column - 2}
              height={y(0) - y(tax)}
              className="fill-destructive"
            />
            <rect
              x={x(live + index) + 1}
              y={y(tax + aid)}
              width={column - 2}
              height={Math.max(0, y(tax) - y(tax + aid) - 1)}
              className="fill-warning"
            />
          </g>
        );
      })}
      {axis.map((index) => {
        // O mês 0 do calendário é março
        const date = monthName(index + 2, YEAR);
        return (
          <Figure.SvgText key={index} x={x(index) + (close ? column / 2 : 0)} y={height - 7} textAnchor="middle">
            {close ? date.name : `${date.name}/${date.year % 100}`}
          </Figure.SvgText>
        );
      })}
      <line x1={x(month)} x2={x(month)} y1={top - 6} y2={bottom} strokeWidth={2} className="stroke-foreground" />
      <circle cx={x(month)} cy={bottom} r={4.5} className="fill-foreground" />
    </svg>
  );
}
