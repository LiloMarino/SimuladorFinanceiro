import { Landmark } from "lucide-react";
import { Figure } from "../figure/figure";
import { signedMoney } from "../figure/format";
import { useTweenNumber } from "../figure/motion-core";
import { useElementSize } from "../figure/use-element-size";
import { SELIC_COPOM, SELIC_TIMELINE, selicExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";

const { amount, selic, meetings, credibilityLoss } = SELIC_COPOM;
const EXAMPLE = selicExample();
const [LOW, HIGH] = [10, 16];
const TICKS = Array.from({ length: (HIGH - LOW) * 4 + 1 }, (_, index) => LOW + index / 4);
const RULER = 122;
const PANEL = 246;
const BOX = PANEL + 14;
const FILL = ["fill-chart-1", "fill-chart-2", "fill-destructive"];
const STROKE = ["stroke-chart-1", "stroke-chart-2", "stroke-destructive"];

/** A alavanca da Selic: um cabo puxa a renda fixa, a bolsa e as compras, e as reuniões guardam a credibilidade. */
export default function SelicCopomIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = SELIC_TIMELINE[beat] ?? SELIC_TIMELINE[0];
  const [setBox, { width, height }] = useElementSize<HTMLDivElement>();
  const rate = useTweenNumber(now.rate, now.move);
  const fixed = useTweenNumber(now.fixed, now.move, "easeOut");
  const stocks = useTweenNumber(now.stocks, now.move, "easeOut");
  const shop = useTweenNumber(now.shop, now.move, "easeOut");
  const sweep = useTweenNumber(now.sweep, now.move, "linear");
  const held = useTweenNumber(now.held, now.move, "linear");
  const pulses = [
    useTweenNumber(now.pulseFixed, now.move),
    useTweenNumber(now.pulseStocks, now.move),
    useTweenNumber(now.pulseShop, now.move),
  ];
  const past = Math.ceil(held - 0.001);
  const date =
    now.step < 2
      ? "jan de 2027"
      : shop > 0
        ? "fev de 2028"
        : `${meetings[Math.max(1, past - 1)]!.replace("/", " de ")} de 2027`;
  const bottom = height < 420 ? 124 : 152;
  const top = height - bottom - 12;

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Cause icon={Landmark} label="Selic nas mãos do presidente" lit={now.step === 2}>
          {displayPercent(Math.round(rate * 4) / 400, 2)}
        </Figure.Cause>
        <Figure.DateChip>{date}</Figure.DateChip>
      </div>
      <div ref={setBox} className="relative min-h-0 flex-1">
        {width > 0 && (
          <Chart
            width={width}
            height={height}
            panelHeight={top}
            bottom={bottom}
            rate={rate}
            values={[amount * (rate / 100) * fixed, EXAMPLE.stocks * stocks, EXAMPLE.purchases * shop]}
            pulses={pulses}
            sweep={sweep}
            held={held}
            step={now.step}
            expected={now.expected}
            reach={now.reach}
            seal={now.seal}
          />
        )}
        <Figure.Seal
          show={now.seal === 1}
          variant="info"
          className="absolute top-0 left-[122px] -translate-x-1/2 -translate-y-1"
        >
          até 3 pontos por reunião
        </Figure.Seal>
        <Figure.Seal show={now.seal === 2} variant="warning" className="absolute top-1/2 left-0">
          1 ponto abaixo
        </Figure.Seal>
        {/* Selo no cabeçalho das reuniões */}
        <div className="absolute right-2" style={{ bottom: bottom - 27 }}>
          <Figure.Seal show={now.seal === 3} variant="destructive">
            inflação acima do teto da meta: −{credibilityLoss} por reunião
          </Figure.Seal>
        </div>
      </div>
    </div>
  );
}

