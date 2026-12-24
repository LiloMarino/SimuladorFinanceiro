import { displayMoney, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { PanelGrid, PanelZone, SignalRise } from "../figure/indicator-floors";
import { ClosingMarkets } from "../figure/market-panel";
import { useSceneClock } from "../figure/motion-core";
import { Narrated } from "../figure/narrated";
import { MoneyReadout, SceneLegend } from "../figure/scene-header";
import { glide, kick, lerp, linear, overshoot, settle, trackFrame } from "../figure/scene-math";
import { Plate } from "../figure/shapes";
import { ChartGrid, PlotClip, SeriesLine, StretchResult, TradeCall } from "../figure/signal-chart";
import { floorScales, chartScale } from "../figure/signal-scale";
import { SvgText } from "../figure/svg-text";
import { RSI_TIMELINE } from "../lib/concept-examples";
import { CLOSES, rsiReading, SWINGS } from "../lib/indicator-examples";
import { moneyAt, moneyTone, READING_STAKE } from "../lib/signal-trades";
import type { IllustrationProps } from "../lib/topics";

const { rsi, calc, rule, hold } = rsiReading();
const TRADE = rule.trades[0]!;
const BUY = TRADE.buy.day;
const SELL = TRADE.sell.day;
const TOP = hold.trades[0]!.sell;
const BOTTOM = CLOSES.indexOf(Math.min(...CLOSES)) + 1;
/** O último pregão seguido com o IFR acima de 70 depois da venda. */
const HOT_END = rsi.findIndex((value, i) => i + 1 > SELL && value! <= 70);
/** O começo do gráfico fechado sobre a conta e sobre a regra. */
const CALC_FROM = calc.day - 14;
const RULE_FROM = BUY - 12;

const close = (day: number) => CLOSES[day - 1]!;
const strength = (day: number) => Math.round(rsi[day - 1]!);
const SHARE = calc.gain / (calc.gain + calc.loss);
const MISSED = `${displayNumber((TOP.price / TRADE.sell.price - 1) * 100, 1)}%`;

const [, B2, B3, B4, B5, B6] = RSI_TIMELINE.map((cue) => cue.start) as [number, number, number, number, number, number];

/** Os instantes da cena, em segundos. */
const AT = {
  days: 0.5,
  averages: 5.4,
  weight: 7,
  join: 9,
  result: 10.5,
  swings: B2 + 0.4,
  half: B2 + 4.6,
  run: B3 + 1,
  buy: B3 + 7,
  dip: B4 + 2.2,
  sell: B4 + 7,
  gain: B4 + 8.6,
  onward: B5 + 1.4,
  missed: B5 + 6.6,
  verdict: B5 + 8.4,
};

const LINES: readonly (readonly [number, string])[] = [
  [0, "O IFR separa o que a ação subiu do que ela caiu, nos últimos 14 pregões."],
  [AT.weight, "Os dias recentes pesam mais na média."],
  [AT.result, `De tudo o que ela andou, ${strength(calc.day)}% foi para cima: IFR ${strength(calc.day)}.`],
  [B2, "Passo pequeno ou grande, tanto faz: conta a proporção."],
  [B3, "Abaixo de 30, caiu rápido demais: compra. Acima de 70, subiu rápido demais: venda."],
  [B5, "A ação continuou subindo, com o IFR acima de 70."],
  [AT.verdict, "Acima de 70 não quer dizer que vai cair."],
  [B6, "Preço que vai e volta: o IFR ajuda. Alta forte: ele manda vender cedo."],
];

/** O enquadramento em cada instante. */
const FRAMING = [
  [0, { x0: RULE_FROM - 0.5, x1: 33.6, y0: 23.5, y1: 31.5 }],
  [B4, { x0: RULE_FROM - 0.5, x1: 33.6, y0: 23.5, y1: 31.5 }],
  [B4 + 1.2, { x0: 19.5, x1: 46.6, y0: 23, y1: 34 }],
  [B5, { x0: 19.5, x1: 46.6, y0: 23, y1: 34 }],
  [B5 + 1.2, { x0: 23.5, x1: 62.6, y0: 23, y1: 40.5 }],
] as const;

/** O dia até onde o preço e o IFR estão desenhados. */
function head(t: number) {
  if (t < B4) return lerp(RULE_FROM, BUY, linear(t, AT.run, 4.5));
  if (t < B4 + 2.6) return lerp(BUY, BOTTOM, linear(t, B4 + 0.6, 1.4));
  if (t < B5) return lerp(BOTTOM, SELL, linear(t, B4 + 3, 3.6));
  if (t < B5 + 4.6) return lerp(SELL, TOP.day, linear(t, AT.onward, 3));
  return lerp(TOP.day, 62, linear(t, B5 + 4.8, 1.4));
}

/** O IFR: a conta, a proporção, a regra dos 30 e dos 70, o acerto, o erro e os dois lado a lado. */
export default function RsiIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = RSI_TIMELINE[beat] ?? RSI_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated t={t} lines={LINES} label="Preço da ação e o IFR dela, de 0 a 100, com as linhas de 30 e de 70">
      {(size) => (
        <>
          <Header t={t} width={size.width} />
          {t < B2 ? <Calculation t={t} {...size} /> : null}
          {t >= B2 && t < B3 ? <Swings t={t} {...size} /> : null}
          {t >= B3 && t < B6 + 0.2 ? <Story t={t} {...size} /> : null}
          {t >= B6 + 0.2 ? <Markets t={t} {...size} /> : null}
        </>
      )}
    </Narrated>
  );
}

