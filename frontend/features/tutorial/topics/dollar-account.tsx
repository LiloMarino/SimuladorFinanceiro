import { Calendar, TrendingDown, TrendingUp } from "lucide-react";
import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { cn } from "@/shared/lib/utils";
import {
  displayDollars,
  displayMoney,
  displayMoneyWhole,
  displayNumber,
  displaySignedMoney,
} from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useTween } from "../figure/motion-core";
import {
  DOLLAR_ACCOUNT,
  DOLLAR_CHART,
  DOLLAR_EXIT_VALUES,
  DOLLAR_TIMELINE,
  dollarAccountExample,
  dollarExit,
  dollarOutcome,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const EXAMPLE = dollarAccountExample();
const [RISE_MIN, RISE_MAX] = DOLLAR_CHART.rise;
const [VALUE_MIN, VALUE_MAX] = DOLLAR_CHART.value;

// Posição no gráfico, em % da área de desenho: a alta do dólar na horizontal e o valor em reais na vertical
const px = (rise: number) => ((rise - RISE_MIN) / (RISE_MAX - RISE_MIN)) * 100;
const py = (value: number) => ((VALUE_MAX - value) / (VALUE_MAX - VALUE_MIN)) * 100;

const dollars = (value: number) => displayDollars(value).replace(",00", "");
const riseText = (rise: number) => `${rise < 0 ? "−" : "+"}${displayNumber(Math.abs(rise) * 100, 1)}%`;

/** O valor da linha da conta em dólar nasce com o dólar parado; a base do valor muda só a escala vertical. */
const LINE_BASE = EXAMPLE.base;
const LINE_ORIGIN = `0 ${py(0)}px`;

function Node({
  show,
  tone,
  aside,
  children,
}: {
  show: boolean;
  tone?: "cdi" | "usd";
  aside?: ReactNode;
  children: ReactNode;
}) {
  return (
    <Figure.Reveal show={show} enter="pop" className="flex items-center gap-2 self-start">
      <div
        className={cn(
          "flex h-8 min-w-30 items-center rounded-lg border bg-muted px-3 font-mono text-sm font-semibold",
          tone && "border-2 bg-card",
          tone === "cdi" && "border-secondary-foreground",
          tone === "usd" && "border-primary",
        )}
      >
        {children}
      </div>
      {aside}
    </Figure.Reveal>
  );
}

function Arrow({ show, children, className }: { show: boolean; children: ReactNode; className?: string }) {
  return (
    <Figure.Reveal
      show={show}
      className={cn(
        "relative flex min-h-5 items-center gap-2 pl-9 text-xs whitespace-nowrap text-secondary-foreground",
        "before:absolute before:top-0 before:bottom-1 before:left-6 before:w-px before:bg-input",
        "after:absolute after:bottom-0 after:left-[21px] after:border-4 after:border-transparent after:border-t-[5px] after:border-t-input",
        className,
      )}
    >
      {children}
    </Figure.Reveal>
  );
}

function Row({ label, value, strong, show }: { label: string; value: ReactNode; strong?: boolean; show: boolean }) {
  return (
    <Figure.Reveal show={show} className={cn("flex items-baseline gap-2 py-1 text-[13px]", !strong && "border-b")}>
      <span className={cn("text-secondary-foreground", strong && "font-semibold text-foreground")}>{label}</span>
      <b className="ml-auto font-mono font-semibold whitespace-nowrap">{value}</b>
    </Figure.Reveal>
  );
}

function ExitCase({
  title,
  icon,
  value,
  levels,
  exit,
}: {
  title: string;
  icon: ReactNode;
  value: number;
  /** Os níveis da linha do tempo em que o caso, o IR e o caixa aparecem. */
  levels: readonly [number, number, number];
  exit: number;
}) {
  const result = dollarExit(value);
  const [caseLevel, taxLevel, cashLevel] = levels;
  return (
    <Figure.Reveal show={exit >= caseLevel} enter="pop" className="rounded-lg border bg-card px-3 py-2">
      <div className="mb-0.5 flex items-center gap-1.5 text-[13px] font-semibold">
        {icon}
        {title}
      </div>
      <Row show label="Valor em reais" value={displayMoneyWhole(value)} />
      <Row show label="Ganho" value={result.gain > 0 ? displayMoneyWhole(result.gain) : "nenhum"} />
      <Row
        show={exit >= taxLevel}
        label={result.tax > 0 ? `IR, ${DOLLAR_ACCOUNT.incomeTax * 100}% do ganho` : "IR"}
        value={
          result.tax > 0 ? (
            <span className="text-destructive">{displaySignedMoney(-result.tax).replace(",00", "")}</span>
          ) : (
            "R$ 0"
          )
        }
      />
      <Row strong show={exit >= cashLevel} label="No caixa" value={displayMoneyWhole(result.cash)} />
    </Figure.Reveal>
  );
}

/** Os dois caminhos de R$ 10.000 por um ano, o gráfico que procura o empate com o CDI e o IR do resgate. */
export default function DollarAccountIllustration({ beat, step, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} step={step} />
    </Figure.Frame>
  );
}

