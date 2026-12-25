import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { signedMoney } from "./format";
import { pathOf, pointsTo, type Point } from "./plot";
import { PriceGrid, SceneDot, ScenePath, ScenePill, type PillTone } from "./scene-chart";
import {
  clamp,
  glide,
  kick,
  lerp,
  lineScale,
  linear,
  overshoot,
  sceneMoney,
  settle,
  type PriceScale,
} from "./scene-math";
import { Block, Bounce, Coin, Rule } from "./shapes";
import { SvgText } from "./svg-text";

// A história de uma opção até o vencimento: o preço da ação, o preço combinado, o que a opção paga e a conta embaixo

type Side = "above" | "below";

interface Term {
  label: string;
  value: number;
  /** O instante em que a parcela cai na conta. */
  at: number;
  /** A parcela sai do gráfico, do trecho que a opção paga, e voa até a conta. */
  paid?: boolean;
}

interface Bracket {
  from: number;
  to: number;
  at: number;
  tone: "good" | "bad";
  /** Uma linha de texto por item, ao lado do trecho. */
  label: readonly string[];
}

interface Band {
  top: number;
  bottom: number;
  ticks: readonly number[];
}

export interface OptionChapter {
  /** Quando o final entra em cena, quando a ação começa a andar e por quantos segundos. */
  at: number;
  run: number;
  runFor: number;
  path: readonly number[];
  band: Band;
  strike: number;
  strikeLabel: string;
  strikeAt: number;
  /** O rótulo fica sob a linha, na ponta do vencimento, quando o preço passa por cima do começo dela. */
  strikeLabelAtEnd?: boolean;
  /** O lado do preço combinado em que a opção paga, e de quem é esse dinheiro. */
  side: Side;
  areaTone: "good" | "bad";
  brackets?: readonly Bracket[];
  tag?: { text: string; tone: PillTone; at: number };
  /** O aviso ao lado do ponto final. */
  ending?: { text: string; tone: PillTone; at: number };
  terms: readonly Term[];
  result?: { label: string; at: number };
}

const LEDGER = 58;
const AXIS = 24;
/** O espaço à direita do vencimento, onde o trecho que a opção paga é medido. */
const MARGIN = 128;

const BRACKET_TONES = {
  good: { bar: "fill-success", text: "fill-success" },
  bad: { bar: "fill-destructive", text: "fill-destructive" },
} as const;

