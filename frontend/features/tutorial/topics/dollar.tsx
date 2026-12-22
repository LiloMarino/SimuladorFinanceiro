import { Headphones, Landmark, TrendingDown, TrendingUp } from "lucide-react";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { monthLabel, monthName, signedMoney, signedNumber } from "../figure/format";
import { useTweenNumber } from "../figure/motion-core";
import { pathOf, type Point } from "../figure/plot";
import { useElementSize } from "../figure/use-element-size";
import { EXCHANGE, EXCHANGE_TIMELINE, exchangeAt } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const YEAR = 2027;
const TICKS = [480, 500, 520, 540, 560, 580];
const LEFT = 48;
const TAG = 120;
/** Meses visíveis antes do de agora. */
const WINDOW = 15;
const RISK = exchangeAt(6);
const REAL = exchangeAt(9);
const points = (value: number) => signedNumber(value, 1).replace(",0", "");

/** O preço de um fone importado: o prêmio de risco empurra a etiqueta para cima e o juro real puxa para baixo. */
export default function DollarIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = EXCHANGE_TIMELINE[beat] ?? EXCHANGE_TIMELINE[0];
  const [setBox, { width, height }] = useElementSize<HTMLDivElement>();
  const month = useTweenNumber(now.month, now.move);
  const force = useTweenNumber(now.force, 0.5);
  const state = exchangeAt(month);

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Cause icon={TrendingUp} label="Prêmio de risco" lit={now.step === 1}>
          {points(state.premium)}
        </Figure.Cause>
        <Figure.Cause icon={Landmark} label="Juro real" lit={now.step === 2}>
          {points(state.realRate)}
        </Figure.Cause>
        <Figure.DateChip>{monthLabel(month, YEAR)}</Figure.DateChip>
      </div>
      <div ref={setBox} className="relative min-h-0 flex-1">
        {width > 0 && <Chart width={width} height={height} month={month} force={force} />}
        <Figure.Seal show={now.seal === 1} variant="destructive" className="absolute top-1 left-14">
          <TrendingUp />o risco empurra: {signedMoney(RISK.price - EXCHANGE.price)}
        </Figure.Seal>
        <Figure.Seal show={now.seal === 2} variant="info" className="absolute top-1 left-14">
          <TrendingDown />o juro real puxa: {signedMoney(REAL.price - RISK.price)}
        </Figure.Seal>
        <Figure.Seal show={now.seal === 3} variant="warning" className="absolute top-1 left-14">
          um ano depois, o dólar caro chega às compras
        </Figure.Seal>
      </div>
      <Figure.Readout
        items={[
          {
            label: "R$ 10 mil em ações",
            value: signedMoney(state.stocks),
            tone: state.stocks < -0.5 ? "danger" : "default",
          },
          {
            label: "R$ 10 mil em dólar",
            value: signedMoney(state.dollar),
            tone: state.dollar > 0.5 ? "success" : "default",
          },
          {
            label: "R$ 10 mil de compras",
            value: signedMoney(state.purchases),
            tone: state.purchases > 0.5 ? "danger" : "default",
          },
        ]}
      />
    </div>
  );
}

