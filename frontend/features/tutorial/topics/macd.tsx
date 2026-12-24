import { displayMoney, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { PanelGrid, PanelZone, SignalRise } from "../figure/indicator-floors";
import { ClosingMarkets } from "../figure/market-panel";
import { useSceneClock } from "../figure/motion-core";
import { Narrated } from "../figure/narrated";
import { MoneyReadout, SceneLegend } from "../figure/scene-header";
import { clamp, glide, kick, lerp, linear, overshoot, settle, trackFrame } from "../figure/scene-math";
import { Plate } from "../figure/shapes";
import { ChartGrid, PlotClip, SeriesLine, SignalMark, StretchResult, TradeCall } from "../figure/signal-chart";
import { floorScales, signedChange, valueAt, type ChartScale } from "../figure/signal-scale";
import { SvgText } from "../figure/svg-text";
import { MACD_TIMELINE } from "../lib/concept-examples";
import { macdReading } from "../lib/indicator-examples";
import { moneyAt, moneyTone, READING_STAKE } from "../lib/signal-trades";
import type { IllustrationProps } from "../lib/topics";

const { closes, fast, slow, line, signal, histogram, trend, side } = macdReading();
const TREND = trend.trades[0]!;
const SIDE = side.trades;
const BUY = TREND.buy.day;
const SELL = TREND.sell.day;
const LAST = closes.length;
/** O dia em que a distância entre as médias é medida, e o do topo antes da venda. */
const MEASURED = 5;
const PEAK = closes.indexOf(Math.max(...closes.slice(0, SELL))) + 1;
/** O começo do trecho de lado no gráfico. */
const SIDE_FROM = 29;

const close = (day: number) => closes[day - 1]!;
const at = (values: typeof line, day: number) => values[day - 1]!;
/** Um valor do MACD com o menos tipográfico. */
const amount = (value: number) => displayNumber(value).replace("-", "−");

const [, B2, B3, B4, B5] = MACD_TIMELINE.map((cue) => cue.start) as [number, number, number, number, number];

/** Os instantes da cena, em segundos. */
const AT = {
  price: 0.3,
  fast: 2,
  slow: 2.8,
  bracket: 4.8,
  drop: 7,
  line: 8.6,
  faster: 10,
  signal: B2 + 1,
  difference: B2 + 4,
  bars: B2 + 5,
  shrinking: B2 + 8.2,
  day10: B2 + 11,
  buy: B2 + 12.4,
  run: B3 + 1.5,
  sell: B3 + 8,
  result: B3 + 10.5,
  side: B4,
  sideRun: B4 + 1.5,
  sideLag: B4 + 5,
  sideResult: B4 + 10.5,
};

const stake = displayMoneyWhole(READING_STAKE);

const LINES: readonly (readonly [number, string])[] = [
  [0, "O MACD é a distância entre a média de 12 e a de 26 dias."],
  [AT.faster, "Quanto mais rápido o preço cai, mais embaixo a linha fica."],
  [B2, "O sinal é a média de 9 dias da própria linha."],
  [AT.difference, "A barra é a linha menos o sinal."],
  [AT.shrinking, "Barras encolhendo: a queda está perdendo força."],
  [AT.day10, `Dia ${BUY}: a barra passou de zero. É a hora de comprar, com a linha ainda negativa.`],
  [B3, "Barra acima de zero: você segura a ação."],
  [AT.sell, `Vendeu depois do topo, de ${displayMoney(close(PEAK))}: as médias chegam atrasadas.`],
  [AT.side, "Agora o preço anda de lado."],
  [AT.sideLag, "A barra passa de zero quando o preço já subiu, e volta quando já caiu."],
  [B5, "Preço com direção: siga as barras. Barras em volta de zero: não confie nelas."],
];

/** O enquadramento em cada instante: os dias, a faixa de preço e a do painel. */
const FRAMING = [
  [0, { x0: 0.4, x1: 12.6, y0: 24.8, y1: 29.6, low: -1.6, high: 0.55 }],
  [B3, { x0: 0.4, x1: 12.6, y0: 24.8, y1: 29.6, low: -1.6, high: 0.55 }],
  [B3 + 1.4, { x0: 0.4, x1: 33.6, y0: 24, y1: 35.5, low: -1.6, high: 1.7 }],
  [AT.side, { x0: 0.4, x1: 33.6, y0: 24, y1: 35.5, low: -1.6, high: 1.7 }],
  [AT.side + 1.4, { x0: SIDE_FROM, x1: LAST + 0.6, y0: 30, y1: 36, low: -0.45, high: 1.35 }],
] as const;

/** O dia até onde o preço, as médias, a linha e o sinal estão desenhados. */
function head(t: number) {
  if (t < B2) return lerp(1, BUY - 1, linear(t, AT.price, 1.6));
  if (t < B3) return BUY - 1 + glide(t, AT.day10, 0.8);
  if (t < AT.side)
    return t < AT.run + 5.5
      ? lerp(BUY, SELL - 2, linear(t, AT.run, 5))
      : lerp(SELL - 2, SELL, linear(t, AT.sell - 1, 1));
  return lerp(SELL, LAST, linear(t, AT.sideRun, 7.5));
}

/** O MACD: a distância entre as médias, o sinal, as barras, um trecho com direção, um de lado e os dois lado a lado. */
export default function MacdIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = MACD_TIMELINE[beat] ?? MACD_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Preço com as médias de 12 e de 26 dias e, embaixo, o MACD com a linha, o sinal e as barras"
    >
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
  const money = moneyAt(closes, t < AT.side ? trend.trades : SIDE, head(t));

  return (
    <g>
      <SceneLegend
        items={[
          { x: 1, label: "preço", width: 2, className: "stroke-muted-foreground/80" },
          { x: 70, label: "média de 12", width: 3, className: "stroke-primary", opacity: settle(t, AT.fast) },
          { x: 180, label: "média de 26", width: 3, className: "stroke-foreground", opacity: settle(t, AT.slow) },
        ]}
      />
      <MoneyReadout
        width={width}
        money={money}
        tone={moneyTone(money)}
        scale={kick(t, AT.buy + 0.6, AT.sell + 0.6, AT.sideResult)}
        opacity={settle(t, AT.buy + 0.6, 0.3) * (1 - settle(t, B5, 0.3))}
      />
    </g>
  );
}

