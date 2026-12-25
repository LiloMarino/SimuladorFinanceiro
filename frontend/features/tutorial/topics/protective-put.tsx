import { useId, type ReactNode } from "react";
import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayResult } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { SceneDot, ScenePill } from "../figure/scene-chart";
import { clamp, glide, kick, lerp, linear, overshoot, settle, trackFrame } from "../figure/scene-math";
import { Bounce, Coin, Hatch, Plate, Pulse, Rule } from "../figure/shapes";
import { ChartGrid, PlotClip, SeriesLine } from "../figure/signal-chart";
import { chartScale, valueAt, type ChartScale } from "../figure/signal-scale";
import { SvgText } from "../figure/svg-text";
import { PROTECTIVE_PUT_TIMELINE } from "../lib/concept-examples";
import { HEDGE_EXAMPLE, HEDGE_HISTORY, HEDGE_PATHS, hedgeOutcome, type HedgeEnding } from "../lib/derivative-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, price: PRICE, strike: STRIKE, premium: PREMIUM } = HEDGE_EXAMPLE;
const TODAY = HEDGE_HISTORY.length;
const EXPIRY = TODAY + HEDGE_PATHS.fall.length;
const FALL = HEDGE_PATHS.fall.at(-1)!;
const RISE = HEDGE_PATHS.rise.at(-1)!;
const SERIES: Record<HedgeEnding, readonly number[]> = {
  fall: [...HEDGE_HISTORY, ...HEDGE_PATHS.fall],
  rise: [...HEDGE_HISTORY, ...HEDGE_PATHS.rise],
};
const FELL = hedgeOutcome(FALL);
const ROSE = hedgeOutcome(RISE);
const COST = displayMoneyWhole(FELL.cost);

const whole = (value: number) => displayResult(value, { whole: true });

const [, B2, B3, B4] = PROTECTIVE_PUT_TIMELINE.map((cue) => cue.start) as [number, number, number, number];

/** Os instantes da cena, em segundos. */
const AT = {
  open: 4.4,
  floor: 5.4,
  paper: 6.4,
  named: 9.8,
  cost: B2 + 0.4,
  coin: B2 + 3.2,
  paid: B2 + 4,
  insurance: B2 + 5.4,
  fold: B3,
  fallRun: B3 + 1.2,
  fallEnd: B3 + 5.4,
  fallWithout: B3 + 6.2,
  fallCover: B3 + 11.2,
  fallWith: B3 + 15.8,
  fallCompare: B3 + 20,
  fallLimit: B3 + 24,
  rise: B4,
  riseRun: B4 + 0.8,
  riseEnd: B4 + 4.8,
  expire: B4 + 5.4,
  riseWithout: B4 + 9.6,
  riseWith: B4 + 13.2,
  moral: B4 + 18.4,
} as const;

