import { transform } from "motion/react";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated } from "../figure/narrated";
import { ClosingMarkets } from "../figure/market-panel";
import { MoneyReadout, SceneLegend } from "../figure/scene-header";
import { clamp, glide, kick, lerp, linear, overshoot, settle, trackFrame } from "../figure/scene-math";
import { Bounce, Plate } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { LONG_PERIOD, MOVING_AVERAGES_TIMELINE, SHORT_PERIOD } from "../lib/concept-examples";
import { averagesReading } from "../lib/indicator-examples";
import { moneyAt, READING_STAKE } from "../lib/signal-trades";
import type { IllustrationProps } from "../lib/topics";
import { ChartGrid, DayDrop, PlotClip, SeriesLine, SignalMark, StretchResult } from "../figure/signal-chart";
import { chartScale, inView, signedChange, valueAt, type ChartScale } from "../figure/signal-scale";

const { closes, short, long, trend, side } = averagesReading();
const TREND = trend.trades[0]!;
const SIDE = side.trades;
const BUY = TREND.buy.day;
const SELL = TREND.sell.day;
const SIDE_FIRST = SIDE[0]!.buy.day;
const SIDE_DAYS = SIDE.flatMap((trade) => [trade.buy.day, trade.sell.day]);
const LAST = closes.length;
/** O dia em que a cena começa, com as contas à vista, dois antes da compra. */
const CALC = BUY - 2;

const close = (day: number) => closes[day - 1]!;

const [, B2, B3, B4, B5] = MOVING_AVERAGES_TIMELINE.map((cue) => cue.start) as [number, number, number, number, number];

/** Os instantes da cena, em segundos. */
const AT = {
  fast: 2.4,
  slow: 6.4,
  lines: 10.6,
  nextDay: B2 + 0.4,
  crossDay: B2 + 4.4,
  buy: B2 + 6,
  open: B3,
  run: B3 + 1.6,
  near: B3 + 7.8,
  sell: B3 + 11.2,
  back: B3 + 12.8,
  result: B3 + 14,
  side: B4,
  sideRun: B4 + 1.6,
  sideEnd: B4 + 13.2,
  sideResult: B4 + 13.6,
  pair: B5 + 0.2,
};

const stake = displayMoneyWhole(READING_STAKE);

const LINES: readonly (readonly [number, string])[] = [
  [0, "Cada ponto é o fechamento de um dia."],
  [AT.fast, `Some os ${SHORT_PERIOD} últimos fechamentos e divida por ${SHORT_PERIOD}: é a média curta.`],
  [AT.slow, `Com os ${LONG_PERIOD} últimos, dividindo por ${LONG_PERIOD}, é a média longa.`],
  [AT.lines, "Com um ponto por dia, cada média vira uma linha."],
  [AT.nextDay, `Dia ${CALC + 1}: entra o preço novo e sai o mais velho. A curta continua embaixo da longa.`],
  [AT.crossDay, `Dia ${BUY}: a curta passa para cima da longa. É a hora de comprar.`],
  [AT.open, "Enquanto a curta está em cima, você segura a ação."],
  [AT.near, `Dia ${SELL}: a curta passa para baixo da longa. É a hora de vender.`],
  [AT.back, "O preço tinha direção, e a regra acompanhou quase toda a subida."],
  [AT.side, "Agora o preço anda de lado. A regra é a mesma."],
  [AT.sideRun + 2.4, "As médias se cruzam todo dia, por centavos. Você compra no alto e vende embaixo."],
  [AT.sideResult, "Cinco compras, cinco vendas, cinco perdas."],
  [B5, `A mesma regra, com ${stake} em cada mercado.`],
  [B5 + 8.6, "Preço com direção: siga o cruzamento. Médias se cruzando todo dia: não confie nele."],
];

const FILTER = [
  "Há quem use uma terceira média, bem longa: só compra com o preço acima dela.",
  "Evita comprar no meio de uma queda, mas não resolve o preço de lado.",
];

