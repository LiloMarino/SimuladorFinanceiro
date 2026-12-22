import { motion, useTransform } from "motion/react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useMotionFlag, useTween } from "../figure/motion-core";
import { pathOf, valueAtIndex, type Point } from "../figure/plot";
import { HATCH_DANGER } from "../figure/tones";
import {
  CALL_FLOOR,
  callPrice,
  leftAfterSale,
  MARGIN_CLOSES,
  MARGIN_EXAMPLE,
  MARGIN_SALE,
  MARGIN_TIMELINE,
  ownShare,
  tradingDayLabels,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, debt: DEBT } = MARGIN_EXAMPLE;
const [BOUGHT] = MARGIN_CLOSES;
const CLOSE_DAY = MARGIN_CLOSES.length - 1;
const CLOSED = MARGIN_CLOSES[CLOSE_DAY] ?? 0;
const PER_SHARE_DEBT = DEBT / SIZE;
const INVESTED = BOUGHT * SIZE - DEBT;
const CALL = callPrice();
const LEFT = leftAfterSale(MARGIN_SALE);
const DAYS = tradingDayLabels("2026-08-03", MARGIN_CLOSES.length + 1);
const TOP = 44;
const TICKS = [0, 10, 20, 30, 40];

// Posição no gráfico, em % da área de desenho: o pregão na horizontal e o preço na vertical
const px = (day: number) => ((day + 0.5) / (MARGIN_CLOSES.length + 1)) * 100;
const py = (price: number) => ((TOP - price) / TOP) * 100;

const CLOSE_LINE: Point[] = MARGIN_CLOSES.map((price, index) => [px(index), py(price)] as const);
const OPEN_LINE = pathOf([
  [px(CLOSE_DAY), py(CLOSED)],
  [px(CLOSE_DAY + 1), py(MARGIN_SALE)],
]);

const signed = (value: number) => `${value < 0 ? "−" : value > 0 ? "+" : ""}${displayMoneyWhole(Math.abs(value))}`;
const percent = (value: number, digits = 0) => displayPercent(value, digits);