const LINES: NarrationLines = [
  [0, `Você tem ${SIZE} ações, a ${displayMoney(PRICE)} cada. Quer ficar com elas, mas teme uma queda.`],
  [
    AT.open,
    `Dá para combinar hoje um preço de venda, ${displayMoney(STRIKE)}, para daqui a dois meses: o dia do **vencimento**.`,
  ],
  [AT.named, "Esse direito de vender por um preço combinado chama-se **put**. Usar ou não é escolha sua."],
  [
    B2,
    `A put custa ${displayMoney(PREMIUM)} por ação. O total, ${COST}, é o **prêmio**: você paga hoje, e ele não volta.`,
  ],
  [AT.insurance, "É como o seguro do carro: paga antes e só usa se precisar."],
  [B3, `Primeiro caso: a ação cai e chega ao vencimento a ${displayMoney(FALL)}.`],
  [
    AT.fallWithout,
    `Sem a put, cada ação perde ${displayMoney(PRICE - FALL)}. Nas ${SIZE}, são ${displayMoneyWhole(-FELL.without)} de perda.`,
  ],
  [
    AT.fallCover,
    `Com a put, você vende a ${displayMoney(STRIKE)} o que vale ${displayMoney(FALL)}. A queda abaixo disso não é mais sua.`,
  ],
  [
    AT.fallWith,
    `Para você ficam os ${displayMoneyWhole(-FELL.kept)} da queda até ${displayMoney(STRIKE)} e os ${COST} do seguro.`,
  ],
  [
    AT.fallCompare,
    `Com a put, você perde ${displayMoneyWhole(-FELL.withPut)}. Sem ela, perderia ${displayMoneyWhole(-FELL.without)}.`,
  ],
  [
    AT.fallLimit,
    `Se a ação cair ainda mais, a put paga mais. A sua perda continua em ${displayMoneyWhole(-FELL.withPut)}.`,
  ],
  [B4, `Segundo caso, com a mesma put: a ação sobe a ${displayMoney(RISE)}.`],
  [
    AT.expire,
    `Ninguém vende por ${displayMoney(STRIKE)} o que vale ${displayMoney(RISE)}. Você não usa a put, e ela vence sem valor.`,
  ],
  [AT.riseWithout, `Sem a put, você ganharia ${displayMoneyWhole(ROSE.without)}.`],
  [
    AT.riseWith,
    `Com ela, os ${COST} do seguro saem do ganho: ficam ${displayMoneyWhole(ROSE.withPut)}. A alta continua sua.`,
  ],
  [AT.moral, `O seguro custa ${COST} nos dois casos. Vale quando uma perda grande faria falta.`],
];

/** A figura da put como piso: o contrato, a queda e a alta, com a conta de cada final. */
export default function ProtectivePutIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PROTECTIVE_PUT_TIMELINE[beat] ?? PROTECTIVE_PUT_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  return (
    <Narrated
      t={t}
      lines={LINES}
      label={`Gráfico do preço da ação com a put como um piso em ${displayMoney(STRIKE)}, e o resultado com e sem ela quando a ação cai e quando sobe`}
    >
      {(size) => <Story t={t} {...size} />}
    </Narrated>
  );
}

/** O espaço embaixo do eixo, onde moram as duas contas. */
const SUMS_ROOM = 112;
/** A largura à direita do vencimento, onde se mede a queda ou a alta de cada ação. */
const MEASURE_ROOM = 128;

/** O enquadramento em cada instante: a câmera abre para os dois meses à frente e dá lugar às contas. A queda e a alta usam a mesma altura por real. */
const FRAMING = [
  [0, { x0: 1, x1: TODAY + 2.5, y0: 36.4, y1: 42.4, room: 0, side: 44 }],
  [AT.open, { x0: 1, x1: TODAY + 2.5, y0: 36.4, y1: 42.4, room: 0, side: 44 }],
  [AT.open + 1.2, { x0: 1, x1: EXPIRY, y0: 28.6, y1: 42.6, room: 0, side: 44 }],
  [AT.fold + 0.3, { x0: 1, x1: EXPIRY, y0: 28.6, y1: 42.6, room: 0, side: 44 }],
  [AT.fold + 1.2, { x0: 1, x1: EXPIRY, y0: 28.6, y1: 42.6, room: SUMS_ROOM, side: MEASURE_ROOM }],
  [AT.rise, { x0: 1, x1: EXPIRY, y0: 28.6, y1: 42.6, room: SUMS_ROOM, side: MEASURE_ROOM }],
  [AT.riseRun, { x0: 1, x1: EXPIRY, y0: 33.4, y1: 47.4, room: SUMS_ROOM, side: MEASURE_ROOM }],
] as const;