/** O capítulo que está em cena no instante `t`. O enquadramento passa do capítulo anterior para ele. */
export function OptionStory({
  t,
  chapters,
  expiry,
  leaves,
  width,
  height,
}: {
  t: number;
  chapters: readonly OptionChapter[];
  /** O prazo até o vencimento, no eixo. */
  expiry: { label: string; at: number };
  /** Quando a história dá lugar ao fecho. */
  leaves: number;
  width: number;
  height: number;
}) {
  const opacity = 1 - settle(t, leaves, 0.3);
  const current = chapters.filter((chapter) => t >= chapter.at).length - 1;
  const chapter = chapters[current];
  if (opacity <= 0 || !chapter) return null;

  const before = chapters[current - 1]?.band ?? chapter.band;
  const moved = glide(t, chapter.at, 0.9);
  const scale = lineScale({
    x: 52,
    y: 12,
    w: width - 52 - MARGIN,
    h: height - 12 - AXIS - LEDGER,
    top: lerp(before.top, chapter.band.top, moved),
    bottom: lerp(before.bottom, chapter.band.bottom, moved),
    n: chapter.path.length - 1,
  });
  const { box } = scale;
  const floor = box.y + box.h;
  const progress = linear(t, chapter.run, chapter.runFor) * (chapter.path.length - 1);
  const ended = progress >= chapter.path.length - 1;
  const price = pointsTo(chapter.path, progress).at(-1)![1];
  const headX = scale.x(progress);
  const headY = scale.y(price);
  const strikeIn = settle(t, chapter.strikeAt);
  const expiryIn = settle(t, expiry.at);
  const [last, final] = chapter.path.slice(-2) as [number, number];
  // O rótulo anda à frente do ponto e termina atrás dele: em cima ou, abaixo do preço combinado, sob a linha
  const priceDrop = final >= chapter.strike ? -13 : last < final ? 40 : 20;
  const paidFrom = chapter.brackets?.at(-1);

  return (
    <g opacity={opacity}>
      <PriceGrid scale={{ ...scale, box: { ...box, x: box.x - 6, w: box.w + 6 } }} ticks={chapter.band.ticks} />
      <SvgText x={box.x} y={floor + 17}>
        hoje
      </SvgText>

      {/* Vencimento */}
      <g opacity={expiryIn}>
        <line
          x1={box.x + box.w}
          x2={box.x + box.w}
          y1={lerp(floor, box.y - 4, expiryIn)}
          y2={floor}
          strokeDasharray="4 4"
          className="stroke-muted-foreground stroke-[1.5]"
        />
        <SvgText kind="strong" textAnchor="middle" x={box.x + box.w} y={floor + 17}>
          {expiry.label}
        </SvgText>
      </g>

      {/* Preço combinado e o trecho em que a opção paga */}
      <PayingArea scale={scale} chapter={chapter} progress={progress} />
      <g opacity={strikeIn}>
        <Rule
          from={box.x}
          to={lerp(box.x, box.x + box.w, strikeIn)}
          y={scale.y(chapter.strike)}
          className="stroke-primary stroke-2 [stroke-dasharray:7_4]"
        />
        <SvgText
          kind="strong"
          halo
          textAnchor={chapter.strikeLabelAtEnd ? "end" : "start"}
          x={chapter.strikeLabelAtEnd ? box.x + box.w - 8 : box.x + 6}
          y={scale.y(chapter.strike) + (chapter.side === "above" && !chapter.strikeLabelAtEnd ? -8 : 18)}
          className="fill-primary"
        >
          {chapter.strikeLabel}
        </SvgText>
      </g>

      {/* A ação */}
      <ScenePath scale={scale} values={chapter.path} progress={progress} />
      <SceneDot x={headX} y={headY} r={6} scale={kick(t, chapter.run + chapter.runFor)} className="fill-foreground" />
      <SvgText
        kind="value"
        halo
        textAnchor={ended ? "end" : "start"}
        x={ended ? headX - 12 : headX + 12}
        y={ended ? headY + priceDrop : headY + 5}
        className="text-sm font-bold"
      >
        {sceneMoney(ended || progress === 0 ? price : Math.round(price * 10) / 10)}
      </SvgText>
      {chapter.tag ? (
        <ScenePill
          x={box.x + 8}
          y={floor - 18}
          anchor="start"
          tone={chapter.tag.tone}
          scale={overshoot(t, chapter.tag.at)}
        >
          {chapter.tag.text}
        </ScenePill>
      ) : null}
      {chapter.ending ? (
        <ScenePill
          x={box.x + box.w + 14}
          y={headY}
          anchor="start"
          tone={chapter.ending.tone}
          scale={overshoot(t, chapter.ending.at)}
        >
          {chapter.ending.text}
        </ScenePill>
      ) : null}

      {/* A diferença medida no vencimento */}
      {chapter.brackets?.map((bracket) => (
        <BracketBar key={bracket.at} t={t} scale={scale} bracket={bracket} />
      ))}

      <Ledger
        t={t}
        chapter={chapter}
        width={width}
        y={height - LEDGER + 6}
        source={paidFrom ? [box.x + box.w + 18, (scale.y(paidFrom.from) + scale.y(paidFrom.to)) / 2] : [headX, headY]}
      />
    </g>
  );
}

/** A área entre a ação e o preço combinado, só do lado em que a opção paga. */
function PayingArea({ scale, chapter, progress }: { scale: PriceScale; chapter: OptionChapter; progress: number }) {
  const { strike, side } = chapter;
  const inside = (price: number) => (side === "above" ? Math.max(price, strike) : Math.min(price, strike));
  const points = pointsTo(chapter.path, progress).flatMap(([at, price], index, all): Point[] => {
    const before = all[index - 1];
    const here: Point = [scale.x(at), scale.y(inside(price))];
    if (!before || (before[1] - strike) * (price - strike) >= 0) return [here];
    // O ponto em que a ação cruza o preço combinado entre dois fechamentos
    const crossing = before[0] + ((strike - before[1]) / (price - before[1])) * (at - before[0]);
    return [[scale.x(crossing), scale.y(strike)], here];
  });
  if (points.length < 2) return null;
  const level = scale.y(strike);
  return (
    <path
      d={`${pathOf(points)} L${points.at(-1)![0]},${level} L${points[0]![0]},${level} Z`}
      className={chapter.areaTone === "good" ? "fill-success/20" : "fill-destructive/20"}
    />
  );
}