/** O enquadramento em cada instante; `room` é o espaço embaixo do eixo, onde as somas moram. */
const FRAMING = [
  [0, { x0: CALC - LONG_PERIOD + 0.4, x1: CALC + 5, y0: 24, y1: 26.7, room: 128 }],
  [AT.open, { x0: CALC - LONG_PERIOD + 0.4, x1: CALC + 5, y0: 24, y1: 26.7, room: 128 }],
  [AT.open + 1.5, { x0: 1, x1: SELL + 3, y0: 22, y1: 41, room: 0 }],
  [AT.near, { x0: 1, x1: SELL + 3, y0: 22, y1: 41, room: 0 }],
  [AT.near + 1.3, { x0: SELL - 5.5, x1: SELL + 2, y0: 36.7, y1: 39.2, room: 0 }],
  [AT.back, { x0: SELL - 5.5, x1: SELL + 2, y0: 36.7, y1: 39.2, room: 0 }],
  [AT.back + 1.2, { x0: 1, x1: SELL + 3, y0: 22, y1: 41, room: 0 }],
  [AT.side, { x0: 1, x1: SELL + 3, y0: 22, y1: 41, room: 0 }],
  [AT.side + 1.4, { x0: SIDE_FIRST - 2.4, x1: LAST + 0.6, y0: 36.2, y1: 38.8, room: 0 }],
] as const;

/** O dia até onde o preço e as médias estão desenhados. */
function head(t: number) {
  if (t < AT.open) return CALC + glide(t, AT.nextDay, 0.8) + glide(t, AT.crossDay, 0.8);
  if (t < AT.near) return lerp(BUY, SELL - 2, linear(t, AT.run, AT.near - 0.2 - AT.run));
  if (t < AT.side)
    return transform(t, [AT.near + 1.4, AT.sell - 0.9, AT.sell - 0.8, AT.sell], [SELL - 2, SELL - 1, SELL - 1, SELL]);
  return lerp(SELL + 1, LAST, linear(t, AT.sideRun, AT.sideEnd - AT.sideRun));
}

/** O cruzamento das médias: a conta das duas, um trecho com direção, um de lado e os dois lado a lado. */
export default function MovingAveragesIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = MOVING_AVERAGES_TIMELINE[beat] ?? MOVING_AVERAGES_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated
      t={t}
      lines={LINES}
      label={`Gráfico do preço com a média curta, de ${SHORT_PERIOD} dias, a longa, de ${LONG_PERIOD}, e as compras e vendas nos cruzamentos`}
    >
      {(size) => (
        <>
          <Header t={t} width={size.width} />
          {t >= AT.pair ? <Markets t={t} {...size} /> : <Story t={t} {...size} />}
        </>
      )}
    </Narrated>
  );
}

const KEYS = [
  { x: 1, label: "preço", at: 0, width: 2, className: "stroke-muted-foreground/80" },
  { x: 70, label: `curta, ${SHORT_PERIOD} dias`, at: AT.fast + 1.6, width: 3, className: "stroke-primary" },
  { x: 182, label: `longa, ${LONG_PERIOD} dias`, at: AT.slow + 2, width: 3, className: "stroke-foreground" },
];

/** A legenda das linhas e o dinheiro de quem segue a regra. */
function Header({ t, width }: { t: number; width: number }) {
  const day = head(t);
  const money = moneyAt(closes, t < AT.side ? trend.trades : SIDE, day);
  const losing = t >= AT.side && t < B5 && money < READING_STAKE - 0.5;
  const winning = t < AT.side && money > READING_STAKE + 0.5;

  return (
    <g>
      <SceneLegend items={KEYS.map((key) => ({ ...key, opacity: key.at ? settle(t, key.at) : 1 }))} />
      <MoneyReadout
        width={width}
        money={money}
        tone={losing ? "fill-destructive" : winning ? "fill-success" : ""}
        scale={kick(t, AT.buy + 0.3, AT.sell, AT.result)}
        opacity={settle(t, AT.buy + 0.3, 0.3) * (1 - settle(t, B5, 0.3))}
      />
    </g>
  );
}