/** O gráfico do preço, do contrato aos dois finais. */
function Story({ t, width, height }: { t: number; width: number; height: number }) {
  const { room, side, ...cam } = trackFrame(t, FRAMING);
  const scale = chartScale({ left: 26, right: width - side, top: 20, bottom: height - 26 - room }, cam);
  const { X, Y, box } = scale;
  const ending: HedgeEnding = t < AT.rise ? "fall" : "rise";
  const day =
    ending === "fall"
      ? lerp(TODAY, EXPIRY, linear(t, AT.fallRun, AT.fallEnd - AT.fallRun))
      : lerp(TODAY, EXPIRY, linear(t, AT.riseRun, AT.riseEnd - AT.riseRun));
  const drawn = t < AT.open ? lerp(1, TODAY, linear(t, 0.2, 2)) : day;
  const price = valueAt(SERIES[ending], day)!;
  const landed = ending === "fall" ? AT.fallEnd : AT.riseEnd;
  const last = ending === "fall" ? FALL : RISE;
  const covered = ending === "fall" ? settle(t, AT.fallCover + 0.3, 0.9) : 0;
  const future = settle(t, AT.open + 0.8);

  return (
    <g>
      <ChartGrid scale={scale} lastDay={EXPIRY} pills={[]} days={false} />

      {/* Os dois dias que importam */}
      <DayLine scale={scale} day={TODAY} opacity={settle(t, 2)}>
        hoje
      </DayLine>
      <DayLine scale={scale} day={EXPIRY} opacity={future}>
        vencimento
      </DayLine>
      <SvgText x={X((TODAY + EXPIRY) / 2)} y={box.bottom + 17} textAnchor="middle" opacity={future}>
        dois meses
      </SvgText>

      {/* O que a ação perdeu ou ganhou desde hoje; o que passa do piso muda de dono quando a put cobre */}
      {day > TODAY ? (
        <>
          {ending === "fall" ? (
            <>
              <Change scale={scale} day={day} from={PRICE} to={STRIKE} className="fill-destructive/20" />
              <Change
                scale={scale}
                day={day}
                from={STRIKE}
                to={cam.y0}
                className="fill-destructive/20"
                opacity={1 - covered}
              />
              <Change scale={scale} day={day} from={STRIKE} to={cam.y0} hatched opacity={covered} />
            </>
          ) : (
            <Change scale={scale} day={day} from={PRICE} to={cam.y1} className="fill-success/20" />
          )}
          <line
            x1={X(TODAY)}
            x2={X(EXPIRY)}
            y1={Y(PRICE)}
            y2={Y(PRICE)}
            className="stroke-muted-foreground"
            strokeDasharray="3 3"
          />
        </>
      ) : null}

      <Floor t={t} scale={scale} />

      <PlotClip scale={scale}>
        <SeriesLine scale={scale} values={SERIES[ending]} to={drawn} width={2.6} className="stroke-foreground" />
      </PlotClip>
      <SceneDot x={X(day)} y={Y(price)} scale={overshoot(t, 2.1)} r={5.5} className="fill-foreground" />
      <Plate
        x={X(TODAY) + 10}
        y={Y(PRICE) - 14}
        anchor="start"
        scale={overshoot(t, 2.3)}
        opacity={1 - settle(t, AT.fallRun)}
      >
        {displayMoney(PRICE)}
      </Plate>
      <Pulse t={t} at={landed} x={X(EXPIRY)} y={Y(last)} />
      <Plate
        x={X(EXPIRY) - 12}
        y={Y(last) + (ending === "fall" ? 11 : -10)}
        anchor="end"
        scale={overshoot(t, landed)}
        opacity={t >= landed ? 1 : 0}
        stroke="stroke-foreground"
      >
        {displayMoney(last)}
      </Plate>

      <Contract t={t} scale={scale} />
      {ending === "fall" ? <FallSums t={t} scale={scale} width={width} height={height} /> : null}
      {ending === "rise" ? <RiseSums t={t} scale={scale} width={width} height={height} /> : null}
    </g>
  );
}

/** Um dia marcado: a linha que atravessa o gráfico e o nome dele no eixo. */
function DayLine({
  scale,
  day,
  opacity,
  children,
}: {
  scale: ChartScale;
  day: number;
  opacity: number;
  children: string;
}) {
  const { X, box } = scale;
  if (opacity <= 0) return null;

  return (
    <g opacity={opacity}>
      <line
        x1={X(day)}
        x2={X(day)}
        y1={box.top - 8}
        y2={box.bottom}
        className="stroke-label-border"
        strokeDasharray="2 4"
      />
      <Plate x={X(day)} y={box.bottom + 19} tone="ink">
        {children}
      </Plate>
    </g>
  );
}

