import { easeInOut } from "motion/react";
import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated } from "../figure/narrated";
import { SceneCandle, ScenePill } from "../figure/scene-chart";
import { clamp, during, glide, kick, lerp, overshoot, settle } from "../figure/scene-math";
import { Plate } from "../figure/shapes";
import { PlotClip, SignalMark } from "../figure/signal-chart";
import { floorScales, candleScale, signedChange, type ChartScale } from "../figure/signal-scale";
import { SvgText } from "../figure/svg-text";
import { OBV_TIMELINE } from "../lib/concept-examples";
import { OBV_LOOKBACK, obvReading } from "../lib/indicator-examples";
import { READING_STAKE, type Trade } from "../lib/signal-trades";
import type { IllustrationProps } from "../lib/topics";

const { candles, closes, balance, trend, side } = obvReading();
const TREND = trend.trades[0]!;
const SIDE = side.trades;
const LAST = candles.length;
/** Os primeiros dias, somados um a um. */
const COUNTED = TREND.buy.day;
/** O dia do volume fora do normal, o que mais negocia. */
const SPIKE = candles.findIndex((candle) => candle.volume === Math.max(...candles.map((c) => c.volume))) + 1;

const candle = (day: number) => candles[day - 1]!;
const total = (day: number) => balance[day - 1]!;
const rose = (day: number) => day > 1 && closes[day - 1]! >= closes[day - 2]!;
/** Para que lado o saldo aponta: acima ou abaixo de `OBV_LOOKBACK` pregões atrás. */
const vote = (day: number) => (day > OBV_LOOKBACK ? Math.sign(total(day) - total(day - OBV_LOOKBACK)) : 0);
const millions = (value: number) => `${Math.abs(value).toLocaleString("pt-BR", { maximumFractionDigits: 1 })} mi`;

/** Os instantes da cena, em segundos. */
const AT = {
  born: 0.3,
  first: 3,
  adds: [3, 7, 10.4, 13, 15.6],
  ref: 19.6,
  buy: 24,
  out: 28,
  run: 29,
  runFor: 8,
  crowd: 33,
  run2: 37.4,
  run2For: 3.4,
  sell: 41,
  gain: 43,
  side: 47.4,
  days: 48.8,
  daysFor: 2,
  sideSaid: 51.4,
  spike: 55.6,
  hold: 60,
  holdFor: 4,
  out2: 64.8,
  tail: 68.4,
  tailFor: 1.4,
  loss: 70.6,
  end: 74.4,
  tip: 78.4,
};

const price = (day: number) => displayMoney(closes[day - 1]!);
const count = SIDE.length === 3 ? "Três" : String(SIDE.length);

const LINES: readonly (readonly [number, string])[] = [
  [0, "O OBV é um saldo de volume. Aqui, ele começa em **zero**."],
  [AT.adds[0]!, `A ação **caiu**: as ${candle(2).volume} milhões de ações negociadas no dia **saem** do saldo.`],
  [AT.adds[1]!, `**Subiu**: as ${candle(3).volume} milhões do dia **entram**.`],
  [AT.adds[2]!, `Subiu de novo: entram mais ${candle(4).volume}.`],
  [AT.adds[3]!, `Caiu: saem ${candle(5).volume}.`],
  [AT.adds[4]!, `Subiu: entram ${candle(6).volume}. O saldo está em **${total(COUNTED)} milhões**.`],
  [AT.ref, `O número em si não importa. Importa se ele está **acima ou abaixo de ${OBV_LOOKBACK} pregões atrás**.`],
  [AT.buy, `Está acima: **compra**, a ${price(TREND.buy.day)}.`],
  [AT.out, "O preço sobe, e o volume cresce nos dias de alta."],
  [AT.crowd, "Tem gente comprando junto: o saldo **confirma** a subida."],
  [AT.run2, "O preço para de subir, e o saldo para junto."],
  [AT.sell, `Ficou abaixo de ${OBV_LOOKBACK} pregões atrás: **venda**, a ${price(TREND.sell.day)}.`],
  [AT.gain, `Uma compra e uma venda: **${signedChange(trend.change)}**.`],
  [AT.side, "Agora o preço anda **de lado**: sobe num dia e cai no outro."],
  [
    AT.sideSaid,
    `Compra a ${price(SIDE[0]!.buy.day)}, venda a ${price(SIDE[0]!.sell.day)}: **${signedChange(SIDE[0]!.change)}**.`,
  ],
  [
    AT.spike,
    `No dia ${SPIKE}, **${candle(SPIKE).volume} milhões** de ações, quase 4 vezes o normal. O saldo salta e dá **compra**.`,
  ],
  [AT.hold, `Esse dia sozinho segura o saldo no alto por **${OBV_LOOKBACK} pregões**, e o preço não sai do lugar.`],
  [
    AT.out2,
    `Quando ele sai da conta, vem a **venda**, a ${price(SIDE[1]!.sell.day)}: **${signedChange(SIDE[1]!.change)}**.`,
  ],
  [AT.tail, "E mais uma compra e venda sem direção."],
  [AT.loss, `${count} compras e ${count.toLowerCase()} perdas: **${signedChange(side.change)}**.`],
  [AT.end, "A mesma regra: com direção, ganhou. De lado, perdeu."],
  [AT.tip, "Confie no saldo quando ele **anda junto com o preço**, e não por causa de um dia só."],
];

