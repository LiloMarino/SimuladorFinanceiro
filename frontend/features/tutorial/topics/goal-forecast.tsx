import { Flag } from "lucide-react";
import { motion, useTransform, type MotionValue } from "motion/react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useInstantMotion, useMotionFlag, useTween } from "../figure/motion-core";
import { pathOf, sample, useRevealClip } from "../figure/plot";
import { GOAL, GOAL_TIMELINE, goalPace, monthsToGoal } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const PAST = -12;
const FUTURE = 72;
const VALUE = { min: 700_000, max: 1_600_000 } as const;
const TICKS = [800_000, 1_000_000, 1_200_000, 1_400_000, 1_600_000];
const YEAR_MARKS = [-12, 0, 12, 24, 36, 48, 60, 72];
const START = GOAL.worth - GOAL.gain12;

// Posição no gráfico, em % da área de desenho: o mês (de hoje, negativo no passado) na horizontal e o patrimônio na vertical
const px = (month: number) => ((month - PAST) / (FUTURE - PAST)) * 100;
const py = (value: number) => ((VALUE.max - value) / (VALUE.max - VALUE.min)) * 100;

const PACES = [
  { key: "l1", pace: goalPace(), line: "stroke-primary", text: "text-primary", dot: "bg-primary" },
  { key: "l2", pace: goalPace(144_000), line: "stroke-success", text: "text-success", dot: "bg-success" },
  { key: "l3", pace: goalPace(96_000), line: "stroke-destructive", text: "text-destructive", dot: "bg-destructive" },
] as const;

const BASE_MONTHS = monthsToGoal(goalPace());

/** A previsão por extenso: o mês exato quando fecha, anos redondos nos ritmos de comparação. */
const forecastLabel = (months: number) =>
  Number.isInteger(months) ? `${months} meses` : `uns ${Math.round(months / 12)} anos`;

/** Último ano de patrimônio: sobe R$ 10.000 por mês, com a oscilação de um patrimônio de verdade. */
const historyAt = (month: number) =>
  GOAL.worth +
  (GOAL.gain12 / GOAL.window) * month +
  14_000 * Math.sin((Math.PI * (month - PAST)) / 12) * Math.sin(1.4 * month + 0.6);

const HISTORY_PATH = pathOf(sample(historyAt, PAST, 0, 60, { x: px, y: py }));

const tick = (value: number) => (value === 800_000 ? "800 mil" : `${displayNumber(value / 1_000_000, 1)} mi`);
const yearLabel = (month: number) => {
  if (month === 0) return "hoje";
  const years = Math.abs(month) / 12;
  const sign = month < 0 ? "−" : "+";
  return month === PAST || month === FUTURE ? `${sign}${years} ${years === 1 ? "ano" : "anos"}` : `${sign}${years}`;
};

/** Recorte que descobre uma reta de hoje até o mês `end` na mesma velocidade em que `progress` avança. */
function useLineClip(progress: MotionValue<number>, end: number) {
  return useTransform(progress, (value) => {
    const right = px(0) + (px(end) - px(0)) * Math.min(1, Math.max(0, value));
    return `inset(-8px ${100 - right}% -8px 0)`;
  });
}

function Forecast({
  pace,
  show,
  move,
  line,
  dot,
}: {
  pace: number;
  show: boolean;
  move: number;
  line: string;
  dot: string;
}) {
  const months = monthsToGoal(pace);
  const progress = useTween(show ? 1 : 0, move, "linear");
  const clip = useLineClip(progress, months);
  const arrived = useMotionFlag(progress, (value) => value >= 0.99);
  return (
    <>
      <motion.div className="absolute inset-0" style={{ clipPath: clip }}>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="size-full overflow-visible">
          <path
            d={pathOf([
              [px(0), py(GOAL.worth)],
              [px(months), py(GOAL.target)],
            ])}
            fill="none"
            strokeWidth={1.6}
            strokeDasharray="5 4"
            vectorEffect="non-scaling-stroke"
            className={line}
          />
        </svg>
      </motion.div>
      <div
        className="absolute size-2.5 -translate-x-1/2 -translate-y-1/2"
        style={{ left: `${px(months)}%`, top: `${py(GOAL.target)}%` }}
      >
        <Figure.Reveal show={arrived} enter="pop" className={cn("size-full rounded-full", dot)}>
          {null}
        </Figure.Reveal>
      </div>
    </>
  );
}