function Header({ t, width }: { t: number; width: number }) {
  const money = moneyAt(CLOSES, rule.trades, head(t));

  return (
    <g>
      <SceneLegend items={[{ x: 1, label: "preço", width: 2, className: "stroke-muted-foreground/80" }]} />
      <MoneyReadout
        width={width}
        money={money}
        tone={moneyTone(money)}
        scale={kick(t, AT.buy + 0.6, AT.sell + 0.6)}
        opacity={settle(t, AT.buy + 0.6, 0.3) * (1 - settle(t, B6, 0.3))}
      />
    </g>
  );
}

/** A conta: os dias de alta e os de queda, a média de cada lado e as duas juntas numa barra de 0 a 100. */
function Calculation({ t, width, height }: { t: number; width: number; height: number }) {
  const split = 30 + (height - 30) * 0.52;
  const scale = chartScale(
    { left: 34, right: width - 8, top: 30, bottom: split },
    { x0: CALC_FROM - 0.5, x1: calc.day + 0.5, y0: 23.8, y1: 30.8 },
  );
  const days = Array.from({ length: calc.day - CALC_FROM }, (_, i) => CALC_FROM + i + 1);
  const join = glide(t, AT.join, 1);
  const start = 140;
  const unit = (width - start - 66) / calc.loss;
  const full = width - 44;
  const first = split + 46;
  const second = first + 38;
  const middle = first + 14;
  const rows = [
    {
      label: "média das altas",
      value: calc.gain,
      at: AT.averages,
      className: "fill-success",
      y: first,
      x: 22,
      share: SHARE,
    },
    {
      label: "média das quedas",
      value: calc.loss,
      at: AT.averages + 0.6,
      className: "fill-destructive",
      y: second,
      x: 22 + full * SHARE,
      share: 1 - SHARE,
    },
  ];

  return (
    <g>
      <ChartGrid scale={scale} lastDay={calc.day} pills={[]} />
      <SeriesLine
        scale={scale}
        values={CLOSES}
        from={CALC_FROM}
        to={calc.day}
        width={2}
        className="stroke-muted-foreground/40"
      />
      {days.map((day, i) => {
        const drawn = linear(t, AT.days + i * 0.3, 0.3);
        if (drawn <= 0) return null;
        return (
          <line
            key={day}
            x1={scale.X(day - 1)}
            y1={scale.Y(close(day - 1))}
            x2={lerp(scale.X(day - 1), scale.X(day), drawn)}
            y2={lerp(scale.Y(close(day - 1)), scale.Y(close(day)), drawn)}
            className={close(day) > close(day - 1) ? "stroke-success" : "stroke-destructive"}
            strokeWidth={3.4}
            strokeLinecap="round"
          />
        );
      })}

      {/* Médias das altas e das quedas */}
      {rows.map((row) => {
        const grown = settle(t, row.at, 0.6);
        if (grown <= 0) return null;
        const x = lerp(start, row.x, join);
        const y = lerp(row.y, middle, join);
        const length = lerp(row.value * unit * grown, full * row.share, join);
        return (
          <g key={row.label}>
            <rect x={x} y={y} width={length} height={20} rx={3} className={row.className} />
            <g opacity={grown * (1 - settle(t, AT.join, 0.3))}>
              <SvgText kind="label" x={start - 10} y={row.y + 14} textAnchor="end">
                {row.label}
              </SvgText>
              <SvgText kind="value" x={start + row.value * unit + 8} y={row.y + 14}>
                {displayMoney(row.value)}
              </SvgText>
            </g>
          </g>
        );
      })}
      {join >= 1 ? (
        <g opacity={settle(t, AT.join + 1, 0.4)}>
          <SvgText x={22} y={middle + 37} textAnchor="middle">
            0
          </SvgText>
          <SvgText x={22 + full} y={middle + 37} textAnchor="middle">
            100
          </SvgText>
          <SvgText kind="value" x={22 + full * SHARE} y={middle + 37} textAnchor="middle">
            {String(strength(calc.day))}
          </SvgText>
          <Plate x={22 + full * SHARE} y={middle - 8} tone="ink" scale={overshoot(t, AT.result)}>
            {`IFR ${strength(calc.day)}`}
          </Plate>
        </g>
      ) : null}
    </g>
  );
}