/** Os três enquadramentos: a conta nos primeiros dias, o gráfico inteiro e, de perto, o trecho de lado. */
const SHOTS = {
  near: {
    from: 0,
    n: COUNTED,
    price: [23.4, 26.9],
    saldo: [-18, 30],
    ticks: [
      [24, 26],
      [0, 20],
    ],
  },
  all: {
    from: 0,
    n: LAST,
    price: [22.4, 39.9],
    saldo: [-20, 405],
    ticks: [
      [25, 30, 35],
      [0, 150, 300],
    ],
  },
  side: {
    from: 26,
    n: LAST - 26,
    price: [34.4, 39.8],
    saldo: [312, 392],
    ticks: [
      [36, 38],
      [320, 350, 380],
    ],
  },
} as const;

type Shot = (typeof SHOTS)[keyof typeof SHOTS];
type Floors = ReturnType<typeof floorScales>;

/** Para onde a câmera está: `away` abre para o gráfico inteiro, e `close` chega perto do trecho de lado. */
function shot(t: number) {
  const away = easeInOut(clamp((t - AT.out) / 1.4));
  const close = easeInOut(clamp((t - AT.side) / 1.2)) * (1 - easeInOut(clamp((t - AT.end) / 1.2)));
  const mix = (read: (s: Shot) => number) =>
    lerp(lerp(read(SHOTS.near), read(SHOTS.all), away), read(SHOTS.side), close);
  const weight = { near: 1 - away, all: away * (1 - close), side: close };
  return { away, close, mix, weight };
}

/** O dia em que a cena está, com a parte do dia que já passou. */
function today(t: number) {
  let day = 1;
  AT.adds.forEach((at, i) => {
    if (t >= at) day = i + 1 + glide(t, at, 0.7);
  });
  const runs = [
    [AT.run, AT.runFor, 6, 27],
    [AT.run2, AT.run2For, 27, 32],
    [AT.days, AT.daysFor, 32, 34],
    [AT.spike, 0.8, 34, SPIKE],
    [AT.hold, AT.holdFor, SPIKE, 39],
    [AT.out2, 0.7, 39, 40],
    [AT.tail, AT.tailFor, 40, LAST],
  ] as const;
  for (const [at, duration, from, to] of runs) if (t >= at) day = lerp(from, to, glide(t, at, duration));
  return day;
}

/** O quanto do volume do dia já entrou no saldo: nos primeiros, a barra leva um tempo até chegar lá. */
const landed = (t: number, day: number) =>
  day === 1 ? 1 : day <= COUNTED ? settle(t, AT.adds[day - 2]! + 1.1, 0.8) : clamp(today(t) - day + 1);
const born = (t: number, day: number) =>
  day === 1 ? settle(t, AT.born) : day <= COUNTED ? settle(t, AT.adds[day - 2]!, 0.6) : clamp(today(t) - day + 1);

/** O saldo de volume em degraus embaixo do preço, com a compra e a venda que ele manda fazer. */
export default function ObvIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = OBV_TIMELINE[beat] ?? OBV_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated t={t} lines={LINES} label="Velas do preço e o saldo de volume em degraus, com as compras e as vendas">
      {(size) => <Stairs t={t} {...size} />}
    </Narrated>
  );
}

