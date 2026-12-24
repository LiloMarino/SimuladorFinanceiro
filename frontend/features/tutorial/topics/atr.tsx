import { displayMoney, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { ClosingMarkets } from "../figure/market-panel";
import { useSceneClock } from "../figure/motion-core";
import { Narrated } from "../figure/narrated";
import { SceneCandle } from "../figure/scene-chart";
import { MoneyReadout } from "../figure/scene-header";
import { kick, lerp, linear, overshoot, settle, trackFrame } from "../figure/scene-math";
import { Plate } from "../figure/shapes";
import { ChartGrid, DayDrop, PlotClip, SignalMark, StretchResult, TradeCall } from "../figure/signal-chart";
import { candleScale, chartScale, type ChartScale } from "../figure/signal-scale";
import { SvgText } from "../figure/svg-text";
import { ATR_TIMELINE } from "../lib/concept-examples";
import { ATR_CANDLES, ATR_CLOSES, ATR_MULTIPLE, atrReading } from "../lib/indicator-examples";
import { moneyAt, moneyTone, READING_STAKE, type Trade } from "../lib/signal-trades";
import type { IllustrationProps } from "../lib/topics";

const { atr, tightStop, wideStop, lateStop, tight, wide, gap } = atrReading();
const TIGHT = tight.trades[0]!;
const WIDE = wide.trades[0]!;
const GAP = gap.trades[0]!;
/** O pregão da compra em que o ATR é apresentado, e o valor dele ali. */
const BUY = WIDE.buy.day;
const RULER = atr[BUY - 1]!;
/** Os dias medidos um a um antes de a régua passar para todos. */
const MEASURED = [BUY - 3, BUY - 2, BUY - 1, BUY];
const CALM = atr[GAP.buy.day - 1]!;
const GAP_OPEN = ATR_CANDLES[GAP.sell.day - 1]!.open;

/** Os fechamentos com o preço da venda no dia dela, por onde o dinheiro passa. */
const pathOf = ({ sell }: Trade) => ATR_CLOSES.map((close, i) => (i + 1 === sell.day ? sell.price : close));
const TIGHT_PATH = pathOf(TIGHT);
const GAP_PATH = pathOf(GAP);

const [, B2, B3, B4, B5] = ATR_TIMELINE.map((cue) => cue.start) as [number, number, number, number, number];

/** Os instantes da cena, em segundos. */
const AT = {
  measure: 2.2,
  others: 6,
  big: 9,
  buy: B2 + 0.8,
  lines: B2 + 3.2,
  tight: B3 + 3,
  rise: B3 + 7,
  wide: B3 + 11,
  again: B4 + 4.4,
  jump: B4 + 7.4,
  sale: B4 + 9,
  news: B4 + 12,
};

const LINES: readonly (readonly [number, string])[] = [
  [0, "Quanto a ação andou em cada dia, da mínima à máxima?"],
  [AT.big, `A média dos últimos 14 pregões é o **ATR**: ${displayMoney(RULER)} por dia.`],
  [B2, "O ATR não diz se é hora de comprar ou de vender. Ele diz a que distância pôr a **proteção**."],
  [
    B3,
    `No dia ${TIGHT.sell.day}, a mínima de ${displayMoney(ATR_CANDLES[TIGHT.sell.day - 1]!.low)} toca a proteção curta: venda.`,
  ],
  [B3 + 5, "Foi só o vai e vem normal do dia."],
  [
    AT.rise + 1.5,
    `A de ${displayMoney(wideStop)} nunca é tocada, e a ação chega a **${displayMoney(WIDE.sell.price)}**.`,
  ],
  [B4, `Dias calmos: a ação quase não anda, e o ATR cai para **${displayMoney(CALM)}**.`],
  [AT.again, `Proteção ${ATR_MULTIPLE} ATR abaixo da compra: no máximo uns 3% de perda.`],
  [AT.jump, "A ação abriu embaixo da proteção. A venda sai no preço da abertura."],
  [AT.news, `O salto entra na conta: o ATR sobe para ${displayMoney(atr[GAP.sell.day - 1]!)}.`],
  [B5, "O ATR mede os dias que passaram. Uma notícia pula por cima dele."],
];

/** O enquadramento em cada instante. */
const FRAMING = [
  [0, { x0: 0.3, x1: 14.7, y0: 28.8, y1: 31.3 }],
  [B2, { x0: 0.3, x1: 14.7, y0: 28.8, y1: 31.3 }],
  [B2 + 1.2, { x0: 2.3, x1: 19.5, y0: 27.5, y1: 31.3 }],
  [B3, { x0: 2.3, x1: 19.5, y0: 27.5, y1: 31.3 }],
  [B3 + 1.4, { x0: 7.4, x1: 33.6, y0: 27.2, y1: 35 }],
  [B4, { x0: 7.4, x1: 33.6, y0: 27.2, y1: 35 }],
  [B4 + 1.4, { x0: 29.4, x1: 49.6, y0: 29.2, y1: 35.4 }],
] as const;

/** O dia até onde as velas estão desenhadas. */
function head(t: number) {
  if (t < B3) return lerp(1, BUY, linear(t, 0, 1.8));
  if (t < AT.rise) return lerp(BUY, TIGHT.sell.day, linear(t, B3 + 1.6, 1.4));
  if (t < B4) return lerp(TIGHT.sell.day, WIDE.sell.day, linear(t, AT.rise, 3.6));
  if (t < AT.jump) return lerp(WIDE.sell.day, GAP.buy.day, linear(t, B4 + 1.4, 2.6));
  if (t < AT.news) return t < AT.jump + 0.6 ? GAP.buy.day : GAP.sell.day;
  return lerp(GAP.sell.day, ATR_CANDLES.length, linear(t, AT.news, 1.2));
}

/** O ATR: a régua de cada dia, a distância da proteção, o salto que passa por cima dela e os dois lado a lado. */
export default function AtrIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = ATR_TIMELINE[beat] ?? ATR_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated t={t} lines={LINES} label="Velas do preço, a régua do ATR ao lado e a proteção de uma compra">
      {(size) => (
        <>
          <Header t={t} width={size.width} />
          {t >= B5 + 0.2 ? <Markets t={t} {...size} /> : <Story t={t} {...size} />}
        </>
      )}
    </Narrated>
  );
}

