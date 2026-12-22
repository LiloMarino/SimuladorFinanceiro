import { Landmark, TrendingDown, TrendingUp } from "lucide-react";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { signedMoney, signedNumber } from "../figure/format";
import { useTweenNumber } from "../figure/motion-core";
import { useElementSize } from "../figure/use-element-size";
import { REAL_RATE, REAL_RATE_TIMELINE, realRateInflation } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const NOTE = 10;
const TOP_VALUE = 130;
const TICKS = [0, 20, 40, 60, 80, 100, 120];
const STACK = 36;
const STACK_WIDTH = 138;
const COLUMNS = 292;
const MONTHS = Array.from({ length: 12 }, (_, index) => index);
const MARKS = [1, 3, 6, 9, 12];

/** O juro real em notas: o juro de R$ 1.000 vira uma pilha e os preços mais altos levam as notas de baixo. */
export default function RealRateIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = REAL_RATE_TIMELINE[beat] ?? REAL_RATE_TIMELINE[0];
  const [setBox, { width, height }] = useElementSize<HTMLDivElement>();
  const rate = useTweenNumber(now.rate, now.move);
  const drop = useTweenNumber(now.drop, now.move, "linear");
  const split = useTweenNumber(now.split, now.move);
  const month = useTweenNumber(now.month, now.move);
  const interest = (REAL_RATE.amount * rate) / 100;
  const inflation = realRateInflation(month, now.direction) * split;
  const left = interest - inflation;
  const growth = now.step > 1 ? -REAL_RATE.growthPerPoint * (rate - REAL_RATE.selic) : 0;
  const months = Math.round(month);

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Figure.Cause icon={Landmark} label="Selic ao ano" lit={now.step !== 1}>
          {displayPercent(rate / 100, 0)}
        </Figure.Cause>
        <Figure.DateChip>
          {months === 0 ? "hoje" : `${months} ${months === 1 ? "mês" : "meses"} depois`}
        </Figure.DateChip>
      </div>
      <div ref={setBox} className="relative min-h-0 flex-1">
        {width > 0 && (
          <Chart
            width={width}
            height={height}
            step={now.step}
            direction={now.direction}
            interest={interest}
            inflation={inflation}
            drop={drop}
            split={split}
            month={month}
          />
        )}
        <Figure.Seal show={now.seal && now.step === 2} variant="destructive" className="absolute top-0 right-0">
          <TrendingUp />
          juro real baixo: os preços aceleram
        </Figure.Seal>
        <Figure.Seal show={now.seal && now.step === 3} variant="success" className="absolute top-0 right-0">
          <TrendingDown />
          juro real alto: os preços desaceleram
        </Figure.Seal>
      </div>
      <Figure.Readout
        items={[
          {
            label: "Sobra (juro real)",
            value: split < 0.02 ? `${displayMoneyWhole(interest)} de juro` : displayMoneyWhole(left),
            tone: split < 0.02 ? "default" : "success",
          },
          {
            label: "Compras encarecem",
            value: signedMoney(inflation),
            tone: inflation > 0.5 ? "danger" : "default",
          },
          {
            label: "O país cresce",
            value: Math.abs(growth) < 0.05 ? "como na história" : `${signedNumber(growth, 1)} ponto`,
            tone: growth > 0.05 ? "success" : growth < -0.05 ? "danger" : "default",
          },
        ]}
      />
    </div>
  );
}