function Stairs({ t, width, height }: { t: number; width: number; height: number }) {
  const { mix, weight } = shot(t);
  const from = mix((s) => s.from);
  const floors = floorScales({
    left: 54,
    right: width - 8,
    top: 18,
    bottom: height - 8,
    share: 0.45,
    cam: { x0: from + 0.5, x1: from + 0.5 + mix((s) => s.n), y0: mix((s) => s.price[0]), y1: mix((s) => s.price[1]) },
    range: [mix((s) => s.saldo[0]), mix((s) => s.saldo[1])],
  });
  const { price: top, panel } = floors;
  const frame: ChartScale = { ...top, box: { ...top.box, top: 0, bottom: height } };

  return (
    <g>
      {/* Faixas do lado que o saldo aponta */}
      <PlotClip scale={frame}>
        <Votes t={t} floors={floors} />
      </PlotClip>
      {(Object.keys(SHOTS) as (keyof typeof SHOTS)[]).map((key) => {
        const opacity = clamp(weight[key] * 2 - 1);
        if (opacity <= 0) return null;
        const [prices, totals] = SHOTS[key].ticks;
        return (
          <g key={key} opacity={opacity}>
            <Ticks scale={top} values={prices} label={(value) => `R$ ${value}`} />
            <Ticks scale={panel} values={totals} label={(value) => `${value} mi`} />
          </g>
        );
      })}
      <PlotClip scale={frame}>
        {candles.map((item, i) => (
          <SceneCandle
            key={i}
            scale={candleScale(top)}
            at={i + 1}
            candle={[item.open, item.high, item.low, item.close]}
            maxWidth={30}
            opacity={born(t, i + 1)}
            {...(i === 0 ? { color: "var(--muted-foreground)" } : {})}
          />
        ))}
        <Steps t={t} floors={floors} />
        <References t={t} floors={floors} />
        <TrendMarks t={t} scale={top} />
        <SideMarks t={t} scale={top} />
        <ScenePill
          x={top.X(SPIKE) - (top.X(1) - top.X(0)) * 0.7}
          y={panel.Y(total(SPIKE)) + 10}
          tone="dark"
          anchor="end"
          size={12}
          scale={overshoot(t, AT.spike + 0.6)}
          opacity={1 - settle(t, AT.end, 0.4)}
        >
          {`dia ${SPIKE}: ${millions(candle(SPIKE).volume)}`}
        </ScenePill>
      </PlotClip>
      <Results t={t} scale={top} />
      {/* Nomes dos andares */}
      <SvgText kind="note" halo className="font-semibold" x={top.box.left + 2} y={top.box.top - 6}>
        Preço
      </SvgText>
      <SvgText kind="note" halo className="font-semibold" x={panel.box.left + 2} y={panel.box.top - 7}>
        OBV: o volume de cada dia, somado ou tirado
      </SvgText>
    </g>
  );
}

function Ticks({
  scale: { box, Y },
  values,
  label,
}: {
  scale: ChartScale;
  values: readonly number[];
  label: (value: number) => string;
}) {
  return values.map((value) => (
    <g key={value}>
      <line x1={box.left} x2={box.right} y1={Y(value)} y2={Y(value)} className="stroke-border" />
      <SvgText x={box.left - 6} y={Y(value) + 4} textAnchor="end">
        {label(value)}
      </SvgText>
    </g>
  ));
}

function Votes({ t, floors: { panel } }: { t: number; floors: Floors }) {
  const slot = panel.X(1) - panel.X(0);

  return candles.map((_, i) => {
    const day = i + 1;
    const shown = day <= COUNTED ? settle(t, AT.buy) * (day === COUNTED ? 1 : 0) : clamp(today(t) - day + 1);
    if (shown <= 0 || !vote(day)) return null;
    return (
      <rect
        key={day}
        x={panel.X(day) - slot / 2}
        y={panel.box.top}
        width={slot + 0.3}
        height={panel.box.bottom - panel.box.top}
        className={vote(day) > 0 ? "fill-success-soft" : "fill-destructive-soft"}
        opacity={shown}
      />
    );
  });
}

