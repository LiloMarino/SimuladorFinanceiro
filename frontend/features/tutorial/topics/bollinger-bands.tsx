import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { ClosingMarkets } from "../figure/market-panel";
import { useSceneClock } from "../figure/motion-core";
import { Narrated } from "../figure/narrated";
import { MoneyReadout, SceneLegend } from "../figure/scene-header";
import { kick, lerp, linear, overshoot, settle, trackFrame } from "../figure/scene-math";
import { Plate } from "../figure/shapes";
import { ChartGrid, DayDrop, PlotClip, SeriesLine, StretchResult, TradeCall } from "../figure/signal-chart";
import { chartScale, type ChartScale, valueAt } from "../figure/signal-scale";
import { BOLLINGER_TIMELINE } from "../lib/concept-examples";
import { bollingerReading, WAVE_CLOSES } from "../lib/indicator-examples";
import { moneyAt, moneyTone, READING_STAKE, type Signal } from "../lib/signal-trades";
import type { IllustrationProps } from "../lib/topics";

const { upper, middle, lower, under, over, hit, miss } = bollingerReading();
const HIT = hit.trades[0]!;
const MISS = miss.trades[0]!;
/** Os pregões da média, e o primeiro dia em que a faixa existe. */
const WINDOW = 20;
const MEAN = middle[WINDOW - 1]!;
/** O afastamento típico: o desvio-padrão dos 20 fechamentos, metade da distância até a banda. */
const SPREAD = (upper[WINDOW - 1]! - MEAN) / 2;
const DAYS = Array.from({ length: WINDOW }, (_, i) => i + 1);

/** Quantos pregões seguidos, a partir de `from`, o fechamento fica do mesmo lado de fora da faixa. */
function run(from: number, outside: (day: number) => boolean) {
  let day = from;
  while (day <= WAVE_CLOSES.length && outside(day)) day += 1;
  return day - from;
}

const STUCK_LOW = run(MISS.buy.day, under);
const STUCK_HIGH = run(MISS.sell.day, over);
const DIP = Math.min(...WAVE_CLOSES.slice(HIT.buy.day - 1, HIT.sell.day));
const BOTTOM = Math.min(...WAVE_CLOSES.slice(MISS.buy.day - 1, MISS.sell.day));
const BOTTOM_DAY = WAVE_CLOSES.indexOf(BOTTOM, MISS.buy.day - 1) + 1;

const [, B2, B3, B4, B5] = BOLLINGER_TIMELINE.map((cue) => cue.start) as [number, number, number, number, number];

/** Os instantes da cena, em segundos. */
const AT = {
  dots: 1.2,
  mean: 3.2,
  gaps: 6,
  ruler: 8.6,
  double: 11.2,
  buy: B2 + 3.4,
  sell: B3 + 4.8,
  gain: B3 + 6.2,
  again: B4 + 4.2,
  stuck: B4 + 5.2,
  exit: B4 + 11.2,
  loss: B4 + 11.8,
  climb: B4 + 13,
};

const LINES: readonly (readonly [number, string])[] = [
  [0, "Os fechamentos dos últimos 20 pregões."],
  [AT.mean, "No meio, a média dos últimos 20 pregões."],
  [AT.gaps, `Quanto o preço costuma se afastar dela? Uns ${displayMoney(SPREAD)}.`],
  [AT.double, "A faixa é o dobro disso, para cima e para baixo."],
  [B2, "O preço se agitou, e a faixa abriu."],
  [B2 + 4.8, "Fechou embaixo da faixa: caiu demais, compra. Em cima: subiu demais, venda."],
  [B3, `O preço ainda foi a ${displayMoney(DIP)}, e voltou.`],
  [AT.sell, "Fechou em cima da faixa: venda."],
  [B4, "Mais à frente, a regra manda comprar de novo."],
  [AT.stuck, `O preço continuou caindo, colado na faixa, por ${STUCK_LOW} pregões.`],
  [AT.climb, "Vendeu, e aí ele subiu colado na de cima."],
  [B5, "Vai e volta: a faixa ajuda. Com direção: ele anda colado nela."],
];

/** O enquadramento em cada instante. */
const FRAMING = [
  [0, { x0: 0.3, x1: 24.6, y0: 29.3, y1: 30.9 }],
  [B2, { x0: 0.3, x1: 24.6, y0: 29.3, y1: 30.9 }],
  [B2 + 1.3, { x0: 13.4, x1: 34.6, y0: 28.2, y1: 32.2 }],
  [B4, { x0: 13.4, x1: 34.6, y0: 28.2, y1: 32.2 }],
  [B4 + 1.3, { x0: 35.4, x1: 75.6, y0: 22, y1: 34 }],
] as const;