function BracketBar({ t, scale, bracket }: { t: number; scale: PriceScale; bracket: Bracket }) {
  const grown = glide(t, bracket.at, 0.7);
  if (grown <= 0) return null;
  const x = scale.box.x + scale.box.w + 12;
  const start = scale.y(bracket.from);
  const end = lerp(start, scale.y(bracket.to), grown);
  const middle = (start + scale.y(bracket.to)) / 2;
  const tone = BRACKET_TONES[bracket.tone];
  const first = middle + 4 - ((bracket.label.length - 1) * 16) / 2;
  return (
    <g>
      <Block
        x={x}
        y={Math.min(start, end) + 1}
        width={12}
        height={Math.abs(end - start) - 2}
        radius={3}
        className={tone.bar}
      />
      <g opacity={settle(t, bracket.at + 0.5)}>
        {bracket.label.map((line, index) => (
          <SvgText key={line} kind={index ? "label" : "strong"} x={x + 20} y={first + index * 16} className={tone.text}>
            {line}
          </SvgText>
        ))}
      </g>
    </g>
  );
}

const moneyTone = (value: number) => (value > 0 ? "fill-success" : value < 0 ? "fill-destructive" : "");

/** A conta do capítulo: cada parcela cai na sua coluna, e a última é o resultado. */
function Ledger({
  t,
  chapter,
  width,
  y,
  source,
}: {
  t: number;
  chapter: OptionChapter;
  width: number;
  y: number;
  source: Point;
}) {
  const { terms, result } = chapter;
  const columns = terms.length + (result ? 1 : 0);
  if (columns === 0) return null;
  const column = width / columns;
  const total = terms.reduce((sum, term) => sum + term.value, 0);
  const center = (index: number) => (index + 0.5) * column;

  return (
    <g>
      <Rule from={0} to={width} y={y} opacity={settle(t, Math.min(...terms.map((term) => term.at)))} />
      {terms.map((term, index) => (
        <g key={term.label}>
          {term.paid ? (
            <Coin
              t={t}
              at={term.at - 0.8}
              from={source}
              to={[center(index), y + 36]}
              className={chapter.areaTone === "good" ? "fill-success" : "fill-destructive"}
            >
              {displayMoneyWhole(Math.abs(term.value))}
            </Coin>
          ) : null}
          <g opacity={settle(t, term.at, 0.3)}>
            <SvgText kind="label" textAnchor="middle" x={center(index)} y={y + 19}>
              {term.label}
            </SvgText>
            <Bounce
              kind="big"
              x={center(index)}
              y={y + 42}
              scale={kick(t, term.at)}
              className={cn(moneyTone(term.value), "text-[17px]")}
            >
              {signedMoney(term.value)}
            </Bounce>
          </g>
        </g>
      ))}
      {result ? (
        <g opacity={settle(t, result.at, 0.3)}>
          <SvgText kind="big" textAnchor="middle" x={terms.length * column} y={y + 42}>
            =
          </SvgText>
          <SvgText kind="strong" textAnchor="middle" x={center(terms.length)} y={y + 19}>
            {result.label}
          </SvgText>
          <Bounce
            kind="total"
            x={center(terms.length)}
            y={y + 43}
            scale={kick(t, result.at)}
            className={moneyTone(total)}
          >
            {signedMoney(total)}
          </Bounce>
        </g>
      ) : null}
    </g>
  );
}

export interface Outcome {
  title: string;
  /** O resultado, em reais, com a ação terminando nesse preço. */
  result: (price: number) => number;
  /** O preço em que a linha dobra. */
  bend?: number;
  /** Onde o ganho ou a perda para: aparece quando a ação chega ao preço `from`. */
  limit?: { value: number; label: string; tone: "good" | "bad"; anchor: "start" | "end"; from: number };
}