/** O saldo: cada barra de volume começa onde a anterior parou, para cima na alta e para baixo na queda. */
function Steps({ t, floors: { panel } }: { t: number; floors: Floors }) {
  const { X, Y } = panel;
  const { away, close } = shot(t);
  const slot = X(1) - X(0);
  const bar = lerp(Math.min(44, slot * 0.62), slot * lerp(0.8, 0.66, close), away);
  const near = 1 - settle(t, AT.out, 0.6);
  const grownAt = (day: number) => (day === 1 ? settle(t, AT.born) : landed(t, day));
  // O topo da barra do dia; o dia 1 é o zero do saldo
  const tip = (day: number) => (day === 1 ? Y(0) : lerp(Y(total(day - 1)), Y(total(day)), grownAt(day)));
  const newest = candles.reduce((found, _, i) => (grownAt(i + 1) > 0 ? i + 1 : found), 1);
  const steps = candles.map((item, i) => {
    const day = i + 1;
    const grown = grownAt(day);
    if (grown <= 0) return null;
    if (day === 1)
      return (
        <line
          key={day}
          x1={X(1) - bar / 2}
          x2={X(1) + bar / 2}
          y1={Y(0)}
          y2={Y(0)}
          className="stroke-foreground"
          strokeWidth={3}
          opacity={grown}
        />
      );
    const from = Y(total(day - 1));
    const to = tip(day);
    const up = rose(day);
    return (
      <g key={day}>
        <line
          x1={X(day - 1) - bar / 2}
          x2={X(day) + bar / 2}
          y1={from}
          y2={from}
          className="stroke-muted-foreground"
          opacity={near * 0.7}
        />
        <rect
          x={X(day) - bar / 2}
          y={Math.min(from, to)}
          width={bar}
          height={Math.max(1.5, Math.abs(to - from))}
          rx={lerp(3, 1, away)}
          className={up ? "fill-success" : "fill-destructive"}
          opacity={0.88}
        />
        {day <= COUNTED ? (
          <ScenePill
            x={X(day)}
            y={up ? to - 15 : to + 15}
            tone={up ? "good" : "bad"}
            size={12}
            scale={grown}
            opacity={near * (1 - settle(t, AT.ref, 0.4))}
          >
            {`${up ? "+" : "−"}${millions(item.volume)}`}
          </ScenePill>
        ) : null}
      </g>
    );
  });

  return (
    <g>
      {steps}
      {settle(t, AT.born) > 0 ? (
        <circle
          cx={X(newest)}
          cy={tip(newest)}
          r={5 * settle(t, AT.born) * kick(t, ...AT.adds.map((at) => at + 1.7))}
          className="fill-foreground stroke-card"
          strokeWidth={1.5}
        />
      ) : null}
      <SvgText kind="title" halo x={X(1)} y={Y(0) - 12} textAnchor="middle" opacity={during(t, AT.born, AT.first + 1)}>
        saldo: 0
      </SvgText>
      <ScenePill
        x={X(COUNTED)}
        y={Y(0) + 17}
        tone="good"
        scale={overshoot(t, AT.ref + 1.6)}
        opacity={1 - settle(t, AT.out, 0.3)}
      >
        {`+${millions(total(COUNTED))}`}
      </ScenePill>
    </g>
  );
}

/** A linha tracejada do saldo de `OBV_LOOKBACK` pregões atrás até o dia. */
function Reference({ day, progress, floors: { panel } }: { day: number; progress: number; floors: Floors }) {
  if (progress <= 0) return null;
  const y = panel.Y(total(day - OBV_LOOKBACK));
  const from = panel.X(day - OBV_LOOKBACK);

  return (
    <g>
      <line
        x1={from}
        x2={lerp(from, panel.X(day), progress)}
        y1={y}
        y2={y}
        className="stroke-foreground"
        strokeWidth={1.5}
        strokeDasharray="5 4"
      />
      <circle cx={from} cy={y} r={4.5 * progress} className="fill-foreground" />
    </g>
  );
}

function References({ t, floors }: { t: number; floors: Floors }) {
  // No trecho de lado, a linha acompanha o dia
  const day = Math.min(LAST, Math.floor(today(t) + 0.02));

  return (
    <g>
      <Reference floors={floors} day={COUNTED} progress={during(t, AT.ref + 0.6, AT.out)} />
      <Reference floors={floors} day={TREND.sell.day} progress={during(t, AT.sell - 0.2, AT.days)} />
      {day > TREND.sell.day ? <Reference floors={floors} day={day} progress={during(t, AT.days + 1, AT.end)} /> : null}
    </g>
  );
}

/** A compra ou a venda no fechamento do dia, com a placa abaixo da mínima ou acima da máxima. */
function Order({
  scale,
  signal,
  side: kind,
  size,
  label,
  anchor,
  shift = 0,
  labelOpacity = 1,
}: {
  scale: ChartScale;
  signal: Trade["buy"];
  side: "buy" | "sell";
  size: number;
  label: string;
  anchor?: "middle" | "end";
  shift?: number;
  labelOpacity?: number;
}) {
  if (size <= 0) return null;
  const { X, Y } = scale;
  const { low, high } = candle(signal.day);

  return (
    <g>
      <SignalMark scale={scale} day={signal.day} value={signal.price} side={kind} size={size * (5.5 / 8)} />
      <Plate
        x={X(signal.day) + shift}
        y={kind === "buy" ? Y(low) + 23 : Y(high) - 11}
        {...(anchor ? { anchor } : {})}
        scale={clamp(size, 0, 1.1)}
        opacity={labelOpacity}
        stroke="stroke-foreground"
      >
        {label}
      </Plate>
    </g>
  );
}