/** O dia até onde o preço está desenhado. */
function head(t: number) {
  if (t < B2) return lerp(1, WINDOW, linear(t, 0, AT.dots));
  if (t < B3) return lerp(WINDOW, HIT.buy.day, linear(t, B2 + 1.6, 1.4));
  if (t < B4) return lerp(HIT.buy.day, HIT.sell.day, linear(t, B3 + 0.4, 4.2));
  if (t < AT.stuck) return lerp(HIT.sell.day, MISS.buy.day, linear(t, B4 + 1.2, 2.8));
  if (t < B4 + 7.8) return lerp(MISS.buy.day, MISS.buy.day + STUCK_LOW - 1, linear(t, AT.stuck, 2.2));
  if (t < AT.climb) return lerp(MISS.buy.day + STUCK_LOW - 1, MISS.sell.day, linear(t, B4 + 7.8, 3.2));
  return lerp(MISS.sell.day, WAVE_CLOSES.length, linear(t, AT.climb, 1.6));
}

/** As Bandas de Bollinger: a faixa sendo montada, um acerto, o preço colado nela e os dois lado a lado. */
export default function BollingerBandsIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = BOLLINGER_TIMELINE[beat] ?? BOLLINGER_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated t={t} lines={LINES} label="O preço com a média de 20 pregões no meio de uma faixa que abre e fecha">
      {(size) => (
        <>
          <Header t={t} width={size.width} />
          {t >= B5 + 0.2 ? <Markets t={t} {...size} /> : <Story t={t} {...size} />}
        </>
      )}
    </Narrated>
  );
}

function Header({ t, width }: { t: number; width: number }) {
  const money = moneyAt(WAVE_CLOSES, t < B4 ? hit.trades : miss.trades, head(t));
  const shown = 1 - settle(t, B5, 0.3);

  return (
    <>
      <g opacity={shown}>
        <SceneLegend
          items={[
            { x: 0, label: "preço", width: 2.4, className: "stroke-foreground" },
            { x: 74, label: "média", width: 2, className: "stroke-chart-5", opacity: settle(t, AT.mean) },
            { x: 148, label: "faixa", width: 2, className: "stroke-primary", opacity: settle(t, AT.double) },
          ]}
        />
      </g>
      <MoneyReadout
        width={width}
        money={money}
        tone={moneyTone(money)}
        scale={kick(t, AT.buy + 0.6, AT.sell + 0.6, AT.exit + 0.6)}
        opacity={settle(t, AT.buy + 0.6, 0.3) * shown}
      />
    </>
  );
}