/** O dinheiro de cada compra: as duas proteções lado a lado no vai e vem, e a única na notícia. */
function Header({ t, width }: { t: number; width: number }) {
  const day = head(t);
  const compared = settle(t, B3, 0.4) * (1 - settle(t, B4, 0.3));
  const alone = moneyAt(GAP_PATH, gap.trades, day);
  const sides = [
    { x: 0, label: "proteção curta", money: moneyAt(TIGHT_PATH, tight.trades, day) },
    { x: width - 196, label: `proteção ${ATR_MULTIPLE} ATR`, money: moneyAt(ATR_CLOSES, wide.trades, day) },
  ];

  return (
    <>
      {compared > 0 ? (
        <g opacity={compared}>
          {sides.map((side) => (
            <g key={side.label}>
              <SvgText kind="label" x={side.x} y={13}>
                {side.label}
              </SvgText>
              <SvgText kind="value" className={moneyTone(side.money)} x={side.x + 196} y={14} textAnchor="end">
                {displayMoneyWhole(side.money)}
              </SvgText>
            </g>
          ))}
        </g>
      ) : null}
      <MoneyReadout
        width={width}
        money={alone}
        tone={moneyTone(alone)}
        scale={kick(t, AT.sale + 0.4)}
        opacity={settle(t, AT.again, 0.3) * (1 - settle(t, B5, 0.3))}
      />
    </>
  );
}

