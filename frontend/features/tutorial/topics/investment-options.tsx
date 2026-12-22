import { motion, useTransform, type MotionValue } from "motion/react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useMotionFlag, useTween } from "../figure/motion-core";
import { pathOf, sample, useRevealClip } from "../figure/plot";
import { fundFee, OPTIONS, OPTIONS_TIMELINE, optionValue } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { months, start, min, max } = OPTIONS;
const STEPS = 48;

// Posição no gráfico, em % da área de desenho: o mês na horizontal e o valor na vertical, na régua comum dos quatro lugares
const px = (month: number) => (month / months) * 100;
const py = (value: number) => ((max - value) / (max - min)) * 100;
const scale = { x: px, y: py };
const line = (valueAt: (month: number) => number) => sample(valueAt, 0, months, STEPS, scale);
const band = (above: (month: number) => number, below: (month: number) => number) =>
  `${pathOf(line(above))} L${pathOf([...line(below)].reverse()).slice(1)} Z`;

const PATHS = {
  up: pathOf(line(optionValue.stockUp)),
  down: pathOf(line(optionValue.stockDown)),
  stocksBand: band(optionValue.stockUp, optionValue.stockDown),
  fixed: pathOf(line(optionValue.fixed)),
  price: pathOf(line(optionValue.treasuryPrice)),
  gross: pathOf(line(optionValue.fundGross)),
  net: pathOf(line(optionValue.fundNet)),
  fundBand: band(optionValue.fundGross, optionValue.fundNet),
};

const STROKE = { fill: "none", vectorEffect: "non-scaling-stroke" } as const;
const SELL_PRICE = optionValue.treasuryPrice(OPTIONS.sellMonth);

type Now = (typeof OPTIONS_TIMELINE)[number];

/** O calendário de cada lugar anda sozinho: os de antes já estão completos e os de depois ainda não começaram. */
function useLane(index: number, now: Now) {
  const target = index < now.lane - 1 ? months : index === now.lane - 1 ? now.month : 0;
  const progress = useTween(target, now.move, "linear");
  const clip = useRevealClip(useTransform(progress, (month) => month / months));
  const ended = now.lane > index + 1 || (now.lane === index + 1 && now.end);
  return { progress, clip, ended };
}

function LaneFrame({ name, note, children }: { name: string; note: string; children: ReactNode }) {
  return (
    <div className="flex min-h-0 flex-1 gap-3">
      <div className="grid w-[84px] shrink-0 content-center">
        <b className="text-[13px] font-semibold">{name}</b>
        <span className="text-xs text-secondary-foreground">{note}</span>
      </div>
      <div className="relative min-h-0 flex-1">
        <div className="absolute inset-y-1.5 right-[84px] left-0">
          <div className="absolute inset-x-0 border-t border-dashed" style={{ top: `${py(start)}%` }} />
          {children}
        </div>
      </div>
    </div>
  );
}

function Curves({ clip, children }: { clip: MotionValue<string>; children: ReactNode }) {
  return (
    <motion.div className="absolute inset-0" style={{ clipPath: clip }}>
      <svg aria-hidden viewBox="0 0 100 100" preserveAspectRatio="none" className="size-full overflow-visible">
        {children}
      </svg>
    </motion.div>
  );
}

/** A ponta da linha: o ponto que anda com o calendário e fica no valor de chegada. */
function Head({
  progress,
  valueAt,
  className,
}: {
  progress: MotionValue<number>;
  valueAt: (month: number) => number;
  className: string;
}) {
  const left = useTransform(progress, (month) => `${px(month)}%`);
  const top = useTransform(progress, (month) => `${py(valueAt(month))}%`);
  const opacity = useTransform(progress, (month) => (month > 0 ? 1 : 0));
  return (
    <motion.span
      className={cn("absolute size-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full", className)}
      style={{ left, top, opacity }}
    />
  );
}

/** O valor de chegada, à direita do fim da linha. */
function EndLabel({
  show,
  value,
  className,
  children,
}: {
  show: boolean;
  value: number;
  className?: string;
  children: ReactNode;
}) {
  return (
    <Figure.Reveal show={show} enter="pop" className="absolute inset-0">
      <span
        className={cn("absolute ml-2 -translate-y-1/2 text-xs leading-tight font-semibold", className)}
        style={{ left: "100%", top: `${py(value)}%` }}
      >
        {children}
      </span>
    </Figure.Reveal>
  );
}

function StocksLane({ now }: { now: Now }) {
  const { progress, clip, ended } = useLane(0, now);
  return (
    <LaneFrame name="Ações" note="preço muda todo dia">
      <Curves clip={clip}>
        <path d={PATHS.stocksBand} className="fill-warning/20" />
        <path d={PATHS.up} className="stroke-success" strokeWidth={2.5} {...STROKE} />
        <path d={PATHS.down} className="stroke-destructive" strokeWidth={2.5} {...STROKE} />
      </Curves>
      <Head progress={progress} valueAt={optionValue.stockUp} className="bg-success" />
      <Head progress={progress} valueAt={optionValue.stockDown} className="bg-destructive" />
      <Figure.Reveal show={ended} className="absolute inset-0">
        <span
          className="absolute -translate-x-1/2 -translate-y-1/2 text-xs whitespace-nowrap text-secondary-foreground"
          style={{ left: "50%", top: `${py(start)}%` }}
        >
          ou um, ou outro
        </span>
      </Figure.Reveal>
      <EndLabel show={ended} value={OPTIONS.stockUp} className="text-success">
        {displayMoneyWhole(OPTIONS.stockUp)}
      </EndLabel>
      <EndLabel show={ended} value={OPTIONS.stockDown} className="text-destructive">
        {displayMoneyWhole(OPTIONS.stockDown)}
      </EndLabel>
    </LaneFrame>
  );
}

