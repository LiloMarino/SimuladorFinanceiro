import { motion, useTransform } from "motion/react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useMotionFlag, useTween } from "../figure/motion-core";
import { AVERAGE_LOTS, AVERAGE_SALE, AVERAGE_TIMELINE, averagePrice } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const [FIRST, SECOND] = AVERAGE_LOTS;
const { size: SIZE, cost: COST, average: AVERAGE } = averagePrice(AVERAGE_LOTS);
const PROFIT = AVERAGE_SALE - AVERAGE;
const MAX = 27;
const TICKS = [0, 5, 10, 15, 20, 25];

// Posição no gráfico, em % da área de desenho: a quantidade de ações na horizontal e o preço na vertical
const px = (shares: number) => (shares / SIZE) * 100;
const py = (price: number) => ((MAX - price) / MAX) * 100;
const box = (from: number, to: number, bottom: number, top: number) => ({
  left: `${px(from)}%`,
  width: `${px(to - from)}%`,
  top: `${py(top)}%`,
  height: `${py(bottom) - py(top)}%`,
});

const costOf = (lot: { size: number; price: number }) => lot.size * lot.price;

function LotLabel({ lot, show }: { lot: { size: number; price: number }; show: boolean }) {
  return (
    <Figure.Reveal show={show} className="absolute inset-0 grid place-content-center text-center">
      <b className="text-xs font-semibold">{lot.size} ações</b>
      <span className="font-mono text-xs">{displayMoneyWhole(costOf(lot))}</span>
      <span className="font-mono text-xs text-secondary-foreground">{displayMoneyWhole(lot.price)} cada</span>
    </Figure.Reveal>
  );
}