function TrendMarks({ t, scale }: { t: number; scale: ChartScale }) {
  const opacity = Math.max(1 - settle(t, AT.side, 0.4), settle(t, AT.end + 0.8));
  if (opacity <= 0) return null;

  return (
    <g opacity={opacity}>
      <Order scale={scale} signal={TREND.buy} side="buy" label="Compra" size={overshoot(t, AT.buy) * kick(t, AT.buy)} />
      <Order
        scale={scale}
        signal={TREND.sell}
        side="sell"
        label="Venda"
        size={overshoot(t, AT.sell) * kick(t, AT.sell)}
      />
    </g>
  );
}

/** Quando cada compra e cada venda do trecho de lado aparecem. */
const SIDE_AT = [
  [AT.days + 1, AT.days + 1.9],
  [AT.spike + 1.4, AT.out2 + 0.8],
  [AT.tail + 0.7, AT.tail + 1.4],
] as const;

function SideMarks({ t, scale }: { t: number; scale: ChartScale }) {
  const { X, Y } = scale;
  const faded = 1 - settle(t, AT.end, 0.4);
  const slot = X(1) - X(0);

  return (
    <g>
      {SIDE.map((trade, i) => {
        const [buyAt, sellAt] = SIDE_AT[i]!;
        const last = i === SIDE.length - 1;
        // As placas de uma operação saem para a seguinte entrar, e os sinais ficam
        const labels = 1 - settle(t, last ? AT.loss : SIDE_AT[i + 1]![0] - 1.4, 0.4);
        const edge = last ? { anchor: "end" as const, shift: slot / 2 } : {};
        return (
          <g key={trade.buy.day}>
            <Order
              scale={scale}
              signal={trade.buy}
              side="buy"
              size={overshoot(t, buyAt)}
              label={`Compra ${displayMoney(trade.buy.price)}`}
              labelOpacity={labels}
              {...edge}
            />
            <Order
              scale={scale}
              signal={trade.sell}
              side="sell"
              size={overshoot(t, sellAt)}
              label={`Venda ${displayMoney(trade.sell.price)}`}
              labelOpacity={labels}
              {...edge}
            />
            <SvgText
              kind="value"
              halo
              className="fill-destructive text-[13px]"
              x={(X(trade.buy.day) + X(trade.sell.day)) / 2}
              y={Y(34.7)}
              textAnchor="middle"
              opacity={settle(t, sellAt + 0.4) * faded}
            >
              {signedChange(trade.change)}
            </SvgText>
          </g>
        );
      })}
      <SvgText
        kind="value"
        halo
        className="fill-destructive text-[15px]"
        x={X(27)}
        y={Y(34.7)}
        opacity={settle(t, AT.loss) * faded}
      >
        {`As ${count.toLowerCase()}: ${signedChange(side.change)}`}
      </SvgText>
    </g>
  );
}

/** O resultado de cada trecho, no espaço que o preço deixa vazio nele. */
function Results({ t, scale }: { t: number; scale: ChartScale }) {
  const { X, box } = scale;
  const closing = settle(t, AT.end + 0.8);
  const gain = Math.max(settle(t, AT.gain) * (1 - settle(t, AT.side, 0.4)), closing);
  const top = box.top + 34;
  const right = X(LAST) + (X(1) - X(0)) / 2;
  const low = box.top + (box.bottom - box.top) * 0.56;
  const becomes = (money: number) => `${displayMoneyWhole(READING_STAKE)} viram ${displayMoneyWhole(money)}`;

  return (
    <g>
      <SvgText kind="label" halo x={X(3)} y={top - 18} opacity={closing}>
        {`${trend.trades.length} compra, com direção`}
      </SvgText>
      <SvgText kind="total" halo className="fill-success text-2xl" x={X(3)} y={top + 6} opacity={gain}>
        {signedChange(trend.change)}
      </SvgText>
      <SvgText kind="label" halo x={X(3)} y={top + 27} opacity={closing}>
        {becomes(trend.money)}
      </SvgText>
      <SvgText kind="label" halo x={right} y={low} textAnchor="end" opacity={closing}>
        {`${SIDE.length} compras, de lado`}
      </SvgText>
      <SvgText
        kind="total"
        halo
        className="fill-destructive text-2xl"
        x={right}
        y={low + 24}
        textAnchor="end"
        opacity={closing}
      >
        {signedChange(side.change)}
      </SvgText>
      <SvgText kind="label" halo x={right} y={low + 45} textAnchor="end" opacity={closing}>
        {becomes(side.money)}
      </SvgText>
    </g>
  );
}