function FixedLane({ now }: { now: Now }) {
  const { progress, clip, ended } = useLane(1, now);
  return (
    <LaneFrame name="Renda fixa" note="o banco promete">
      <Curves clip={clip}>
        <path d={PATHS.fixed} className="stroke-primary" strokeWidth={2.5} {...STROKE} />
      </Curves>
      <Head progress={progress} valueAt={optionValue.fixed} className="bg-primary" />
      <EndLabel show={ended} value={optionValue.fixed(months)}>
        {displayMoneyWhole(optionValue.fixed(months))}
        <br />
        <span className="font-normal text-secondary-foreground">o combinado, sem susto</span>
      </EndLabel>
    </LaneFrame>
  );
}

function TreasuryLane({ now }: { now: Now }) {
  const { progress, clip, ended } = useLane(2, now);
  const sold = useMotionFlag(progress, (month) => month >= OPTIONS.sellMonth);
  return (
    <LaneFrame name="Tesouro" note="o governo paga">
      <Curves clip={clip}>
        <path
          d={PATHS.fixed}
          className="stroke-foreground"
          strokeWidth={1.5}
          strokeDasharray="5 4"
          opacity={0.55}
          {...STROKE}
        />
        <path d={PATHS.price} className="stroke-primary" strokeWidth={2.5} {...STROKE} />
      </Curves>
      <Head progress={progress} valueAt={optionValue.treasuryPrice} className="bg-primary" />
      <Figure.Reveal show={sold} enter="pop" className="absolute inset-0">
        <span
          className="absolute size-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-foreground bg-card"
          style={{ left: `${px(OPTIONS.sellMonth)}%`, top: `${py(SELL_PRICE)}%` }}
        />
        <span
          className="absolute -translate-x-1/2 translate-y-2 text-xs whitespace-nowrap text-secondary-foreground"
          style={{ left: `${px(OPTIONS.sellMonth)}%`, top: `${py(SELL_PRICE)}%` }}
        >
          vender no mês {OPTIONS.sellMonth}:{" "}
          <b className="font-mono font-semibold text-foreground">{displayMoneyWhole(SELL_PRICE)}</b>
        </span>
      </Figure.Reveal>
      <EndLabel show={ended} value={optionValue.fixed(months)}>
        {displayMoneyWhole(optionValue.fixed(months))}
        <br />
        <span className="font-normal text-secondary-foreground">no vencimento</span>
      </EndLabel>
    </LaneFrame>
  );
}

function FundsLane({ now }: { now: Now }) {
  const { progress, clip, ended } = useLane(3, now);
  return (
    <LaneFrame name="Fundos" note="a gestora escolhe">
      <Curves clip={clip}>
        <path d={PATHS.fundBand} className="fill-muted-foreground/25" />
        <path
          d={PATHS.gross}
          className="stroke-foreground"
          strokeWidth={1.5}
          strokeDasharray="5 4"
          opacity={0.55}
          {...STROKE}
        />
        <path d={PATHS.net} className="stroke-primary" strokeWidth={2.5} {...STROKE} />
      </Curves>
      <Head progress={progress} valueAt={optionValue.fundNet} className="bg-primary" />
      <Figure.Reveal show={ended} enter="pop" className="absolute inset-0">
        <span
          className="absolute -translate-x-full -translate-y-[calc(100%+6px)]"
          style={{ left: "100%", top: `${py(optionValue.fundGross(months))}%` }}
        >
          <Badge variant="destructive" size="sm" numeric>
            taxa −{displayMoneyWhole(fundFee())}
          </Badge>
        </span>
      </Figure.Reveal>
      <EndLabel show={ended} value={optionValue.fundNet(months)}>
        {displayMoneyWhole(optionValue.fundNet(months))}
        <br />
        <span className="font-normal text-secondary-foreground">após a taxa</span>
      </EndLabel>
    </LaneFrame>
  );
}

/** R$ 10.000 por 12 meses em cada lugar do jogo, na mesma régua e no mesmo calendário. */
export default function InvestmentOptionsIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = OPTIONS_TIMELINE[beat] ?? OPTIONS_TIMELINE[0];
  const month = useTween(now.month, now.move, "linear");
  return (
    <>
      {/* Título e calendário */}
      <div className="flex shrink-0 items-center justify-between gap-2">
        <Figure.Heading>R$ 10.000 por um ano, em cada lugar</Figure.Heading>
        <Figure.MonthChip month={month} />
      </div>
      <Figure.Months month={month} count={months} every={3} className="shrink-0" />

      {/* Um lugar por faixa, na mesma régua */}
      <div className="flex min-h-0 flex-1 flex-col divide-y">
        <StocksLane now={now} />
        <FixedLane now={now} />
        <TreasuryLane now={now} />
        <FundsLane now={now} />
      </div>
    </>
  );
}
