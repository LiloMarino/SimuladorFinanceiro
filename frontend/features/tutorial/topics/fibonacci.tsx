import { Ruler as RulerIcon } from "lucide-react";
import { motion, useTransform } from "motion/react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useInstantMotion, useTween } from "../figure/motion-core";
import { valueAtIndex, type Point } from "../figure/plot";
import {
  FIB_BOTTOM,
  FIB_FAILURE,
  FIB_PULLBACK,
  FIB_RISE,
  FIB_SWING,
  FIB_TIMELINE,
  retracement,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { low: LOW, high: HIGH } = FIB_SWING;
const RISE = HIGH - LOW;
const TOP = 22;
const BOTTOM = 9.5;
const TICKS = [10, 12, 14, 16, 18, 20];
const HALF = retracement(0.5);
const HELD = retracement(0.382);
const LAST_LINE = retracement(0.618);

// Os pregões do gráfico: a subida, a correção que volta e, no lugar da volta, a queda que passa direto
const RISE_END = FIB_RISE.length - 1;
const FORK = RISE_END + FIB_BOTTOM;
const SLOTS = RISE_END + FIB_PULLBACK.length + 1;

// Posição no gráfico, em % da área de desenho: o pregão na horizontal e o preço na vertical
const px = (day: number) => (day / SLOTS) * 100;
const py = (price: number) => ((TOP - price) / (TOP - BOTTOM)) * 100;

const series = (prices: readonly number[], from: number): Point[] =>
  prices.map((price, index) => [px(from + index), py(price)] as const);
const RISE_LINE = series(FIB_RISE, 0);
const DOWN_LINE = series(FIB_PULLBACK.slice(0, FIB_BOTTOM + 1), RISE_END);
const BACK_LINE = series(FIB_PULLBACK.slice(FIB_BOTTOM), FORK);
const FAILURE_LINE = series(FIB_FAILURE, FORK);

/** Os níveis na ordem em que são traçados; `order` é o valor de `lines` que liga cada um. */
const LEVELS = [
  { share: 0, order: 1, line: "border-muted-foreground", text: "text-secondary-foreground" },
  { share: 1, order: 1, line: "border-muted-foreground", text: "text-secondary-foreground" },
  { share: 0.236, order: 2, line: "border-chart-2", text: "text-chart-2" },
  { share: 0.382, order: 3, line: "border-chart-1", text: "text-chart-1" },
  { share: 0.5, order: 4, line: "border-chart-4", text: "text-chart-4" },
  { share: 0.618, order: 5, line: "border-chart-6", text: "text-chart-6" },
] as const;

const lost = (price: number) => displayMoney(HIGH - price);
const share = (value: number) => displayPercent(value, value * 100 === Math.round(value * 100) ? 0 : 1);

/** A subida, os dois cliques, os níveis correndo e a barra do ganho esvaziando enquanto o preço devolve. */
export default function FibonacciIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FIB_TIMELINE[beat] ?? FIB_TIMELINE[0];
  const instant = useInstantMotion();
  const rise = useTween(now.rise, now.move, "linear");
  const pullback = useTween(now.pullback, now.move, "linear");
  const failure = useTween(now.failure, now.move, "linear");
  const down = useTransform(pullback, (value) => Math.min(value, FIB_BOTTOM));
  const back = useTransform(pullback, (value) => value - FIB_BOTTOM);
  const price = useTransform([rise, pullback, failure], ([r = 0, p = 0, f = 0]: number[]) => {
    if (f > 0) return valueAtIndex(FIB_FAILURE, f);
    return p > 0 ? valueAtIndex(FIB_PULLBACK, p) : valueAtIndex(FIB_RISE, r);
  });
  const barTop = useTransform(price, (value) => `${py(value)}%`);
  const barHeight = useTransform(price, (value) => `${py(LOW) - py(value)}%`);
  const gapHeight = useTransform(price, (value) => `${py(value) - py(HIGH)}%`);
  const broke = now.failure > 0;
  const cursor = now.clicks === 2 ? { left: px(RISE_END), top: py(HIGH) } : { left: px(0), top: py(LOW) };

  return (
    <>
      {/* Título e ferramenta */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>
          A subida de {displayMoney(LOW)} a {displayMoney(HIGH)}
        </Figure.Heading>
        <Badge variant="outline" size="chip">
          <RulerIcon />
          Fibonacci · tecla F
        </Badge>
      </div>

      {/* Gráfico, nomes dos níveis e a barra do ganho */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-2 right-64 bottom-6 left-12">
          <Figure.Grid ticks={TICKS} y={py} format={displayMoneyWhole} />
          <span className="absolute top-full right-0 mt-2 text-xs text-secondary-foreground">pregões →</span>

          {/* Os níveis correm do fim para o começo da subida, e o nome de cada um fica fora do gráfico */}
          {LEVELS.map((level) => {
            const value = retracement(level.share);
            const shown = now.lines >= level.order;
            const crossed = broke && level.share >= 0.382 && level.share < 1;
            return (
              <div key={level.share}>
                <i
                  className={cn(
                    "absolute inset-x-0 origin-right border-t-[1.5px] transition-transform duration-500 motion-reduce:transition-none",
                    instant && "transition-none",
                    crossed ? "border-dashed border-destructive" : level.line,
                    now.held && level.share === 0.382 && "border-t-[3px]",
                    shown ? "scale-x-100" : "scale-x-0",
                  )}
                  style={{ top: `${py(value)}%` }}
                />
                <span
                  className={cn(
                    "absolute left-full -translate-y-1/2 pl-1.5 font-mono text-xs whitespace-nowrap transition-opacity",
                    crossed ? "text-destructive" : level.text,
                    !shown && "opacity-0",
                  )}
                  style={{ top: `${py(value)}%` }}
                >
                  {share(level.share)} · {displayMoney(value)}
                </span>
              </div>
            );
          })}

          {/* O preço */}
          <Figure.Canvas>
            <Figure.Trace points={RISE_LINE} progress={rise} className="stroke-foreground" />
            <Figure.Trace points={DOWN_LINE} progress={down} className="stroke-foreground" />
            <g className={cn("transition-opacity", now.faded && "opacity-25")}>
              <Figure.Trace points={BACK_LINE} progress={back} className="stroke-foreground" />
            </g>
            <Figure.Trace points={FAILURE_LINE} progress={failure} className="stroke-destructive" dashed />
          </Figure.Canvas>

          {/* Os dois cliques da ferramenta */}
          <Figure.Dot show={now.clicks >= 1} left={px(0)} top={py(LOW)} tone="primary" />
          <Figure.Dot show={now.clicks >= 2} left={px(RISE_END)} top={py(HIGH)} tone="primary" />
          <Figure.Pin show={now.clicks >= 1 && now.lines === 0} left={px(1)} top={py(LOW)} anchor="translate-y-0.5">
            <Figure.Tag tone="primary">1º clique: mínima {displayMoney(LOW)}</Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.clicks >= 2 && now.lines === 0} left={px(RISE_END)} top={py(21.2)}>
            <Figure.Tag tone="primary">2º clique: máxima {displayMoney(HIGH)}</Figure.Tag>
          </Figure.Pin>
          <Figure.Ruler
            show={now.clicks >= 2 && now.lines === 0}
            left={px(24)}
            from={py(LOW)}
            to={py(HIGH)}
            tone="primary"
          />
          <Figure.Pin
            show={now.clicks >= 2 && now.lines === 0}
            left={px(24)}
            top={py(15)}
            anchor="translate-x-2 -translate-y-1/2"
          >
            <Figure.Tag tone="primary">{displayMoney(RISE)} de subida</Figure.Tag>
          </Figure.Pin>
          {now.clicks > 0 && now.lines === 0 && (
            <motion.svg
              aria-hidden
              viewBox="0 0 14 21"
              className="absolute h-5.5 w-3.5 overflow-visible"
              initial={false}
              animate={{ left: `${cursor.left}%`, top: `${cursor.top}%` }}
              transition={{ duration: instant ? 0 : 0.5, ease: "easeInOut" }}
            >
              <path
                d="M0,0 L0,17 L4.5,13 L8,20.5 L11,19 L7.6,11.8 L13.5,11.8 Z"
                className="fill-foreground stroke-background"
              />
            </motion.svg>
          )}

          {/* A conta de um nível, acima do topo da subida */}
          <Figure.Pin show={now.math} left={0} top={py(21.2)} anchor="-translate-y-1/2">
            <Badge variant="info" size="sm" numeric>
              {displayMoney(HIGH)} − {share(0.236)} × {displayMoney(RISE)} = {displayMoney(retracement(0.236))}
            </Badge>
          </Figure.Pin>

          {/* O que o preço fez */}
          <Figure.Pin show={now.stopped} left={100} top={py(11)} anchor="-translate-x-full -translate-y-1/2">
            <Badge variant="success" size="sm">
              parou perto de {displayMoney(HELD)} e voltou
            </Badge>
          </Figure.Pin>
          <Figure.Pin show={now.warned} left={100} top={py(11.2)} anchor="-translate-x-full -translate-y-1/2">
            <Badge variant="destructive" size="note" className="w-44">
              abaixo de {share(0.618)} ({displayMoney(LAST_LINE)}): sobra pouco do ganho
            </Badge>
          </Figure.Pin>
        </div>

        {/* A barra do ganho: o que ainda está no preço cheio, o que já voltou em vermelho claro */}
        <div className="absolute top-2 right-0 bottom-6 w-30">
          <span
            className="absolute left-0 -translate-y-full pb-1 text-xs font-semibold whitespace-nowrap"
            style={{ top: `${py(HIGH)}%` }}
          >
            ganho de {displayMoneyWhole(RISE)}
          </span>
          <motion.i
            className="absolute left-0 w-4 bg-destructive-soft"
            style={{ top: `${py(HIGH)}%`, height: gapHeight }}
          />
          <motion.i className="absolute left-0 w-4 bg-primary" style={{ top: barTop, height: barHeight }} />
          <span
            className="absolute left-0 pt-1 font-mono text-xs leading-tight whitespace-pre text-destructive"
            style={{ top: `${py(LOW)}%` }}
          >
            <Figure.Live
              of={[price]}
              format={(value) => (value < HIGH && now.pullback > 0 ? `agora:\nperdeu ${lost(value)}` : "")}
            />
          </span>
          <Figure.Pin show={now.lines >= 4 && now.pullback === 0} left={0} top={py(HALF)} anchor="-translate-y-1/2">
            <span className="flex items-center gap-1">
              <i className="w-5 border-t-2 border-foreground" />
              <span className="font-mono text-xs leading-tight">
                metade:
                <br />
                {displayMoneyWhole(HIGH - HALF)} de {displayMoneyWhole(RISE)}
              </span>
            </span>
          </Figure.Pin>
          <Figure.Pin show={now.marked} left={0} top={py(HELD)} anchor="-translate-y-1/2">
            <span className="flex items-center gap-1">
              <i className="w-5 border-t-2 border-dashed border-foreground" />
              <span className="font-mono text-xs leading-tight font-semibold">
                no fundo:
                <br />
                perdeu R$ {displayNumber(HIGH - HELD)}
                <br />
                de {displayMoneyWhole(RISE)}
              </span>
            </span>
          </Figure.Pin>
        </div>
      </div>
    </>
  );
}
