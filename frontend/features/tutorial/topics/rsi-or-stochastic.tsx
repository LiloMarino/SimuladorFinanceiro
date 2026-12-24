import { displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { PanelGrid, PanelZone, SignalRise } from "../figure/indicator-floors";
import { ClosingMarkets } from "../figure/market-panel";
import { useSceneClock } from "../figure/motion-core";
import { Narrated } from "../figure/narrated";
import { SceneCandle } from "../figure/scene-chart";
import { kick, overshoot, settle, track, trackFrame } from "../figure/scene-math";
import { Plate, type PlateTone } from "../figure/shapes";
import { ChartGrid, PlotClip, SeriesLine, TradeCall } from "../figure/signal-chart";
import { candleScale, chartScale, signedChange, type Camera, type ChartScale } from "../figure/signal-scale";
import { RSI_OR_STOCHASTIC_TIMELINE } from "../lib/concept-examples";
import { CANDLES, CLOSES, comparisonReading } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";

const { k, rsi, position, strength } = comparisonReading();
const EARLY = position.trades[0]!;
const LATE = strength.trades[0]!;
/** Quantos pregões o estocástico compra antes do IFR, e o quanto o preço cai entre as duas compras. */
const LEAD = LATE.buy.day - EARLY.buy.day;
const FURTHER = Math.round((1 - LATE.buy.price / EARLY.buy.price) * 100);
/** Os três pregões de lado em que os dois são lidos lado a lado. */
const SIDE_DAYS = [66, 67, 68];

const [, B2, B3, B4] = RSI_OR_STOCHASTIC_TIMELINE.map((cue) => cue.start) as [number, number, number, number];

/** Os instantes da cena, em segundos. */
const AT = {
  rsi: 3.8,
  position: 7.5,
  side: B2 + 0.5,
  jump: B2 + 4,
  still: B2 + 8,
  earlyBuy: B3 + 2.1,
  lateBuy: B3 + 4.4,
  warned: B3 + 5,
  earlySell: B3 + 7.4,
  lateSell: B3 + 9.2,
  results: B3 + 10.5,
  same: B4 + 7.4,
};

const LINES: readonly (readonly [number, string])[] = [
  [0, "Os dois vão de 0 a 100, mas respondem a perguntas diferentes."],
  [AT.rsi, "O IFR mede **quanto do caminho foi para cima**."],
  [AT.position, "O estocástico mede **a que altura da faixa o preço fechou**."],
  [AT.jump, "O preço mal se mexeu, e o estocástico pulou."],
  [AT.still, "O IFR quase não saiu do lugar."],
  [B3, ""],
  [AT.warned, `O estocástico avisou ${LEAD} pregões antes, e o preço ainda caiu ${FURTHER}%.`],
  [AT.same, "Os dois leem o mesmo preço: concordarem não são duas provas."],
];

/** O enquadramento dos dois primeiros passos: o trecho de lado, e depois os três pregões de perto. */
const FRAMING = [
  [0, { x0: 52.4, x1: 69.6, y0: 36, y1: 39.2 }],
  [B2, { x0: 52.4, x1: 69.6, y0: 36, y1: 39.2 }],
  [B2 + 1.2, { x0: 62.4, x1: 69.6, y0: 36, y1: 39 }],
] as const;

const SIGNALS_CAM = { x0: 13.4, x1: 46.6, y0: 22.5, y1: 33 };

/** O dia até onde o preço está desenhado no passo das compras. */
const head = (t: number) =>
  track(t, [
    [B3 + 0.6, 14],
    [AT.earlyBuy, EARLY.buy.day],
    [AT.earlyBuy + 1, EARLY.buy.day],
    [AT.lateBuy, LATE.buy.day],
    [AT.lateBuy + 1, LATE.buy.day],
    [AT.earlySell, EARLY.sell.day],
    [AT.earlySell + 0.8, EARLY.sell.day],
    [AT.lateSell, LATE.sell.day],
    [AT.lateSell + 0.8, LATE.sell.day],
    [AT.lateSell + 1.8, 46],
  ]);

/** IFR e estocástico lado a lado: o que cada um mede, três dias de lado e quem avisa primeiro. */
export default function RsiOrStochasticIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = RSI_OR_STOCHASTIC_TIMELINE[beat] ?? RSI_OR_STOCHASTIC_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated t={t} lines={LINES} label="O preço da ação e, embaixo, o IFR e o estocástico dela, cada um de 0 a 100">
      {(size) => (t >= B4 + 0.2 ? <Markets t={t} {...size} /> : <Story t={t} {...size} />)}
    </Narrated>
  );
}

/** As três alturas do desenho: o preço em cima, o IFR no meio e o estocástico embaixo. */
function floors(width: number, height: number, cam: Camera) {
  const top = 16;
  const bottom = height - 26;
  const gap = 24;
  const price = top + (bottom - top) * 0.44;
  const panel = (bottom - price - gap * 2) / 2;
  const scale = (from: number, to: number, range: Camera) =>
    chartScale({ left: 34, right: width - 8, top: from, bottom: to }, range);
  const notes = { ...cam, y0: 0, y1: 100 };

  return {
    price: scale(top, price, cam),
    rsi: scale(price + gap, price + gap + panel, notes),
    position: scale(bottom - panel, bottom, notes),
  };
}