/** O gráfico único, com a câmera: a conta das médias, o trecho com direção e o de lado. */
function Story({ t, width, height }: { t: number; width: number; height: number }) {
  const { room, ...cam } = trackFrame(t, FRAMING);
  const scale = chartScale({ left: 30, right: width - 8, top: 44, bottom: height - 26 - room }, cam);
  const { X, Y, box } = scale;
  const day = head(t);
  const buyIn = overshoot(t, AT.buy);
  const sellIn = overshoot(t, AT.sell);
  const inSide = t >= AT.side + 0.7;
  const today =
    t > AT.fast && t < AT.nextDay + 0.4 ? CALC : t > AT.nextDay + 0.8 && t < AT.crossDay + 0.4 ? CALC + 1 : undefined;
  const pills = [
    ...(buyIn > 0 ? [BUY] : []),
    ...(t >= AT.sell ? [SELL] : []),
    ...(today ? [today] : []),
    ...(inSide ? SIDE_DAYS.filter((signal) => day >= signal) : []),
  ];
  const result = settle(t, AT.result) * (1 - settle(t, AT.side, 0.4));
  // As duas linhas de médias nascem da esquerda e chegam ao ponto já calculado
  const grown = t < AT.lines + 1.2 ? lerp(LONG_PERIOD, CALC, linear(t, AT.lines, 1.2)) : day;
  const bought = [...(t >= AT.open ? trend.trades : []), ...(t >= AT.side ? SIDE : [])];

  return (
    <g>
      <ChartGrid scale={scale} lastDay={LAST} pills={pills} />
      <PlotClip scale={scale}>
        {result > 0 ? (
          <rect
            x={X(BUY)}
            y={box.top - 6}
            width={X(SELL) - X(BUY)}
            height={box.bottom - box.top + 6}
            className="fill-success-soft"
            opacity={result}
          />
        ) : null}
        <SeriesLine
          scale={scale}
          values={closes}
          to={t < AT.nextDay ? lerp(6, CALC, linear(t, 0.2, 1.6)) : day}
          width={2}
          className="stroke-muted-foreground/80"
        />
        {t >= AT.lines ? (
          <>
            <SeriesLine
              scale={scale}
              values={long}
              from={LONG_PERIOD}
              to={grown}
              width={2.6}
              className="stroke-foreground"
            />
            <SeriesLine
              scale={scale}
              values={short}
              from={SHORT_PERIOD}
              to={grown}
              width={2.6}
              className="stroke-primary"
            />
          </>
        ) : null}
        {bought.map(({ buy, sell }) =>
          day > buy.day ? (
            <SeriesLine
              key={buy.day}
              scale={scale}
              values={closes}
              from={buy.day}
              to={Math.min(day, sell.day)}
              width={4}
              className={cn("opacity-90", sell.price > buy.price ? "stroke-success" : "stroke-destructive")}
            />
          ) : null,
        )}
      </PlotClip>

      {today ? <DayDrop scale={scale} day={today} value={close(today)} /> : null}
      <Opening t={t} scale={scale} day={day} />

      {/* Compra e venda do trecho com direção */}
      {!inSide ? (
        <g opacity={1 - settle(t, AT.side)}>
          {[
            { signal: TREND.buy, side: "buy" as const, size: buyIn, drop: settle(t, AT.buy + 0.2) },
            { signal: TREND.sell, side: "sell" as const, size: sellIn, drop: settle(t, AT.sell + 0.2) },
          ].map((mark) => {
            const { day: signalDay, price } = mark.signal;
            if (mark.size <= 0 || !inView(scale, signalDay, price)) return null;
            const slim = cam.x1 - cam.x0 > 20;
            const buy = mark.side === "buy";
            const place = buy
              ? slim
                ? { x: X(signalDay) + 9, y: box.bottom - 12, anchor: "start" as const }
                : { x: X(signalDay) + 16, y: Y(price) - 12, anchor: "start" as const }
              : slim
                ? { x: X(signalDay) - 14, y: Y(price) - 14, anchor: "end" as const }
                : { x: X(signalDay) + 2, y: Y(price) + 32, anchor: "middle" as const };
            return (
              <g key={mark.side}>
                <DayDrop scale={scale} day={signalDay} value={price} progress={mark.drop} />
                <SignalMark scale={scale} day={signalDay} value={price} side={mark.side} size={mark.size} />
                <Plate {...place} scale={clamp(mark.size, 0, 1.1)} stroke="stroke-foreground">
                  {`${buy ? "compra" : "venda"} ${displayMoney(price)}`}
                </Plate>
              </g>
            );
          })}
        </g>
      ) : null}
      <StretchResult
        x={X(SELL - 20)}
        y={box.top + 24}
        change={trend.change}
        note={`${stake} × ${displayNumber(TREND.sell.price)} ÷ ${displayNumber(TREND.buy.price)} = ${displayMoneyWhole(trend.money)}`}
        scale={kick(t, AT.result)}
        opacity={result}
      />

      {/* Compras e vendas do trecho de lado */}
      {inSide ? (
        <>
          {SIDE.map((trade) => (
            <g key={trade.buy.day}>
              {day >= trade.buy.day ? (
                <>
                  <DayDrop scale={scale} day={trade.buy.day} value={trade.buy.price} />
                  <SignalMark scale={scale} day={trade.buy.day} value={trade.buy.price} side="buy" />
                  <SvgText kind="value" halo x={X(trade.buy.day)} y={Y(trade.buy.price) - 14} textAnchor="middle">
                    {displayNumber(trade.buy.price)}
                  </SvgText>
                </>
              ) : null}
              {day >= trade.sell.day ? (
                <>
                  <DayDrop scale={scale} day={trade.sell.day} value={trade.sell.price} />
                  <SignalMark scale={scale} day={trade.sell.day} value={trade.sell.price} side="sell" />
                  <Plate x={X(trade.sell.day)} y={Y(trade.sell.price) + 25} tone="ground">
                    {displayNumber(trade.sell.price)}
                  </Plate>
                  <Plate x={X(trade.sell.day)} y={Y(trade.sell.price) + 43} tone="dangerSoft">
                    {signedChange(trade.change)}
                  </Plate>
                </>
              ) : null}
            </g>
          ))}
          <StretchResult
            x={X((SIDE_FIRST + LAST) / 2)}
            y={box.top + 8}
            change={side.change}
            note={`de ${stake} para ${displayMoneyWhole(side.money)}`}
            scale={kick(t, AT.sideResult)}
            opacity={settle(t, AT.sideResult, 0.4)}
          />
        </>
      ) : null}

      <Sums t={t} scale={scale} base={box.bottom + 4} />
    </g>
  );
}