function Scene({ beat, step }: Pick<IllustrationProps, "beat" | "step">) {
  const now = DOLLAR_TIMELINE[beat] ?? DOLLAR_TIMELINE[0];
  const { usd, iof, exit, rise, move } = now;
  const { applied, exchange, fedRate } = DOLLAR_ACCOUNT;
  const lit = now.chart || step >= 2;
  const withIof = iof >= 3;
  const base = withIof ? EXAMPLE.baseIof : EXAMPLE.base;
  const breakEven = withIof ? EXAMPLE.breakEvenIof : EXAMPLE.breakEven;
  const held = withIof ? EXAMPLE.grownIof : EXAMPLE.grown;
  const { end, diff } = dollarOutcome(base, rise);
  const seconds = { transitionDuration: `${move}s` };

  // Os valores contam até o do trecho: os que acompanham o cursor, com a mesma curva e o mesmo tempo dele
  const riseNow = useTween(rise, move, "easeInOut");
  const baseNow = useTween(base, move, "easeInOut");
  const breakEvenNow = useTween(breakEven, move, "easeInOut");
  const dollarsNow = useTween(iof >= 2 ? EXAMPLE.dollarsIof : EXAMPLE.dollars, 0.7);
  const heldNow = useTween(usd >= 5 ? held : EXAMPLE.dollars, withIof ? 0.6 : 1);
  const endMoney = (baseValue: number, riseValue: number) => displayMoneyWhole(baseValue * (1 + riseValue));
  const lossMoney = (baseValue: number, riseValue: number) =>
    displayMoneyWhole(Math.abs(baseValue * (1 + riseValue) - EXAMPLE.cdiEnd));

  const verdict =
    Math.abs(diff) < 5 ? (
      <>
        <b>empata</b> com o CDI
      </>
    ) : diff > 0 ? (
      <>
        <b className="text-success">
          ganha <Figure.Live of={[baseNow, riseNow]} format={lossMoney} />
        </b>{" "}
        do CDI
      </>
    ) : (
      <>
        <b className="text-destructive">
          perde <Figure.Live of={[baseNow, riseNow]} format={lossMoney} />
        </b>{" "}
        para o CDI
      </>
    );

  return (
    <>
      {/* Cabeçalho */}
      <div className="flex items-center gap-2">
        <Figure.Heading>R$ 10.000 por um ano, por dois caminhos</Figure.Heading>
        <Badge variant="outline" className="ml-auto">
          <Calendar className="size-3.5" />1 ano
        </Badge>
      </div>

      {/* Os dois caminhos */}
      <div className="grid shrink-0 grid-cols-2 gap-3.5">
        <Figure.Part lit={now.cdi} className="flex flex-col gap-0.5 rounded-xl border bg-card px-3 py-2">
          <h5 className="mb-1 flex items-center gap-1.5 text-xs font-semibold text-secondary-foreground">
            <i className="size-2 rounded-full bg-secondary-foreground" />
            No CDI
          </h5>
          <Node show>{displayMoneyWhole(applied)}</Node>
          <Arrow show className="grow">
            <span>
              rende <b className="font-mono font-semibold text-foreground">13%</b> no ano
            </span>
          </Arrow>
          <Node show tone="cdi">
            {now.cdi ? (
              <Figure.Counting bump value={EXAMPLE.cdiEnd} from={applied} seconds={0.8} format={displayMoneyWhole} />
            ) : (
              "R$ ?"
            )}
          </Node>
        </Figure.Part>

        <div className="flex flex-col gap-0.5 rounded-xl border bg-card px-3 py-2">
          <h5 className="mb-1 flex items-center gap-1.5 text-xs font-semibold text-secondary-foreground">
            <i className="size-2 rounded-full bg-primary" />
            Na conta em dólar
          </h5>
          <Node show={usd >= 1}>{displayMoneyWhole(applied)}</Node>
          <Arrow show={usd >= 2}>
            <span>
              câmbio a <b className="font-mono font-semibold text-foreground">{displayMoney(exchange)}</b>
            </span>
            <Figure.Reveal show={iof >= 1} enter="pop">
              <Badge variant="destructive" size="sm">
                IOF 1,1%
              </Badge>
            </Figure.Reveal>
          </Arrow>
          <Node show={usd >= 3}>
            <Figure.Live of={[dollarsNow]} format={dollars} />
          </Node>
          <Arrow show={usd >= 4}>
            <span>
              rende <b className="font-mono font-semibold text-foreground">{fedRate * 100}%</b> no ano, o juro do Fed
            </span>
          </Arrow>
          <Node show={usd >= 5}>
            <Figure.Live of={[heldNow]} format={dollars} />
          </Node>
          <Arrow show={usd >= 6} className={cn(!lit && "opacity-45")}>
            {lit ? (
              <span>
                câmbio a{" "}
                <b className="font-mono font-semibold text-foreground">
                  <Figure.Live of={[riseNow]} format={(value) => displayMoney(exchange * (1 + value))} />
                </b>
                <Figure.Live
                  of={[riseNow]}
                  format={(value) => (Math.abs(value) > 0.0005 ? ` (${riseText(value)})` : "")}
                />
              </span>
            ) : (
              <span>volta para reais em 1 ano</span>
            )}
          </Arrow>
          <Node
            show={usd >= 6}
            tone="usd"
            aside={
              <Figure.Reveal show={step >= 3} enter="pop">
                <Badge variant="destructive" size="sm">
                  IR 15%
                </Badge>
              </Figure.Reveal>
            }
          >
            {lit ? (
              <Figure.Live
                of={[heldNow, riseNow]}
                format={(dollarsValue, riseValue) => displayMoneyWhole(dollarsValue * exchange * (1 + riseValue))}
              />
            ) : (
              "R$ ?"
            )}
          </Node>
        </div>
      </div>

      {/* Gráfico do empate e resgate */}
      <div className="relative min-h-0 flex-1">
        <Figure.Reveal show={now.chart && exit === 0} className="absolute inset-0 flex flex-col gap-1.5">
          <p className="min-h-5 text-[13px] text-secondary-foreground [&_b]:font-mono [&_b]:font-semibold [&_b]:text-foreground">
            {iof >= 4 ? (
              <>
                Com o IOF, dólar{" "}
                <b>
                  <Figure.Live of={[riseNow]} format={riseText} />
                </b>{" "}
                dá{" "}
                <b>
                  <Figure.Live of={[baseNow, riseNow]} format={endMoney} />
                </b>{" "}
                e{" "}
                <b className="text-destructive">
                  perde <Figure.Live of={[baseNow, riseNow]} format={lossMoney} />
                </b>
                ; o empate vai a <b>+{displayNumber(EXAMPLE.breakEvenIof * 100, 1)}%</b>
              </>
            ) : (
              <>
                Dólar{" "}
                <b>
                  <Figure.Live of={[riseNow]} format={(value) => (Math.abs(value) < 0.0005 ? "0%" : riseText(value))} />
                </b>{" "}
                no ano: a conta em dólar fecha em{" "}
                <b>
                  <Figure.Live of={[baseNow, riseNow]} format={endMoney} />
                </b>{" "}
                e {verdict}
              </>
            )}
          </p>
          <div className="relative min-h-0 flex-1">
            <div className="absolute inset-x-0 top-5 bottom-9 left-16 right-4">
              {/* Zonas */}
              <div
                className="absolute inset-y-0 left-0 bg-destructive-soft/55 transition-[width] ease-[cubic-bezier(0.42,0,0.58,1)] motion-reduce:transition-none"
                style={{ width: `${px(breakEven)}%`, ...seconds }}
              />
              <div
                className="absolute inset-y-0 right-0 bg-success-soft/80 transition-[left] ease-[cubic-bezier(0.42,0,0.58,1)] motion-reduce:transition-none"
                style={{ left: `${px(breakEven)}%`, ...seconds }}
              />
              <span className="absolute top-1 left-2 text-xs text-secondary-foreground">o CDI rende mais</span>
              <span className="absolute right-2 bottom-1 text-xs text-secondary-foreground">
                a conta em dólar rende mais
              </span>

              {/* Eixos */}
              {DOLLAR_CHART.ticks.map((value) => (
                <div key={value} className="absolute inset-x-0 border-t" style={{ top: `${py(value)}%` }}>
                  <span className="absolute right-full -translate-y-1/2 pr-2 font-mono text-xs whitespace-nowrap text-secondary-foreground">
                    {displayMoneyWhole(value)}
                  </span>
                </div>
              ))}
              {[-0.1, 0, 0.1, 0.2].map((x) => (
                <span
                  key={x}
                  className="absolute top-full mt-1 -translate-x-1/2 font-mono text-xs text-secondary-foreground"
                  style={{ left: `${px(x)}%` }}
                >
                  {x === 0 ? "0%" : riseText(x)}
                </span>
              ))}
              <span className="absolute top-full mt-5 left-1/2 -translate-x-1/2 text-xs whitespace-nowrap text-secondary-foreground">
                quanto o dólar subiu ou caiu no ano
              </span>

              {/* Linhas */}
              <svg
                aria-hidden
                viewBox="0 0 100 100"
                preserveAspectRatio="none"
                className="absolute inset-0 size-full overflow-visible"
              >
                <line
                  x1={0}
                  x2={100}
                  y1={py(EXAMPLE.cdiEnd)}
                  y2={py(EXAMPLE.cdiEnd)}
                  className="stroke-secondary-foreground"
                  strokeWidth={2.5}
                  vectorEffect="non-scaling-stroke"
                />
                {withIof && (
                  <line
                    x1={0}
                    x2={100}
                    y1={py(LINE_BASE * (1 + RISE_MIN))}
                    y2={py(LINE_BASE * (1 + RISE_MAX))}
                    className="stroke-primary"
                    strokeWidth={1.5}
                    strokeDasharray="4 4"
                    opacity={0.4}
                    vectorEffect="non-scaling-stroke"
                  />
                )}
                <line
                  x1={0}
                  x2={100}
                  y1={py(LINE_BASE * (1 + RISE_MIN))}
                  y2={py(LINE_BASE * (1 + RISE_MAX))}
                  className="stroke-primary transition-transform ease-[cubic-bezier(0.42,0,0.58,1)] motion-reduce:transition-none"
                  strokeWidth={2.5}
                  vectorEffect="non-scaling-stroke"
                  style={{ transformOrigin: LINE_ORIGIN, transform: `scaleY(${base / LINE_BASE})`, ...seconds }}
                />
              </svg>
              <span
                className="absolute -translate-y-[calc(100%+6px)] pl-1.5 font-mono text-xs font-semibold text-secondary-foreground"
                style={{ top: `${py(EXAMPLE.cdiEnd)}%`, left: 0 }}
              >
                CDI: {displayMoneyWhole(EXAMPLE.cdiEnd)}
              </span>
              <span
                className="absolute -translate-x-full -translate-y-[calc(100%+9px)] font-mono whitespace-nowrap text-xs font-semibold text-primary"
                style={{ top: `${py(LINE_BASE * 1.15)}%`, left: `${px(0.15)}%` }}
              >
                {withIof ? "conta em dólar, com IOF" : "conta em dólar"}
              </span>

              {/* Empate */}
              <div
                className={cn(
                  "absolute inset-y-0 border-l-[1.5px] border-dashed border-foreground transition-[left,opacity] ease-[cubic-bezier(0.42,0,0.58,1)] motion-reduce:transition-none",
                  !now.found && "opacity-0",
                )}
                style={{ left: `${px(breakEven)}%`, ...seconds }}
              >
                <span className="absolute -top-5 -translate-x-1/2 font-mono text-xs font-semibold whitespace-nowrap">
                  empate <Figure.Live of={[breakEvenNow]} format={(value) => `+${displayNumber(value * 100, 1)}%`} />
                </span>
              </div>

              {/* Cursor */}
              <div
                className={cn(
                  "absolute w-[2.5px] -translate-x-1/2 transition-[left,top,height] ease-[cubic-bezier(0.42,0,0.58,1)] motion-reduce:transition-none",
                  Math.abs(diff) < 5 ? "bg-foreground" : diff > 0 ? "bg-success" : "bg-destructive",
                )}
                style={{
                  left: `${px(rise)}%`,
                  top: `${py(Math.max(EXAMPLE.cdiEnd, end))}%`,
                  height: `${Math.abs(py(end) - py(EXAMPLE.cdiEnd))}%`,
                  ...seconds,
                }}
              />
              <span
                className="absolute size-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full border-[2.5px] border-secondary-foreground bg-card transition-[left,top] ease-[cubic-bezier(0.42,0,0.58,1)] motion-reduce:transition-none"
                style={{ left: `${px(rise)}%`, top: `${py(EXAMPLE.cdiEnd)}%`, ...seconds }}
              />
              <span
                className="absolute size-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-[2.5px] border-primary bg-card transition-[left,top] ease-[cubic-bezier(0.42,0,0.58,1)] motion-reduce:transition-none"
                style={{ left: `${px(rise)}%`, top: `${py(end)}%`, ...seconds }}
              />
            </div>
          </div>
        </Figure.Reveal>

        <Figure.Reveal show={exit >= 1} className="absolute inset-0 flex flex-col gap-2">
          <p className="text-[13px] text-secondary-foreground">
            No resgate, o IR é <b className="text-foreground">15% do ganho em reais</b>. Exemplo com R$ 10.000
            aplicados:
          </p>
          <div className="grid grid-cols-2 gap-3">
            <ExitCase
              title="O dólar subiu"
              icon={<TrendingUp className="size-4 text-success" />}
              value={DOLLAR_EXIT_VALUES[0]}
              levels={[2, 3, 4]}
              exit={exit}
            />
            <ExitCase
              title="O dólar caiu"
              icon={<TrendingDown className="size-4 text-destructive" />}
              value={DOLLAR_EXIT_VALUES[1]}
              levels={[5, 6, 7]}
              exit={exit}
            />
          </div>
        </Figure.Reveal>
      </div>
    </>
  );
}
