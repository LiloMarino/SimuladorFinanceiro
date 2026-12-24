import { displayMoney, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { PanelGrid, PanelZone, SignalRise } from "../figure/indicator-floors";
import { ClosingMarkets } from "../figure/market-panel";
import { useSceneClock } from "../figure/motion-core";
import { Narrated } from "../figure/narrated";
import { SceneCandle } from "../figure/scene-chart";
import { MoneyReadout } from "../figure/scene-header";
import { glide, kick, lerp, linear, overshoot, settle, trackFrame } from "../figure/scene-math";
import { Plate } from "../figure/shapes";
import { ChartGrid, PlotClip, SeriesLine, StretchResult, TradeCall } from "../figure/signal-chart";
import { floorScales, candleScale, type ChartScale } from "../figure/signal-scale";
import { SvgText } from "../figure/svg-text";
import { STOCHASTIC_TIMELINE } from "../lib/concept-examples";
import { stochasticReading, WAVE_CANDLES, WAVE_CLOSES, wholeNote } from "../lib/indicator-examples";
import { moneyAt, moneyTone, READING_STAKE } from "../lib/signal-trades";
import type { IllustrationProps } from "../lib/topics";

const { k, d, hit, miss } = stochasticReading();
const HIT = hit.trades[0]!;
const MISS = miss.trades[0]!;
const BUY = HIT.buy.day;
const SELL = HIT.sell.day;
/** Os pregões que a faixa cobre. */
const WINDOW = 14;
/** O último pregão seguido com o %K abaixo de 20 depois da compra que falhou. */
const STUCK_END = k.findIndex((value, i) => i + 1 > MISS.buy.day && value! >= 20);
const STUCK = STUCK_END - MISS.buy.day + 1;

/** A faixa dos 14 pregões que acabam no dia `end`, da menor mínima à maior máxima. */
function range(end: number) {
  const candles = WAVE_CANDLES.slice(end - WINDOW, end);
  return {
    from: end - WINDOW + 1,
    low: Math.min(...candles.map((candle) => candle.low)),
    high: Math.max(...candles.map((candle) => candle.high)),
  };
}

/** A conta do começo, no dia da compra. */
const CALC = range(BUY);
const ABOVE = HIT.buy.price - CALC.low;
const SPAN = CALC.high - CALC.low;
const HEIGHT = wholeNote(k[BUY - 1]!);
const WALK_FROM = BUY - 6;

const [, B2, B3, B4, B5] = STOCHASTIC_TIMELINE.map((cue) => cue.start) as [number, number, number, number, number];

/** Os instantes da cena, em segundos. */
const AT = {
  box: 1.5,
  close: 5,
  division: 8.5,
  height: 11,
  walk: B2 + 1,
  average: B2 + 4.6,
  zones: B2 + 7.4,
  buy: B2 + 9.4,
  run: B3 + 2,
  sell: B3 + 4.8,
  gain: B3 + 6.4,
  again: B4 + 2.3,
  plunge: B4 + 3.5,
  stuck: B4 + 8.8,
  exit: B4 + 12.2,
  loss: B4 + 13,
};

const LINES: readonly (readonly [number, string])[] = [
  [0, "Olhe a faixa dos últimos 14 pregões: da mínima à máxima."],
  [AT.close, `O fechamento está ${displayMoney(ABOVE)} acima do chão, numa faixa de ${displayMoney(SPAN)}.`],
  [AT.height, `De 0 a 100, a que altura o preço fechou: **${HEIGHT}**.`],
  [B2, "Essa altura, dia após dia, é a linha **%K**."],
  [AT.average, "O %D é a média de 3 dias do %K."],
  [AT.zones, "Abaixo de 20, perto do chão: compra. Acima de 80, perto do teto: venda."],
  [B3 + 5.5, "O preço ia e voltava, e a regra pegou uma volta."],
  [B4 + 5, "Perto do chão da faixa, e o chão continuou descendo."],
  [B5, "Preço que vai e volta: a regra ajuda. Preço em queda: o chão não segura."],
];

/** O enquadramento em cada instante. */
const FRAMING = [
  [0, { x0: 7.4, x1: 24.6, y0: 28, y1: 31.2 }],
  [B3, { x0: 7.4, x1: 24.6, y0: 28, y1: 31.2 }],
  [B3 + 1.2, { x0: 13.4, x1: 36.6, y0: 28, y1: 32.2 }],
  [B4, { x0: 13.4, x1: 36.6, y0: 28, y1: 32.2 }],
  [B4 + 1.2, { x0: 33.4, x1: 70.6, y0: 23, y1: 32 }],
] as const;

/** O dia até onde o preço está desenhado. */
function head(t: number) {
  if (t < B3) return BUY;
  if (t < B4) return lerp(BUY, SELL, linear(t, AT.run, 2.5));
  if (t < AT.plunge) return lerp(SELL, MISS.buy.day, linear(t, B4 + 0.6, 1.5));
  if (t < B4 + 10) return lerp(MISS.buy.day, STUCK_END, linear(t, AT.plunge, 5));
  return lerp(STUCK_END, MISS.sell.day, linear(t, B4 + 10, 2));
}

/** O estocástico: a conta da altura, o %K e o %D, um acerto, uma queda e os dois lado a lado. */
export default function StochasticIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = STOCHASTIC_TIMELINE[beat] ?? STOCHASTIC_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated t={t} lines={LINES} label="Velas do preço com a faixa dos últimos 14 pregões e, embaixo, o estocástico">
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

  return (
    <MoneyReadout
      width={width}
      money={money}
      tone={moneyTone(money)}
      scale={kick(t, AT.buy + 0.6, AT.sell + 0.6, AT.exit + 0.6)}
      opacity={settle(t, AT.buy + 0.6, 0.3) * (1 - settle(t, B5, 0.3))}
    />
  );
}

