import { ArrowDown } from "lucide-react";
import { motion, useTransform, type MotionValue } from "motion/react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useMotionFlag, useTween } from "../figure/motion-core";
import { pathOf, useRevealClip } from "../figure/plot";
import { RISK_PATHS, RISK_RETURNS, RISK_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const A = RISK_PATHS.steady;
const B = RISK_PATHS.bumpy;
const YEARS = A.length - 1;
const VALUE_MIN = 8_000;
const VALUE_MAX = 18_000;
const TICKS = [8_000, 10_000, 12_000, 14_000, 16_000, 18_000];
const PER_YEAR = 24;
const RATE_UNIT = 36 / 0.3;

// Posição no gráfico, em % da área de desenho: o ano na horizontal e o valor na vertical
const px = (year: number) => (year / YEARS) * 100;
const py = (value: number) => ((VALUE_MAX - value) / (VALUE_MAX - VALUE_MIN)) * 100;

/** O valor do ativo no ano `year`, em reta entre um fim de ano e o seguinte. */
function valueAt(path: readonly number[], year: number) {
  const index = Math.min(Math.floor(year), path.length - 2);
  const from = path[index] ?? 0;
  return from + ((path[index + 1] ?? from) - from) * (year - index);
}

const LINES = {
  a: pathOf(A.map((value, year) => [px(year), py(value)] as const)),
  b: pathOf(B.map((value, year) => [px(year), py(value)] as const)),
};

/** O vão entre o B e o A, em trechos: um para cada vez que o B está à frente ou atrás. */
const GAPS = (() => {
  const runs: { ahead: boolean; years: number[] }[] = [];
  for (let index = 0; index <= YEARS * PER_YEAR; index += 1) {
    const year = index / PER_YEAR;
    const isAhead = valueAt(B, year) >= valueAt(A, year);
    const last = runs.at(-1);
    if (last?.ahead === isAhead) {
      last.years.push(year);
    } else {
      // O trecho novo começa no último ponto do anterior, para os vãos se encostarem no cruzamento
      const previous = last?.years.at(-1);
      runs.push({ ahead: isAhead, years: previous === undefined ? [year] : [previous, year] });
    }
  }
  const shape = (ahead: boolean) =>
    runs
      .filter((run) => run.ahead === ahead)
      .map(({ years }) => {
        const top = years.map((year) => [px(year), py(valueAt(A, year))] as const);
        const bottom = years.map((year) => [px(year), py(valueAt(B, year))] as const);
        return `${pathOf(top)} L${pathOf([...bottom].reverse()).slice(1)} Z`;
      })
      .join(" ");
  return { ahead: shape(true), behind: shape(false) };
})();

const STROKE = { fill: "none", vectorEffect: "non-scaling-stroke" } as const;
const signedPercent = (rate: number) => `${rate < 0 ? "−" : "+"}${Math.round(Math.abs(rate) * 100)}%`;

function Total({
  tone,
  label,
  year,
  path,
}: {
  tone: string;
  label: string;
  year: MotionValue<number>;
  path: readonly number[];
}) {
  return (
    <div className="grid rounded-lg border bg-card px-3 py-1.5">
      <span className="flex items-center gap-1.5 text-xs text-secondary-foreground">
        <i className={cn("size-2.5 rounded-full", tone)} />
        {label}
      </span>
      <b className="font-mono text-sm font-semibold">
        <Figure.Live of={[year]} format={(value) => displayMoneyWhole(valueAt(path, value))} />
      </b>
    </div>
  );
}

function Pill({
  show,
  at,
  anchor,
  children,
}: {
  show: boolean;
  at: readonly [number, number];
  anchor: string;
  children: ReactNode;
}) {
  return (
    <Figure.Reveal show={show} enter="pop" className="absolute inset-0">
      <span
        className={cn("absolute whitespace-nowrap", anchor)}
        style={{ left: `${px(at[0])}%`, top: `${py(at[1])}%` }}
      >
        {children}
      </span>
    </Figure.Reveal>
  );
}

/** Uma barra do retorno do ano: sobe do eixo no positivo e desce no negativo, quando o ano já passou. */
function RateBar({
  year,
  index,
  rate,
  tone,
  label,
}: {
  year: MotionValue<number>;
  index: number;
  rate: number;
  tone: string;
  label?: boolean;
}) {
  const passed = useMotionFlag(year, (value) => value >= index + 1 - 0.001);
  const down = rate < 0;
  return (
    <span
      className={cn(
        "absolute left-0 flex w-3.5 flex-col items-center transition-transform duration-300 ease-[cubic-bezier(0,0,0.58,1)] motion-reduce:transition-none",
        down ? "top-1/2 origin-top" : "bottom-1/2 origin-bottom flex-col-reverse",
        !passed && "scale-y-0",
      )}
    >
      <i
        className={cn("block w-full rounded-[2px]", down ? "bg-destructive" : tone)}
        style={{ height: Math.abs(rate) * RATE_UNIT }}
      />
      {label && (
        <b className={cn("font-mono text-xs font-semibold", down ? "text-destructive" : "text-foreground")}>
          {signedPercent(rate)}
        </b>
      )}
    </span>
  );
}

/** Dois ativos: o que rende 10% todo ano e o que sobe forte, cai 30% no terceiro ano e termina na frente. */
export default function RiskReturnIllustration({ beat, step, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} step={step} />
    </Figure.Frame>
  );
}