/** Duas ações indo e voltando, uma com passo pequeno e outra com passo grande, e o IFR das duas perto do meio. */
function Swings({ t, width, height }: { t: number; width: number; height: number }) {
  const gap = 18;
  const panel = (width - gap) / 2;
  const bottom = 56 + (height - 56) * 0.52;

  return (
    <g opacity={settle(t, B2 + 0.1, 0.4)}>
      {SWINGS.map((swing, i) => {
        const x = i * (panel + gap);
        const scale = chartScale(
          { left: x + 28, right: x + panel - 10, top: 56, bottom },
          { x0: 0.6, x1: swing.closes.length + 0.4, y0: 29.8, y1: 31.2 },
        );
        const bar = { left: x + 14, width: panel - 28, y: bottom + 34 };
        const half = settle(t, AT.half, 0.6);
        return (
          <g key={swing.step}>
            <SvgText kind="strong" x={x + panel / 2} y={42} textAnchor="middle">
              {`passos de ${displayMoney(swing.step)}`}
            </SvgText>
            <ChartGrid scale={scale} lastDay={swing.closes.length} pills={[]} days={false} />
            <SeriesLine
              scale={scale}
              values={swing.closes}
              to={lerp(1, swing.closes.length, linear(t, AT.swings, 3.6))}
              width={2.4}
              className="stroke-muted-foreground"
            />
            <g opacity={half}>
              <rect x={bar.left} y={bar.y} width={bar.width} height={20} rx={3} className="fill-destructive" />
              <rect
                x={bar.left}
                y={bar.y}
                width={(bar.width * swing.rsi) / 100}
                height={20}
                rx={3}
                className="fill-success"
              />
              <SvgText x={bar.left} y={bar.y + 37}>
                0
              </SvgText>
              <SvgText x={bar.left + bar.width} y={bar.y + 37} textAnchor="end">
                100
              </SvgText>
              <Plate x={x + panel / 2} y={bar.y + 58} tone="ink" scale={overshoot(t, AT.half + 0.4)}>
                IFR perto de 50
              </Plate>
            </g>
          </g>
        );
      })}
    </g>
  );
}

