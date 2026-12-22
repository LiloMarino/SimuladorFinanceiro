import { motion, useMotionValue, useTransform, type MotionValue } from "motion/react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useInstantMotion, useMotionFlag, useTween } from "../figure/motion-core";
import type { Point } from "../figure/plot";
import { DIVIDEND_EXAMPLE, DIVIDEND_PRICES, DIVIDEND_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, average: AVERAGE, price: PRICE, drop: DROP, perShare: PER_SHARE } = DIVIDEND_EXAMPLE;
const PAY_MONTHS: readonly number[] = DIVIDEND_EXAMPLE.payMonths;
const PAYMENT = (PER_SHARE * SIZE) / PAY_MONTHS.length;
const TOTAL = PER_SHARE * SIZE;
const MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
const TOP = 33;
const TICKS = [0, 10, 20, 30];

// Posição no gráfico, em % da área de desenho: o mês na horizontal e o preço na vertical
const px = (month: number) => (month / MONTHS.length) * 100;
const py = (value: number) => ((TOP - value) / TOP) * 100;

const PRICE_LINE: Point[] = DIVIDEND_PRICES.map((value, month) => [px(month), py(value)] as const);

const yieldOn = (base: number) => displayPercent(PER_SHARE / base, 1);
const dateOf = (month: number) => {
  const index = Math.min(MONTHS.length - 1, Math.floor(month));
  if (month >= MONTHS.length) return `${MONTHS[index]} de 2026`;
  return PAY_MONTHS.includes(index) ? `15 de ${MONTHS[index]} de 2026` : `${MONTHS[index]} de 2026`;
};

/** Um pagamento que sai do mês dele e se empilha no caixa. */
function Payment({ month, at, index }: { month: MotionValue<number>; at: number; index: number }) {
  const instant = useInstantMotion();
  const paid = useMotionFlag(month, (value) => value >= at + 0.5);
  return (
    <motion.div
      className="absolute"
      initial={false}
      animate={paid ? { right: 12, top: `${18 + index * 9}%`, opacity: 1 } : { right: 300, top: "88%", opacity: 0 }}
      transition={{ duration: instant ? 0 : 0.6, ease: "easeInOut" }}
    >
      <Badge variant="dividend" size="sm" numeric>
        +{displayMoneyWhole(PAYMENT)}
      </Badge>
    </motion.div>
  );
}

/** A barra de um rendimento: o preço que serve de base, com o provento do ano no pé e a razão em cima. */
function YieldBar({
  value,
  grow,
  left,
  label,
}: {
  value: MotionValue<number>;
  grow: MotionValue<number>;
  left: string;
  label: string;
}) {
  const top = useTransform([value, grow], ([v = 0, g = 0]: number[]) => `${py(v * g)}%`);
  const opacity = useTransform(grow, (g) => Math.min(1, g * 4));
  return (
    <motion.div className="absolute inset-y-0 w-14 text-center" style={{ left, opacity }}>
      <motion.i className="absolute inset-x-2 bottom-0 bg-muted-foreground/30" style={{ top }} />
      <i className="absolute inset-x-2 bottom-0 bg-dividend-bar" style={{ top: `${py(PER_SHARE)}%` }} />
      <motion.span className="absolute inset-x-0 -translate-y-full pb-0.5 font-mono text-xs" style={{ top }}>
        <b className="block text-[13px] font-semibold">
          <Figure.Live of={[value]} format={yieldOn} />
        </b>
        <Figure.Live of={[value]} format={displayMoney} />
      </motion.span>
      <span className="absolute inset-x-0 top-full pt-1 text-xs leading-tight whitespace-pre-line">{label}</span>
    </motion.div>
  );
}