function Story({ t, width, height }: { t: number; width: number; height: number }) {
  const cam = trackFrame(t, FRAMING);
  const { price, panel } = floorScales({
    left: 34,
    right: width - 8,
    top: 30,
    bottom: height - 26,
    // O preço ocupa a altura toda até o painel nascer
    share: lerp(1, 0.58, glide(t, B2, 1)),
    cam,
    range: [0, 100],
  });
  const day = head(t);
  const shown = settle(t, B2 + 0.4, 0.6);
  const boxEnd =
    t < B2 ? BUY : t < B3 ? Math.floor(lerp(WALK_FROM, BUY, linear(t, AT.walk, 3.5))) : Math.max(BUY, Math.floor(day));
  const boxOpacity =
    t < B3 ? settle(t, AT.box) : t < B4 ? 1 - settle(t, B3, 0.6) : settle(t, AT.again) * (1 - settle(t, AT.exit, 0.6));
  // Onde a linha do %K e a do %D param
  const kDay = t < B3 ? boxEnd : day;
  const dDay = t < B3 ? lerp(WINDOW, BUY, linear(t, AT.average, 1.2)) : day;
  const inMiss = t >= B4 + 0.6;
  const trade = inMiss ? MISS : HIT;
  const bought = t >= (inMiss ? AT.again : AT.buy);
  const sold = t >= (inMiss ? AT.exit : AT.sell);
  const buyAt = inMiss ? AT.again : AT.buy;
  const sellAt = inMiss ? AT.exit : AT.sell;
  const stuck = settle(t, AT.stuck, 0.6) * (1 - settle(t, AT.exit, 0.5));

  return (
    <g>
      <ChartGrid scale={price} lastDay={WAVE_CLOSES.length} pills={[]} days={t < B2} />
      {shown > 0 ? (
        <g opacity={shown}>
          <PanelZone panel={panel} level={20} side="below" tone="buy" opacity={settle(t, AT.zones)} />
          <PanelZone panel={panel} level={80} side="above" tone="sell" opacity={settle(t, AT.zones)} />
          <PanelGrid
            panel={panel}
            lastDay={WAVE_CLOSES.length}
            pills={[...(bought ? [trade.buy.day] : []), ...(sold ? [trade.sell.day] : [])]}
            name="Estocástico"
            levels={[20, 80]}
          />
        </g>
      ) : null}

      <Range t={t} price={price} end={boxEnd} opacity={boxOpacity} />
      <PlotClip scale={price}>
        {WAVE_CANDLES.slice(0, Math.floor(day)).map((candle, i) => (
          <SceneCandle
            key={i}
            scale={candleScale(price)}
            at={i + 1}
            candle={[candle.open, candle.high, candle.low, candle.close]}
          />
        ))}
      </PlotClip>
      <Division t={t} price={price} />

      {shown > 0 ? (
        <PlotClip scale={panel}>
          <SeriesLine scale={panel} values={k} from={WINDOW} to={kDay} width={2.4} className="stroke-chart-1" />
          {t >= AT.average ? (
            <g strokeDasharray="6 4">
              <SeriesLine scale={panel} values={d} from={WINDOW} to={dDay} width={2} className="stroke-chart-5" />
            </g>
          ) : null}
          {t < B3 && t >= AT.walk ? (
            <circle cx={panel.X(kDay)} cy={panel.Y(k[kDay - 1]!)} r={4.5} className="fill-chart-1" />
          ) : null}
        </PlotClip>
      ) : null}

      {/* Compra e venda, que sobem do painel até o preço */}
      <SignalRise
        price={price}
        panel={panel}
        day={trade.buy.day}
        level={k[trade.buy.day - 1]!}
        value={trade.buy.price}
        progress={settle(t, buyAt, 0.6)}
      />
      <TradeCall
        scale={price}
        signal={trade.buy}
        side="buy"
        size={overshoot(t, buyAt + 0.5)}
        dx={inMiss ? 12 : -14}
        dy={inMiss ? -8 : 6}
        anchor={inMiss ? "start" : "end"}
      />
      <SignalRise
        price={price}
        panel={panel}
        day={trade.sell.day}
        level={k[trade.sell.day - 1]!}
        value={trade.sell.price}
        progress={settle(t, sellAt, 0.6)}
      />
      <TradeCall scale={price} signal={trade.sell} side="sell" size={overshoot(t, sellAt + 0.5)} dy={-16} />
      {[
        { point: trade.buy, at: buyAt, visible: bought },
        { point: trade.sell, at: sellAt, visible: sold },
      ].map(({ point, at, visible }) =>
        visible && point.day >= cam.x0 ? (
          <Plate
            key={point.day}
            x={panel.X(point.day) + (k[point.day - 1]! > 50 ? 8 : -8)}
            y={panel.Y(k[point.day - 1]!) + (point === HIT.buy ? 16 : 5)}
            anchor={k[point.day - 1]! > 50 ? "start" : "end"}
            scale={overshoot(t, at)}
          >
            {`%K ${wholeNote(k[point.day - 1]!)}`}
          </Plate>
        ) : null,
      )}

      {shown > 0 ? (
        <g opacity={shown}>
          {/* Legenda do painel */}
          {[
            { x: 90, label: "%K", opacity: 1, className: "stroke-chart-1" },
            { x: 134, label: "%D", opacity: settle(t, AT.average), className: "stroke-chart-5" },
          ].map((key) => (
            <g key={key.label} opacity={key.opacity}>
              <line
                x1={panel.box.left + key.x}
                x2={panel.box.left + key.x + 14}
                y1={panel.box.top - 11}
                y2={panel.box.top - 11}
                className={key.className}
                strokeWidth={2.4}
              />
              <SvgText kind="label" halo x={panel.box.left + key.x + 19} y={panel.box.top - 7}>
                {key.label}
              </SvgText>
            </g>
          ))}
        </g>
      ) : null}

      <StretchResult
        x={price.X(19)}
        y={price.box.top + 14}
        change={hit.change}
        note={`${displayMoneyWhole(READING_STAKE)} viram ${displayMoneyWhole(hit.money)}`}
        scale={kick(t, AT.gain)}
        opacity={settle(t, AT.gain) * (1 - settle(t, B4, 0.4))}
      />
      <StretchResult
        x={price.X(58)}
        y={price.box.top + 24}
        change={miss.change}
        note={`${displayMoneyWhole(READING_STAKE)} viram ${displayMoneyWhole(miss.money)}`}
        scale={kick(t, AT.loss)}
        opacity={settle(t, AT.loss)}
      />

      {/* Quanto tempo o %K ficou abaixo de 20 */}
      {stuck > 0 ? (
        <g opacity={stuck}>
          <path
            d={`M${panel.X(MISS.buy.day)},${panel.Y(20) - 2}v-6H${panel.X(STUCK_END)}v6`}
            className="fill-none stroke-foreground"
            strokeWidth={1.6}
          />
          <Plate x={panel.X((MISS.buy.day + STUCK_END) / 2)} y={panel.Y(20) - 12}>
            {`${STUCK} pregões seguidos abaixo de 20`}
          </Plate>
        </g>
      ) : null}
    </g>
  );
}