function Story({ t, width, height }: { t: number; width: number; height: number }) {
  // A faixa da direita guarda a régua grande do ATR
  const scale = chartScale({ left: 34, right: width - 62, top: 30, bottom: height - 26 }, trackFrame(t, FRAMING));
  const day = head(t);
  const late = t >= B4 + 0.6;
  const pills = late
    ? [...(t >= AT.again ? [GAP.buy.day] : []), ...(t >= AT.sale ? [GAP.sell.day] : [])]
    : [
        ...(t >= AT.buy ? [BUY] : []),
        ...(t >= AT.tight ? [TIGHT.sell.day] : []),
        ...(t >= AT.wide ? [WIDE.sell.day] : []),
      ];

  return (
    <g>
      <ChartGrid scale={scale} lastDay={ATR_CANDLES.length} pills={pills} />
      <Gap t={t} scale={scale} />
      <PlotClip scale={scale}>
        {ATR_CANDLES.slice(0, Math.floor(day)).map((candle, i) => (
          <SceneCandle
            key={i}
            scale={candleScale(scale)}
            at={i + 1}
            candle={[candle.open, candle.high, candle.low, candle.close]}
          />
        ))}
      </PlotClip>
      <DayRulers t={t} scale={scale} />
      <BigRuler t={t} scale={scale} day={day} />

      {late ? <LateBuy t={t} scale={scale} /> : <Protections t={t} scale={scale} />}
    </g>
  );
}

/** A régua da mínima à máxima: grossa e com o valor nos quatro dias medidos, fina nos demais. */
function DayRulers({ t, scale }: { t: number; scale: ChartScale }) {
  const opacity = 1 - settle(t, B2, 0.5);
  if (opacity <= 0) return null;
  const slot = scale.X(1) - scale.X(0);
  const offset = Math.min(13, slot * 0.42);

  return (
    <g opacity={opacity}>
      {ATR_CANDLES.slice(0, BUY).map((candle, i) => {
        const day = i + 1;
        const order = MEASURED.indexOf(day);
        const measured = order >= 0;
        const grown = settle(t, measured ? AT.measure + order * 0.7 : AT.others + i * 0.12, 0.4);
        if (grown <= 0) return null;
        const x = scale.X(day) + offset;
        const floor = scale.Y(candle.low);
        const top = lerp(floor, scale.Y(candle.high), grown);

        return (
          <g key={day}>
            <path
              d={`M${x - 3},${floor}h6M${x},${floor}V${top}M${x - 3},${top}h6`}
              className="fill-none stroke-foreground"
              strokeWidth={measured ? 1.8 : 0.9}
            />
            {measured && grown >= 1 ? (
              <SvgText kind="strong" halo x={scale.X(day)} y={scale.Y(candle.high) - 7} textAnchor="middle">
                {displayNumber(candle.high - candle.low)}
              </SvgText>
            ) : null}
          </g>
        );
      })}
    </g>
  );
}

/** O ATR do dia, numa régua do mesmo tamanho do gráfico, ao lado dele. */
function BigRuler({ t, scale, day }: { t: number; scale: ChartScale; day: number }) {
  const shown = settle(t, AT.big, 0.6);
  if (shown <= 0) return null;
  // Depois da venda o preço segue desenhado, e a régua fica no ATR do dia dela, o que a fala cita
  const value = atr[Math.min(Math.floor(day), GAP.sell.day) - 1] ?? RULER;
  const { right, top, bottom } = scale.box;
  const size = (scale.Y(0) - scale.Y(value)) * shown;
  const x = right + 30;
  const from = (top + bottom) / 2 - size / 2;

  return (
    <g>
      <path
        d={`M${x - 10},${from}h20M${x},${from}v${size}M${x - 10},${from + size}h20`}
        className="fill-none stroke-primary"
        strokeWidth={3.5}
      />
      <SvgText kind="strong" x={x} y={from - 10} textAnchor="middle">
        ATR
      </SvgText>
      <SvgText kind="strong" x={x} y={from + size + 20} textAnchor="middle">
        {displayMoney(value)}
      </SvgText>
    </g>
  );
}