/** Os pontos do começo, com o preço de cada dia, o resultado de cada conta subindo ao gráfico e o nome das linhas. */
function Opening({ t, scale, day }: { t: number; scale: ChartScale; day: number }) {
  const opacity = 1 - settle(t, AT.open);
  if (opacity <= 0) return null;
  const { X, Y, box } = scale;
  const rising = [
    { values: long, period: LONG_PERIOD, start: AT.slow, rowY: box.bottom + 112, className: "fill-foreground" },
    { values: short, period: SHORT_PERIOD, start: AT.fast, rowY: box.bottom + 62, className: "fill-primary" },
  ];
  const names = settle(t, AT.lines + 0.6, 0.4) * opacity;

  // Os dois nomes ficam na altura da ponta de cada linha, afastados o bastante para não se tocarem
  const ends = [
    { y: Y(valueAt(short, day)!), label: "curta", className: "fill-primary font-semibold" },
    { y: Y(valueAt(long, day)!), label: "longa", className: "fill-foreground" },
  ].sort((a, b) => a.y - b.y);
  const lower = Math.min(box.bottom - 8, Math.max(ends[1]!.y, ends[0]!.y + 17));
  const heights = [Math.min(ends[0]!.y, lower - 17), lower];

  return (
    <g opacity={opacity}>
      {Array.from({ length: LONG_PERIOD + 2 }, (_, i) => BUY - LONG_PERIOD - 1 + i).map((dot) => {
        const born = dot <= CALC ? 0.2 + ((dot - 6) / 5) * 1.6 : (dot === CALC + 1 ? AT.nextDay : AT.crossDay) + 0.7;
        const size = overshoot(t, born, 0.4);
        if (size <= 0) return null;
        return (
          <g key={dot}>
            <circle
              cx={X(dot)}
              cy={Y(close(dot))}
              r={4 * size}
              className="fill-card stroke-muted-foreground/80"
              strokeWidth={2}
            />
            {dot < BUY || t < AT.buy ? (
              <SvgText
                kind="value"
                halo
                x={X(dot) + (dot < CALC + 1 ? 6 : 0)}
                y={Y(close(dot)) - 10}
                textAnchor="middle"
                opacity={clamp(size)}
              >
                {displayNumber(close(dot))}
              </SvgText>
            ) : null}
          </g>
        );
      })}
      {rising.map((average) => {
        const progress = glide(t, average.start + 0.45 + average.period * 0.22 + 0.7, 0.7);
        if (progress <= 0) return null;
        return (
          <circle
            key={average.period}
            cx={lerp(X(CALC) + 74, X(day), progress)}
            cy={lerp(average.rowY, Y(valueAt(average.values, day)!), progress)}
            r={5.5}
            className={cn("stroke-card", average.className)}
            strokeWidth={1.5}
          />
        );
      })}
      {names > 0
        ? ends.map((end, i) => (
            <SvgText
              key={end.label}
              kind="label"
              halo
              className={end.className}
              x={X(day) + 14}
              y={heights[i]! + 4}
              opacity={names}
            >
              {end.label}
            </SvgText>
          ))
        : null}
    </g>
  );
}

const ROWS = [
  {
    period: SHORT_PERIOD,
    offset: 62,
    start: AT.fast,
    window: "fill-info-soft stroke-primary",
    result: "fill-primary",
    label: `Média curta: soma dos ${SHORT_PERIOD} últimos fechamentos ÷ ${SHORT_PERIOD}`,
  },
  {
    period: LONG_PERIOD,
    offset: 112,
    start: AT.slow,
    window: "fill-card stroke-foreground",
    result: "",
    label: `Média longa: soma dos ${LONG_PERIOD} últimos fechamentos ÷ ${LONG_PERIOD}`,
  },
];