function Chart({
  width,
  height,
  panelHeight,
  bottom,
  rate,
  values,
  pulses,
  sweep,
  held,
  step,
  expected,
  reach,
  seal,
}: {
  width: number;
  height: number;
  panelHeight: number;
  bottom: number;
  rate: number;
  values: readonly number[];
  pulses: readonly number[];
  sweep: number;
  held: number;
  step: number;
  expected: boolean;
  reach: boolean;
  seal: number;
}) {
  const y = (value: number) => 42 + ((HIGH - value) / (HIGH - LOW)) * (panelHeight - 62);
  const knob = y(rate);
  const rowHeight = panelHeight / 3;
  const scale = (width - PANEL - 28 - 74) / EXAMPLE.fixedBefore;
  const bar = height < 420 ? 18 : 24;
  const rows = [
    { name: "Renda fixa", note: "juros em um ano", label: displayMoneyWhole(values[0]!), ghost: EXAMPLE.fixedBefore },
    { name: "Bolsa", note: "no dia da decisão", label: signedMoney(values[1]!), ghost: 0 },
    { name: "Compras", note: "um ano depois, mais caras", label: signedMoney(values[2]!), ghost: 0 },
  ];
  const slot = width / meetings.length;
  const base = height - 22;
  const columnHeight = bottom - 70;

  return (
    <svg className="absolute inset-0 size-full overflow-visible">
      {/* Régua da Selic */}
      <g className="transition-opacity duration-300" style={{ opacity: reach ? 1 : 0 }}>
        <rect
          x={RULER - 7}
          y={y(HIGH)}
          width={33}
          height={y(LOW) - y(HIGH)}
          rx={10}
          className="fill-info-soft stroke-info-border"
        />
      </g>
      <rect x={RULER - 4} y={y(HIGH) - 4} width={8} height={y(LOW) - y(HIGH) + 8} rx={4} className="fill-input" />
      <rect x={RULER - 4} y={knob} width={8} height={y(LOW) + 4 - knob} rx={4} className="fill-primary" />
      {TICKS.map((tick) => (
        <g key={tick}>
          <line
            x1={RULER + 8}
            x2={RULER + (tick % 1 === 0 ? 18 : 13)}
            y1={y(tick)}
            y2={y(tick)}
            className="stroke-risk-base"
            opacity={tick % 1 === 0 ? 0.9 : 0.45}
          />
          {tick % 1 === 0 && tick !== selic && Math.abs(tick - rate) > 0.35 && !(seal === 2 && tick === rate - 1) && (
            <Figure.SvgText x={RULER - 12} y={y(tick) + 4} textAnchor="end">
              {tick}%
            </Figure.SvgText>
          )}
        </g>
      ))}
      <g className="transition-opacity duration-300" style={{ opacity: expected ? 1 : 0 }}>
        <line
          x1={4}
          x2={RULER - 8}
          y1={y(selic)}
          y2={y(selic)}
          strokeWidth={1.5}
          strokeDasharray="4 4"
          className="stroke-foreground"
        />
        <Figure.SvgText kind="label" x={4} y={y(selic) - 22}>
          o mercado
        </Figure.SvgText>
        <Figure.SvgText kind="label" x={4} y={y(selic) - 7}>
          espera {selic}%
        </Figure.SvgText>
      </g>
      <rect x={RULER - 34} y={knob - 16} width={68} height={32} rx={9} className="fill-primary" />
      <text
        x={RULER}
        y={knob + 6}
        textAnchor="middle"
        className="fill-primary-foreground font-mono text-base font-semibold"
      >
        {displayPercent(rate / 100, 2, { trim: true })}
      </text>

      {/* Efeitos do cabo */}
      <rect x={PANEL} y={0} width={width - PANEL} height={panelHeight} rx={10} className="fill-card stroke-border" />
      {rows.map((row, index) => {
        const top = rowHeight * index;
        const middle = top + rowHeight / 2;
        const from = RULER + 36;
        const mid = (from + PANEL) / 2;
        const wired = index === 2 ? step === 3 : step === 2 || (index === 0 && step === 0);
        const pulse = pulses[index]!;
        const rest = 1 - pulse;
        const dot = {
          x: rest ** 3 * from + 3 * rest * pulse * mid + pulse ** 3 * PANEL,
          y: rest ** 2 * (rest + 3 * pulse) * knob + pulse ** 2 * (3 * rest + pulse) * middle,
        };
        const lit = [step === 0 || step === 2, step === 2, step === 3][index]! || (step === 3 && index < 2);
        const value = values[index]!;
        const length = Math.max(2, value * scale);
        return (
          <g key={row.name}>
            {index > 0 && <line x1={PANEL} x2={width} y1={top} y2={top} className="stroke-border" />}
            <path
              d={`M${from},${knob} C${mid},${knob} ${mid},${middle} ${PANEL},${middle}`}
              fill="none"
              strokeWidth={wired ? 2.5 : 1.5}
              className={wired ? STROKE[index] : "stroke-input"}
            />
            {pulse > 0 && pulse < 1 && (
              <circle cx={dot.x} cy={dot.y} r={5.5} strokeWidth={2} className={`${FILL[index]} stroke-card`} />
            )}
            <g opacity={lit ? 1 : 0.72}>
              <Figure.SvgText kind="strong" x={BOX} y={middle - 24}>
                {row.name}
              </Figure.SvgText>
              <Figure.SvgText kind="label" x={BOX} y={middle - 9} className="text-xs">
                {row.note}
              </Figure.SvgText>
              {row.ghost > 0 && value < row.ghost - 1 && (
                <rect
                  x={BOX}
                  y={middle + 4}
                  width={row.ghost * scale}
                  height={bar}
                  rx={3}
                  fill="none"
                  strokeDasharray="3 3"
                  className="stroke-risk-base"
                />
              )}
              <rect x={BOX} y={middle + 4} width={length} height={bar} rx={3} className={FILL[index]} />
              <Figure.SvgText
                kind="value"
                x={BOX + Math.max(row.ghost, value) * scale + 7}
                y={middle + 4 + bar / 2 + 4}
                className={value >= 0.5 ? (["", "fill-success", "fill-destructive"][index] ?? "") : ""}
              >
                {row.label}
              </Figure.SvgText>
            </g>
          </g>
        );
      })}

      {/* Reuniões do ano */}
      <rect x={0} y={height - bottom} width={width} height={bottom} rx={10} className="fill-card stroke-border" />
      <Figure.SvgText kind="strong" x={12} y={height - bottom + 18}>
        {meetings.length} reuniões do Copom
      </Figure.SvgText>
      {seal !== 3 && (
        <Figure.SvgText kind="label" x={width - 12} y={height - bottom + 18} textAnchor="end" className="text-xs">
          credibilidade, de 0 a 100
        </Figure.SvgText>
      )}
      {meetings.map((meeting, index) => {
        const done = Math.min(1, Math.max(0, held - index));
        const count = Math.min(index + 1, Math.max(0, Math.ceil(held - 0.001)));
        const value = done > 0 ? 100 - credibilityLoss * (index + done) : 100 - credibilityLoss * count;
        const lift = step === 1 ? -5 * Math.max(0, 1 - Math.abs(sweep - index - 0.5)) : 0;
        const center = slot * (index + 0.5);
        const column = Math.min(38, slot * 0.6);
        const full = (columnHeight * value) / 100;
        return (
          <g key={meeting}>
            <rect
              x={center - column / 2}
              y={base - columnHeight + lift}
              width={column}
              height={columnHeight - lift}
              rx={3}
              fill="none"
              strokeDasharray="3 3"
              className="stroke-input"
            />
            <rect
              x={center - column / 2}
              y={base - full + lift}
              width={column}
              height={full - lift}
              rx={3}
              className={done > 0 ? "fill-chart-4" : "fill-chart-4/30"}
            />
            <Figure.SvgText
              kind="value"
              x={center}
              y={base - full + 15 + lift}
              textAnchor="middle"
              className={done > 0 ? "fill-primary-foreground" : ""}
            >
              {Math.round(value)}
            </Figure.SvgText>
            <Figure.SvgText x={center} y={height - 7} textAnchor="middle">
              {meeting}
            </Figure.SvgText>
          </g>
        );
      })}
    </svg>
  );
}