/** Uma proteção: a linha do preço dela, do dia da compra até a borda, com o valor em cima. */
function StopLine({
  scale,
  from,
  stop,
  grown,
  className,
  below = false,
}: {
  scale: ChartScale;
  from: number;
  stop: number;
  grown: number;
  className: string;
  below?: boolean;
}) {
  if (grown <= 0) return null;
  const x = Math.max(scale.box.left, scale.X(from));
  const { right } = scale.box;

  return (
    <g>
      <line
        x1={x}
        x2={lerp(x, right, grown)}
        y1={scale.Y(stop)}
        y2={scale.Y(stop)}
        className={className}
        strokeWidth={2}
        strokeDasharray="7 4"
      />
      {grown >= 1 ? (
        <Plate x={right} y={scale.Y(stop) + (below ? 20 : -7)} anchor="end">
          {`proteção ${displayMoney(stop)}`}
        </Plate>
      ) : null}
    </g>
  );
}

/** A compra no vai e vem com as duas proteções: a curta é tocada e a de 2 ATR acompanha a alta. */
function Protections({ t, scale }: { t: number; scale: ChartScale }) {
  if (t < AT.buy) return null;
  const rulers = 1 - settle(t, B3, 0.5);
  const x = scale.X(BUY + 1.2);

  return (
    <g>
      <DayDrop scale={scale} day={BUY} value={WIDE.buy.price} progress={settle(t, AT.buy, 0.5)} />
      {t >= AT.tight ? <DayDrop scale={scale} day={TIGHT.sell.day} value={TIGHT.sell.price} /> : null}
      {t >= AT.wide ? <DayDrop scale={scale} day={WIDE.sell.day} value={WIDE.sell.price} /> : null}
      <StopLine
        scale={scale}
        from={BUY}
        stop={tightStop}
        grown={settle(t, AT.lines, 0.8)}
        className="stroke-warning"
        below
      />
      <StopLine
        scale={scale}
        from={BUY}
        stop={wideStop}
        grown={settle(t, AT.lines + 1.6, 0.8)}
        className="stroke-primary"
        below
      />
      {rulers > 0 ? (
        <g opacity={rulers}>
          {Array.from({ length: ATR_MULTIPLE }, (_, i) => {
            const grown = settle(t, AT.lines + 0.8 + i * 0.5, 0.4);
            const from = scale.Y(WIDE.buy.price - RULER * i);
            const to = lerp(from, scale.Y(WIDE.buy.price - RULER * (i + 1)), grown);

            return grown > 0 ? (
              <g key={i}>
                <path
                  d={`M${x - 6},${from}h12M${x},${from}V${to}M${x - 6},${to}h12`}
                  className="fill-none stroke-primary"
                  strokeWidth={2.5}
                />
                <SvgText kind="strong" halo x={x + 10} y={lerp(from, to, 0.3) + 4}>
                  1 ATR
                </SvgText>
              </g>
            ) : null;
          })}
        </g>
      ) : null}

      <TradeCall
        scale={scale}
        signal={WIDE.buy}
        side="buy"
        size={overshoot(t, AT.buy)}
        dx={t < B3 + 0.7 ? 12 : -12}
        dy={-16}
        anchor={t < B3 + 0.7 ? "start" : "end"}
      />
      <TradeCall
        scale={scale}
        signal={TIGHT.sell}
        side="sell"
        size={overshoot(t, AT.tight)}
        dx={12}
        dy={24}
        anchor="start"
      />
      {t >= AT.wide ? (
        <g>
          <SignalMark scale={scale} day={WIDE.sell.day} value={WIDE.sell.price} side="sell" />
          <Plate
            x={scale.X(WIDE.sell.day) - 12}
            y={scale.Y(WIDE.sell.price) - 10}
            anchor="end"
            scale={overshoot(t, AT.wide)}
          >
            {displayMoney(WIDE.sell.price)}
          </Plate>
        </g>
      ) : null}

      <StretchResult
        x={scale.X(BUY) - 72}
        y={scale.Y((tightStop + wideStop) / 2) - 2}
        change={tight.change}
        note={`${displayMoneyWhole(READING_STAKE)} viram ${displayMoneyWhole(tight.money)}`}
        scale={kick(t, AT.tight + 0.8)}
        opacity={settle(t, AT.tight + 0.8)}
      />
      <StretchResult
        x={scale.X(17)}
        y={scale.box.top + 26}
        change={wide.change}
        note={`${displayMoneyWhole(READING_STAKE)} viram ${displayMoneyWhole(wide.money)}`}
        scale={kick(t, AT.wide + 0.6)}
        opacity={settle(t, AT.wide + 0.6)}
      />
    </g>
  );
}

