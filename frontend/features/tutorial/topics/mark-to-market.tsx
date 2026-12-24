import { motion, useTransform, type MotionValue } from "motion/react";
import { Check, Hourglass, Landmark, Lock, Receipt, UserRound } from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import {
  displayMoney,
  displayMoneyWhole,
  displayNumber,
  displayPercent,
  displaySignedMoney,
} from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { SPRING, SPRING_SOFT, useInstantMotion, useMotionFlag, useTween } from "../figure/motion-core";
import { MARK_COVER, MARK_TIMELINE, MARK_TO_MARKET, markCoverLoss, markToMarketAt } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { term, elapsed, rate, marketRate, lowerRate } = MARK_TO_MARKET;
const MATURITY = markToMarketAt(term).curve;
const TODAY = markToMarketAt(elapsed);
const TODAY_LOWER = markToMarketAt(elapsed, lowerRate);
const YEARS = Array.from({ length: term + 1 }, (_, year) => year);
const VALUE_MIN = 18_500;
const VALUE_MAX = 36_500;
const TICKS = [20_000, 25_000, 30_000, 35_000];
const STEPS_PER_YEAR = 20;

// Posição no gráfico, em % da área de desenho: o ano na horizontal e o valor do título na vertical
const px = (year: number) => (year / term) * 100;
const py = (value: number) => ((VALUE_MAX - value) / (VALUE_MAX - VALUE_MIN)) * 100;

function pathOf(valueAt: (year: number) => number, from: number, to: number) {
  const count = Math.round((to - from) * STEPS_PER_YEAR);
  return Array.from({ length: count + 1 }, (_, index) => {
    const year = from + ((to - from) * index) / count;
    return `${index === 0 ? "M" : "L"}${px(year)},${py(valueAt(year))}`;
  }).join(" ");
}

const PATHS = {
  curve: pathOf((year) => markToMarketAt(year).curve, 0, term),
  projection: pathOf((year) => markToMarketAt(year).curve, elapsed, term),
  market: pathOf((year) => markToMarketAt(year).market, elapsed, term),
  lower: pathOf((year) => markToMarketAt(year, lowerRate).market, elapsed, term),
};

/** Preço de mercado no ano, entre a taxa de hoje (`gain` 0) e a taxa menor (`gain` 1). */
function marketAt(year: number, gain: number) {
  const high = markToMarketAt(year).market;
  return high + (markToMarketAt(year, lowerRate).market - high) * gain;
}

const percent = (value: number) => displayPercent(value, 2, { trim: true });
const signed = (value: number) => (value > 0.005 ? `+${displayMoney(value)}` : displaySignedMoney(value));

const money = (value: number) => displayMoney(value);

function YearTick({ tick, year, show }: { tick: number; year: MotionValue<number>; show: boolean }) {
  const near = useMotionFlag(year, (value) => Math.abs(tick - value) < 0.5);
  return (
    <span
      className={cn(
        "absolute top-full mt-1 -translate-x-1/2 font-mono text-xs whitespace-nowrap text-secondary-foreground",
        show && near && "font-semibold text-foreground",
      )}
      style={{ left: `${px(tick)}%` }}
    >
      ano {tick}
    </span>
  );
}

function Cell({
  label,
  value,
  hint,
  show,
  tone,
}: {
  label: string;
  value: ReactNode;
  hint: ReactNode;
  show: boolean;
  tone?: "negative" | "positive" | "market" | undefined;
}) {
  return (
    <div
      className={cn(
        "grid gap-0.5 rounded-lg border bg-card px-3 py-1.5 transition-opacity duration-300 ease-[cubic-bezier(0,0,0.58,1)] motion-reduce:transition-none",
        !show && "opacity-45",
      )}
    >
      <span className="text-xs text-secondary-foreground">{label}</span>
      <b
        className={cn(
          "font-mono text-sm font-semibold",
          tone === "negative" && "text-destructive",
          tone === "positive" && "text-success",
          tone === "market" && "text-primary",
        )}
      >
        {value}
      </b>
      <em className="text-xs text-muted-foreground not-italic">{hint}</em>
    </div>
  );
}