/** A área entre o preço de hoje e o da ação até `day`, só na faixa de preço de `from` a `to`. */
function Change({
  scale,
  day,
  from,
  to,
  className,
  hatched = false,
  opacity = 1,
}: {
  scale: ChartScale;
  day: number;
  from: number;
  to: number;
  className?: string;
  hatched?: boolean;
  opacity?: number;
}) {
  const id = useId();
  if (opacity <= 0) return null;
  const { X, Y } = scale;
  const prices = SERIES[to > from ? "rise" : "fall"];
  const days = Array.from({ length: Math.floor(day) - TODAY + 1 }, (_, i) => TODAY + i);
  const line = [...days, day].map((at) => `${X(at)},${Y(valueAt(prices, at)!)}`);
  const [top, bottom] = [Math.min(Y(from), Y(to)), Math.max(Y(from), Y(to))];

  return (
    <g opacity={opacity}>
      <clipPath id={`${id}-band`}>
        <rect x={X(TODAY)} y={top} width={X(EXPIRY) - X(TODAY)} height={bottom - top} />
      </clipPath>
      {hatched ? <Hatch id={`${id}-hatch`} tone="success" /> : null}
      <polygon
        points={[`${X(TODAY)},${Y(PRICE)}`, ...line, `${X(day)},${Y(PRICE)}`].join(" ")}
        clipPath={`url(#${id}-band)`}
        className={className}
        fill={hatched ? `url(#${id}-hatch)` : undefined}
      />
    </g>
  );
}

/** O piso: a put vale de hoje ao vencimento, no preço combinado, com o nome e o prêmio pago ao lado. */
function Floor({ t, scale }: { t: number; scale: ChartScale }) {
  const { X, Y } = scale;
  const reach = glide(t, AT.floor, 0.9);
  if (reach <= 0) return null;
  const y = Y(STRIKE);
  const expired = settle(t, AT.expire + 0.4);
  const tag = settle(t, AT.fold + 0.6);
  const hold = kick(t, AT.fallCover + 0.2) - 1;

  return (
    <g>
      <line
        x1={X(TODAY)}
        x2={lerp(X(TODAY), X(EXPIRY), reach)}
        y1={y}
        y2={y}
        strokeWidth={6 + hold * 22}
        strokeLinecap="round"
        className="stroke-primary"
        opacity={1 - expired * 0.72}
      />
      <Plate x={X(TODAY) - 8} y={y + 6} anchor="end" tone="primary" scale={overshoot(t, AT.floor)} opacity={1 - tag}>
        {displayMoney(STRIKE)}
      </Plate>
      <g opacity={tag}>
        <SvgText kind="strong" halo className="fill-primary" x={X(TODAY) - 10} y={y + 17} textAnchor="end">
          {`put de ${displayMoney(STRIKE)}`}
        </SvgText>
        <SvgText kind="label" halo x={X(TODAY) - 10} y={y + 33} textAnchor="end">
          {`${COST} pagos`}
        </SvgText>
      </g>
      <ScenePill x={X(EXPIRY) - 8} y={y + 22} anchor="end" tone="plain" scale={overshoot(t, AT.expire + 0.4)}>
        a put vence sem valor
      </ScenePill>
    </g>
  );
}

const PAPER = { width: 268, height: 172 } as const;