/** A conta embaixo dos dias: cada termo na coluna do seu dia, e a janela anda uma coluna quando o dia vira. */
function Sums({ t, scale, base }: { t: number; scale: ChartScale; base: number }) {
  const opacity = 1 - settle(t, AT.open, 0.4);
  if (opacity <= 0) return null;
  const { X, Y } = scale;
  const end = CALC + glide(t, AT.nextDay, 0.8) + glide(t, AT.crossDay, 0.8);
  const today = Math.round(end);
  const moving = Math.abs(end - today) > 0.02;
  const column = X(1) - X(0);

  return (
    <g opacity={opacity}>
      {ROWS.map(({ period, offset, start, window, result, label }) => {
        if (t < start) return null;
        const y = base + offset;
        const first = end - period + 1;
        const firstDay = CALC - period + 1;
        const ready = start + 0.45 + period * 0.22 + 0.45;
        return (
          <g key={period}>
            <SvgText kind="label" x={X(6.6)} y={y - 17} opacity={settle(t, start, 0.3)}>
              {label}
            </SvgText>
            <rect
              x={X(first) - column / 2 + 2}
              y={y - 11}
              width={column * period - 4}
              height={22}
              rx={6}
              className={window}
              strokeWidth={1.3}
              opacity={settle(t, start + 0.2, 0.4)}
            />
            {Array.from({ length: BUY - firstDay + 1 }, (_, i) => firstDay + i).map((term, i) => {
              const born =
                term > CALC ? (term === CALC + 1 ? AT.nextDay : AT.crossDay) + 0.35 : start + 0.45 + i * 0.22;
              const progress = glide(t, born, 0.55);
              // O termo que a janela deixou para trás se apaga
              const inside = clamp(1 - (first - term) * 1.6) * (term <= end + 0.6 ? 1 : 0);
              if (progress <= 0 || inside <= 0) return null;
              return (
                <g key={term}>
                  <SvgText
                    kind="value"
                    x={X(term)}
                    y={lerp(Y(close(term)), y, progress) + 4}
                    textAnchor="middle"
                    opacity={Math.min(1, progress * 3) * inside}
                  >
                    {displayNumber(close(term))}
                  </SvgText>
                  {term > first + 0.5 ? (
                    <SvgText
                      kind="label"
                      x={X(term - 0.5)}
                      y={y + 4}
                      textAnchor="middle"
                      opacity={clamp((progress - 0.8) * 5) * inside}
                    >
                      +
                    </SvgText>
                  ) : null}
                </g>
              );
            })}
            <g opacity={moving ? 0 : settle(t, ready, 0.3)}>
              <SvgText kind="value" x={X(end + 0.62)} y={y + 4}>
                ÷ {period} =
              </SvgText>
              <Bounce
                x={X(end + 0.62) + 40}
                y={y + 4}
                anchor="start"
                scale={kick(t, ready, AT.nextDay + 0.8, AT.crossDay + 0.8)}
                className={result}
              >
                {displayNumber((period === SHORT_PERIOD ? short : long)[today - 1]!)}
              </Bounce>
            </g>
          </g>
        );
      })}
    </g>
  );
}

const MARKETS = [
  { title: "Preço com direção", trades: trend.trades, from: 8, cam: { x0: 6, x1: SELL + 1, y0: 22, y1: 39.5 } },
  { title: "Preço de lado", trades: SIDE, from: SELL + 1, cam: { x0: SELL + 0.4, x1: LAST + 0.6, y0: 36, y1: 38.4 } },
];

const OVERLAY = [
  { values: long, from: LONG_PERIOD, className: "stroke-foreground" },
  { values: short, from: SHORT_PERIOD, className: "stroke-primary" },
];

/** O fecho: os dois mercados lado a lado e a nota da terceira média. */
function Markets({ t, width, height }: { t: number; width: number; height: number }) {
  return (
    <g>
      <ClosingMarkets
        t={t}
        at={B5}
        closes={closes}
        overlay={OVERLAY}
        markets={MARKETS}
        width={width}
        height={height}
        foot={57}
      />
      {/* A terceira média */}
      <g opacity={settle(t, B5 + 10.4)}>
        {FILTER.map((text, i) => (
          <SvgText key={text} kind="label" halo x={width / 2} y={height - 30 + i * 17} textAnchor="middle">
            {text}
          </SvgText>
        ))}
      </g>
    </g>
  );
}