/** A faixa dos 14 pregões: do chão, que vale 0, ao teto, que vale 100. */
function Range({ t, price, end, opacity }: { t: number; price: ChartScale; end: number; opacity: number }) {
  if (opacity <= 0) return null;
  const { from, low, high } = range(end);
  const slot = price.X(1) - price.X(0);
  const left = Math.max(price.box.left, price.X(from) - slot / 2);
  const right = price.X(end) + slot / 2;
  const top = price.Y(high);
  const bottom = price.Y(low);
  const ends = 1 - settle(t, AT.zones, 0.4);

  return (
    <g opacity={opacity}>
      <rect
        x={left}
        y={top}
        width={Math.max(0, right - left)}
        height={bottom - top}
        rx={4}
        className="fill-primary/10 stroke-primary"
        strokeWidth={1.4}
      />
      {ends > 0 ? (
        <g opacity={ends}>
          {[
            { mark: "100", text: `máxima ${displayMoney(high)}`, y: top - 4 },
            { mark: "0", text: `mínima ${displayMoney(low)}`, y: bottom + 18 },
          ].map((edge) => (
            <g key={edge.mark}>
              <Plate x={left} y={edge.y} anchor="start" tone="ink">
                {edge.mark}
              </Plate>
              <Plate x={left + edge.mark.length * 8 + 16} y={edge.y} anchor="start">
                {edge.text}
              </Plate>
            </g>
          ))}
        </g>
      ) : null}
    </g>
  );
}