/** O vão sem negócio entre o fechamento da compra e a abertura do dia seguinte. */
function Gap({ t, scale }: { t: number; scale: ChartScale }) {
  const opacity = settle(t, AT.jump + 0.8, 0.5);
  if (opacity <= 0) return null;
  const slot = scale.X(1) - scale.X(0);
  const top = scale.Y(GAP.buy.price);

  return (
    <rect
      x={scale.X(GAP.buy.day)}
      y={top}
      width={slot}
      height={scale.Y(GAP_OPEN) - top}
      className="fill-warning-soft stroke-warning"
      strokeDasharray="4 3"
      opacity={opacity}
    />
  );
}

/** A compra depois dos dias calmos, a proteção dela e a venda na abertura que já veio embaixo. */
function LateBuy({ t, scale }: { t: number; scale: ChartScale }) {
  if (t < AT.again) return null;

  return (
    <g>
      <DayDrop scale={scale} day={GAP.buy.day} value={GAP.buy.price} progress={settle(t, AT.again, 0.5)} />
      {t >= AT.sale ? <DayDrop scale={scale} day={GAP.sell.day} value={GAP.sell.price} /> : null}
      <StopLine
        scale={scale}
        from={GAP.buy.day - 4}
        stop={lateStop}
        grown={settle(t, AT.again + 0.6, 0.8)}
        className="stroke-primary"
        below
      />
      <TradeCall
        scale={scale}
        signal={GAP.buy}
        side="buy"
        size={overshoot(t, AT.again)}
        dx={-12}
        dy={-16}
        anchor="end"
      />
      <TradeCall
        scale={scale}
        signal={GAP.sell}
        side="sell"
        size={overshoot(t, AT.sale)}
        dx={-18}
        dy={5}
        anchor="end"
      />
      <StretchResult
        x={scale.X(37)}
        y={scale.Y(31.8)}
        change={gap.change}
        note={`${displayMoneyWhole(READING_STAKE)} viram ${displayMoneyWhole(gap.money)}`}
        scale={kick(t, AT.sale + 0.8)}
        opacity={settle(t, AT.sale + 0.8)}
      />
    </g>
  );
}

const MARKETS = [
  {
    title: "Vai e vem normal",
    trades: wide.trades,
    from: BUY - 2,
    cam: { x0: 10, x1: 34, y0: 28, y1: 35 },
    held: true,
  },
  {
    title: "Salto na abertura",
    trades: gap.trades,
    from: GAP.buy.day - 3,
    cam: { x0: 40, x1: 49, y0: 29.5, y1: 35.5 },
  },
];

function Markets({ t, width, height }: { t: number; width: number; height: number }) {
  return <ClosingMarkets t={t} at={B5} closes={GAP_PATH} markets={MARKETS} width={width} height={height} />;
}