function Card({
  show,
  icon,
  title,
  className,
  children,
}: {
  show: boolean;
  icon: ReactNode;
  title: ReactNode;
  className?: string;
  children: ReactNode;
}) {
  return (
    <Figure.Reveal
      show={show}
      className={cn("grid content-start gap-1 rounded-lg border bg-card px-3 py-2", className)}
    >
      <b className="flex items-center gap-1.5 text-[13px] font-semibold">
        {icon}
        {title}
      </b>
      <span className="text-[13px] text-secondary-foreground [&_b]:font-semibold [&_b]:text-foreground">
        {children}
      </span>
    </Figure.Reveal>
  );
}

function CoverRow({
  show,
  label,
  value,
  status,
  loss,
}: {
  show: boolean;
  label: string;
  value: number;
  status: string;
  loss?: boolean;
}) {
  return (
    <Figure.Reveal
      show={show}
      className={cn("flex items-center gap-2 border-t py-1 text-[13px]", loss && "text-destructive")}
    >
      <span>{label}</span>
      <b className="font-mono font-semibold">{displayMoneyWhole(value)}</b>
      <span className="ml-auto inline-flex items-center gap-1 text-xs font-semibold">
        {!loss && <Check className="size-3.5 text-success" />}
        {status}
      </span>
    </Figure.Reveal>
  );
}

/** O valor do título pela curva, o preço de mercado com a taxa em alta e em queda e a marcação, até o vencimento. */
export default function MarkToMarketIllustration({ beat, step, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} step={step} />
    </Figure.Frame>
  );
}

