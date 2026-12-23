import { TrendingDown, TrendingUp } from "lucide-react";
import { Badge } from "@/shared/components/ui/badge";
import { displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { linear, sceneMoney, settle, track } from "../figure/scene-math";
import { Block, Rule } from "../figure/shapes";
import { SERVICE_PRICE, SERVICE_PRICE_TIMELINE, serviceDemand, servicePriceExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const CROWD = 36;
const PER_ROW = 12;

/** O preço do Autônomo numa régua, os clientes que ele traz e a renda de cada preço tentado. */
export default function ServicePriceIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = SERVICE_PRICE_TIMELINE[beat] ?? SERVICE_PRICE_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  const b3 = SERVICE_PRICE_TIMELINE[3]!.start;
  const month = Math.round(
    track(t, [
      [b3 + 1.7, 1],
      [b3 + 3.8, 12],
    ]),
  );

  return (
    <Figure.Stage
      title="O preço contra o mercado"
      chip={<Figure.DateChip>{t < b3 + 1.7 ? "Hoje" : `Mês ${month} de 12`}</Figure.DateChip>}
    >
      {(size) => <Market t={t} {...size} />}
    </Figure.Stage>
  );
}

function Market({ t, width: W, height: H }: { t: number; width: number; height: number }) {
  const example = servicePriceExample();
  const { market, marketNextYear, raised, high, range } = SERVICE_PRICE;
  const b = SERVICE_PRICE_TIMELINE.map((cue) => cue.start);
  const price = track(t, [
    [b[1]! + 0.6, market],
    [b[1]! + 2.4, raised],
    [b[2]! + 0.6, raised],
    [b[2]! + 2.8, high],
    [b[3]! + 0.3, high],
    [b[3]! + 1.4, market],
  ]);
  const reference = track(t, [
    [b[3]! + 1.7, market],
    [b[3]! + 3.8, marketNextYear],
  ]);
  const demand = serviceDemand(price, reference);
  const crowd = Math.round(demand.clients);
  const shown = Math.round(price * 2) / 2;

  // A folga cresce com a altura do palco
  const gap = Math.max(0, Math.min(1, (H - 440) / 130));
  const rulerLeft = 14;
  const rulerRight = W - 14;
  const X = (value: number) => rulerLeft + ((value - range[0]) / (range[1] - range[0])) * (rulerRight - rulerLeft);
  const rulerY = 36;
  const crowdY = rulerY + 42 + 10 * gap;
  const step = Math.min(31, (W - 4) / PER_ROW);
  const row = 30 + 6 * gap;
  const sumY = crowdY + 3 * row + 20;
  const top = sumY + 30 + 14 * gap;
  const base = H - 20;
  const Y = (value: number) => base - (value / 6_000) * (base - top - 16);
  const left = 52;
  const slot = (W - left - 4) / 4;
  const columnX = (i: number) => left + slot * i + slot / 2;
  const columnWidth = Math.min(64, slot * 0.55);
  const columns = [
    { name: sceneMoney(market), value: example.base, at: b[0]! + 2.2, fill: "fill-info-border" },
    { name: sceneMoney(raised), value: example.up, at: b[1]! + 2.2, fill: "fill-success" },
    { name: sceneMoney(high), value: example.far, at: b[2]! + 2.6, fill: "fill-destructive" },
    { name: `1 ano em ${sceneMoney(market)}`, value: example.later, at: b[3]! + 3.4, fill: "fill-primary" },
  ];
  const sumAt = (x: number, y: number) => ({ left: (x / W) * 100, top: (y / H) * 100 });

  return (
    <>
      <svg className="absolute inset-0 size-full overflow-visible">
        {/* Régua dos preços aceitos */}
        <rect
          x={rulerLeft}
          y={rulerY - 4}
          width={rulerRight - rulerLeft}
          height={8}
          rx={4}
          className="fill-card stroke-input"
        />
        <Block
          x={X(reference)}
          y={rulerY - 4}
          width={price > reference + 0.05 ? X(price) - X(reference) : 0}
          height={8}
          className="fill-destructive/30"
        />
        {[range[0], 180, range[1]].map((value) => (
          <Figure.SvgText
            key={value}
            x={X(value)}
            y={rulerY + 22}
            textAnchor={value === range[0] ? "start" : value === range[1] ? "end" : "middle"}
          >
            {displayMoneyWhole(value)}
          </Figure.SvgText>
        ))}
        <line
          x1={X(reference)}
          x2={X(reference)}
          y1={rulerY - 14}
          y2={rulerY + 10}
          className="stroke-foreground stroke-2"
        />
        <Figure.SvgText kind="value" textAnchor="middle" x={X(reference)} y={rulerY + 22}>
          {`mercado ${displayMoneyWhole(Math.round(reference))}`}
        </Figure.SvgText>
        <circle cx={X(price)} cy={rulerY} r={9} className="fill-primary stroke-card stroke-[3px]" />
        <Figure.SvgText kind="value" textAnchor="middle" x={X(price)} y={rulerY - 18} className="fill-primary">
          {`você ${sceneMoney(shown)}`}
        </Figure.SvgText>

        {/* Os clientes, um boneco cada */}
        {Array.from({ length: CROWD }, (_, i) => {
          const on = i < crowd && t >= b[0]! + 0.3 + i * 0.035;
          const fresh = on && i >= SERVICE_PRICE.clients;
          return (
            <g
              key={i}
              transform={`translate(${(W - step * PER_ROW) / 2 + step / 2 + (i % PER_ROW) * step},${crowdY + Math.floor(i / PER_ROW) * row + 8})`}
              strokeWidth={1.4}
              className={
                fresh ? "fill-success stroke-success" : on ? "fill-primary stroke-primary" : "fill-none stroke-input"
              }
            >
              <circle cx={0} cy={-7} r={4.6} />
              <path d="M-8,11 a8,10 0 0 1 16,0 z" />
            </g>
          );
        })}

        {/* A conta do mês */}
        <Figure.SvgText kind="value" x={2} y={sumY} opacity={linear(t, b[0]! + 1.8, 0.35)}>
          {`${Math.abs(demand.clients - crowd) < 0.05 ? crowd : displayNumber(demand.clients, 1)} clientes × ${sceneMoney(shown)} = ${displayMoneyWhole(price * demand.clients)}`}
        </Figure.SvgText>
        <Figure.SvgText
          kind="label"
          x={2}
          y={sumY + 17}
          opacity={linear(t, b[0]! + 2.2, 0.35)}
          className={demand.emptyChance > 0.05 ? "fill-destructive" : undefined}
        >
          {`chance de um mês sem nenhum cliente: ${displayPercent(demand.emptyChance, 0)}`}
        </Figure.SvgText>

        {/* A renda de cada preço tentado, a partir de zero */}
        {[0, 2_000, 4_000, 6_000].map((value) => (
          <g key={value}>
            <Rule from={left} to={W - 2} y={Y(value)} className={value ? "stroke-border" : "stroke-input"} />
            <Figure.SvgText textAnchor="end" x={left - 7} y={Y(value) + 4}>
              {value ? `R$ ${value / 1_000} mil` : "0"}
            </Figure.SvgText>
          </g>
        ))}
        <Figure.SvgText kind="label" x={2} y={top}>
          Renda do mês em cada preço
        </Figure.SvgText>
        {columns.map((column, i) => {
          const grown = settle(t, column.at, 0.8);
          const x = columnX(i);
          const height = base - Y(column.value * grown);
          return (
            <g key={column.name}>
              <Figure.SvgText
                textAnchor="middle"
                x={x}
                y={base + 15}
                className={grown > 0 ? "fill-foreground font-semibold" : undefined}
              >
                {column.name}
              </Figure.SvgText>
              {grown > 0 ? (
                <>
                  <Block
                    x={x - columnWidth / 2}
                    y={base - height}
                    width={columnWidth}
                    height={height}
                    radius={3}
                    className={column.fill}
                  />
                  <Figure.SvgText kind="value" halo textAnchor="middle" x={x} y={base - height - 6}>
                    {displayMoneyWhole(column.value * grown)}
                  </Figure.SvgText>
                </>
              ) : (
                <rect
                  x={x - columnWidth / 2}
                  y={Y(example.base)}
                  width={columnWidth}
                  height={base - Y(example.base)}
                  rx={3}
                  strokeDasharray="3 4"
                  className="fill-none stroke-input"
                />
              )}
            </g>
          );
        })}
        <Rule
          from={left}
          to={W - 2}
          y={Y(example.base)}
          className="stroke-foreground/55 [stroke-dasharray:4_4]"
          opacity={linear(t, b[0]! + 3, 0.35)}
        />
      </svg>

      <Figure.Pin
        show={t >= b[1]! + 3.2 && t < b[2]! + 0.1}
        {...sumAt(columnX(1) + 16, Y(example.up) - 22)}
        anchor="-translate-x-1/2 -translate-y-full"
      >
        <Badge variant="success" size="chip">
          <TrendingUp />
          {`+${displayMoneyWhole(example.gain)} por mês`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin
        show={t >= b[2]! + 3.6 && t < b[3]! + 0.1}
        {...sumAt(W - 2, sumY - 3)}
        anchor="-translate-x-full -translate-y-1/2"
      >
        <Badge variant="destructive" size="chip">
          <TrendingDown />
          {`−${displayMoneyWhole(example.loss)} contra o preço de mercado`}
        </Badge>
      </Figure.Pin>
      <Figure.Pin show={t >= b[3]! + 4.2} {...sumAt(W - 2, sumY - 3)} anchor="-translate-x-full -translate-y-1/2">
        <Badge variant="destructive" size="chip">
          <TrendingDown />
          {`renda +${displayPercent(example.incomeGrowth, 0)} · preços +${displayPercent(example.priceGrowth, 0)}`}
        </Badge>
      </Figure.Pin>
    </>
  );
}
