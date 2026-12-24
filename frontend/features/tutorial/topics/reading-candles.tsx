import { motion, useTransform } from "motion/react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { Candles } from "../figure/candles";
import { useMotionFlag, useTween } from "../figure/motion-core";
import {
  barAt,
  PATTERN_FALL,
  PATTERN_NEXT,
  PATTERN_RISE,
  PATTERN_SCORE,
  PATTERN_TIMELINE,
} from "../lib/concept-examples";
import { HAMMER_CANDLES, HAMMER_DAY, HAMMER_MISS_CANDLES } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";

const HAMMER = HAMMER_CANDLES[HAMMER_DAY]!;
// Caminho do preço no pregão do martelo: abertura, mínima, máxima e fechamento
const PATH = [
  [0, HAMMER.open],
  [0.45, HAMMER.low],
  [0.85, HAMMER.high],
  [1, HAMMER.close],
] as const;

const SLOT = PATTERN_FALL.length;
const SLOTS = SLOT + 1 + PATTERN_NEXT.length;
const WIDE = { top: 25.3, bottom: 23.2 } as const;
const MISSING = { top: 46, bottom: 36 } as const;
const FALLING = { top: 29.4, bottom: 23 } as const;
const BIG_WIDTH = 64;
const SMALL_WIDTH = 12;
const LAST = PATTERN_NEXT[PATTERN_NEXT.length - 1]![3];
const BODY = HAMMER.close - HAMMER.open;
const SHADOW = HAMMER.open - HAMMER.low;

const candleOf = ([open, high, low, close]: readonly [number, number, number, number]) => ({
  open,
  high,
  low,
  close,
});
const TWINS = [
  {
    title: "depois de uma queda",
    candles: [...PATTERN_FALL.map(candleOf), HAMMER],
    range: FALLING,
    ticks: [24, 26, 28],
    name: "martelo: sugere alta",
    variant: "info",
  },
  {
    title: "depois de uma alta",
    candles: [...PATTERN_RISE.map(candleOf), HAMMER],
    range: { top: 25.8, bottom: 22.4 },
    ticks: [23, 24, 25],
    name: "enforcado: sugere baixa",
    variant: "warning",
  },
] as const;

type Cue = (typeof PATTERN_TIMELINE)[number];

const mix = (from: number, to: number, t: number) => from + (to - from) * t;
const scale = (range: { top: number; bottom: number }) => (price: number) =>
  ((range.top - price) / (range.top - range.bottom)) * 100;
const px = (slot: number) => ((slot + 0.5) / SLOTS) * 100;
const wide = scale(WIDE);
const fallY = scale(FALLING);
const missY = scale(MISSING);

/** O rótulo de um dos quatro preços, ao lado da vela grande. */
function PriceLabel({ show, price, text, right }: { show: boolean; price: number; text: string; right?: boolean }) {
  return (
    <Figure.Pin show={show} left={50} top={wide(price)} anchor={cn("-translate-y-1/2", right ? "left-11" : "right-11")}>
      <Figure.Tag tone="foreground">
        {text} {displayMoney(price)}
      </Figure.Tag>
    </Figure.Pin>
  );
}

/** A vela se formando no fim de uma queda, os 5 pregões seguintes, um martelo que erra e a mesma forma depois de uma alta. */
export default function ReadingCandlesIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PATTERN_TIMELINE[beat] ?? PATTERN_TIMELINE[0];

  if (now.step === 3) return <MissScene now={now} />;
  if (now.step === 4) return <TwinScene named={now.named} />;
  return <HammerScene now={now} />;
}

/** Título e o que está em cena. */
function Header({ children }: { children: ReactNode }) {
  return (
    <div className="flex shrink-0 items-center justify-between gap-2">
      <Figure.Heading>Cada vela é um pregão</Figure.Heading>
      <Badge variant="secondary" size="chip" numeric>
        {children}
      </Badge>
    </div>
  );
}