function Scene({ beat, step }: { beat: number; step: number }) {
  const now = MARK_TIMELINE[beat] ?? MARK_TIMELINE[0];
  const instant = useInstantMotion();
  // Hoje, a projeção, o desconto de trás para a frente e a taxa do título novo aceleram e freiam; o preço e a
  // marcação contam do valor da curva até o seu
  const year = useTween(now.year, now.move, "easeInOut");
  const projection = useTween(now.proj ? term : elapsed, now.move, "easeInOut");
  const back = useTween(now.back, now.move, "easeInOut");
  const lowerBack = useTween(now.lowerBack, now.move, "easeInOut");
  const newRate = useTween(now.lower ? lowerRate : marketRate, now.move, "easeInOut");
  const gain = useTween(now.gain ? 1 : 0, 0.9, "easeInOut");
  const marketMix = useTween(now.market ? 1 : 0, 0.6);
  const markdownMix = useTween(now.markdown ? 1 : 0, 0.6);
  const atMaturity = useMotionFlag(year, (value) => value >= term - 0.01);
  const pastToday = useMotionFlag(year, (value) => value > elapsed + 0.01);
  // Perto do vencimento o rótulo do ganho sai, e o valor do vencimento fica com o canto
  const nearMaturity = useMotionFlag(year, (value) => value > 3.2);
  const bracket = now.markdown && !atMaturity;
  const lowerLine = now.lowerBack < term;
  const waiting = step === 4;
  const yours = useMotionFlag(newRate, (value) => value < rate);
  const left = useTransform(year, (value) => `${px(value)}%`);
  const gapNow = useTransform([year, gain], ([value, mix]: number[]) => {
    return marketAt(value ?? 0, mix ?? 0) - markToMarketAt(value ?? 0).curve;
  });
  const positive = useMotionFlag(gapNow, (value) => value > 0);
  const curveTop = useTransform(year, (value) => `${py(markToMarketAt(value).curve)}%`);
  const marketTop = useTransform([year, marketMix, gain], ([value, mix, won]: number[]) => {
    const { curve } = markToMarketAt(value ?? 0);
    return `${py(curve + (marketAt(value ?? 0, won ?? 0) - curve) * (mix ?? 0))}%`;
  });
  const highTop = useTransform(year, (value) => `${py(markToMarketAt(value).market)}%`);
  const bracketHeight = useTransform([year, markdownMix, gain], ([value, mix, won]: number[]) => {
    const { curve } = markToMarketAt(value ?? 0);
    return `${Math.abs(py(marketAt(value ?? 0, won ?? 0)) - py(curve)) * (mix ?? 0)}%`;
  });
  // O colchete desce da curva na perda e sobe dela no ganho
  const bracketTop = useTransform([year, markdownMix, gain], ([value, mix, won]: number[]) => {
    const { curve } = markToMarketAt(value ?? 0);
    const rise = py(curve) - py(marketAt(value ?? 0, won ?? 0));
    return `${py(curve) - Math.max(rise, 0) * (mix ?? 0)}%`;
  });
  const highHeight = useTransform(year, (value) => {
    const { curve, market } = markToMarketAt(value);
    return `${py(market) - py(curve)}%`;
  });
  const toLeft = useTransform(year, (value) => term - value);
  const curveClip = useTransform(year, (value) => `inset(-6px ${100 - px(value)}% -6px 0)`);
  const projectionClip = useTransform(projection, (value) => `inset(-6px ${100 - px(value)}% -6px 0)`);
  const backClip = useTransform(back, (value) => `inset(-6px 0 -6px ${px(value)}%)`);
  const lowerClip = useTransform(lowerBack, (value) => `inset(-6px 0 -6px ${px(value)}%)`);
  const markdownAt = (value: number, mix: number, won: number) =>
    (marketAt(value, won) - markToMarketAt(value).curve) * mix;
  const fade = "transition-opacity duration-300 ease-[cubic-bezier(0,0,0.58,1)] motion-reduce:transition-none";
  const swap = instant ? { duration: 0 } : SPRING_SOFT;

  return (
    <>
      {/* Células de valor */}
      <div className="grid shrink-0 grid-cols-3 gap-2.5">
        <Cell
          show
          label="Pela curva"
          value={<Figure.Live of={[year]} format={(value) => money(markToMarketAt(value).curve)} />}
          hint={
            <Figure.Live
              of={[year]}
              format={(value) =>
                value === 0
                  ? "rende 11,80% ao ano"
                  : value >= term - 0.01
                    ? "no vencimento"
                    : `ano ${displayNumber(value, 1)} de ${term}`
              }
            />
          }
        />
        <Cell
          show={now.market}
          tone="market"
          label="Preço de mercado"
          value={
            now.market ? (
              <Figure.Live
                bump={now.market}
                of={[year, marketMix, gain]}
                format={(value, mix, won) => {
                  const { curve } = markToMarketAt(value);
                  return money(curve + (marketAt(value, won) - curve) * mix);
                }}
              />
            ) : (
              "—"
            )
          }
          hint={
            waiting ? (
              <Figure.Live
                of={[year]}
                format={(value) => `a ${percent(marketRate)}: ${money(markToMarketAt(value).market)}`}
              />
            ) : (
              "o que o Tesouro paga hoje"
            )
          }
        />
        <Cell
          show={now.markdown}
          tone={atMaturity ? undefined : positive ? "positive" : "negative"}
          label="Marcação"
          value={
            now.markdown ? (
              <Figure.Live
                bump={now.markdown}
                of={[year, markdownMix, gain]}
                format={(value, mix, won) => signed(markdownAt(value, mix, won))}
              />
            ) : (
              "—"
            )
          }
          hint={
            waiting ? (
              <Figure.Live
                of={[year]}
                format={(value) => `a ${percent(marketRate)}: ${signed(markdownAt(value, 1, 0))}`}
              />
            ) : (
              "mercado menos curva"
            )
          }
        />
      </div>

      {/* Gráfico */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-3 right-3 bottom-6 left-16">
          {TICKS.map((value) => (
            <div key={value} className="absolute inset-x-0 border-t" style={{ top: `${py(value)}%` }}>
              <span className="absolute right-full -translate-y-1/2 pr-2 font-mono text-xs whitespace-nowrap text-secondary-foreground">
                R$ {value / 1000} mil
              </span>
            </div>
          ))}
          {YEARS.map((tick) => (
            <YearTick key={tick} tick={tick} year={year} show={now.now} />
          ))}

          {/* Hoje */}
          <motion.div
            className={cn(
              "absolute inset-y-0 border-l border-dashed border-muted-foreground",
              fade,
              !now.now && "opacity-0",
            )}
            style={{ left }}
          >
            <span
              className={cn(
                "absolute bottom-1.5 text-xs whitespace-nowrap text-secondary-foreground",
                atMaturity ? "right-1.5" : "left-1.5",
              )}
            >
              {atMaturity ? "vencimento" : pastToday ? "hoje" : `hoje · faltam ${term - elapsed} anos`}
            </span>
          </motion.div>

          {/* Linhas */}
          <svg
            aria-hidden
            viewBox="0 0 100 100"
            preserveAspectRatio="none"
            className="absolute inset-0 size-full overflow-visible"
          >
            <motion.path
              d={PATHS.projection}
              fill="none"
              className="stroke-foreground"
              strokeWidth={1.5}
              strokeDasharray="5 4"
              opacity={0.55}
              vectorEffect="non-scaling-stroke"
              style={{ clipPath: projectionClip }}
            />
            <g className={cn(fade, lowerLine && "opacity-40")}>
              <motion.path
                d={PATHS.market}
                fill="none"
                className="stroke-primary"
                strokeWidth={2}
                strokeDasharray="6 4"
                vectorEffect="non-scaling-stroke"
                style={{ clipPath: backClip }}
              />
            </g>
            <g className={cn(fade, !lowerLine && "opacity-0")}>
              <motion.path
                d={PATHS.lower}
                fill="none"
                className="stroke-primary"
                strokeWidth={2}
                strokeDasharray="6 4"
                vectorEffect="non-scaling-stroke"
                style={{ clipPath: lowerClip }}
              />
            </g>
            <motion.path
              d={PATHS.curve}
              fill="none"
              className="stroke-foreground"
              strokeWidth={2.5}
              vectorEffect="non-scaling-stroke"
              style={{ clipPath: curveClip }}
            />
            <g className={cn(fade, lowerLine && "opacity-40")}>
              <motion.path
                d={PATHS.market}
                fill="none"
                className="stroke-primary"
                strokeWidth={2.5}
                vectorEffect="non-scaling-stroke"
                style={{ clipPath: curveClip }}
              />
            </g>
            <g className={cn(fade, !lowerLine && "opacity-0")}>
              <motion.path
                d={PATHS.lower}
                fill="none"
                className="stroke-primary"
                strokeWidth={2.5}
                vectorEffect="non-scaling-stroke"
                style={{ clipPath: curveClip }}
              />
            </g>
          </svg>

          {/* Rótulos das linhas */}
          <Figure.Reveal show={now.maturity} enter="pop" className="absolute inset-0">
            <span
              className="absolute size-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-foreground"
              style={{ left: "100%", top: `${py(MATURITY)}%` }}
            />
            <span
              className="absolute -translate-x-full -translate-y-[calc(100%+8px)] pr-2 font-mono text-xs font-semibold whitespace-nowrap"
              style={{ left: "100%", top: `${py(MATURITY)}%` }}
            >
              {displayMoney(MATURITY)} no vencimento
            </span>
            <span
              className={cn(
                "absolute -translate-x-full -translate-y-[calc(100%+10px)] text-xs whitespace-nowrap text-secondary-foreground",
                fade,
                lowerLine && "opacity-0",
              )}
              style={{ left: `${px(3.4)}%`, top: `${py(markToMarketAt(3.4).curve)}%` }}
            >
              curva, 11,80% ao ano
            </span>
            {/* Com as duas linhas de preço, o rótulo da curva fica embaixo dela, antes de hoje */}
            <span
              className={cn(
                "absolute -translate-x-full translate-y-1 pr-1.5 text-xs whitespace-nowrap text-secondary-foreground",
                fade,
                !lowerLine && "opacity-0",
              )}
              style={{ left: `${px(elapsed)}%`, top: `${py(markToMarketAt(0.6).curve)}%` }}
            >
              curva, 11,80% ao ano
            </span>
          </Figure.Reveal>
          <Figure.Reveal show={now.back < term} className="absolute inset-0">
            <span
              className={cn(
                "absolute translate-y-5 font-mono text-xs font-semibold whitespace-nowrap text-primary",
                fade,
                lowerLine && "opacity-50",
              )}
              style={{ left: `${px(3)}%`, top: `${py(markToMarketAt(3).market)}%` }}
            >
              {percent(marketRate)} ao ano
            </span>
          </Figure.Reveal>
          <Figure.Reveal show={lowerLine} className="absolute inset-0">
            <span
              className="absolute -translate-x-full -translate-y-[calc(100%+4px)] font-mono text-xs font-semibold whitespace-nowrap text-primary"
              style={{ left: `${px(3)}%`, top: `${py(markToMarketAt(3, lowerRate).market)}%` }}
            >
              {percent(lowerRate)} ao ano
            </span>
          </Figure.Reveal>

          {/* Marcação: o colchete entre a curva e o mercado */}
          <motion.div
            className={cn(
              "absolute ml-2.5 w-1 border-y-2 border-r-2",
              positive ? "border-success" : "border-destructive",
              fade,
              !bracket && "opacity-0",
            )}
            style={{ left, top: bracketTop, height: bracketHeight }}
          >
            <span
              className={cn(
                "absolute font-mono text-xs font-semibold whitespace-nowrap",
                fade,
                positive
                  ? "right-full bottom-full mr-5 mb-0.5 text-success"
                  : "top-full left-2 mt-0.5 text-destructive",
                positive && nearMaturity && "opacity-0",
              )}
            >
              marcação{" "}
              <Figure.Live
                of={[year, markdownMix, gain]}
                format={(value, mix, won) => signed(markdownAt(value, mix, won))}
              />
            </span>
          </motion.div>
          {/* Na espera, a marcação à taxa de hoje encolhe junto */}
          <motion.div
            className={cn(
              "absolute ml-2.5 w-1 border-y-2 border-r-2 border-destructive",
              fade,
              waiting && bracket ? "opacity-40" : "opacity-0",
            )}
            style={{ left, top: curveTop, height: highHeight }}
          />

          {/* Pontos de hoje */}
          <motion.span
            className={cn(
              "absolute size-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-[2.5px] border-primary bg-card",
              fade,
              !waiting && "opacity-0",
            )}
            style={{ left, top: highTop }}
          />
          <motion.span
            className="absolute size-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-[2.5px] border-primary bg-card"
            initial={false}
            animate={{ opacity: now.market ? 1 : 0, scale: now.market ? 1 : 0.6 }}
            transition={instant ? { duration: 0 } : { opacity: { duration: 0.18 }, default: SPRING }}
            style={{ left, top: marketTop }}
          />
          <motion.span
            className="absolute size-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-[2.5px] border-foreground bg-card"
            style={{ left, top: curveTop }}
          />
        </div>
      </div>

      {/* Faixa de cada passo */}
      <div className="relative h-36 shrink-0">
        <Figure.Reveal show={step === 0} className="absolute inset-0 flex">
          <Card
            show
            className="flex-1"
            icon={<Lock className="size-3.5" />}
            title="Prefixado de 5 anos a 11,80% ao ano"
          >
            Você aplicou <b>R$ 20.000</b>. A taxa fica travada: no vencimento, daqui a 5 anos, o título paga{" "}
            <b>{displayMoney(MATURITY)}</b>. A linha escura é a curva, o que ele vale a cada dia se ninguém mexer na
            taxa.
          </Card>
        </Figure.Reveal>

        <Figure.Reveal show={step === 1} className="absolute inset-0 grid content-start gap-2">
          <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-2.5">
            <Figure.Reveal show={now.comparison >= 1} className="grid rounded-lg border bg-card px-3 py-1.5">
              <span className="text-xs text-secondary-foreground">O seu</span>
              <b className="font-mono text-sm font-semibold">11,80% ao ano</b>
              <em className="text-xs text-muted-foreground not-italic">comprado há 2 anos</em>
              <Figure.Reveal show={now.consequence >= 2} className="text-xs font-semibold text-destructive">
                ninguém paga o preço cheio por ele
              </Figure.Reveal>
            </Figure.Reveal>
            <Figure.Reveal show={now.comparison >= 2} className="text-xs text-secondary-foreground">
              contra
            </Figure.Reveal>
            <Figure.Reveal
              show={now.comparison >= 2}
              className="grid rounded-lg border border-primary bg-card px-3 py-1.5"
            >
              <span className="text-xs text-secondary-foreground">O mesmo título, novo, hoje</span>
              <b className="font-mono text-sm font-semibold text-primary">{percent(marketRate)} ao ano</b>
              <em className="text-xs text-muted-foreground not-italic">o que o Tesouro vende hoje</em>
              <Figure.Reveal show={now.consequence >= 1} className="text-xs font-semibold">
                rende mais que o seu
              </Figure.Reveal>
            </Figure.Reveal>
          </div>
          <Figure.Reveal
            show={now.why}
            className="text-[13px] text-secondary-foreground [&_b]:font-semibold [&_b]:text-foreground"
          >
            <p>
              O seu só sai com desconto: <s>{displayMoney(TODAY.curve)}</s> → <b>{displayMoney(TODAY.market)}</b>. É o
              que faz os {displayMoney(MATURITY)} do vencimento renderem {percent(marketRate)} nos {term - elapsed} anos
              que faltam.
            </p>
          </Figure.Reveal>
        </Figure.Reveal>

        <Figure.Reveal show={step === 2} className="absolute inset-0 grid grid-cols-2 content-start gap-2.5">
          <Card show={now.cards >= 1} icon={<UserRound className="size-3.5" />} title="Você vende">
            Recebe <b>{displayMoney(TODAY.market)}</b>, o preço de mercado. A perda de{" "}
            <b className="text-destructive">{displayMoney(TODAY.curve - TODAY.market)}</b> fica realizada: não volta
            mais.
          </Card>
          <Card
            show={now.cards >= 2}
            icon={<Receipt className="size-3.5" />}
            title={`Despesa de ${displayMoneyWhole(MARK_COVER.expense)}, caixa R$ 0`}
          >
            <span className="inline-flex items-center gap-1.5">
              <i className="inline-block h-3.5 w-6 rounded-full bg-success p-px">
                <i className="ml-auto block size-2.5 rounded-full bg-white" />
              </i>
              cobertura ligada: vende também Prefixado e IPCA+
            </span>
            <span className="mt-1 grid">
              <CoverRow show={now.rows >= 1} label="Liquidez diária" value={MARK_COVER.daily} status="vendida" />
              <CoverRow show={now.rows >= 2} label="Tesouro Selic" value={MARK_COVER.selic} status="vendido" />
              <CoverRow
                loss
                show={now.rows >= 3}
                label="Prefixado"
                value={MARK_COVER.fixed}
                status={`perde ${money(markCoverLoss())}`}
              />
            </span>
          </Card>
        </Figure.Reveal>

        {/* E se a taxa cair? */}
        <Figure.Reveal show={step === 3} className="absolute inset-0 grid content-start gap-2">
          <div className="flex items-center gap-2.5">
            <motion.div
              layout
              transition={swap}
              className={cn("grid flex-1 rounded-lg border bg-card px-3 py-1.5", yours && "border-success")}
              style={{ order: yours ? 3 : 1 }}
            >
              <span className="text-xs text-secondary-foreground">O seu</span>
              <b className="font-mono text-sm font-semibold">11,80% ao ano</b>
              <em className="text-xs text-muted-foreground not-italic">
                {yours ? "agora é o que rende mais" : "comprado há 2 anos"}
              </em>
            </motion.div>
            <span className="order-2 text-xs text-secondary-foreground">contra</span>
            <motion.div
              layout
              transition={swap}
              className={cn("grid flex-1 rounded-lg border bg-card px-3 py-1.5", !yours && "border-primary")}
              style={{ order: yours ? 1 : 3 }}
            >
              <span className="text-xs text-secondary-foreground">O mesmo título, novo, hoje</span>
              <b className="font-mono text-sm font-semibold text-primary">
                <Figure.Live of={[newRate]} format={(value) => `${percent(value)} ao ano`} />
              </b>
              <em className="text-xs text-muted-foreground not-italic">
                {yours ? "agora rende menos" : "o que o Tesouro vende hoje"}
              </em>
            </motion.div>
          </div>
          <Figure.Reveal show={now.gain} className="text-[13px] text-secondary-foreground">
            <p>
              O seu passa a valer <b className="font-semibold text-foreground">{displayMoney(TODAY_LOWER.market)}</b>,{" "}
              <b className="font-semibold text-success">{signed(TODAY_LOWER.market - TODAY_LOWER.curve)}</b> acima da
              curva.
            </p>
          </Figure.Reveal>
          <Figure.Reveal show={now.lesson} className="text-[13px] font-semibold">
            <p>O preço é esta conta. O que o mercado disputa todo dia é a taxa.</p>
          </Figure.Reveal>
        </Figure.Reveal>

        <Figure.Reveal show={waiting} className="absolute inset-0 grid grid-cols-2 content-start gap-2.5">
          <Card
            show
            icon={<Hourglass className="size-3.5" />}
            title={
              atMaturity ? (
                "No vencimento: a marcação zerou"
              ) : (
                <>
                  Esperando: faltam <Figure.Live of={[toLeft]} format={(value) => displayNumber(value, 1)} /> anos
                </>
              )
            }
          >
            {atMaturity ? (
              <>
                Com a taxa em alta ou em queda, o título paga a curva inteira:{" "}
                <b className="whitespace-nowrap">{displayMoney(MATURITY)}</b>.
              </>
            ) : (
              "Os dois preços de mercado andam para o vencimento, e as marcações encolhem."
            )}
          </Card>
          <Card show={now.wait} icon={<Landmark className="size-3.5" />} title="Tesouro Selic">
            Quase não marca, porque segue a taxa do dia. Para não depender da cobertura, deixe caixa para as despesas.
          </Card>
        </Figure.Reveal>
      </div>
    </>
  );
}