function Scene({ beat, step }: { beat: number; step: number }) {
  const now = RISK_TIMELINE[beat] ?? RISK_TIMELINE[0];
  const a = useTween(now.a, now.move, "linear");
  const b = useTween(now.b, now.move, "linear");
  const cursorYear = useTween(step === 0 ? now.a : now.b, now.move, "linear");
  const aClip = useRevealClip(useTransform(a, (year) => year / YEARS));
  const bClip = useRevealClip(useTransform(b, (year) => year / YEARS));
  const cursor = useTransform(cursorYear, (year) => `${px(year)}%`);
  const aDot = useTransform(a, (year) => `${py(valueAt(A, year))}%`);
  const bDot = useTransform(b, (year) => `${py(valueAt(B, year))}%`);
  const aLeft = useTransform(a, (year) => `${px(year)}%`);
  const bLeft = useTransform(b, (year) => `${px(year)}%`);

  return (
    <>
      {/* Valor de cada ativo */}
      <div className="grid shrink-0 grid-cols-2 gap-2.5">
        <Total tone="bg-primary" label="A · 10% todo ano" year={a} path={A} />
        <Total tone="bg-risk-premium" label="B · sobe e cai" year={b} path={B} />
      </div>

      {/* Gráfico */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute top-3 right-[68px] bottom-6 left-16">
          {TICKS.map((value) => (
            <div key={value} className="absolute inset-x-0 border-t" style={{ top: `${py(value)}%` }}>
              <span className="absolute right-full -translate-y-1/2 pr-2 font-mono text-xs whitespace-nowrap text-secondary-foreground">
                R$ {value / 1000} mil
              </span>
            </div>
          ))}
          {A.map((_, year) => (
            <span
              key={year}
              className="absolute top-full mt-1 -translate-x-1/2 font-mono text-xs whitespace-nowrap text-secondary-foreground"
              style={{ left: `${px(year)}%` }}
            >
              {year === 0 ? "hoje" : `ano ${year}`}
            </span>
          ))}

          {/* O vão entre os dois: verde com o B à frente, vermelho atrás */}
          <motion.div className="absolute inset-0" style={{ clipPath: bClip }}>
            <svg aria-hidden viewBox="0 0 100 100" preserveAspectRatio="none" className="size-full overflow-visible">
              <path d={GAPS.ahead} className="fill-success/20" />
              <path d={GAPS.behind} className="fill-destructive/20" />
            </svg>
          </motion.div>

          {/* Linhas */}
          <motion.div className="absolute inset-0" style={{ clipPath: aClip }}>
            <svg aria-hidden viewBox="0 0 100 100" preserveAspectRatio="none" className="size-full overflow-visible">
              <path d={LINES.a} className="stroke-primary" strokeWidth={2.5} {...STROKE} />
            </svg>
          </motion.div>
          <motion.div className="absolute inset-0" style={{ clipPath: bClip }}>
            <svg aria-hidden viewBox="0 0 100 100" preserveAspectRatio="none" className="size-full overflow-visible">
              <path d={LINES.b} className="stroke-risk-premium" strokeWidth={2.5} {...STROKE} />
            </svg>
          </motion.div>

          {/* Ano em cena */}
          <motion.div
            className={cn(
              "absolute inset-y-0 border-l border-dashed border-muted-foreground transition-opacity duration-300 motion-reduce:transition-none",
              now.a === 0 && "opacity-0",
            )}
            style={{ left: cursor }}
          />
          <motion.span
            className="absolute size-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-[2.5px] border-primary bg-card"
            style={{ left: aLeft, top: aDot }}
          />
          <motion.span
            className="absolute size-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-[2.5px] border-risk-premium bg-card"
            style={{ left: bLeft, top: bDot }}
          />

          {/* Selos do momento */}
          <Pill
            show={now.note === 1}
            at={[2, ((A[2] ?? 0) + (B[2] ?? 0)) / 2]}
            anchor="-translate-x-1/2 -translate-y-1/2"
          >
            <Badge variant="success" size="chip" numeric>
              B à frente +{displayMoneyWhole((B[2] ?? 0) - (A[2] ?? 0))}
            </Badge>
          </Pill>
          <Pill show={now.note === 2} at={[3.15, 16_800]} anchor="-translate-y-1/2">
            <Badge variant="destructive" size="chip" numeric>
              <ArrowDown />
              caiu 30%: −{displayMoneyWhole((B[2] ?? 0) - (B[3] ?? 0))}
            </Badge>
          </Pill>
          <Pill show={now.note === 2} at={[3, 9_400]} anchor="-translate-x-1/2 -translate-y-1/2">
            <Badge variant="outline" size="chip" numeric>
              sacar aqui: A dá {displayMoneyWhole((A[3] ?? 0) - (B[3] ?? 0))} a mais
            </Badge>
          </Pill>
          <Pill
            show={now.note === 3}
            at={[YEARS, B[YEARS] ?? 0]}
            anchor="-translate-x-full -translate-y-[calc(100%+8px)]"
          >
            <Badge variant="success" size="chip" numeric>
              B +{displayMoneyWhole((B[YEARS] ?? 0) - (A[YEARS] ?? 0))}
            </Badge>
          </Pill>
          <Pill show={now.note === 3} at={[YEARS, A[YEARS] ?? 0]} anchor="ml-2 -translate-y-1/2">
            <b className="font-mono text-xs font-semibold text-primary">{displayMoneyWhole(A[YEARS] ?? 0)}</b>
          </Pill>
          <Pill show={now.note === 3} at={[YEARS, B[YEARS] ?? 0]} anchor="ml-2 -translate-y-1/2">
            <b className="font-mono text-xs font-semibold text-risk-premium">{displayMoneyWhole(B[YEARS] ?? 0)}</b>
          </Pill>
        </div>
      </div>

      {/* Quanto cada um rendeu no ano */}
      <div className="grid shrink-0 gap-1">
        <Figure.Heading>Quanto cada um rendeu no ano</Figure.Heading>
        <div className="relative mr-[68px] ml-16 h-[88px]">
          <div className="absolute inset-x-0 top-1/2 border-t" />
          {RISK_RETURNS.steady.map((rate, index) => (
            <span
              key={`a${index}`}
              className="absolute inset-y-0 -translate-x-full"
              style={{ left: `${px(index + 0.5)}%` }}
            >
              <RateBar year={a} index={index} rate={rate} tone="bg-primary" />
            </span>
          ))}
          {RISK_RETURNS.bumpy.map((rate, index) => (
            <span key={`b${index}`} className="absolute inset-y-0" style={{ left: `${px(index + 0.5)}%` }}>
              <RateBar year={b} index={index} rate={rate} tone="bg-risk-premium" label />
            </span>
          ))}
        </div>
      </div>
    </>
  );
}