/** O contrato pendurado no piso: o que se combina, quanto custa e a moeda que paga. No primeiro final ele se recolhe. */
function Contract({ t, scale }: { t: number; scale: ChartScale }) {
  const opened = overshoot(t, AT.paper, 0.6) * (1 - glide(t, AT.fold, 0.7));
  if (opened <= 0) return null;
  const { X, Y } = scale;
  const x = (X(TODAY) + X(EXPIRY)) / 2 - PAPER.width / 2;
  const y = Y(STRIKE) + 24;
  const inner = { left: x + 14, right: x + PAPER.width - 14 };
  const named = settle(t, AT.named + 0.2);
  const priceY = y + 146;
  const purse = [X(TODAY) - 66, priceY - 4] as const;
  const terms = [
    { label: "suas ações", value: String(SIZE) },
    { label: "preço combinado", value: displayMoney(STRIKE) },
    { label: "vencimento", value: "em dois meses" },
  ];

  return (
    <g>
      <g
        transform={`translate(0,${Y(STRIKE)}) scale(1,${opened}) translate(0,${-Y(STRIKE)})`}
        opacity={clamp(opened * 2)}
      >
        {[x + 34, x + PAPER.width - 34].map((hook) => (
          <line key={hook} x1={hook} x2={hook} y1={Y(STRIKE)} y2={y} className="stroke-primary" strokeWidth={2} />
        ))}
        <rect
          x={x}
          y={y}
          width={PAPER.width}
          height={lerp(PAPER.height - 48, PAPER.height, glide(t, AT.cost - 0.4, 0.5))}
          rx={8}
          className="fill-card stroke-info-border"
        />
        <SvgText kind="title" x={inner.left} y={y + 25} opacity={1 - named}>
          Direito de vender
        </SvgText>
        <SvgText kind="title" className="fill-primary" x={inner.left} y={y + 25} opacity={named}>
          Put: o direito de vender
        </SvgText>
        <Rule from={inner.left} to={inner.right} y={y + 37} />
        {terms.map(({ label, value }, i) => (
          <g key={label} opacity={settle(t, AT.paper + 0.5 + i * 0.35)}>
            <SvgText kind="label" x={inner.left} y={y + 58 + i * 21}>
              {label}
            </SvgText>
            <SvgText kind="value" x={inner.right} y={y + 58 + i * 21} textAnchor="end">
              {value}
            </SvgText>
          </g>
        ))}

        {/* O prêmio */}
        <g opacity={settle(t, AT.cost)}>
          <line
            x1={x}
            x2={x + PAPER.width}
            y1={y + 119}
            y2={y + 119}
            className="stroke-info-border"
            strokeDasharray="4 4"
          />
          <SvgText kind="label" x={inner.left} y={priceY}>
            prêmio
          </SvgText>
          <SvgText kind="value" x={inner.right - 60} y={priceY} textAnchor="end">
            {`${displayMoney(PREMIUM)} × ${SIZE} =`}
          </SvgText>
          <Bounce
            x={inner.right}
            y={priceY}
            anchor="end"
            className="fill-primary"
            scale={kick(t, AT.cost + 1.2, AT.paid)}
            opacity={settle(t, AT.cost + 1.2)}
          >
            {COST}
          </Bounce>
        </g>
      </g>

      {/* O dinheiro sai do jogador e fica no contrato */}
      <ScenePill
        x={purse[0]}
        y={purse[1]}
        tone="plain"
        scale={overshoot(t, AT.cost + 1.6)}
        opacity={1 - settle(t, AT.fold, 0.3)}
      >
        seu dinheiro
      </ScenePill>
      <Coin t={t} at={AT.coin} from={purse} to={[inner.right - 20, priceY - 4]}>
        {COST}
      </Coin>
      <ScenePill
        x={inner.right - 2}
        y={y + 20}
        anchor="end"
        tone="info"
        scale={overshoot(t, AT.paid)}
        opacity={1 - settle(t, AT.fold, 0.3)}
      >
        pago
      </ScenePill>
    </g>
  );
}

/** A medida de uma ação no vencimento: o traço que vai de um preço ao outro, com o que ele vale ao lado. */
function Measure({
  scale,
  from,
  to,
  progress = 1,
  tone,
  opacity = 1,
  children,
}: {
  scale: ChartScale;
  from: number;
  to: number;
  progress?: number;
  tone: "good" | "bad";
  opacity?: number;
  children?: readonly string[];
}) {
  if (progress <= 0 || opacity <= 0) return null;
  const { Y, box } = scale;
  const x = box.right + 14;
  const start = Y(from);
  const end = lerp(start, Y(to), progress);
  // A medida abre com o preço por ação ou com quem fica com ela
  const words = !children?.[0]?.includes("R$");
  const middle = (Y(from) + Y(to)) / 2 + 4 - ((children?.length ?? 1) - 1) * 8;

  return (
    <g opacity={opacity}>
      <path
        d={`M${x - 4},${start}H${x + 4}M${x},${start}V${end}M${x - 4},${end}H${x + 4}`}
        className={cn("fill-none", tone === "good" ? "stroke-success" : "stroke-destructive")}
        strokeWidth={2.4}
      />
      {children?.map((text, i) => (
        <SvgText
          key={text}
          kind={i > 0 ? "label" : words ? "strong" : "value"}
          x={x + 11}
          y={middle + i * 16}
          opacity={clamp(progress * 3 - 2)}
          className={i === 0 ? (tone === "good" ? "fill-success" : "fill-destructive") : undefined}
        >
          {text}
        </SvgText>
      ))}
    </g>
  );
}