/** A vela grande, a queda antes dela e os pregões em que o martelo acerta. */
function HammerScene({ now }: { now: Cue }) {
  const draw = useTween(now.draw, now.move, "linear");
  const shrink = useTween(now.shrink, now.move, "easeInOut");
  const fall = useTween(now.fall, now.move, "linear");
  const next = useTween(now.next, now.move, "linear");

  // Os preços já alcançados pelo pregão grande ligam o rótulo de cada um
  const reachedLow = useMotionFlag(draw, (value) => value >= PATH[1][0]);
  const reachedHigh = useMotionFlag(draw, (value) => value >= PATH[2][0]);
  const closed = useMotionFlag(draw, (value) => value >= 1);
  const big = now.shrink === 0;
  const played = useMotionFlag(next, (value) => value >= 0.5);
  const session = useTransform(
    next,
    (value) => `depois do martelo: pregão ${Math.ceil(value)} de ${PATTERN_NEXT.length}`,
  );
  const gridOpacity = useTransform(shrink, [0.4, 1], [0, 1]);

  return (
    <>
      <Header>{played ? <motion.span>{session}</motion.span> : big ? "um pregão" : "gráfico diário"}</Header>

      {/* O gráfico */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-3 right-3 bottom-3 left-14">
          <motion.div className="absolute inset-0" style={{ opacity: gridOpacity }}>
            <Figure.Grid ticks={[23, 24, 25, 26, 27, 28, 29]} y={fallY} format={displayMoneyWhole} />
          </motion.div>

          {/* A queda */}
          {PATTERN_FALL.map(([open, high, low, close], index) => (
            <Figure.MovingCandle
              key={index}
              of={[fall]}
              shape={(f = 0) => ({
                open,
                high,
                low,
                close,
                y: fallY,
                left: px(index),
                width: SMALL_WIDTH,
                opacity: f > index ? 1 : 0,
              })}
            />
          ))}

          {/* A vela grande, que encolhe até o lugar dela */}
          <Figure.MovingCandle
            of={[draw, shrink]}
            shape={(d = 0, s = 0) => ({
              ...barAt(PATH, d),
              y: (price) => mix(wide(price), fallY(price), s),
              left: mix(50, px(SLOT), s),
              width: mix(BIG_WIDTH, SMALL_WIDTH, s),
            })}
          />

          {/* Os pregões seguintes */}
          {PATTERN_NEXT.map(([open, high, low, close], index) => (
            <Figure.MovingCandle
              key={index}
              of={[next]}
              shape={(n = 0) => ({
                open,
                high,
                low,
                close,
                y: fallY,
                left: px(SLOT + 1 + index),
                width: SMALL_WIDTH,
                opacity: n > index ? 1 : 0,
              })}
            />
          ))}

          {/* Os quatro preços e as partes da vela */}
          <PriceLabel show={big && now.draw > 0} price={HAMMER.open} text="abertura" />
          <PriceLabel show={big && reachedLow} price={HAMMER.low} text="mínima" />
          <PriceLabel show={big && reachedHigh} price={HAMMER.high} text="máxima" right />
          <PriceLabel show={big && closed} price={HAMMER.close} text="fechamento" right />
          <Figure.Pin show={now.anatomy} left={50} top={wide((HAMMER.open + HAMMER.close) / 2)}>
            <span className="text-xs font-semibold text-white">corpo</span>
          </Figure.Pin>
          <Figure.Pin
            show={now.anatomy}
            left={50}
            top={wide((HAMMER.open + HAMMER.low) / 2)}
            anchor="left-3 -translate-y-1/2"
          >
            <Figure.Tag tone="muted">sombra</Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.green} left={50} top={96}>
            <Badge variant="info" size="sm">
              verde: fechou acima da abertura
            </Badge>
          </Figure.Pin>

          {/* A queda antes do martelo e a forma dele */}
          <Figure.Canvas>
            <line
              x1={px(0)}
              y1={fallY(29.2)}
              x2={px(SLOT - 1)}
              y2={fallY(26)}
              strokeWidth={1.5}
              strokeDasharray="5 4"
              vectorEffect="non-scaling-stroke"
              className={cn("stroke-muted-foreground transition-opacity", !now.measures && "opacity-0")}
            />
          </Figure.Canvas>
          <Figure.Pin show={now.measures} left={px(3)} top={fallY(29.1)} anchor="-translate-y-1/2">
            <Figure.Tag tone="muted">{PATTERN_FALL.length} pregões de queda</Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.measures} left={px(SLOT)} top={fallY(24.85)} anchor="left-3 -translate-y-1/2">
            <span className="grid">
              <Figure.Tag tone="foreground">corpo {displayMoney(BODY)}</Figure.Tag>
              <Figure.Tag tone="foreground">
                sombra {displayMoney(SHADOW)} = {Math.round(SHADOW / BODY)} × corpo
              </Figure.Tag>
            </span>
          </Figure.Pin>
          <Figure.Pin show={now.sellers} left={px(SLOT - 1.6)} top={fallY(23.9)}>
            <Figure.Tag tone="destructive" strong>
              ↓ vendedores
            </Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.buyers} left={px(SLOT + 1.8)} top={fallY(23.9)}>
            <Figure.Tag tone="success" strong>
              ↑ compradores
            </Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.hammer} left={px(SLOT)} top={fallY(23.2)}>
            <Badge variant="info" size="sm">
              martelo: sugere alta
            </Badge>
          </Figure.Pin>

          {/* O que aconteceu depois */}
          <Figure.Pin show={played} left={px(SLOT)} top={fallY(23.2)}>
            <Figure.Tag tone="primary" strong>
              martelo
            </Figure.Tag>
          </Figure.Pin>
          <Figure.Level show={now.hit} top={fallY(HAMMER.close)} tone="muted" from={px(SLOT)} />
          <Figure.Ruler show={now.hit} left={97} from={fallY(HAMMER.close)} to={fallY(LAST)} tone="success" />
          <Figure.Pin show={now.hit} left={97} top={fallY(28.4)} anchor="-translate-x-full -translate-y-1/2">
            <Figure.Tag tone="success" strong>
              +{displayPercent(LAST / HAMMER.close - 1, 1)}
            </Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.hit} left={100} top={fallY(23.4)} anchor="-translate-x-full -translate-y-1/2">
            <Badge variant="success" size="sm">
              acertou: +{displayPercent(LAST / HAMMER.close - 1, 1)} em {PATTERN_NEXT.length} pregões
            </Badge>
          </Figure.Pin>
        </div>
      </div>
    </>
  );
}