function Chart({ width, height, month, force }: { width: number; height: number; month: number; force: number }) {
  // A ponta da linha fica parada e os meses passam por ela, da direita para a esquerda
  const head = width - TAG - 30;
  const x = (at: number) => head + ((at - month) * (head - LEFT)) / WINDOW;
  const y = (value: number) => 18 + ((580 - value) / 100) * (height - 48);
  const { price, history } = exchangeAt(month);
  const start = Math.ceil((month - WINDOW) * 10);
  const samples = Array.from({ length: Math.floor(month * 10) - start + 1 }, (_, index) => (start + index) / 10);
  const lineOf = (value: (at: number) => number): Point[] => [...samples, month].map((at) => [x(at), y(value(at))]);
  const paid = lineOf((at) => exchangeAt(at).price);
  const alone = lineOf((at) => exchangeAt(at).history);
  const above = price >= EXCHANGE.price + 0.5;
  const apart = Math.min(1, Math.max(0, (price - EXCHANGE.price) / 25));
  const py = y(price);
  // Acima da etiqueta sobra o comprimento da seta, que aponta para baixo sem cobrir o cabeçalho.
  const tagTop = Math.min(Math.max(py - 50, 44), height - 122);
  const center = head + 18 + TAG / 2;
  const up = force > 0;
  const from = up ? tagTop + 108 : tagTop - 4;
  const length = 40 * Math.abs(force);
  const sign = up ? 1 : -1;
  const quarters = Array.from({ length: 7 }, (_, index) => (Math.ceil((month - WINDOW) / 3) + index) * 3).filter(
    (at) => at <= month + 1 && x(at) > LEFT + 14,
  );

  return (
    <>
      <svg className="absolute inset-0 size-full overflow-visible">
        {TICKS.map((tick) => (
          <g key={tick}>
            <line x1={LEFT} x2={width} y1={y(tick)} y2={y(tick)} className="stroke-border" />
            <Figure.SvgText x={LEFT - 7} y={y(tick) + 4} textAnchor="end">
              R$ {tick}
            </Figure.SvgText>
          </g>
        ))}
        {quarters.map((at) => {
          const date = monthName(at, YEAR);
          return (
            <Figure.SvgText key={at} x={x(at)} y={height - 10} textAnchor="middle">
              {date.name === "jan" ? `${date.name}/${date.year % 100}` : date.name}
            </Figure.SvgText>
          );
        })}
        {above && (
          <path d={`${pathOf([...paid, ...[...alone].reverse()])} Z`} className="fill-destructive-soft opacity-80" />
        )}
        <path
          d={pathOf(paid)}
          fill="none"
          strokeWidth={2.5}
          strokeLinejoin="round"
          strokeLinecap="round"
          className={above ? "stroke-destructive" : "stroke-primary"}
        />
        {/* O dólar sem o governo */}
        <g opacity={apart}>
          <path
            d={pathOf(alone)}
            fill="none"
            strokeWidth={1.5}
            strokeDasharray="4 4"
            className="stroke-muted-foreground"
          />
          <circle cx={head} cy={y(history)} r={4} className="fill-muted-foreground" />
          <Figure.SvgText kind="label" x={head + 18} y={y(EXCHANGE.price) - 4}>
            sem o governo
          </Figure.SvgText>
          <Figure.SvgText kind="value" x={head + 18} y={y(EXCHANGE.price) + 13}>
            {displayMoneyWhole(history)}
          </Figure.SvgText>
        </g>
        {length > 1 && (
          <g>
            <path
              d={`M${center},${from + sign * length} V${from + sign * 4}`}
              strokeWidth={9}
              className={up ? "stroke-destructive" : "stroke-primary"}
            />
            <path
              d={`M${center - 12},${from + sign * 13} L${center},${from} L${center + 12},${from + sign * 13} Z`}
              className={up ? "fill-destructive" : "fill-primary"}
            />
          </g>
        )}
        <line x1={head} x2={head + 18} y1={py} y2={py} strokeWidth={1.5} className="stroke-foreground" />
        <circle
          cx={head}
          cy={py}
          r={5}
          strokeWidth={2}
          className={cn("stroke-card", above ? "fill-destructive" : "fill-primary")}
        />
      </svg>
      <div
        className="absolute flex flex-col items-center gap-0.5 rounded-xl border border-input bg-card px-2 py-2 shadow-md"
        style={{ left: head + 18, top: tagTop, width: TAG }}
      >
        <Headphones className="size-9 text-foreground" />
        <span className="text-xs font-medium whitespace-nowrap text-secondary-foreground">fone de US$ 100</span>
        <b className={cn("font-mono text-xl font-semibold", price > 520 && "text-destructive")}>
          {displayMoneyWhole(price)}
        </b>
      </div>
    </>
  );
}
