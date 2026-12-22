import { motion, useTransform } from "motion/react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useMotionFlag, useTween } from "../figure/motion-core";
import {
  barAt,
  PATTERN_FALL,
  PATTERN_NEXT,
  PATTERN_RISE,
  PATTERN_SCORE,
  PATTERN_TIMELINE,
} from "../lib/concept-examples";
import { HAMMER_CANDLES, HAMMER_DAY } from "../lib/indicator-examples";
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
const FALLING = { top: 29.4, bottom: 23 } as const;
const RISING = { top: 25.8, bottom: 22.4 } as const;
const BIG_WIDTH = 64;
const SMALL_WIDTH = 12;
const LAST = PATTERN_NEXT[PATTERN_NEXT.length - 1]![3];
const BODY = HAMMER.close - HAMMER.open;
const SHADOW = HAMMER.open - HAMMER.low;

const mix = (from: number, to: number, t: number) => from + (to - from) * t;
const scale = (range: { top: number; bottom: number }) => (price: number) =>
  ((range.top - price) / (range.top - range.bottom)) * 100;
const px = (slot: number) => ((slot + 0.5) / SLOTS) * 100;
const wide = scale(WIDE);
const fallY = scale(FALLING);
const riseY = scale(RISING);
const morphed = (t: number) =>
  scale({ top: mix(FALLING.top, RISING.top, t), bottom: mix(FALLING.bottom, RISING.bottom, t) });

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

/** A vela se formando, indo para o fim de uma queda, os 5 pregões seguintes e a mesma forma depois de uma alta. */
export default function ReadingCandlesIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PATTERN_TIMELINE[beat] ?? PATTERN_TIMELINE[0];
  const draw = useTween(now.draw, now.move, "linear");
  const shrink = useTween(now.shrink, now.move, "easeInOut");
  const fall = useTween(now.fall, now.move, "linear");
  const next = useTween(now.next, now.move, "linear");
  const morph = useTween(now.morph, now.move, "easeInOut");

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
      {/* Título e o que está em cena */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>Cada vela é um pregão</Figure.Heading>
        <Badge variant="secondary" size="chip" numeric>
          {played && now.morph === 0 ? <motion.span>{session}</motion.span> : big ? "um pregão" : "gráfico diário"}
        </Badge>
      </div>

      {/* O gráfico */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-3 right-3 bottom-3 left-14">
          <motion.div className="absolute inset-0" style={{ opacity: gridOpacity }}>
            {now.morph === 0 ? (
              <Figure.Grid ticks={[23, 24, 25, 26, 27, 28, 29]} y={fallY} format={displayMoneyWhole} />
            ) : (
              <Figure.Grid ticks={[23, 24, 25]} y={riseY} format={displayMoneyWhole} />
            )}
          </motion.div>

          {/* A queda, que vira alta */}
          {PATTERN_FALL.map(([open, high, low, close], index) => (
            <Figure.MovingCandle
              key={index}
              of={[fall, morph]}
              shape={(f = 0, t = 0) => {
                const [o, h, l, c] = PATTERN_RISE[index]!;
                return {
                  open: mix(open, o, t),
                  high: mix(high, h, t),
                  low: mix(low, l, t),
                  close: mix(close, c, t),
                  y: morphed(t),
                  left: px(index),
                  width: SMALL_WIDTH,
                  opacity: f > index ? 1 : 0,
                };
              }}
            />
          ))}

          {/* A vela grande, que encolhe até o lugar dela */}
          <Figure.MovingCandle
            of={[draw, shrink, morph]}
            shape={(d = 0, s = 0, t = 0) => {
              const chart = morphed(t);
              return {
                ...barAt(PATH, d),
                y: (price) => mix(wide(price), chart(price), s),
                left: mix(50, px(SLOT), s),
                width: mix(BIG_WIDTH, SMALL_WIDTH, s),
              };
            }}
          />

          {/* Os pregões seguintes */}
          {PATTERN_NEXT.map(([open, high, low, close], index) => (
            <Figure.MovingCandle
              key={index}
              of={[next, morph]}
              shape={(n = 0, t = 0) => ({
                open,
                high,
                low,
                close,
                y: fallY,
                left: px(SLOT + 1 + index),
                width: SMALL_WIDTH,
                opacity: n > index ? 1 - t : 0,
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
              className={cn(
                "stroke-muted-foreground transition-opacity",
                !(now.measures && now.morph === 0) && "opacity-0",
              )}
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
          <Figure.Pin show={played && now.morph === 0} left={px(SLOT)} top={fallY(23.2)}>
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

          {/* A mesma forma depois de uma alta */}
          <Figure.Pin show={now.hanged} left={px(0)} top={riseY(24.9)} anchor="-translate-y-1/2">
            <Figure.Tag tone="muted">{PATTERN_RISE.length} pregões de alta</Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.hanged} left={px(SLOT)} top={riseY(22.9)} anchor="-translate-x-1/3 -translate-y-1/2">
            <Badge variant="warning" size="sm">
              depois de uma alta: enforcado, sugere baixa
            </Badge>
          </Figure.Pin>
          <Figure.Pin show={now.card} left={100} top={riseY(24.4)} anchor="-translate-x-full -translate-y-1/2">
            <span className="grid w-40 gap-1.5 rounded-lg border bg-card px-3 py-2 text-xs">
              <span className="flex items-center justify-between gap-2">
                <b className="font-semibold">Enforcado</b>
                <Badge variant="destructive" size="sm">
                  sugere baixa
                </Badge>
              </span>
              <span>
                Acertou {PATTERN_SCORE.hits} de {PATTERN_SCORE.total} vezes nesta ação (
                {displayPercent(PATTERN_SCORE.hits / PATTERN_SCORE.total, 0)})
              </span>
              <span className="flex gap-0.5">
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
              <span className="text-secondary-foreground">
                O catálogo, na camada Padrões de vela, mostra os 11 que o jogo reconhece.
              </span>
            </span>
          </Figure.Pin>
        </div>
      </div>
    </>
  );
}