/** A conta da altura do fechamento dentro da faixa. */
function Division({ t, price }: { t: number; price: ChartScale }) {
  const opacity = 1 - settle(t, B2, 0.4);
  const grown = settle(t, AT.close, 0.6);
  if (opacity <= 0 || grown <= 0) return null;
  const x = price.X(BUY + 1);
  const floor = price.Y(CALC.low);
  const close = price.Y(HIT.buy.price);
  const ceiling = price.Y(CALC.high);

  return (
    <g opacity={opacity}>
      <line x1={price.X(BUY)} x2={x} y1={close} y2={close} className="stroke-foreground" strokeDasharray="4 3" />
      <circle cx={price.X(BUY)} cy={close} r={4.5} className="fill-foreground stroke-card" strokeWidth={1.5} />
      <path
        d={`M${x - 6},${floor}h12M${x},${floor}V${lerp(floor, ceiling, grown)}M${x - 6},${lerp(floor, ceiling, grown)}h12`}
        className="fill-none stroke-foreground"
        strokeWidth={1.6}
      />
      <line x1={x} x2={x} y1={floor} y2={lerp(floor, close, grown)} className="stroke-primary" strokeWidth={5} />
      <Plate x={price.X(BUY) - 10} y={close + 6} anchor="end" scale={overshoot(t, AT.close)}>
        {`fechou ${displayMoney(HIT.buy.price)}`}
      </Plate>
      <Plate x={x + 8} y={(floor + close) / 2 + 6} anchor="start" scale={overshoot(t, AT.close + 0.4)}>
        {displayMoney(ABOVE)}
      </Plate>
      <Plate x={x + 8} y={price.Y(CALC.low + SPAN * 0.6)} anchor="start" scale={overshoot(t, AT.close + 0.8)}>
        {displayMoney(SPAN)}
      </Plate>
      <Plate x={price.X((CALC.from + BUY) / 2)} y={price.box.top - 8} tone="ink" scale={overshoot(t, AT.division)}>
        {`${displayNumber(ABOVE)} ÷ ${displayNumber(SPAN)} = ${HEIGHT}%`}
      </Plate>
      <Plate x={price.X(BUY) - 10} y={close + 28} anchor="end" tone="primary" scale={overshoot(t, AT.height)}>
        {`altura ${HEIGHT}`}
      </Plate>
    </g>
  );
}

const MARKETS = [
  { title: "Preço que vai e volta", trades: hit.trades, from: BUY - 4, cam: { x0: 14, x1: 31, y0: 28, y1: 32 } },
  { title: "Preço em queda", trades: miss.trades, from: MISS.buy.day - 2, cam: { x0: 37, x1: 68.5, y0: 23.5, y1: 31 } },
];

function Markets({ t, width, height }: { t: number; width: number; height: number }) {
  return <ClosingMarkets t={t} at={B5} closes={WAVE_CLOSES} markets={MARKETS} width={width} height={height} />;
}