/** O patrimônio de hoje, o ritmo do último ano e a reta que cruza a meta, com o ritmo mudando a previsão. */
export default function GoalForecastIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = GOAL_TIMELINE[beat] ?? GOAL_TIMELINE[0];
  const instant = useInstantMotion();
  const road = useTween(now.road, now.move, "easeInOut");
  const history = useTween(now.hist ? 1 : 0, now.move, "easeInOut");
  const month = useTween(now.l1 ? BASE_MONTHS : 0, now.move, "linear");
  const historyClip = useRevealClip(history);
  const fill = useTransform(road, (value) => `${value * 100}%`);
  const badgeLeft = fill;
  const worthLabel = (value = 0) => displayMoneyWhole(value * GOAL.target);
  const lackLabel = (value = 0) => `faltam ${displayMoneyWhole(GOAL.target - value * GOAL.target)}`;
  const stairs = Array.from({ length: GOAL.window }, (_, index) => index);

  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>Meta de {displayMoneyWhole(GOAL.target)}</Figure.Heading>
        <Figure.MonthChip month={month} />
      </div>

      {/* Barra até a meta */}
      <div className="grid shrink-0 gap-1.5 pt-6">
        <div className="relative h-3 rounded-full bg-muted">
          <motion.i className="absolute inset-y-0 left-0 rounded-full bg-primary" style={{ width: fill }} />
          <motion.div className="absolute bottom-full -translate-x-1/2 pb-1" style={{ left: badgeLeft }}>
            <Badge variant="default" size="sm" numeric>
              <Figure.Live of={[road]} format={(value) => `${Math.round(value * 100)}%`} />
            </Badge>
          </motion.div>
          <Flag className="absolute top-1/2 -right-1 size-4 translate-x-full -translate-y-1/2 text-foreground" />
        </div>
        <div className="flex justify-between gap-2 font-mono text-xs">
          <b className="font-semibold">
            <Figure.Live of={[road]} format={worthLabel} />
          </b>
          <span className="text-secondary-foreground">
            <Figure.Live of={[road]} format={lackLabel} />
          </span>
        </div>
      </div>

      {/* Gráfico do patrimônio e das previsões */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-2 right-3 bottom-7 left-14">
          {TICKS.map((value) => (
            <div key={value} className="absolute inset-x-0 border-t border-border/70" style={{ top: `${py(value)}%` }}>
              <span className="absolute right-full -translate-y-1/2 pr-2 font-mono text-xs whitespace-nowrap text-secondary-foreground">
                {tick(value)}
              </span>
            </div>
          ))}
          {YEAR_MARKS.map((at) => (
            <span
              key={at}
              className={cn(
                "absolute top-full mt-1.5 -translate-x-1/2 font-mono text-xs whitespace-nowrap text-secondary-foreground",
                at === 0 && "font-semibold text-foreground",
              )}
              style={{ left: `${px(at)}%` }}
            >
              {yearLabel(at)}
            </span>
          ))}
          <i className="absolute inset-y-0 border-l border-dashed border-border" style={{ left: `${px(0)}%` }} />

          {/* A meta */}
          <div
            className="absolute right-0 border-t border-dashed border-foreground"
            style={{ left: `${px(0)}%`, top: `${py(GOAL.target)}%` }}
          >
            <span className="absolute bottom-full pb-0.5 text-xs whitespace-nowrap text-secondary-foreground">
              meta {displayMoneyWhole(GOAL.target)}
            </span>
          </div>

          {/* O último ano de patrimônio */}
          <motion.div className="absolute inset-0" style={{ clipPath: historyClip }}>
            <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="size-full overflow-visible">
              <path
                d={HISTORY_PATH}
                fill="none"
                strokeWidth={1.8}
                vectorEffect="non-scaling-stroke"
                className="stroke-muted-foreground"
              />
            </svg>
          </motion.div>
          <div
            className="absolute size-2.5 -translate-x-1/2 -translate-y-1/2"
            style={{ left: `${px(0)}%`, top: `${py(GOAL.worth)}%` }}
          >
            <Figure.Reveal show={now.hist} enter="pop" className="size-full rounded-full bg-foreground">
              {null}
            </Figure.Reveal>
          </div>

          {/* A escadinha: R$ 10.000 a cada mês do último ano */}
          {stairs.map((index) => {
            const low = START + (GOAL.gain12 / GOAL.window) * index;
            return (
              <i
                key={index}
                className={cn(
                  "absolute origin-bottom bg-primary transition-[opacity,transform] duration-300 ease-[cubic-bezier(0,0,0.58,1)]",
                  (instant || !now.stairs) && "transition-none",
                  now.stairs ? "scale-y-100 opacity-100" : "scale-y-0 opacity-0",
                )}
                style={{
                  left: `${px(PAST + index)}%`,
                  width: `${px(PAST + 1) - px(PAST)}%`,
                  top: `${py(low + GOAL.gain12 / GOAL.window)}%`,
                  height: `${(GOAL.gain12 / GOAL.window / (VALUE.max - VALUE.min)) * 100}%`,
                  transitionDelay: instant || !now.stairs ? undefined : `${index * 70}ms`,
                }}
              />
            );
          })}

          {/* A soma dos 12 degraus */}
          <Figure.Reveal show={now.bracket} className="absolute inset-0">
            <i
              className="absolute w-1.5 rounded-r-sm border-y border-r border-foreground/60"
              style={{
                left: `calc(${px(0)}% + 6px)`,
                top: `${py(GOAL.worth)}%`,
                height: `${(GOAL.gain12 / (VALUE.max - VALUE.min)) * 100}%`,
              }}
            />
            <div
              className="absolute grid gap-1"
              style={{ left: `calc(${px(0)}% + 20px)`, top: `${py(GOAL.worth - 20_000)}%` }}
            >
              <Badge variant="default" size="sm" numeric>
                +{displayMoneyWhole(GOAL.gain12)} em {GOAL.window} meses
              </Badge>
              <Badge variant="inverse" size="sm" numeric>
                = {displayMoneyWhole(GOAL.gain12 / GOAL.window)} por mês
              </Badge>
            </div>
          </Figure.Reveal>

          {/* As previsões */}
          {PACES.map(({ key, pace, line, dot }) => (
            <Forecast key={key} pace={pace} show={now[key]} move={now.move} line={line} dot={dot} />
          ))}
          <div
            className="absolute grid gap-0.5"
            style={{ left: `calc(${px(0)}% + 8px)`, top: `calc(${py(GOAL.target)}% + 14px)` }}
          >
            {PACES.map(({ key, pace, text }) => (
              <Figure.Reveal key={key} show={now[key]} className={cn("font-mono text-xs whitespace-nowrap", text)}>
                {displayMoneyWhole(pace)}/mês: {forecastLabel(monthsToGoal(pace))}
              </Figure.Reveal>
            ))}
          </div>
        </div>
      </div>
    </>
  );
}