/** A regra no preço e no painel: a compra abaixo de 30, a venda acima de 70 e a alta que seguiu sem quem vendeu. */
function Story({ t, width, height }: { t: number; width: number; height: number }) {
  const cam = trackFrame(t, FRAMING);
  const { price, panel } = floorScales({
    left: 34,
    right: width - 8,
    top: 30,
    bottom: height - 26,
    share: 0.6,
    cam,
    range: [0, 100],
  });
  const day = head(t);
  const early = 1 - settle(t, B5, 0.4);
  const bought = t >= AT.buy;
  const sold = t >= AT.sell;
  const dip = settle(t, AT.dip) * early;
  const missed = settle(t, AT.missed, 0.6);
  const bracket = price.X(TOP.day);

  return (
    <g opacity={settle(t, B3 + 0.05, 0.4)}>
      <PanelZone panel={panel} level={30} side="below" tone="buy" />
      <PanelZone panel={panel} level={70} side="above" tone="sell" />
      <ChartGrid scale={price} lastDay={CLOSES.length} pills={[]} days={false} />
      <PanelGrid
        panel={panel}
        lastDay={CLOSES.length}
        pills={[...(bought ? [BUY] : []), ...(sold ? [SELL] : [])]}
        name="IFR"
        levels={[30, 70]}
      />

      <PlotClip scale={price}>
        <SeriesLine scale={price} values={CLOSES} to={day} width={2.2} className="stroke-muted-foreground/80" />
        {day > BUY ? (
          <SeriesLine
            scale={price}
            values={CLOSES}
            from={BUY}
            to={Math.min(day, SELL)}
            width={4}
            className="stroke-success"
          />
        ) : null}
      </PlotClip>
      <PlotClip scale={panel}>
        {day > SELL ? (
          <rect
            x={panel.X(SELL)}
            y={panel.box.top}
            width={panel.X(Math.min(day, HOT_END)) - panel.X(SELL)}
            height={panel.Y(70) - panel.box.top}
            className="fill-destructive"
            opacity={0.18}
          />
        ) : null}
        <SeriesLine scale={panel} values={rsi} to={day} width={2.4} className="stroke-chart-1" />
        {day > SELL ? (
          <SeriesLine
            scale={panel}
            values={rsi}
            from={SELL}
            to={Math.min(day, HOT_END)}
            width={4}
            className="stroke-destructive"
          />
        ) : null}
      </PlotClip>

      {/* Compra e venda, que sobem do painel até o preço */}
      <SignalRise
        price={price}
        panel={panel}
        day={BUY}
        level={rsi[BUY - 1]!}
        value={TRADE.buy.price}
        progress={settle(t, AT.buy, 0.6)}
      />
      <TradeCall
        scale={price}
        signal={TRADE.buy}
        side="buy"
        size={overshoot(t, AT.buy + 0.5)}
        dx={8}
        dy={-40}
        anchor="start"
      />
      {bought ? (
        <Plate
          x={panel.X(BUY) - 8}
          y={panel.Y(rsi[BUY - 1]!) + 18}
          anchor="end"
          scale={overshoot(t, AT.buy)}
          opacity={early}
        >
          {`IFR ${strength(BUY)}`}
        </Plate>
      ) : null}
      {dip > 0 ? (
        <g opacity={dip}>
          <circle cx={price.X(BOTTOM)} cy={price.Y(close(BOTTOM))} r={4} className="fill-foreground" />
          <Plate x={price.X(BOTTOM) + 6} y={price.Y(close(BOTTOM)) + 2} anchor="start">
            ainda caiu um pouco
          </Plate>
        </g>
      ) : null}
      <SignalRise
        price={price}
        panel={panel}
        day={SELL}
        level={rsi[SELL - 1]!}
        value={TRADE.sell.price}
        progress={settle(t, AT.sell, 0.6)}
      />
      <TradeCall
        scale={price}
        signal={TRADE.sell}
        side="sell"
        size={overshoot(t, AT.sell + 0.5)}
        dx={-10}
        dy={-10}
        anchor="end"
      />
      {sold ? (
        <Plate
          x={panel.X(SELL) - 8}
          y={panel.Y(rsi[SELL - 1]!) - 2}
          anchor="end"
          scale={overshoot(t, AT.sell)}
          opacity={early}
        >
          {`IFR ${strength(SELL)}`}
        </Plate>
      ) : null}
      <StretchResult
        x={price.X(27)}
        y={price.box.top + 24}
        change={rule.change}
        note={`${displayMoneyWhole(READING_STAKE)} viram ${displayMoneyWhole(rule.money)}`}
        scale={kick(t, AT.gain)}
        opacity={settle(t, AT.gain) * early}
      />

      {/* O que a ação subiu depois da venda */}
      {missed > 0 ? (
        <g opacity={missed}>
          <line
            x1={price.X(SELL)}
            x2={bracket}
            y1={price.Y(TRADE.sell.price)}
            y2={price.Y(TRADE.sell.price)}
            className="stroke-foreground"
            strokeDasharray="4 3"
          />
          <path
            d={`M${bracket - 6},${price.Y(TRADE.sell.price)}h12M${bracket},${price.Y(TRADE.sell.price)}V${lerp(price.Y(TRADE.sell.price), price.Y(TOP.price), missed)}M${bracket - 6},${lerp(price.Y(TRADE.sell.price), price.Y(TOP.price), missed)}h12`}
            className="fill-none stroke-foreground"
            strokeWidth={1.8}
          />
          <circle cx={bracket} cy={price.Y(TOP.price)} r={4} className="fill-foreground" />
          <Plate x={bracket} y={price.Y(TOP.price) - 10}>
            {displayMoney(TOP.price)}
          </Plate>
          <Plate
            x={bracket - 10}
            y={price.Y((TOP.price + TRADE.sell.price) / 2)}
            anchor="end"
            tone="dangerSoft"
            scale={overshoot(t, AT.missed + 0.4)}
          >
            {`${MISSED} que ficaram na mesa`}
          </Plate>
        </g>
      ) : null}
    </g>
  );
}

const CLOSING_CAM = { x0: RULE_FROM + 8, x1: TOP.day + 1.6, y0: 22, y1: 40.5 };

const MARKETS = [
  { title: "Vendeu quando passou de 70", trades: rule.trades, from: CLOSING_CAM.x0 + 0.6, cam: CLOSING_CAM },
  {
    title: `Segurou até o dia ${TOP.day}`,
    trades: hold.trades,
    from: CLOSING_CAM.x0 + 0.6,
    cam: CLOSING_CAM,
    held: true,
  },
];

function Markets({ t, width, height }: { t: number; width: number; height: number }) {
  return <ClosingMarkets t={t} at={B6} closes={CLOSES} markets={MARKETS} width={width} height={height} />;
}