function Story({ t, width, height }: { t: number; width: number; height: number }) {
  const scale = chartScale({ left: 34, right: width - 8, top: 30, bottom: height - 26 }, trackFrame(t, FRAMING));
  const day = head(t);
  const rolling = settle(t, B2 + 0.3, 0.8);
  const inMiss = t >= B4 + 0.6;
  const trade = inMiss ? MISS : HIT;
  const buyAt = inMiss ? AT.again : AT.buy;
  const sellAt = inMiss ? AT.exit : AT.sell;
  const pills = [...(t >= buyAt + 0.5 ? [trade.buy.day] : []), ...(t >= sellAt + 0.5 ? [trade.sell.day] : [])];

  return (
    <g>
      <ChartGrid scale={scale} lastDay={WAVE_CLOSES.length} pills={pills} />
      <Stuck
        scale={scale}
        from={MISS.buy.day}
        days={STUCK_LOW}
        text={`${STUCK_LOW} pregões colados embaixo`}
        labelY={scale.box.bottom - 10}
        opacity={settle(t, AT.stuck + 0.3, 0.5) * (1 - settle(t, AT.climb, 0.4))}
      />
      <Stuck
        scale={scale}
        from={MISS.sell.day}
        days={STUCK_HIGH}
        text={`${STUCK_HIGH} pregões colados em cima`}
        labelY={scale.box.top + 74}
        opacity={settle(t, AT.climb + 0.6, 0.5)}
      />

      <PlotClip scale={scale}>
        {rolling > 0 ? <Band scale={scale} to={day} opacity={rolling} /> : null}
        <SeriesLine scale={scale} values={WAVE_CLOSES} to={day} width={2.2} className="stroke-foreground" />
      </PlotClip>
      <Construction t={t} scale={scale} />

      {[
        { point: trade.buy, at: buyAt },
        { point: trade.sell, at: sellAt },
      ].map(({ point, at }) =>
        t >= at ? (
          <DayDrop key={point.day} scale={scale} day={point.day} value={point.price} progress={settle(t, at, 0.5)} />
        ) : null,
      )}
      <TradeCall
        scale={scale}
        signal={trade.buy}
        side="buy"
        size={overshoot(t, buyAt)}
        dx={inMiss ? -14 : 14}
        dy={inMiss ? 5 : 16}
        anchor={inMiss ? "end" : "start"}
      />
      <TradeCall scale={scale} signal={trade.sell} side="sell" size={overshoot(t, sellAt)} dy={-18} />
      <Edge t={t} scale={scale} signal={HIT.buy} values={lower} at={AT.buy + 0.4} until={B3} dx={14} dy={38} />
      <Edge t={t} scale={scale} signal={HIT.sell} values={upper} at={AT.sell + 0.4} until={B4} dx={-14} dy={14} />
      <Edge t={t} scale={scale} signal={MISS.buy} values={lower} at={AT.again + 0.4} until={B5} dx={-14} dy={26} />
      <Edge t={t} scale={scale} signal={MISS.sell} values={upper} at={AT.exit + 0.4} until={B5} dx={14} dy={22} />

      {t >= B4 + 9 ? (
        <Plate x={scale.X(BOTTOM_DAY)} y={scale.Y(BOTTOM) + 24} scale={overshoot(t, B4 + 9)}>
          {displayMoney(BOTTOM)}
        </Plate>
      ) : null}

      <StretchResult
        x={scale.X(18)}
        y={scale.box.top + 26}
        change={hit.change}
        note={`${displayMoneyWhole(READING_STAKE)} viram ${displayMoneyWhole(hit.money)}`}
        scale={kick(t, AT.gain)}
        opacity={settle(t, AT.gain) * (1 - settle(t, B4, 0.4))}
      />
      <StretchResult
        x={scale.X(60)}
        y={scale.box.top + 26}
        change={miss.change}
        note={`${displayMoneyWhole(READING_STAKE)} viram ${displayMoneyWhole(miss.money)}`}
        scale={kick(t, AT.loss)}
        opacity={settle(t, AT.loss)}
      />
    </g>
  );
}

/** A faixa que anda com o preço, do 20º pregão até `to`, com a média no meio. */
function Band({ scale, to, opacity }: { scale: ChartScale; to: number; opacity: number }) {
  if (to <= WINDOW) return null;
  const days = Array.from({ length: Math.floor(to) - WINDOW + 1 }, (_, i) => WINDOW + i);
  if (to % 1) days.push(to);
  const points = (values: typeof upper) => days.map((day) => `${scale.X(day)},${scale.Y(valueAt(values, day)!)}`);

  return (
    <g opacity={opacity}>
      <path d={`M${[...points(upper), ...points(lower).reverse()].join("L")}Z`} className="fill-primary/10" />
      <SeriesLine scale={scale} values={upper} from={WINDOW} to={to} width={1.6} className="stroke-primary" />
      <SeriesLine scale={scale} values={lower} from={WINDOW} to={to} width={1.6} className="stroke-primary" />
      <SeriesLine scale={scale} values={middle} from={WINDOW} to={to} width={2} className="stroke-chart-5" />
    </g>
  );
}