function Chart({
  width,
  height,
  step,
  direction,
  interest,
  inflation,
  drop,
  split,
  month,
}: {
  width: number;
  height: number;
  step: number;
  direction: number;
  interest: number;
  inflation: number;
  drop: number;
  split: number;
  month: number;
}) {
  const bottom = height - 27;
  const y = (value: number) => bottom - (value / TOP_VALUE) * (bottom - 40);
  const slot = (width - COLUMNS) / MONTHS.length;
  const cut = y(inflation);
  const brace = (from: number, to: number) => `M${STACK + STACK_WIDTH + 8},${from} h7 V${to} h-7`;
  const side = STACK + STACK_WIDTH + 21;
  const notes = Math.ceil(interest / NOTE - 1e-6);
  const fill = split > 0.02 ? "fill-success" : "fill-chart-1";

  return (
    <svg className="absolute inset-0 size-full overflow-visible">
      {TICKS.map((tick) => (
        <g key={tick}>
          <line
            x1={STACK - 4}
            x2={width}
            y1={y(tick)}
            y2={y(tick)}
            className={tick === 0 ? "stroke-risk-base" : "stroke-border"}
          />
          <Figure.SvgText x={STACK - 8} y={y(tick) + 4} textAnchor="end">
            {tick}
          </Figure.SvgText>
        </g>
      ))}
      <Figure.SvgText kind="strong" x={0} y={14}>
        Juro de {displayMoneyWhole(REAL_RATE.amount)} em um ano
      </Figure.SvgText>
      <Figure.SvgText x={0} y={29}>
        em reais
      </Figure.SvgText>

      {/* Pilha de notas */}
      {Array.from({ length: notes }, (_, index) => {
        const low = index * NOTE;
        const high = Math.min(interest, low + NOTE);
        const fallen = Math.min(1, Math.max(0, drop * 13 - index));
        const top = y(high) - (1 - fallen) * 40;
        const size = y(low) - y(high) - 2;
        if (size < 1) return null;
        const eaten = Math.min(size, (Math.min(1, Math.max(0, (inflation - low) / NOTE)) * NOTE * size) / (high - low));
        return (
          <g key={low} opacity={fallen}>
            <rect x={STACK} y={top} width={STACK_WIDTH} height={size} rx={3} className={fill} />
            {eaten > 0.3 && (
              <rect
                x={STACK}
                y={top + size - eaten}
                width={STACK_WIDTH}
                height={eaten}
                rx={3}
                className="fill-destructive"
              />
            )}
            {size > 15 && (
              <Figure.SvgText
                kind="value"
                x={STACK + STACK_WIDTH / 2}
                y={top + size / 2 + 4}
                textAnchor="middle"
                className="fill-primary-foreground text-xs"
              >
                R$ {NOTE}
              </Figure.SvgText>
            )}
          </g>
        );
      })}

      {/* Corte entre o que sobra e o que os preços levam */}
      {split > 0.02 ? (
        <g opacity={split}>
          <line
            x1={STACK - 4}
            x2={width}
            y1={cut}
            y2={cut}
            strokeWidth={1.5}
            strokeDasharray="5 4"
            className="stroke-foreground"
          />
          <path d={brace(y(interest) + 1, cut - 3)} fill="none" strokeWidth={1.5} className="stroke-success" />
          <path d={brace(cut + 3, bottom - 1)} fill="none" strokeWidth={1.5} className="stroke-destructive" />
          <Figure.SvgText kind="label" halo x={side} y={(y(interest) + cut) / 2 - 3}>
            sobra
          </Figure.SvgText>
          <Figure.SvgText kind="value" halo x={side} y={(y(interest) + cut) / 2 + 14} className="fill-success">
            {displayMoneyWhole(interest - inflation)}
          </Figure.SvgText>
          <Figure.SvgText kind="label" halo x={side} y={(cut + bottom) / 2 - 3}>
            preços
          </Figure.SvgText>
          <Figure.SvgText kind="value" halo x={side} y={(cut + bottom) / 2 + 14} className="fill-destructive">
            {displayMoneyWhole(inflation)}
          </Figure.SvgText>
        </g>
      ) : (
        <Figure.SvgText kind="value" halo x={side - 9} y={y(interest) + 15} className="fill-primary">
          {displayMoneyWhole(interest)}
        </Figure.SvgText>
      )}

      {/* Os doze meses seguintes */}
      <Figure.SvgText x={COLUMNS - 8} y={bottom + 16} textAnchor="end">
        mês
      </Figure.SvgText>
      {MONTHS.map((index) => {
        const arrived = step < 2 ? 1 : Math.min(1, Math.max(0, month - index));
        const prices = realRateInflation(step < 2 ? 0 : Math.min(month, index + 1), direction) * split;
        const x = COLUMNS + slot * index + 1.5;
        return (
          <g key={index} opacity={step < 2 ? 0.45 : 0.25 + 0.75 * arrived}>
            <rect
              x={x}
              y={y(interest)}
              width={slot - 3}
              height={Math.max(0, y(prices) - y(interest))}
              rx={2}
              className={fill}
            />
            <rect x={x} y={y(prices)} width={slot - 3} height={y(0) - y(prices)} className="fill-destructive" />
          </g>
        );
      })}
      {MARKS.map((mark) => (
        <Figure.SvgText key={mark} x={COLUMNS + slot * (mark - 0.5)} y={bottom + 16} textAnchor="middle">
          {mark}
        </Figure.SvgText>
      ))}
    </svg>
  );
}
