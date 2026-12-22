import { motion, useTransform } from "motion/react";
import { ArrowDown, ArrowUp, Calendar, Lock } from "lucide-react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { SPRING, SPRING_SOFT, useInstantMotion, useMotionFlag, useTween } from "../figure/motion-core";
import {
  ipcaAt,
  ipcaPlusRate,
  selicAt,
  todayFixedRate,
  TREASURY_BONDS,
  TREASURY_BONDS_TIMELINE,
  TREASURY_RULER,
  treasuryEquivalents,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

type Timeline = (typeof TREASURY_BONDS_TIMELINE)[number];

// Escala vertical das lanes, em % ao ano, e a de barras da comparação
const RATE_MIN = 9;
const RATE_MAX = 18;
const GRID = [10, 14, 18];
const BAR_MAX = 16;
const MONTH_STEP = 0.1;
const MONTHS = Array.from({ length: Math.round(12 / MONTH_STEP) + 1 }, (_, index) => index * MONTH_STEP);

const percent = (value: number) => `${displayNumber(value)}%`;
const rulerPct = (rate: number) => ((rate - TREASURY_RULER.min) / (TREASURY_RULER.max - TREASURY_RULER.min)) * 100;
const monthPct = (month: number) => (month / 12) * 100;
const ratePct = (rate: number) => ((RATE_MAX - rate) / (RATE_MAX - RATE_MIN)) * 100;
const pathOf = (rateAt: (month: number) => number) =>
  MONTHS.map((month, index) => `${index === 0 ? "M" : "L"}${monthPct(month)},${ratePct(rateAt(month))}`).join(" ");

interface Lane {
  key: "selic" | "fixed" | "ipca";
  name: string;
  /** A classe da cor do título, nos mesmos tokens do gráfico do jogo. */
  dot: string;
  text: string;
  stroke: string;
  ring: string;
  indicator: "Selic" | "IPCA";
  indicatorAt: (month: number) => number;
  rateAt: (month: number) => number;
  how: ReactNode;
}

const LANES: readonly Lane[] = [
  {
    key: "selic",
    name: "Tesouro Selic",
    dot: "bg-chart-1",
    text: "text-chart-1",
    stroke: "stroke-chart-1",
    ring: "border-chart-1",
    indicator: "Selic",
    indicatorAt: selicAt,
    rateAt: (month) => selicAt(month) + TREASURY_BONDS.selicSpread,
    how: "Selic + 0,10%",
  },
  {
    key: "fixed",
    name: "Tesouro Prefixado",
    dot: "bg-chart-7",
    text: "text-chart-7",
    stroke: "stroke-chart-7",
    ring: "border-chart-7",
    indicator: "Selic",
    indicatorAt: selicAt,
    rateAt: () => TREASURY_BONDS.fixedRate,
    how: (
      <span className="inline-flex items-center gap-1">
        <Lock className="size-3" />
        travado na compra
      </span>
    ),
  },
  {
    key: "ipca",
    name: "Tesouro IPCA+",
    dot: "bg-chart-4",
    text: "text-chart-4",
    stroke: "stroke-chart-4",
    ring: "border-chart-4",
    indicator: "IPCA",
    indicatorAt: ipcaAt,
    rateAt: (month) => ipcaPlusRate(ipcaAt(month)),
    how: `IPCA + ${displayNumber(TREASURY_BONDS.ipcaSpread)}%`,
  },
];

const PATHS = {
  selic: pathOf((month) => selicAt(month) + TREASURY_BONDS.selicSpread),
  fixed: pathOf(() => TREASURY_BONDS.fixedRate),
  ipca: pathOf((month) => ipcaPlusRate(ipcaAt(month))),
  selicIndicator: pathOf(selicAt),
};

/** A opacidade de cada lane: a acesa em cheio, as já vistas a 60% e as que ainda vêm a 35%. */
function laneOpacity(focus: Timeline["focus"], index: number) {
  if (focus === "all") return "opacity-100";
  if (focus === "compare") return index === 1 ? "opacity-100" : "opacity-30";
  const current = LANES.findIndex((lane) => lane.key === focus);
  return index === current ? "opacity-100" : index < current ? "opacity-60" : "opacity-35";
}

function LaneRow({ lane, index, now, month }: { lane: Lane; index: number; now: Timeline; month: number }) {
  // O mês anda em ritmo constante pelo trecho; o ponto, a linha e os números seguem o mesmo valor
  const monthNow = useTween(month, now.move, "linear");
  const clip = useTransform(monthNow, (value) => `inset(-6px ${100 - monthPct(value)}% -6px 0)`);
  const left = useTransform(monthNow, (value) => `${monthPct(value)}%`);
  const top = useTransform(monthNow, (value) => `${ratePct(lane.rateAt(value))}%`);
  const selicTop = useTransform(monthNow, (value) => `${ratePct(selicAt(value))}%`);
  const selicOpacity = useTransform(monthNow, (value) => (value === 0 ? 0 : 1));
  const trend = useTransform(monthNow, (value) => {
    const change = lane.indicatorAt(Math.min(12, value + 0.15)) - lane.indicatorAt(value);
    return value > 0 && value < 12 && Math.abs(change) > 0.004 ? Math.sign(change) : 0;
  });
  const rising = useMotionFlag(trend, (value) => value > 0);
  const falling = useMotionFlag(trend, (value) => value < 0);
  const path = PATHS[lane.key];

  return (
    <div
      className={cn(
        "grid min-h-0 flex-1 grid-cols-[minmax(0,8.5rem)_minmax(0,1fr)_minmax(0,5.5rem)] items-center gap-2 rounded-xl border bg-card px-3 py-1.5 transition-opacity duration-300 ease-[cubic-bezier(0,0,0.58,1)] motion-reduce:transition-none",
        laneOpacity(now.focus, index),
      )}
    >
      <div className="grid gap-0.5">
        <b className="flex items-center gap-1.5 text-[13px] font-semibold">
          <i className={cn("size-2 rounded-full", lane.dot)} />
          {lane.name}
        </b>
        <span className="flex items-center gap-1 text-xs text-secondary-foreground">
          {lane.indicator}{" "}
          <b className="font-mono font-semibold text-foreground">
            <Figure.Live of={[monthNow]} format={(value) => percent(lane.indicatorAt(value))} />
          </b>
          {rising && <ArrowUp className="size-3" />}
          {falling && <ArrowDown className="size-3" />}
        </span>
        <span className="text-xs text-muted-foreground">{lane.how}</span>
      </div>

      {/* Gráfico de 12 meses */}
      <div className="relative ml-8 h-full min-h-10">
        {GRID.map((value) => (
          <div key={value} className="absolute inset-x-0 border-t" style={{ top: `${ratePct(value)}%` }}>
            <span className="absolute right-full -translate-y-1/2 pr-1.5 font-mono text-xs text-secondary-foreground">
              {value}%
            </span>
          </div>
        ))}
        <motion.svg
          aria-hidden
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
          className="absolute inset-0 size-full overflow-visible"
          style={{ clipPath: clip }}
        >
          {lane.key === "fixed" && (
            <path
              d={PATHS.selicIndicator}
              fill="none"
              className="stroke-risk-base"
              strokeWidth={1.5}
              strokeDasharray="4 3"
              vectorEffect="non-scaling-stroke"
            />
          )}
          <path
            d={path}
            fill="none"
            className={lane.stroke}
            strokeWidth={2.5}
            strokeLinejoin="round"
            vectorEffect="non-scaling-stroke"
          />
        </motion.svg>
        {lane.key === "fixed" && (
          <motion.span
            className="absolute ml-1.5 -translate-y-1/2 font-mono text-xs text-secondary-foreground"
            style={{ left, top: selicTop, opacity: selicOpacity }}
          >
            Selic
          </motion.span>
        )}
        <motion.span
          className={cn(
            "absolute size-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-[2.5px] bg-card",
            lane.ring,
          )}
          style={{ left, top }}
        />
      </div>

      <div className="grid justify-items-end">
        <b className={cn("font-mono text-lg font-semibold", lane.text)}>
          <Figure.Live of={[monthNow]} format={(value) => percent(lane.rateAt(value))} />
        </b>
        <small className="text-xs text-muted-foreground">ao ano</small>
      </div>
    </div>
  );
}

function Marker({ lane, label, rate, show }: { lane: Lane; label: string; rate: number; show: boolean }) {
  return (
    <Figure.Reveal
      show={show}
      enter="drop"
      className={cn("absolute top-0 grid -translate-x-1/2 justify-items-center gap-0.5", lane.text)}
    >
      <small className="text-xs text-secondary-foreground">{label}</small>
      <b className="font-mono text-sm font-semibold">{percent(rate)}</b>
      <i className={cn("size-3 rounded-full border-[2.5px] bg-card", lane.ring)} />
    </Figure.Reveal>
  );
}

function CompareRow({
  show,
  label,
  total,
  children,
}: {
  show: boolean;
  label: ReactNode;
  total: string;
  children: ReactNode;
}) {
  return (
    <Figure.Reveal show={show} className="grid grid-cols-[minmax(0,12rem)_minmax(0,1fr)_auto] items-center gap-2.5">
      <span className="flex items-center gap-1.5 text-[13px] text-secondary-foreground">{label}</span>
      <span className="flex h-3 overflow-hidden rounded-full bg-muted">{children}</span>
      <b className="font-mono text-sm font-semibold">{total}</b>
    </Figure.Reveal>
  );
}

/** Trecho da barra que cresce de lado, com a mola suave da barra principal e a viva do selo de prêmio. */
function Bar({
  rate,
  on,
  className,
  lively = false,
}: {
  rate: number;
  on: boolean;
  className: string;
  lively?: boolean;
}) {
  const instant = useInstantMotion();
  return (
    <motion.i
      className={cn("h-full", className)}
      initial={false}
      animate={{ width: on ? `${(rate / BAR_MAX) * 100}%` : "0%" }}
      transition={instant ? { duration: 0 } : lively ? SPRING : SPRING_SOFT}
    />
  );
}

/** Os três títulos num ano de exemplo, o Equivale hoje que os põe na mesma régua e a taxa de hoje de um Prefixado novo. */
export default function TreasuryBondsIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = TREASURY_BONDS_TIMELINE[beat] ?? TREASURY_BONDS_TIMELINE[0];
  const equivalents = treasuryEquivalents();
  const active = LANES.findIndex((lane) => lane.key === now.focus);
  const activeMonth = active >= 0 ? now.months[active] : null;
  const badgeMonth = useTween(activeMonth ?? 0, now.move, "linear");

  return (
    <>
      {/* Cabeçalho */}
      <div className="flex items-center gap-2">
        <Figure.Heading>Os três títulos quando os indicadores mudam</Figure.Heading>
        <Badge variant="outline" className="ml-auto">
          <Calendar className="size-3.5" />
          {activeMonth === null ? (
            "hoje"
          ) : (
            <>
              mês <Figure.Live of={[badgeMonth]} format={(value) => String(Math.round(value))} />
            </>
          )}
        </Badge>
      </div>

      {/* Lanes */}
      <div className="flex min-h-0 flex-1 flex-col gap-2">
        {LANES.map((lane, index) => (
          <LaneRow key={lane.key} lane={lane} index={index} now={now} month={now.months[index] ?? 0} />
        ))}
      </div>

      {/* Equivale hoje e comparação */}
      <div className="relative h-28 shrink-0">
        <Figure.Reveal show={now.focus === "all"} className="absolute inset-0 rounded-xl border bg-card px-3 py-2">
          <p className="text-[13px] text-secondary-foreground">
            <b className="font-semibold text-foreground">Equivale hoje</b> · quanto cada um rende ao ano com os
            indicadores de hoje
          </p>
          <div className="relative mx-6 mt-2 h-14">
            <span aria-hidden className="absolute inset-x-0 bottom-5 h-px bg-input" />
            {Array.from(
              { length: TREASURY_RULER.max - TREASURY_RULER.min + 1 },
              (_, index) => TREASURY_RULER.min + index,
            ).map((rate) => (
              <span
                key={rate}
                className="absolute bottom-0 -translate-x-1/2 font-mono text-xs text-secondary-foreground"
                style={{ left: `${rulerPct(rate)}%` }}
              >
                {rate}%
              </span>
            ))}
            {[
              { lane: LANES[0], label: "Selic", rate: equivalents.selic },
              { lane: LANES[1], label: "Prefixado", rate: equivalents.fixed },
              { lane: LANES[2], label: "IPCA+", rate: equivalents.ipca },
            ].map(({ lane, label, rate }, index) =>
              lane ? (
                <div key={label} className="absolute top-0 bottom-5" style={{ left: `${rulerPct(rate)}%` }}>
                  <Marker lane={lane} label={label} rate={rate} show={now.ruler > index} />
                </div>
              ) : null,
            )}
          </div>
        </Figure.Reveal>

        <div
          className={cn(
            "absolute inset-0 grid content-start gap-2.5 rounded-xl border bg-card px-3 py-3 transition-opacity duration-300 ease-[cubic-bezier(0,0,0.58,1)] motion-reduce:transition-none",
            now.focus !== "compare" && "opacity-0",
          )}
        >
          <CompareRow
            show={now.compare >= 1}
            label={
              <>
                <Lock className="size-3.5" />O seu Prefixado, comprado antes
              </>
            }
            total={percent(TREASURY_BONDS.fixedRate)}
          >
            <Bar rate={TREASURY_BONDS.fixedRate} on={now.compare >= 1} className="bg-chart-7" />
          </CompareRow>
          <CompareRow show={now.compare >= 2} label="Um Prefixado novo, hoje" total={percent(todayFixedRate())}>
            <Bar rate={TREASURY_BONDS.todayBase} on={now.compare >= 2} className="bg-risk-base" />
            <Bar rate={TREASURY_BONDS.todayPremium} on={now.compare >= 3} className="bg-risk-premium" lively />
          </CompareRow>
          <Figure.Reveal
            show={now.compare >= 4}
            className="flex flex-wrap gap-x-3 gap-y-1 text-xs whitespace-nowrap text-secondary-foreground"
          >
            <span className="inline-flex items-center gap-1.5">
              <i className="size-2.5 rounded-sm bg-risk-base" />
              <span>
                taxa base <b className="font-mono font-semibold text-foreground">{percent(TREASURY_BONDS.todayBase)}</b>
                : juros e inflação
              </span>
            </span>
            <span className="inline-flex items-center gap-1.5">
              <i className="size-2.5 rounded-sm bg-risk-premium" />
              <span>
                <b className="font-mono font-semibold text-warning">+{displayNumber(TREASURY_BONDS.todayPremium)}</b>{" "}
                pontos de prêmio de risco do país
              </span>
            </span>
          </Figure.Reveal>
        </div>
      </div>
    </>
  );
}