/** A montagem da faixa sobre os 20 primeiros pregões: a média, o afastamento de cada dia e o dobro dele. */
function Construction({ t, scale }: { t: number; scale: ChartScale }) {
  const opacity = 1 - settle(t, B2, 0.6);
  if (opacity <= 0 || t < AT.dots) return null;
  const { X, Y } = scale;
  const mean = settle(t, AT.mean, 0.8);
  const gaps = settle(t, AT.gaps, 1);
  const ruler = settle(t, AT.ruler, 0.6);
  const doubled = settle(t, AT.double, 0.8);
  const reach = SPREAD * ruler * (1 + doubled);
  const bar = X(WINDOW + 1.4);

  return (
    <g opacity={opacity}>
      {doubled > 0 ? (
        <rect
          x={X(1)}
          y={Y(MEAN + reach)}
          width={X(WINDOW) - X(1)}
          height={Y(MEAN - reach) - Y(MEAN + reach)}
          className="fill-primary/10 stroke-primary"
          strokeWidth={1.4}
          opacity={doubled}
        />
      ) : null}
      {mean > 0 ? (
        <line
          x1={X(1)}
          x2={lerp(X(1), X(WINDOW), mean)}
          y1={Y(MEAN)}
          y2={Y(MEAN)}
          className="stroke-chart-5"
          strokeWidth={2}
        />
      ) : null}
      {gaps > 0
        ? DAYS.map((day) => (
            <line
              key={day}
              x1={X(day)}
              x2={X(day)}
              y1={Y(MEAN)}
              y2={lerp(Y(MEAN), Y(WAVE_CLOSES[day - 1]!), gaps)}
              className="stroke-primary"
              strokeWidth={3}
            />
          ))
        : null}
      {DAYS.filter((day) => t >= AT.dots + day * 0.07).map((day) => (
        <circle
          key={day}
          cx={X(day)}
          cy={Y(WAVE_CLOSES[day - 1]!)}
          r={3.5}
          className="fill-foreground stroke-card"
          strokeWidth={1.2}
        />
      ))}
      <Plate x={X(WINDOW / 2)} y={Y(29.5)} scale={overshoot(t, AT.mean + 0.6)}>
        {`média ${displayMoney(MEAN)}`}
      </Plate>
      {ruler > 0 ? (
        <path
          d={`M${bar - 6},${Y(MEAN + reach)}h12M${bar},${Y(MEAN + reach)}V${Y(MEAN - reach * doubled)}M${bar - 6},${Y(MEAN - reach * doubled)}h12`}
          className="fill-none stroke-foreground"
          strokeWidth={1.6}
        />
      ) : null}
      {t < AT.double ? (
        <Plate x={bar + 9} y={Y(MEAN + SPREAD / 2) + 5} anchor="start" scale={overshoot(t, AT.ruler + 0.3)}>
          {displayMoney(SPREAD)}
        </Plate>
      ) : (
        [upper, lower].map((values, i) => (
          <Plate
            key={i}
            x={bar - 6}
            y={Y(values[WINDOW - 1]!) + (i ? 20 : -8)}
            anchor="start"
            scale={overshoot(t, AT.double + 0.6)}
          >
            {displayMoney(values[WINDOW - 1]!)}
          </Plate>
        ))
      )}
    </g>
  );
}

/** O preço da faixa no dia de um sinal, numa placa presa à do sinal: a distância entre as duas vale em qualquer zoom. */
function Edge({
  t,
  scale,
  signal: { day, price },
  values,
  at,
  until,
  dx,
  dy,
}: {
  t: number;
  scale: ChartScale;
  signal: Signal;
  values: typeof upper;
  at: number;
  until: number;
  dx: number;
  dy: number;
}) {
  if (t < at || t >= until) return null;

  return (
    <Plate x={scale.X(day) + dx} y={scale.Y(price) + dy} anchor={dx < 0 ? "end" : "start"}>
      {`faixa ${displayMoney(values[day - 1]!)}`}
    </Plate>
  );
}

/** Os pregões seguidos fora da faixa, acesos. */
function Stuck({
  scale,
  from,
  days,
  text,
  labelY,
  opacity,
}: {
  scale: ChartScale;
  from: number;
  days: number;
  text: string;
  labelY: number;
  opacity: number;
}) {
  if (opacity <= 0) return null;
  const left = scale.X(from - 0.5);
  const right = Math.min(scale.box.right, scale.X(from + days - 0.5));
  const { top, bottom } = scale.box;

  return (
    <g opacity={opacity}>
      <rect x={left} y={top} width={Math.max(0, right - left)} height={bottom - top} className="fill-warning-soft" />
      <Plate x={Math.min((left + right) / 2, scale.box.right - 84)} y={labelY}>
        {text}
      </Plate>
    </g>
  );
}

const MARKETS = [
  {
    title: "Preço que vai e volta",
    trades: hit.trades,
    from: HIT.buy.day - 4,
    cam: { x0: 15.5, x1: 33, y0: 28.4, y1: 32 },
  },
  {
    title: "Preço com direção",
    trades: miss.trades,
    from: MISS.buy.day - 2,
    cam: { x0: 38.5, x1: 70, y0: 22, y1: 33 },
  },
];

const OVERLAY = [
  { values: upper, from: WINDOW, className: "stroke-primary/50" },
  { values: lower, from: WINDOW, className: "stroke-primary/50" },
  { values: middle, from: WINDOW, className: "stroke-chart-5/60" },
];

function Markets({ t, width, height }: { t: number; width: number; height: number }) {
  return (
    <ClosingMarkets
      t={t}
      at={B5}
      closes={WAVE_CLOSES}
      overlay={OVERLAY}
      markets={MARKETS}
      width={width}
      height={height}
    />
  );
}