/** A operação meio emprestada: a queda sai toda da parte do jogador, a chamada dispara e a venda paga o banco. */
export default function ForcedLossCutIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = MARGIN_TIMELINE[beat] ?? MARGIN_TIMELINE[0];
  const bar = useTween(now.bar, now.move, "easeInOut");
  const day = useTween(now.day, now.move, "linear");
  const open = useTween(now.open, now.move, "linear");
  const clock = useTransform([day, open], ([d = 0, o = 0]: number[]) => d + (o > 0 ? 1 : 0));
  const price = useTransform([day, open], ([d = 0, o = 0]: number[]) =>
    o > 0 ? CLOSED + (MARGIN_SALE - CLOSED) * o : valueAtIndex(MARGIN_CLOSES, d),
  );
  const weak = useMotionFlag(price, (value) => ownShare(value) < CALL_FLOOR);
  const own = useTransform(price, (value) =>
    pathOf([
      [0, py(value)],
      [100, py(value)],
      [100, py(PER_SHARE_DEBT)],
      [0, py(PER_SHARE_DEBT)],
    ]),
  );
  const ownTop = useTransform(price, (value) => `${py(value)}%`);
  const ownHeight = useTransform(price, (value) => `${py(PER_SHARE_DEBT) - py(value)}%`);
  const suffix = now.open > 0 ? " · abertura" : now.closed ? " · fechamento" : "";

  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>
          {SIZE} ações a {displayMoneyWhole(BOUGHT)}, metade emprestada
        </Figure.Heading>
        <Figure.DayChip day={clock} labels={DAYS} suffix={suffix} />
      </div>

      {/* Gráfico e barra da operação */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-2 right-40 bottom-2 left-14">
          <Figure.Grid ticks={TICKS} y={py} format={displayMoneyWhole} />

          {/* A dívida, fixa, e a parte do jogador por cima dela */}
          <i className="absolute inset-x-0 bottom-0 bg-muted-foreground/15" style={{ top: `${py(PER_SHARE_DEBT)}%` }} />
          <Figure.Canvas>
            <motion.path d={own} className="fill-info-soft" />
          </Figure.Canvas>
          <Figure.Pin show left={0} top={py(9)} anchor="translate-x-2 -translate-y-1/2">
            <Figure.Tag tone="muted">
              dívida: {displayMoneyWhole(DEBT)}, ou {displayMoneyWhole(PER_SHARE_DEBT)} por ação
            </Figure.Tag>
          </Figure.Pin>

          {/* A chamada de margem e a faixa abaixo dela */}
          <Figure.Reveal show={now.zone} className="absolute inset-0">
            <i
              className={cn("absolute inset-x-0", HATCH_DANGER)}
              style={{ top: `${py(CALL)}%`, height: `${py(PER_SHARE_DEBT) - py(CALL)}%` }}
            />
          </Figure.Reveal>
          <Figure.Level show={now.call} top={py(CALL)} tone="destructive" />
          <Figure.Pin show={now.call} left={0} top={py(CALL)} anchor="translate-y-1">
            <Figure.Tag tone="destructive">
              chamada {displayMoney(CALL)} · {percent(CALL_FLOOR)}
            </Figure.Tag>
          </Figure.Pin>

          {/* O preço */}
          <Figure.Canvas>
            <Figure.Trace points={CLOSE_LINE} progress={day} className="stroke-foreground" />
            {now.open > 0 && (
              <path
                d={OPEN_LINE}
                fill="none"
                strokeWidth={2}
                strokeDasharray="2 4"
                vectorEffect="non-scaling-stroke"
                className="stroke-destructive"
              />
            )}
          </Figure.Canvas>
          <Figure.Dot show left={px(0)} top={py(BOUGHT)} tone="foreground" />

          <Figure.Pin show={now.shrunk} left={100} top={py(41.6)} anchor="-translate-x-full -translate-y-1/2">
            <Badge variant="outline" size="sm" numeric>
              preço −{percent(1 - 31 / BOUGHT, 1)} · sua parte −{percent(1 - (31 * SIZE - DEBT) / INVESTED)}
            </Badge>
          </Figure.Pin>
          <Figure.Pin show={now.closed} left={100} top={py(37)} anchor="-translate-x-full -translate-y-1/2">
            <Badge variant="warning" size="note">
              <span className="text-right">
                fechou a {displayMoney(CLOSED)} ({percent(ownShare(CLOSED), 1)}):
                <br />
                chamada de margem
              </span>
            </Badge>
          </Figure.Pin>
          <Figure.Dot show={now.sold} left={px(CLOSE_DAY + 1)} top={py(MARGIN_SALE)} tone="destructive" />
          <Figure.Pin show={now.sold} left={100} top={py(34)} anchor="-translate-x-full -translate-y-1/2">
            <Badge variant="destructive" size="sm">
              vendida a {displayMoney(MARGIN_SALE)}
            </Badge>
          </Figure.Pin>
          <Figure.Pin show={now.split} left={100} top={py(23.5)} anchor="-translate-x-full -translate-y-1/2">
            <Figure.Tag tone="primary" strong>
              sobram para você {displayMoneyWhole(LEFT)}
            </Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.split} left={100} top={py(13)} anchor="-translate-x-full -translate-y-1/2">
            <Figure.Tag tone="muted" strong>
              voltam ao banco {displayMoneyWhole(DEBT)}
            </Figure.Tag>
          </Figure.Pin>
          <Figure.Pin show={now.left} left={50} top={py(4)}>
            <Badge variant="destructive" size="sm">
              sobram {displayMoneyWhole(LEFT)} dos seus {displayMoneyWhole(INVESTED)} (−
              {percent(1 - LEFT / INVESTED)})
            </Badge>
          </Figure.Pin>
        </div>

        {/* A operação em uma barra, na mesma escala do preço */}
        <div className="absolute top-2 right-0 bottom-2 w-36">
          <span className="absolute -top-1 left-0 text-xs text-secondary-foreground">a operação</span>
          <motion.div className="absolute inset-0 origin-bottom" style={{ scaleY: bar }}>
            <i
              className={cn(
                "absolute bottom-0 left-0 w-5 bg-muted-foreground/40 transition-opacity",
                now.split && "opacity-40",
              )}
              style={{ top: `${py(PER_SHARE_DEBT)}%` }}
            />
            <motion.i
              className={cn("absolute left-0 w-5", weak ? "bg-destructive" : "bg-primary")}
              style={{ top: ownTop, height: ownHeight }}
            />
          </motion.div>
          <motion.span className="absolute left-6 pt-0.5 font-mono text-xs whitespace-nowrap" style={{ top: ownTop }}>
            <span className="block text-secondary-foreground">sua parte</span>
            <b className={cn("font-semibold", weak && "text-destructive")}>
              <Figure.Live
                of={[price]}
                format={(value) =>
                  `${displayMoneyWhole(Math.round(value * SIZE - DEBT))} · ${percent(ownShare(value))}`
                }
              />
            </b>
          </motion.span>
          <span className="absolute left-6 font-mono text-xs" style={{ top: `${py(12)}%` }}>
            <span className="block text-secondary-foreground">dívida</span>
            <b className="font-semibold">{displayMoneyWhole(DEBT)}</b>
          </span>
        </div>
      </div>

      <Figure.Readout
        items={[
          { label: "Preço da ação", value: <Figure.Live of={[price]} format={displayMoney} /> },
          {
            label: "Valor da operação",
            value: <Figure.Live of={[price]} format={(value) => displayMoneyWhole(Math.round(value * SIZE))} />,
          },
          {
            label: "Sua parte do total",
            value: <Figure.Live of={[price]} format={(value) => percent(ownShare(value), 1)} />,
            tone: weak ? "danger" : "default",
          },
          {
            label: "Resultado",
            value: <Figure.Live of={[price]} format={(value) => signed(Math.round((value - BOUGHT) * SIZE))} />,
          },
        ]}
      />
    </>
  );
}