/** Outro martelo depois de outra queda: este erra, e o placar conta os acertos nesta ação. */
function MissScene({ now }: { now: Cue }) {
  const miss = useTween(now.miss, now.move, "linear");
  const missNext = useTween(now.missNext, now.move, "linear");
  const hammer = HAMMER_MISS_CANDLES[HAMMER_DAY]!;
  const last = HAMMER_MISS_CANDLES.at(-1)!.close;
  const change = displayPercent(last / hammer.close - 1, 1).replace("-", "−");
  const played = useMotionFlag(miss, (value) => value > HAMMER_DAY);

  return (
    <>
      <Header>outra queda, outro martelo</Header>

      <div className="relative min-h-0 flex-1">
        <div className="absolute top-3 right-3 bottom-3 left-14">
          <Figure.Grid ticks={[38, 40, 42, 44]} y={missY} format={displayMoneyWhole} />
          {HAMMER_MISS_CANDLES.map((candle, index) => {
            const after = index > HAMMER_DAY;
            return (
              <Figure.MovingCandle
                key={index}
                of={[after ? missNext : miss]}
                shape={(count = 0) => ({
                  ...candle,
                  y: missY,
                  left: px(index),
                  width: SMALL_WIDTH,
                  opacity: count > (after ? index - HAMMER_DAY - 1 : index) ? 1 : 0,
                })}
              />
            );
          })}

          <Figure.Pin show={played} left={px(HAMMER_DAY)} top={missY(37.9)}>
            <Figure.Tag tone="primary" strong>
              martelo
            </Figure.Tag>
          </Figure.Pin>
          <Figure.Level show={now.missed} top={missY(hammer.close)} tone="muted" from={px(HAMMER_DAY)} />
          <Figure.Ruler show={now.missed} left={97} from={missY(hammer.close)} to={missY(last)} tone="destructive" />
          <Figure.Pin show={now.missed} left={97} top={missY(41)} anchor="-translate-x-full -translate-y-1/2">
            <Figure.Tag tone="destructive" strong>
              {change}
            </Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.missed} left={0} top={missY(37)} anchor="-translate-y-1/2">
            <Badge variant="destructive" size="sm">
              errou: {change} em {PATTERN_NEXT.length} pregões
            </Badge>
          </Figure.Pin>

          {/* O placar do padrão */}
          <Figure.Pin show={now.score} left={100} top={missY(45)} anchor="-translate-x-full -translate-y-1/2">
            <span className="grid gap-1.5 text-right text-xs">
              <span>
                Martelo: acertou {PATTERN_SCORE.hits} de {PATTERN_SCORE.total} vezes nesta ação (
                {displayPercent(PATTERN_SCORE.hits / PATTERN_SCORE.total, 0)})
              </span>
              <span className="flex justify-end gap-0.5">
                {Array.from({ length: PATTERN_SCORE.total }, (_, index) => (
                  <i
                    key={index}
                    className={cn(
                      "size-2.5 rounded-[2px]",
                      index < PATTERN_SCORE.hits ? "bg-success" : "bg-destructive-soft",
                    )}
                  />
                ))}
              </span>
            </span>
          </Figure.Pin>
        </div>
      </div>
    </>
  );
}

/** A mesma vela depois de uma queda e depois de uma alta, lado a lado. */
function TwinScene({ named }: { named: boolean }) {
  return (
    <>
      <Header>a mesma vela</Header>

      <div className="grid min-h-0 flex-1 grid-cols-2 gap-4">
        {TWINS.map((twin) => (
          <div key={twin.title} className="flex min-h-0 flex-col gap-2">
            <span className="text-center text-xs text-secondary-foreground">{twin.title}</span>
            <Candles
              candles={twin.candles}
              shown={twin.candles.length}
              yMin={twin.range.bottom}
              yMax={twin.range.top}
              yTicks={twin.ticks}
              formatY={displayMoneyWhole}
              left={46}
            />
            <span className={cn("flex justify-center transition-opacity", !named && "opacity-0")}>
              <Badge variant={twin.variant} size="chip">
                {twin.name}
              </Badge>
            </span>
          </div>
        ))}
      </div>
    </>
  );
}