const ROW_LINE = {
  without: { label: "sem a put", className: "stroke-muted-foreground", dash: "5 4" },
  with: { label: "com a put", className: "stroke-primary", dash: undefined },
} as const;

/** As colunas dos dois termos das contas. */
const TERMS = [0.33, 0.57] as const;

/** A linha de uma conta embaixo do gráfico: de quem é, os termos e o resultado. */
function SumRow({
  row,
  t,
  at,
  resultAt,
  result,
  width,
  height,
  children,
}: {
  row: keyof typeof ROW_LINE;
  t: number;
  at: number;
  resultAt: number;
  result: number;
  width: number;
  height: number;
  children: (y: number) => ReactNode;
}) {
  if (t < at) return null;
  const y = height - (row === "without" ? 72 : 18);
  const { label, className, dash } = ROW_LINE[row];

  return (
    <g>
      <g opacity={settle(t, at)}>
        {row === "with" ? <Rule from={0} to={width} y={y - 29} /> : null}
        <line x1={0} x2={18} y1={y - 4} y2={y - 4} className={className} strokeWidth={3} strokeDasharray={dash} />
        <SvgText kind="strong" x={25} y={y}>
          {label}
        </SvgText>
      </g>
      {children(y)}
      <g opacity={settle(t, resultAt, 0.3)}>
        <SvgText kind="value" x={width * 0.75} y={y} textAnchor="middle">
          =
        </SvgText>
        <Bounce
          x={width - 1}
          y={y + 1}
          anchor="end"
          kind="total"
          scale={kick(t, resultAt, AT.fallCompare)}
          className={result < 0 ? "fill-destructive" : "fill-success"}
        >
          {whole(result)}
        </Bounce>
      </g>
    </g>
  );
}

/** O termo de uma conta: sai do lugar do gráfico em que foi medido e pousa na coluna dele. */
function Term({
  t,
  at,
  from,
  x,
  y,
  note,
  children,
}: {
  t: number;
  at: number;
  from: readonly [number, number];
  x: number;
  y: number;
  note: string;
  children: string;
}) {
  const progress = glide(t, at, 0.8);
  if (progress <= 0) return null;

  return (
    <g>
      <SvgText
        kind="value"
        halo
        textAnchor="middle"
        x={lerp(from[0], x, progress)}
        y={lerp(from[1], y, progress)}
        opacity={clamp(progress * 5)}
        className="text-[13px]"
      >
        {children}
      </SvgText>
      <SvgText kind="note" textAnchor="middle" x={x} y={y + 16} opacity={settle(t, at + 0.7, 0.3)}>
        {note}
      </SvgText>
    </g>
  );
}

type SumsProps = { t: number; scale: ChartScale; width: number; height: number };