function Story({ t, width, height }: { t: number; width: number; height: number }) {
  const signals = t >= B3;
  const cam = signals ? SIGNALS_CAM : trackFrame(t, FRAMING);
  const { price, rsi: upper, position: lower } = floors(width, height, cam);
  const day = signals ? head(t) : SIDE_DAYS.at(-1)! + 1;
  const panels = [
    { panel: upper, values: rsi, name: "IFR", levels: [30, 70], at: AT.rsi, className: "stroke-chart-1" },
    {
      panel: lower,
      values: k,
      name: "Estocástico",
      levels: [20, 80],
      at: AT.position,
      className: "stroke-chart-5",
    },
  ];
  const calls = [
    {
      trade: EARLY,
      buyAt: AT.earlyBuy,
      sellAt: AT.earlySell,
      values: k,
      panel: lower,
      buy: { dx: 10, dy: -16, anchor: "start" },
      sell: { dx: 4, dy: 30, anchor: "start" },
    },
    {
      trade: LATE,
      buyAt: AT.lateBuy,
      sellAt: AT.lateSell,
      values: rsi,
      panel: upper,
      buy: { dx: -10, dy: 18, anchor: "end" },
      sell: { dx: -10, dy: -4, anchor: "end" },
    },
  ] as const;
  const fired = signals
    ? calls.flatMap(({ trade, buyAt, sellAt }) => [
        ...(t >= buyAt ? [trade.buy.day] : []),
        ...(t >= sellAt ? [trade.sell.day] : []),
      ])
    : [];

  return (
    <g key={signals ? "signals" : "side"} opacity={signals ? settle(t, B3 + 0.05, 0.4) : 1}>
      <ChartGrid scale={price} lastDay={CLOSES.length} pills={[]} days={false} />
      {panels.map((item) => {
        const shown = signals ? 1 : settle(t, item.at, 0.6);
        return shown > 0 ? (
          <g key={item.name} opacity={shown}>
            <PanelZone panel={item.panel} level={item.levels[0]!} side="below" tone="buy" />
            <PanelZone panel={item.panel} level={item.levels[1]!} side="above" tone="sell" />
            <PanelGrid
              panel={item.panel}
              lastDay={CLOSES.length}
              pills={fired}
              name={item.name}
              levels={item.levels}
              days={item.panel === lower}
            />
            <PlotClip scale={item.panel}>
              <SeriesLine scale={item.panel} values={item.values} to={day} width={2.4} className={item.className} />
            </PlotClip>
          </g>
        ) : null;
      })}
      <PlotClip scale={price}>
        {CANDLES.slice(0, Math.floor(day)).map((candle, i) => (
          <SceneCandle
            key={i}
            scale={candleScale(price)}
            at={i + 1}
            candle={[candle.open, candle.high, candle.low, candle.close]}
          />
        ))}
      </PlotClip>

      {signals ? (
        <>
          {calls.map(({ trade, buyAt, sellAt, values, panel, ...plates }) =>
            (["buy", "sell"] as const).map((side) => {
              const at = side === "buy" ? buyAt : sellAt;
              const point = trade[side];
              return (
                <g key={`${side}-${point.day}`}>
                  <SignalRise
                    price={price}
                    panel={panel}
                    day={point.day}
                    level={values[point.day - 1]!}
                    value={point.price}
                    progress={settle(t, at, 0.6)}
                    foot={lower.box.bottom}
                  />
                  <TradeCall scale={price} signal={point} side={side} size={overshoot(t, at + 0.5)} {...plates[side]} />
                </g>
              );
            }),
          )}
          {[
            { text: `estocástico ${signedChange(position.change)}`, tone: "dangerSoft" as PlateTone, y: 2 },
            { text: `IFR ${signedChange(strength.change)}`, tone: "success" as PlateTone, y: 22 },
          ].map((result) => (
            <Plate
              key={result.text}
              x={price.X(24)}
              y={price.box.top + result.y}
              tone={result.tone}
              scale={kick(t, AT.results)}
              opacity={settle(t, AT.results)}
            >
              {result.text}
            </Plate>
          ))}
        </>
      ) : (
        <Readings t={t} price={price} upper={upper} lower={lower} />
      )}
    </g>
  );
}

/** Os três dias de lado, com o preço e a nota de cada um escritos no próprio dia. */
function Readings({ t, price, upper, lower }: { t: number; price: ChartScale; upper: ChartScale; lower: ChartScale }) {
  return SIDE_DAYS.map((day, i) => {
    const at = AT.side + 1 + i * 0.9;
    if (t < at) return null;
    const scale = overshoot(t, at);
    const x = price.X(day);
    return (
      <g key={day}>
        <Plate x={x} y={price.Y(CANDLES[day - 1]!.high) - 6} scale={scale}>
          {displayNumber(CLOSES[day - 1]!)}
        </Plate>
        {[
          { panel: lower, value: k[day - 1]! },
          { panel: upper, value: rsi[day - 1]! },
        ].map(({ panel, value }) => (
          <g key={panel.box.top}>
            <circle cx={x} cy={panel.Y(value)} r={4.5} className="fill-foreground stroke-card" strokeWidth={1.5} />
            <Plate x={x} y={panel.Y(value) - 8} scale={scale}>
              {String(Math.round(value))}
            </Plate>
          </g>
        ))}
      </g>
    );
  });
}

const CLOSING_CAM = { x0: 18, x1: 45, y0: 23, y1: 32 };

const MARKETS = [
  { title: "Estocástico", trades: position.trades, from: EARLY.buy.day - 2, cam: CLOSING_CAM },
  { title: "IFR", trades: strength.trades, from: EARLY.buy.day - 2, cam: CLOSING_CAM },
];

function Markets({ t, width, height }: { t: number; width: number; height: number }) {
  return <ClosingMarkets t={t} at={B4} closes={CLOSES} markets={MARKETS} width={width} height={height} />;
}
