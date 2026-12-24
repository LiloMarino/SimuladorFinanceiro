import { transform } from "motion/react";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { clamp, glide, kick, lerp, linear, overshoot, settle, track } from "../figure/scene-math";
import { Bounce, Plate } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { useElementSize } from "../figure/use-element-size";
import { LONG_PERIOD, READING_AVERAGES_TIMELINE, SHORT_PERIOD } from "../lib/concept-examples";
import { averagesReading, READING_STAKE } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";
import { ChartGrid, DayDrop, PlotClip, SeriesLine, SignalMark, StretchResult } from "./signal-chart";
import { chartScale, inView, signedChange, valueAt, type Camera, type ChartScale } from "./signal-scale";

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

const [, B2, B3, B4, B5] = READING_AVERAGES_TIMELINE.map((cue) => cue.start) as [
  number,
  number,
  number,
  number,
  number,
];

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

function framing(t: number) {
  const at = (key: keyof (typeof FRAMING)[number][1]) =>
    track(
      t,
      FRAMING.map(([time, frame]) => [time, frame[key]] as const),
    );
  return { x0: at("x0"), x1: at("x1"), y0: at("y0"), y1: at("y1"), room: at("room") };
}

/** O dia até onde o preço e as médias estão desenhados. */
function head(t: number) {
  if (t < AT.open) return CALC + glide(t, AT.nextDay, 0.8) + glide(t, AT.crossDay, 0.8);
  if (t < AT.near) return lerp(BUY, SELL - 2, linear(t, AT.run, AT.near - 0.2 - AT.run));
  if (t < AT.side)
    return transform(t, [AT.near + 1.4, AT.sell - 0.9, AT.sell - 0.8, AT.sell], [SELL - 2, SELL - 1, SELL - 1, SELL]);
  return lerp(SELL + 1, LAST, linear(t, AT.sideRun, AT.sideEnd - AT.sideRun));
}

/** O dinheiro no dia fracionado `day`: acompanha o preço com a compra aberta e fica parado depois da venda. */
const moneyAt = (trades: typeof SIDE, day: number) =>
  trades.reduce(
    (money, { buy, sell }) =>
      day <= buy.day ? money : (money * valueAt(closes, Math.min(day, sell.day))!) / buy.price,
    READING_STAKE,
  );

/** O cruzamento das médias: a conta das duas, um trecho com direção, um de lado e os dois lado a lado. */
export default function ReadingAveragesIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = READING_AVERAGES_TIMELINE[beat] ?? READING_AVERAGES_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  const [setBox, size] = useElementSize<HTMLDivElement>();
  const [since, line] = LINES.filter(([at]) => t >= at).at(-1) ?? LINES[0]!;

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2.5 short:gap-2">
      <p
        className="min-h-[42px] shrink-0 text-[15px] leading-[21px] font-semibold text-balance short:min-h-[38px] short:text-sm short:leading-[19px]"
        style={{ opacity: since === 0 ? 1 : settle(t, since, 0.3) }}
      >
        {line}
      </p>
      <div ref={setBox} className="relative min-h-0 flex-1">
        {size.width > 0 ? (
          <svg
            className="absolute inset-0 size-full overflow-visible"
            role="img"
            aria-label={`Gráfico do preço com a média curta, de ${SHORT_PERIOD} dias, a longa, de ${LONG_PERIOD}, e as compras e vendas nos cruzamentos`}
          >
            <Header t={t} width={size.width} />
            {t >= AT.pair ? <Markets t={t} {...size} /> : <Story t={t} {...size} />}
          </svg>
        ) : null}
      </div>
    </div>
  );
}

const KEYS = [
  { x: 1, label: "preço", at: 0, width: 2, className: "stroke-muted-foreground/80" },
  { x: 70, label: `curta, ${SHORT_PERIOD} dias`, at: AT.fast + 1.6, width: 3, className: "stroke-primary" },
  { x: 182, label: `longa, ${LONG_PERIOD} dias`, at: AT.slow + 2, width: 3, className: "stroke-foreground" },
];

/** A legenda das linhas e o dinheiro de quem segue a regra. */
function Header({ t, width }: { t: number; width: number }) {
  const opacity = settle(t, AT.buy + 0.3, 0.3) * (1 - settle(t, B5, 0.3));
  const day = head(t);
  const money = moneyAt(t < AT.side ? trend.trades : SIDE, day);
  const losing = t >= AT.side && t < B5 && money < READING_STAKE - 0.5;
  const winning = t < AT.side && money > READING_STAKE + 0.5;

  return (
    <g>
      {KEYS.map((key) => (
        <g key={key.label} opacity={key.at ? settle(t, key.at) : 1}>
          <line x1={key.x} x2={key.x + 16} y1={9} y2={9} className={key.className} strokeWidth={key.width} />
          <SvgText kind="label" x={key.x + 22} y={13}>
            {key.label}
          </SvgText>
        </g>
      ))}
      {opacity > 0 ? (
        <g opacity={opacity}>
          <SvgText kind="label" x={width - 92} y={13} textAnchor="end">
            seu dinheiro
          </SvgText>
          <Bounce
            x={width - 1}
            y={14}
            anchor="end"
            scale={kick(t, AT.buy + 0.3, AT.sell, AT.result)}
            className={losing ? "fill-destructive text-[15px]" : winning ? "fill-success text-[15px]" : "text-[15px]"}
          >
            {displayMoneyWhole(money)}
          </Bounce>
        </g>
      ) : null}
    </g>
  );
}