/** Duas compras como áreas de ações por preço, a fatia cara descendo até o preço médio e a venda acima dele. */
export default function AveragePriceIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = AVERAGE_TIMELINE[beat] ?? AVERAGE_TIMELINE[0];
  const lot1 = useTween(now.lot1, now.move, "easeInOut");
  const lot2 = useTween(now.lot2, now.move, "easeInOut");
  const merge = useTween(now.merge, now.move, "easeInOut");
  const gain = useTween(now.gain, now.move, "linear");
  const merged = useMotionFlag(merge, (value) => value >= 0.99);

  // A fatia sai do topo da compra cara e pousa em cima da barata
  const sliceLeft = useTransform(merge, (t) => `${px(FIRST.size * (1 - t))}%`);
  const sliceWidth = useTransform(merge, (t) => `${px(SECOND.size + (FIRST.size - SECOND.size) * t)}%`);
  const sliceTop = useTransform(merge, (t) => `${py(SECOND.price - (SECOND.price - AVERAGE) * t)}%`);
  const sliceHeight = useTransform(
    merge,
    (t) => `${py(AVERAGE - (AVERAGE - FIRST.price) * t) - py(SECOND.price - (SECOND.price - AVERAGE) * t)}%`,
  );
  const shares = now.lot2 ? SIZE : now.lot1 ? FIRST.size : 0;
  const paid = now.lot2 ? COST : now.lot1 ? costOf(FIRST) : 0;

  return (
    <>
      {/* Título e totais */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>Duas compras da mesma ação</Figure.Heading>
        <div className="flex gap-1.5">
          <Badge variant="secondary" size="chip" numeric>
            Ações
            <Figure.Counting value={shares} seconds={0.8} format={(value) => displayNumber(value, 0)} />
          </Badge>
          <Badge variant="secondary" size="chip" numeric>
            Pago
            <Figure.Counting value={paid} seconds={0.8} format={(value) => displayMoneyWhole(Math.round(value))} />
          </Badge>
        </div>
      </div>

      {/* Gráfico de preço por quantidade */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-3 right-2 bottom-7 left-14">
          <Figure.Grid ticks={TICKS} y={py} format={displayMoneyWhole} />
          {[0, FIRST.size, SIZE].map((mark) => (
            <span
              key={mark}
              className={cn(
                "absolute top-full mt-1.5 font-mono text-xs whitespace-nowrap text-secondary-foreground",
                mark === SIZE ? "-translate-x-full" : mark > 0 && "-translate-x-1/2",
              )}
              style={{ left: `${px(mark)}%` }}
            >
              {mark === SIZE ? `${mark} ações` : mark}
            </span>
          ))}

          {/* As duas compras */}
          <motion.div
            className="absolute origin-bottom border border-background bg-muted-foreground/25"
            style={{ ...box(0, FIRST.size, 0, FIRST.price), scaleY: lot1 }}
          >
            <LotLabel lot={FIRST} show={now.lot1 > 0 && !now.merging} />
          </motion.div>
          <motion.div
            className="absolute origin-bottom border border-background bg-muted-foreground/45"
            style={{ ...box(FIRST.size, SIZE, 0, now.merging ? AVERAGE : SECOND.price), scaleY: lot2 }}
          >
            <LotLabel lot={SECOND} show={now.lot2 > 0 && !now.merging} />
          </motion.div>

          {/* A fatia que desce */}
          <motion.i
            className={cn("absolute border border-primary bg-info-soft", (!now.merging || merged) && "opacity-0")}
            style={{ left: sliceLeft, width: sliceWidth, top: sliceTop, height: sliceHeight }}
          />

          {/* O preço médio */}
          <Figure.Reveal show={merged} enter="pop" className="absolute inset-0">
            <i className="absolute bg-info-soft" style={box(0, SIZE, 0, AVERAGE)} />
            <i
              className="absolute border-l border-dashed border-primary/60"
              style={box(FIRST.size, SIZE, 0, AVERAGE)}
            />
          </Figure.Reveal>
          <Figure.Level show={merged} top={py(AVERAGE)} tone="primary" dashed={false} />
          {[
            { at: FIRST.size / 2, lot: FIRST },
            { at: FIRST.size + SECOND.size / 2, lot: SECOND },
          ].map(({ at, lot }) => (
            <Figure.Pin key={at} show={merged} left={px(at)} top={py(1.6)}>
              <Figure.Tag tone="muted">
                {lot.size} × {displayMoneyWhole(lot.price)}
              </Figure.Tag>
            </Figure.Pin>
          ))}
          <Figure.Pin show={now.notes >= 1} left={px(250)} top={py(13.5)}>
            <span className="grid justify-items-center gap-0.5">
              <Figure.Tag tone="foreground">
                {displayMoneyWhole(COST)} ÷ {SIZE} ações
              </Figure.Tag>
              <Figure.Tag tone="primary" strong>
                {displayMoney(AVERAGE)} por ação
              </Figure.Tag>
            </span>
          </Figure.Pin>
          <Figure.Pin show={now.notes >= 2} left={px(250)} top={py(7)} enter="rise">
            <span className="grid justify-items-center gap-0.5">
              <Figure.Tag tone="muted">mais perto de {displayMoneyWhole(SECOND.price)}:</Figure.Tag>
              <Figure.Tag tone="muted">foi o preço da compra maior</Figure.Tag>
            </span>
          </Figure.Pin>
          <Figure.Pin show={merged} left={100} top={py(AVERAGE - 1.2)} anchor="-translate-x-full -translate-y-1/2">
            <Badge variant="default" size="sm" numeric>
              médio {displayMoney(AVERAGE)}
            </Badge>
          </Figure.Pin>

          {/* A venda e o lucro */}
          <motion.i
            className="absolute origin-left bg-success-soft"
            style={{ ...box(0, SIZE, AVERAGE, AVERAGE_SALE), scaleX: gain }}
          />
          <Figure.Level show={now.sale > 0} top={py(AVERAGE_SALE)} tone="success" origin="right" />
          <Figure.Pin
            show={now.sale > 0}
            left={100}
            top={py(AVERAGE_SALE + 1.3)}
            anchor="-translate-x-full -translate-y-1/2"
          >
            <Badge variant="success" size="sm" numeric>
              venda {displayMoney(AVERAGE_SALE)}
            </Badge>
          </Figure.Pin>
          <Figure.Pin show={now.gain > 0} left={0} top={py(AVERAGE_SALE + 1.3)} anchor="-translate-y-1/2">
            <Figure.Tag tone="success" strong>
              +{displayMoney(PROFIT)} × {SIZE} ={" "}
              <Figure.Live of={[gain]} format={(t) => `+${displayMoneyWhole(Math.round(PROFIT * SIZE * t))}`} />
            </Figure.Tag>
          </Figure.Pin>
        </div>
      </div>
    </>
  );
}