/** Os pagamentos do ano caindo no caixa e o mesmo provento medido sobre o preço de hoje e sobre o preço médio. */
export default function DividendsIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = DIVIDEND_TIMELINE[beat] ?? DIVIDEND_TIMELINE[0];
  const month = useTween(now.month, now.move, "linear");
  const dy = useTween(now.dy, now.move, "easeOut");
  const yoc = useTween(now.yoc, now.move, "easeOut");
  const quote = useTween(now.quote, now.move, "easeInOut");
  const average = useMotionValue<number>(AVERAGE);
  const cash = useTransform(month, (value) => PAY_MONTHS.filter((at) => value >= at + 0.5).length * PAYMENT);
  const paidMonths = useTransform(month, (value) => PAY_MONTHS.filter((at) => value >= at + 0.5).length);

  return (
    <>
      {/* Título e data */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>
          {SIZE} PETR4 · preço médio {displayMoney(AVERAGE)}
        </Figure.Heading>
        <Badge variant="inverse" size="chip" numeric>
          <Figure.Live of={[month]} format={dateOf} />
        </Badge>
      </div>

      {/* Gráfico do ano e, ao lado, o caixa e depois os rendimentos */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-2 right-36 bottom-9 left-12">
          <Figure.Grid ticks={TICKS} y={py} format={displayMoneyWhole} />
          <Figure.Canvas>
            <Figure.Trace points={PRICE_LINE} progress={month} className="stroke-foreground" />
          </Figure.Canvas>
          <Figure.Level show top={py(AVERAGE)} tone="primary" />
          <Figure.Pin show left={0} top={py(AVERAGE)} anchor="translate-y-1">
            <Figure.Tag tone="primary">seu preço médio {displayMoney(AVERAGE)}</Figure.Tag>
          </Figure.Pin>

          {/* Os meses do ano, com os que pagam em destaque */}
          <div className="absolute inset-x-0 top-full flex pt-1">
            {MONTHS.map((name, index) => (
              <span
                key={name}
                className={cn(
                  "grid flex-1 justify-items-center rounded-sm text-xs",
                  PAY_MONTHS.includes(index)
                    ? "bg-dividend-soft font-semibold text-dividend"
                    : "text-secondary-foreground",
                )}
              >
                {name}
                <PaidDot month={month} index={index} />
              </span>
            ))}
          </div>

          {/* As contas de cada passo */}
          <Figure.Pin show={now.yield} left={3} top={py(18)} anchor="-translate-y-1/2">
            <Badge variant="info" size="sm" numeric>
              {displayNumber(PER_SHARE)} ÷ {displayNumber(PRICE)} = {yieldOn(PRICE)} ao ano
            </Badge>
          </Figure.Pin>
          <Figure.Pin show={now.dropped} left={3} top={py(10)} anchor="-translate-y-1/2">
            <Badge variant="warning" size="note" className="w-60">
              se o preço caísse a {displayMoney(DROP)}, o DY iria a {yieldOn(DROP)}: o provento é o mesmo
            </Badge>
          </Figure.Pin>
          <Figure.Pin show={now.onCost} left={3} top={py(15)} anchor="-translate-y-1/2">
            <Badge variant="info" size="note" className="w-60">
              {displayNumber(PER_SHARE)} ÷ {displayNumber(AVERAGE)} = {yieldOn(AVERAGE)} sobre o que você pagou
            </Badge>
          </Figure.Pin>
          <Figure.Pin show={now.exempt} left={3} top={py(16)} anchor="-translate-y-1/2">
            <Badge variant="success" size="sm">
              isento de IR: os {displayMoneyWhole(TOTAL)} caem inteiros
            </Badge>
          </Figure.Pin>
          <Figure.Pin show={now.reinvest} left={3} top={py(10)} anchor="-translate-y-1/2">
            <Badge variant="outline" size="note" className="w-60">
              parados no caixa, não rendem; reinvestidos, viram {Math.floor(TOTAL / PRICE)} ações
            </Badge>
          </Figure.Pin>
        </div>

        {/* O caixa */}
        <Figure.Reveal show={now.chips} className="absolute inset-0">
          <span className="absolute top-2 right-3 text-xs text-secondary-foreground">seu caixa</span>
          {PAY_MONTHS.map((at, index) => (
            <Payment key={at} month={month} at={at} index={index} />
          ))}
          <span className="absolute top-[58%] right-3 font-mono text-xs font-semibold">
            <Figure.Live of={[cash]} format={(value) => `${displayMoneyWhole(value)} no caixa`} />
          </span>
        </Figure.Reveal>

        {/* DY sobre o preço de hoje e YoC sobre o preço médio, na escala do gráfico */}
        <div className="absolute top-2 right-0 bottom-9 w-32">
          <YieldBar value={quote} grow={dy} left="0px" label={"DY\nhoje"} />
          <YieldBar value={average} grow={yoc} left="64px" label={"YoC\nseu médio"} />
        </div>
      </div>

      <Figure.Readout
        items={[
          { label: "Por ação, 12m", value: displayMoney(PER_SHARE) },
          {
            label: "No seu caixa",
            value: <Figure.Live of={[paidMonths]} format={(count) => displayMoneyWhole(count * PAYMENT)} />,
          },
          { label: "DY 12m", value: now.dy > 0 ? <Figure.Live of={[quote]} format={yieldOn} /> : "—" },
          { label: "YoC", value: now.yoc > 0 ? yieldOn(AVERAGE) : "—" },
        ]}
      />
    </>
  );
}

/** A marca do mês que já pagou. */
function PaidDot({ month, index }: { month: MotionValue<number>; index: number }) {
  const paid = useMotionFlag(month, (value) => value >= index + 0.5);
  return <i className={cn("size-1 rounded-full bg-dividend", !(paid && PAY_MONTHS.includes(index)) && "opacity-0")} />;
}