/** O gráfico único, com a câmera: a conta das médias, o trecho com direção e o de lado. */
function Story({ t, width, height }: { t: number; width: number; height: number }) {
  const { room, ...cam } = framing(t);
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

const MARKETS: readonly { title: string; trades: typeof SIDE; from: number; cam: Camera }[] = [
  { title: "Preço com direção", trades: trend.trades, from: 8, cam: { x0: 6, x1: SELL + 1, y0: 22, y1: 39.5 } },
  { title: "Preço de lado", trades: SIDE, from: SELL + 1, cam: { x0: SELL + 0.4, x1: LAST + 0.6, y0: 36, y1: 38.4 } },
];

/** O fecho: os dois mercados andam ao mesmo tempo, com o mesmo dinheiro na largada. */
function Markets({ t, width, height }: { t: number; width: number; height: number }) {
  const gap = 18;
  const panel = (width - gap) / 2;
  const progress = clamp((t - B5 - 1) / 6.2);

  return (
    <g opacity={settle(t, AT.pair, 0.6)}>
      {MARKETS.map((market, i) => (
        <Market
          key={market.title}
          {...market}
          t={t}
          progress={progress}
          x={i * (panel + gap)}
          width={panel}
          height={height}
        />
      ))}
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

function Market({
  title,
  trades,
  from,
  cam,
  t,
  progress,
  x,
  width,
  height,
}: (typeof MARKETS)[number] & { t: number; progress: number; x: number; width: number; height: number }) {
  const day = lerp(from, trades.at(-1)!.sell.day, progress);
  const scale = chartScale({ left: x + 28, right: x + width - 10, top: 124, bottom: height - 84 }, cam);
  const money = moneyAt(trades, day);
  const up = money >= READING_STAKE;
  const ended = progress >= 1;
  const tone = Math.abs(money - READING_STAKE) < 0.5 ? "" : up ? "fill-success" : "fill-destructive";
  const bought = trades.filter((trade) => day >= trade.buy.day).length;
  const compact = trades.length > 1;

  return (
    <g>
      <rect
        x={x + 0.5}
        y={30.5}
        width={width - 1}
        height={height - 87}
        rx={10}
        className={cn("fill-card", !ended ? "stroke-border" : up ? "stroke-success/30" : "stroke-destructive/30")}
      />
      <SvgText kind="label" className="fill-foreground" x={x + 12} y={51}>
        {title}
      </SvgText>
      <SvgText kind="label" x={x + width - 12} y={51} textAnchor="end">
        {`${bought} ${bought === 1 ? "compra" : "compras"}`}
      </SvgText>
      <Bounce x={x + 12} y={78} anchor="start" kind="total" scale={kick(t, B5 + 7.2)} className={tone}>
        {displayMoneyWhole(money)}
      </Bounce>
      {ended ? (
        <Bounce x={x + width - 12} y={78} anchor="end" kind="total" scale={kick(t, B5 + 7.2)} className={tone}>
          {signedChange(money / READING_STAKE - 1)}
        </Bounce>
      ) : null}
      <ChartGrid
        scale={scale}
        lastDay={LAST}
        pills={trades.flatMap((trade) => [trade.buy.day, trade.sell.day]).filter((signal) => day >= signal)}
        compact={compact}
      />
      <PlotClip scale={scale}>
        <SeriesLine scale={scale} values={closes} to={day} width={2} className="stroke-muted-foreground/80" />
        <SeriesLine scale={scale} values={long} from={LONG_PERIOD} to={day} width={2} className="stroke-foreground" />
        <SeriesLine scale={scale} values={short} from={SHORT_PERIOD} to={day} width={2} className="stroke-primary" />
        {trades.map(({ buy, sell }) =>
          day > buy.day ? (
            <SeriesLine
              key={buy.day}
              scale={scale}
              values={closes}
              from={buy.day}
              to={Math.min(day, sell.day)}
              width={3.4}
              className={up && !compact ? "stroke-success" : "stroke-destructive"}
            />
          ) : null,
        )}
      </PlotClip>
      {trades.flatMap((trade) =>
        (["buy", "sell"] as const).map((signal) => {
          const { day: signalDay, price } = trade[signal];
          return day >= signalDay ? (
            <g key={signalDay}>
              <DayDrop scale={scale} day={signalDay} value={price} compact={compact} />
              <SignalMark scale={scale} day={signalDay} value={price} side={signal} size={compact ? 5.5 / 8 : 1} />
            </g>
          ) : null;
        }),
      )}
    </g>
  );
}