/** A queda: o que cada ação perdeu, o que passa para a put e as duas contas. */
function FallSums({ t, scale, width, height }: SumsProps) {
  const { X, Y, box } = scale;
  const covered = settle(t, AT.fallCover + 0.3);
  const label = box.right + 58;
  const [first, second] = [width * TERMS[0], width * TERMS[1]];

  return (
    <g>
      {/* As medidas de cada ação */}
      <Measure
        scale={scale}
        from={PRICE}
        to={FALL}
        tone="bad"
        progress={glide(t, AT.fallWithout + 0.3, 0.9)}
        opacity={1 - covered}
      >
        {[displayResult(FALL - PRICE), "por ação"]}
      </Measure>
      <Measure scale={scale} from={PRICE} to={STRIKE} tone="bad" opacity={covered}>
        {["fica com você", `${displayMoney(PRICE - STRIKE)} × ${SIZE}`, `= ${displayMoneyWhole(-FELL.kept)}`]}
      </Measure>
      <Measure scale={scale} from={STRIKE} to={FALL} tone="good" opacity={covered}>
        {["a put paga", `${displayMoney(STRIKE - FALL)} × ${SIZE}`, `= ${displayMoneyWhole(FELL.paid)}`]}
      </Measure>

      {/* As duas contas */}
      <SumRow
        row="without"
        t={t}
        at={AT.fallWithout + 0.6}
        resultAt={AT.fallWithout + 2.8}
        result={FELL.without}
        width={width}
        height={height}
      >
        {(y) => (
          <>
            <Term
              t={t}
              at={AT.fallWithout + 1.4}
              from={[label, Y((PRICE + FALL) / 2)]}
              x={first}
              y={y}
              note="queda por ação"
            >
              {displayResult(FALL - PRICE)}
            </Term>
            <SvgText
              kind="value"
              className="text-[13px]"
              textAnchor="middle"
              x={second}
              y={y}
              opacity={settle(t, AT.fallWithout + 2.2)}
            >
              {`× ${SIZE} ações`}
            </SvgText>
          </>
        )}
      </SumRow>
      <SumRow
        row="with"
        t={t}
        at={AT.fallWith}
        resultAt={AT.fallWith + 3}
        result={FELL.withPut}
        width={width}
        height={height}
      >
        {(y) => (
          <>
            <Term
              t={t}
              at={AT.fallWith + 0.4}
              from={[label, Y((PRICE + STRIKE) / 2)]}
              x={first}
              y={y}
              note={`queda até ${displayMoney(STRIKE)}`}
            >
              {whole(FELL.kept)}
            </Term>
            <Term t={t} at={AT.fallWith + 1.8} from={[X(TODAY) - 50, Y(STRIKE) + 33]} x={second} y={y} note="seguro">
              {whole(-FELL.cost)}
            </Term>
          </>
        )}
      </SumRow>
    </g>
  );
}

/** A alta: o que cada ação ganhou e as duas contas, a da put com o seguro descontado. */
function RiseSums({ t, scale, width, height }: SumsProps) {
  const { X, Y, box } = scale;
  const [first, second] = [width * TERMS[0], width * TERMS[1]];
  const source = [box.right + 58, Y((PRICE + RISE) / 2)] as const;

  return (
    <g>
      <Measure scale={scale} from={PRICE} to={RISE} tone="good" progress={glide(t, AT.riseWithout, 0.9)}>
        {[displayResult(RISE - PRICE), "por ação"]}
      </Measure>
      <SumRow
        row="without"
        t={t}
        at={AT.riseWithout}
        resultAt={AT.riseWithout + 2.2}
        result={ROSE.without}
        width={width}
        height={height}
      >
        {(y) => (
          <>
            <Term t={t} at={AT.riseWithout + 0.9} from={source} x={first} y={y} note="alta por ação">
              {displayResult(RISE - PRICE)}
            </Term>
            <SvgText
              kind="value"
              className="text-[13px]"
              textAnchor="middle"
              x={second}
              y={y}
              opacity={settle(t, AT.riseWithout + 1.7)}
            >
              {`× ${SIZE} ações`}
            </SvgText>
          </>
        )}
      </SumRow>
      <SumRow
        row="with"
        t={t}
        at={AT.riseWith}
        resultAt={AT.riseWith + 2.2}
        result={ROSE.withPut}
        width={width}
        height={height}
      >
        {(y) => (
          <>
            <Term t={t} at={AT.riseWith + 0.2} from={source} x={first} y={y} note="alta inteira">
              {whole(ROSE.kept)}
            </Term>
            <Term t={t} at={AT.riseWith + 1.2} from={[X(TODAY) - 50, Y(STRIKE) + 33]} x={second} y={y} note="seguro">
              {whole(-ROSE.cost)}
            </Term>
          </>
        )}
      </SumRow>
    </g>
  );
}