/** O fecho: o preço percorre a faixa inteira, e o resultado dos dois lados se desenha junto. */
export function OutcomePanels({
  t,
  at,
  outcomes,
  prices,
  results,
  ticks,
  tickLabel = String,
  caption = "preço da ação no vencimento, em R$",
  runFor = 7,
  width,
  height,
}: {
  t: number;
  at: number;
  outcomes: readonly Outcome[];
  /** A faixa do eixo de baixo e a dos resultados, do menor ao maior. */
  prices: readonly [number, number];
  results: readonly [number, number];
  ticks: readonly number[];
  tickLabel?: (tick: number) => string;
  caption?: string;
  runFor?: number;
  width: number;
  height: number;
}) {
  const opacity = settle(t, at + 0.2);
  if (opacity <= 0) return null;
  const gap = 18;
  const panel = (width - gap) / 2;
  const price = lerp(prices[0], prices[1], linear(t, at + 1.4, runFor));

  return (
    <g opacity={opacity}>
      {outcomes.map((outcome, index) => (
        <OutcomePanel
          key={outcome.title}
          outcome={outcome}
          x={index * (panel + gap)}
          width={panel}
          height={height}
          price={price}
          prices={prices}
          results={results}
          ticks={ticks}
          tickLabel={tickLabel}
          caption={caption}
        />
      ))}
    </g>
  );
}

function OutcomePanel({
  outcome: { title, result, bend, limit },
  x,
  width,
  height,
  price,
  prices: [cheap, dear],
  results: [worst, best],
  ticks,
  tickLabel,
  caption,
}: {
  outcome: Outcome;
  x: number;
  width: number;
  height: number;
  price: number;
  prices: readonly [number, number];
  results: readonly [number, number];
  ticks: readonly number[];
  tickLabel: (tick: number) => string;
  caption: string;
}) {
  const left = x + 18;
  const right = x + width - 18;
  const top = 84;
  const bottom = height - 54;
  const X = (value: number) => lerp(left, right, (value - cheap) / (dear - cheap));
  const Y = (value: number) => lerp(bottom, top, (value - worst) / (best - worst));
  const zero = Y(0);
  const now = result(price);

  // Os preços em que a linha muda de direção ou troca de sinal, para a área fechar exatamente no zero
  const step = (dear - cheap) / 120;
  const stops = Array.from({ length: 121 }, (_, index) => cheap + index * step)
    .concat(bend ?? [])
    .filter((value) => value < price)
    .concat(price)
    .sort((a, b) => a - b);
  const line = stops.map((value): Point => [X(value), Y(result(value))]);
  const area = (keep: (y: number) => number) =>
    `${pathOf(line.map(([px, py]): Point => [px, keep(py)]))} L${line.at(-1)![0]},${zero} L${left},${zero} Z`;
  const limitIn = limit ? clamp(((price - limit.from) / (dear - cheap)) * 8) : 0;

  return (
    <g>
      <Block x={x} y={0} width={width} height={height} radius={10} className="fill-card stroke-border" />
      <SvgText kind="title" x={x + 14} y={24}>
        {title}
      </SvgText>
      <SvgText kind="total" x={x + 14} y={52} className={moneyTone(Math.round(now))}>
        {signedMoney(Math.round(now))}
      </SvgText>

      {/* Ganho acima do zero, perda abaixo */}
      <path d={area((y) => Math.min(y, zero))} className="fill-success/20" />
      <path d={area((y) => Math.max(y, zero))} className="fill-destructive/20" />
      <Rule from={left} to={right} y={zero} className="stroke-muted-foreground stroke-[1.5]" />
      <SvgText textAnchor="end" x={right} y={zero - 5}>
        R$ 0
      </SvgText>
      {limit ? (
        <SvgText
          kind="strong"
          halo
          x={limit.anchor === "start" ? left : right}
          textAnchor={limit.anchor}
          y={Y(limit.value) + (limit.tone === "bad" ? 20 : -10)}
          className={BRACKET_TONES[limit.tone].text}
          opacity={limitIn}
        >
          {limit.label}
        </SvgText>
      ) : null}
      <path
        d={pathOf(line)}
        fill="none"
        strokeWidth={3}
        strokeLinecap="round"
        strokeLinejoin="round"
        className="stroke-foreground"
      />
      <SceneDot x={X(price)} y={Y(now)} r={6} className={now >= 0 ? "fill-success" : "fill-destructive"} />

      {/* Preço da ação no vencimento */}
      {ticks.map((tick) => (
        <SvgText
          key={tick}
          textAnchor="middle"
          x={X(tick)}
          y={bottom + 24}
          className={cn(Math.abs(price - tick) < 0.5 && "fill-foreground font-semibold")}
        >
          {tickLabel(tick)}
        </SvgText>
      ))}
      <SvgText kind="note" textAnchor="middle" x={x + width / 2} y={bottom + 42}>
        {caption}
      </SvgText>
    </g>
  );
}