function Story({ t, width, height }: { t: number; width: number; height: number }) {
  const { low, high, ...cam } = trackFrame(t, FRAMING);
  const { price, panel } = floorScales({
    left: 34,
    right: width - 8,
    top: 30,
    bottom: height - 26,
    cam,
    range: [low, high],
  });
  const day = head(t);
  const inSide = t >= AT.side + 0.7;
  const lineDay = t < B2 ? lerp(1, BUY - 1, linear(t, AT.line, 2.4)) : day;
  const signalDay = t < B2 + 3.2 ? lerp(1, BUY - 1, linear(t, AT.signal, 2)) : day;
  const signals = inSide ? SIDE.flatMap((trade) => [trade.buy, trade.sell]) : [TREND.buy, TREND.sell];
  const risen = inSide ? signals.filter((point) => day >= point.day) : [];
  const zones = settle(t, AT.day10 + 0.6);
  const result = settle(t, AT.result) * (1 - settle(t, AT.side, 0.4));

  return (
    <g>
      <PanelZone panel={panel} level={0} side="above" tone="buy" opacity={zones} />
      <PanelZone panel={panel} level={0} side="below" tone="sell" opacity={zones} />
      <ChartGrid scale={price} lastDay={LAST} pills={[]} days={false} />
      <PanelGrid
        panel={panel}
        lastDay={LAST}
        pills={inSide ? [] : [...(t >= AT.buy ? [BUY] : []), ...(t >= AT.sell + 0.6 ? [SELL] : [])]}
        name="MACD"
        levels={[-1, 0, 1]}
      />
      <PlotClip scale={price}>
        <SeriesLine scale={price} values={closes} to={day} width={2} className="stroke-muted-foreground/80" />
        <SeriesLine
          scale={price}
          values={slow}
          to={Math.min(day, lerp(1, BUY - 1, linear(t, AT.slow, 1.2)) + (t >= B2 ? LAST : 0))}
          width={2.6}
          className="stroke-foreground"
        />
        <SeriesLine
          scale={price}
          values={fast}
          to={Math.min(day, lerp(1, BUY - 1, linear(t, AT.fast, 1.2)) + (t >= B2 ? LAST : 0))}
          width={2.6}
          className="stroke-primary"
        />
        {(inSide ? SIDE : t >= B3 ? trend.trades : []).map(({ buy, sell }) =>
          day > buy.day ? (
            <SeriesLine
              key={buy.day}
              scale={price}
              values={closes}
              from={buy.day}
              to={Math.min(day, sell.day)}
              width={4}
              className={sell.price > buy.price ? "stroke-success" : "stroke-destructive"}
            />
          ) : null,
        )}
      </PlotClip>

      <PlotClip scale={panel}>
        <Histogram t={t} panel={panel} day={day} />
        {t >= AT.signal ? (
          <path
            d={linePath(panel, signal, signalDay)}
            className="fill-none stroke-chart-5"
            strokeWidth={2.2}
            strokeDasharray="6 4"
          />
        ) : null}
        {t >= AT.line ? (
          <SeriesLine scale={panel} values={line} to={lineDay} width={2.4} className="stroke-chart-1" />
        ) : null}
      </PlotClip>

      <Distance t={t} price={price} panel={panel} />

      {/* Compra e venda, que sobem do painel até o preço */}
      {!inSide ? (
        <g opacity={1 - settle(t, AT.side, 0.4)}>
          <SignalRise
            price={price}
            panel={panel}
            day={BUY}
            level={at(histogram, BUY)}
            value={TREND.buy.price}
            progress={settle(t, AT.buy, 0.6)}
          />
          <TradeCall
            scale={price}
            signal={TREND.buy}
            side="buy"
            size={overshoot(t, AT.buy + 0.5)}
            dx={lerp(-72, 70, glide(t, B3, 1.4))}
            dy={lerp(-8, 26, glide(t, B3, 1.4))}
          />
          <SignalRise
            price={price}
            panel={panel}
            day={SELL}
            level={at(histogram, SELL)}
            value={TREND.sell.price}
            progress={settle(t, AT.sell, 0.6)}
          />
          <TradeCall scale={price} signal={TREND.sell} side="sell" size={overshoot(t, AT.sell + 0.5)} dy={30} />
          {t >= AT.sell + 0.8 ? (
            <g opacity={settle(t, AT.sell + 0.8)}>
              <circle cx={price.X(PEAK)} cy={price.Y(close(PEAK))} r={4} className="fill-foreground" />
              <Plate x={price.X(PEAK)} y={price.Y(close(PEAK)) - 8}>
                {`topo ${displayMoney(close(PEAK))}`}
              </Plate>
            </g>
          ) : null}
        </g>
      ) : null}
      <StretchResult
        x={price.X(8)}
        y={price.box.top + 30}
        change={trend.change}
        note={`${stake} viram ${displayMoneyWhole(trend.money)}`}
        scale={kick(t, AT.result)}
        opacity={result}
      />

      {/* Compras e vendas do trecho de lado */}
      {inSide ? (
        <>
          {risen.map((point) => (
            <SignalRise
              key={point.day}
              price={price}
              panel={panel}
              day={point.day}
              level={at(histogram, point.day)}
              value={point.price}
              progress={1}
              labelled={false}
            />
          ))}
          {SIDE.map((trade) => (
            <g key={trade.buy.day}>
              {day >= trade.buy.day ? (
                <>
                  <SignalMark scale={price} day={trade.buy.day} value={trade.buy.price} side="buy" />
                  <Plate x={price.X(trade.buy.day)} y={price.Y(trade.buy.price) - 8} tone="ground">
                    {displayNumber(trade.buy.price)}
                  </Plate>
                </>
              ) : null}
              {day >= trade.sell.day ? (
                <>
                  <SignalMark scale={price} day={trade.sell.day} value={trade.sell.price} side="sell" />
                  <Plate x={price.X(trade.sell.day)} y={price.Y(trade.sell.price) + 25} tone="ground">
                    {displayNumber(trade.sell.price)}
                  </Plate>
                  <Plate x={price.X(trade.sell.day)} y={price.Y(trade.sell.price) + 43} tone="dangerSoft">
                    {signedChange(trade.change)}
                  </Plate>
                </>
              ) : null}
            </g>
          ))}
          <StretchResult
            x={price.X((SIDE_FROM + LAST) / 2)}
            y={price.box.top + 16}
            change={side.change}
            note={`de ${stake} para ${displayMoneyWhole(side.money)}`}
            scale={kick(t, AT.sideResult)}
            opacity={settle(t, AT.sideResult, 0.4)}
          />
        </>
      ) : null}

      {/* Legenda do painel */}
      <g>
        {[
          { x: 48, label: "linha", opacity: settle(t, AT.line), className: "stroke-chart-1" },
          { x: 108, label: "sinal", opacity: settle(t, AT.signal), className: "stroke-chart-5" },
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
    </g>
  );
}

/** A linha do sinal, tracejada, até o dia fracionado `to`. */
function linePath({ X, Y }: ChartScale, values: typeof signal, to: number) {
  const days = Array.from({ length: Math.floor(to) }, (_, i) => i + 1);
  if (to % 1) days.push(to);
  return `M${days.map((day) => `${X(day).toFixed(1)},${Y(valueAt(values, day)!).toFixed(1)}`).join("L")}`;
}

/** As barras, da linha menos o sinal, nas cores das velas. */
function Histogram({ t, panel, day }: { t: number; panel: ChartScale; day: number }) {
  if (t < AT.bars) return null;
  const { X, Y } = panel;
  const width = Math.max(3, (X(1) - X(0)) * 0.62);

  return histogram.map((value, i) => {
    const bar = i + 1;
    const grown = bar < BUY ? settle(t, AT.bars + i * 0.25, 0.4) : clamp(day - bar + 1);
    if (grown <= 0) return null;
    const tip = lerp(Y(0), Y(value!), grown);
    return (
      <rect
        key={bar}
        x={X(bar) - width / 2}
        y={Math.min(Y(0), tip)}
        width={width}
        height={Math.max(1, Math.abs(tip - Y(0)))}
        className={value! >= 0 ? "fill-candle-up" : "fill-candle-down"}
        opacity={0.6}
      />
    );
  });
}

/** A conta do começo: a distância entre as médias num dia, que desce ao painel como um ponto, e a da primeira barra acima de zero. */
function Distance({ t, price, panel }: { t: number; price: ChartScale; panel: ChartScale }) {
  const opacity = 1 - settle(t, B2, 0.4);
  const x = price.X(MEASURED);
  const above = price.Y(at(slow, MEASURED));
  const below = price.Y(at(fast, MEASURED));
  const gap = at(line, MEASURED);
  const grown = settle(t, AT.bracket, 0.7);
  const fall = glide(t, AT.drop, 1);
  const sum = settle(t, AT.day10 + 0.8) * (1 - settle(t, B3, 0.4));

  return (
    <>
      {opacity > 0 && grown > 0 ? (
        <g opacity={opacity}>
          <path
            d={`M${x - 6},${above}h12M${x},${above}V${lerp(above, below, grown)}M${x - 6},${lerp(above, below, grown)}h12`}
            className="fill-none stroke-foreground"
            strokeWidth={1.8}
          />
          <Plate x={x + 12} y={(above + below) / 2 + 22} anchor="start" scale={overshoot(t, AT.bracket + 0.5)}>
            {`distância: ${amount(-gap)}`}
          </Plate>
          {fall > 0 ? (
            <>
              <circle cx={x} cy={lerp((above + below) / 2, panel.Y(gap), fall)} r={5} className="fill-chart-1" />
              <Plate
                x={x + 10}
                y={lerp((above + below) / 2, panel.Y(gap), fall) + 20}
                anchor="start"
                opacity={clamp((fall - 0.6) * 2.5)}
              >
                {amount(gap)}
              </Plate>
            </>
          ) : null}
        </g>
      ) : null}
      {sum > 0 ? (
        <g opacity={sum}>
          <Plate x={panel.X(BUY) + 6} y={panel.box.top + 20} anchor="end">
            {`${amount(at(line, BUY))} − (${amount(at(signal, BUY))}) = +${amount(at(histogram, BUY))}`}
          </Plate>
        </g>
      ) : null}
    </>
  );
}

const MARKETS = [
  { title: "Preço com direção", trades: trend.trades, from: 8, cam: { x0: 7, x1: SELL + 1.5, y0: 24.5, y1: 35 } },
  { title: "Preço de lado", trades: SIDE, from: SELL + 1, cam: { x0: SELL + 1, x1: LAST + 0.6, y0: 31, y1: 35 } },
];

const OVERLAY = [
  { values: slow, className: "stroke-foreground" },
  { values: fast, className: "stroke-primary" },
];

function Markets({ t, width, height }: { t: number; width: number; height: number }) {
  return (
    <ClosingMarkets t={t} at={B5} closes={closes} overlay={OVERLAY} markets={MARKETS} width={width} height={height} />
  );
}
