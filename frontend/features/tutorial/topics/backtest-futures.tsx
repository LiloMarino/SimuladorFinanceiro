import { Badge } from "@/shared/components/ui/badge";
import { displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { clamp, glide, kick, lerp, plateWidth, settle } from "../figure/scene-math";
import { Block, Bounce, Plate, Pulse, Rule, type PlateTone } from "../figure/shapes";
import {
  BACKTEST_FUTURES,
  BACKTEST_FUTURES_TIMELINE,
  backtestFuturesExample,
  beatShare,
} from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const example = backtestFuturesExample();
const FUTURES = example.ranked.length;
const CAPITAL = BACKTEST_FUTURES.capital / 1_000;

// Os instantes da cena, em segundos: a contagem contra o CDI, depois os piores e o meio
const READ = 8;
const SPREAD = 14.5;
const SWEEP = { from: READ + 0.5, to: READ + 3 };
const MARKS = [SPREAD + 0.6, SPREAD + 2, SPREAD + 3.4] as const;
const DROP = 0.3;
const FALL = 0.9;

/** Sorteio repetível, para a cena desenhar sempre a mesma chuva. */
function random(seed: number) {
  let state = seed;
  return () => (state = (state * 1103515245 + 12345) % 2147483648) / 2147483648;
}

/** Ordem de largada embaralhada de forma fixa. */
function shuffled(size: number, key: number) {
  const next = random(key);
  const order = Array.from({ length: size }, (_, i) => i);
  for (let i = size - 1; i > 0; i--) {
    const j = Math.floor(next() * (i + 1));
    [order[i], order[j]] = [order[j]!, order[i]!];
  }
  return order;
}

/** Monte: a faixa de cada bolinha e quantas já estão embaixo dela quando ela chega. */
function pile(values: readonly number[], order: readonly number[], width: number) {
  const bins = values.map((value) => Math.floor(value / width));
  const stack = bins.map((bin, i) => bins.filter((other, j) => other === bin && order[j]! < order[i]!).length);
  return { bins, stack, peak: Math.max(...stack) + 1 };
}

// Passos 1 a 3: os 100 futuros num monte só, com o futuro da primeira semente largando na frente
const BIN = 20;
const ORDER = (() => {
  const order = shuffled(FUTURES, 4127);
  const first = order.indexOf(0);
  [order[first], order[example.named]] = [order[example.named]!, order[first]!];
  return order;
})();
const PILE = pile(
  example.ranked.map((future) => future.value),
  ORDER,
  BIN,
);

// Caminho desenhado de cada futuro, do capital inicial até o valor final da rodada
const POINTS = 40;
const WALKS = example.ranked.map(({ value }, i) => {
  const next = random(9301 * (i + 7) + 49297);
  let sum = 0;
  const walk = Array.from({ length: POINTS + 1 }, (_, k) => (k ? (sum += next() - 0.5) : 0));
  return walk.map((noise, k) => {
    const u = k / POINTS;
    const path = CAPITAL + (value - CAPITAL) * u ** 1.45 + (noise - sum * u) * 13;
    return Math.max(Math.min(60, value), path);
  });
});

const launchAt = (order: number) => (order === 0 ? 0.4 : 2.5 + ((order - 1) / (FUTURES - 2)) * 3);
const flight = (order: number) => (order === 0 ? 1.5 : 0.9);
const landedAt = (order: number) => launchAt(order) + flight(order) + DROP;

// Passo 4: cada lado roda o teste duas vezes, na mesma régua
const WIDE_BIN = 40;
const RAINS = example.repeats.map((pair, side) =>
  pair.map((block, round) => {
    const order = shuffled(block.net.length, 977 + side * 31 + round * 7);
    return { ...block, order, share: beatShare(block), ...pile(block.net, order, WIDE_BIN) };
  }),
);
const WIDE_PEAK = Math.max(...RAINS.flat().map((rain) => rain.peak));
/** Quando cada rodada de cada lado começa a chover, e quanto dura a largada. */
const TURNS = [
  { starts: [21.4, 25.2], spread: 1.6 },
  { starts: [30, 34.4], spread: 2 },
] as const;
const VERDICTS = [
  { phrase: "ainda é sorte", tone: "danger", bar: "fill-destructive" },
  { phrase: "dá para confiar", tone: "success", bar: "fill-success" },
] as const;
const END = 39;

const SINGLE_TITLES = [
  "Cada bolinha é um futuro possível",
  "Cada futuro contra o CDI dele mesmo",
  "Onde os 100 futuros terminam",
] as const;

const thousands = (value: number) => `R$ ${displayNumber(value, 0)} mil`;

const BEAT_LEGEND = [
  { swatch: "strong", label: "passou do CDI" },
  { swatch: "danger", label: "ficou atrás" },
] as const;

/** Uma chuva de futuros que forma o monte: contado contra o CDI, lido do pior ao meio e repetido. */
export default function BacktestFuturesIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = BACKTEST_FUTURES_TIMELINE[beat] ?? BACKTEST_FUTURES_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);

  if (now.step < 3) {
    const done = ORDER.filter((order) => t >= landedAt(order)).length;
    const chips = [
      <Badge key="done" variant="outline" size="chip" numeric>
        {`${done} de ${FUTURES} terminaram`}
      </Badge>,
      <Figure.Legend key="beat" items={BEAT_LEGEND} />,
      <Figure.Legend key="worst" items={[{ swatch: "ink", label: `os ${FUTURES / 10} piores` }]} />,
    ];
    return (
      <Figure.Stage title={SINGLE_TITLES[now.step]!} chip={chips[now.step]}>
        {(size) => <SinglePile t={t} step={now.step} {...size} />}
      </Figure.Stage>
    );
  }

  const title =
    t < TURNS[1].starts[0] - 0.4
      ? "Primeiro: 20 futuros, duas vezes"
      : t < END
        ? "Agora: 100 futuros, duas vezes"
        : "Com 100, repetir dá quase o mesmo";

  return (
    <Figure.Stage title={title} chip={<Figure.Legend items={BEAT_LEGEND} />}>
      {(size) => <Repeats t={t} {...size} />}
    </Figure.Stage>
  );
}

function SinglePile({ t, step, width: W, height: H }: { t: number; step: number; width: number; height: number }) {
  const left = 48;
  const right = W - 8;
  const X = (value: number) => left + (value / 640) * (right - left);
  const base = H - 42;
  const pitch = Math.min(X(BIN) - X(0), ((H - 60) * 0.56) / PILE.peak);
  const radius = pitch / 2 - 0.6;
  const top = 18;
  const landing = base - PILE.peak * pitch - 16;
  const Yt = (year: number) => top + (year / BACKTEST_FUTURES.years) * (landing - top);
  const column = (i: number) => X(PILE.bins[i]! * BIN + BIN / 2);
  const rest = (i: number) => base - radius - 1 - PILE.stack[i]! * pitch;
  const peak = base - PILE.peak * pitch;
  const running = 1 - settle(t, READ - 0.6, 0.5);

  const tone = (i: number) => {
    const { value, cdi } = example.ranked[i]!;
    const plain = { fill: "fill-muted-foreground/55", stroke: "stroke-muted-foreground/55" };
    const ink = { fill: "fill-foreground", stroke: "stroke-foreground" };
    if (step === 2) return i < FUTURES / 10 && t >= MARKS[1] ? ink : plain;
    if (step === 0) return i === example.named ? ink : plain;
    if (t < lerp(SWEEP.from, SWEEP.to, i / (FUTURES - 1))) return plain;
    return value > cdi
      ? { fill: "fill-primary", stroke: "stroke-primary" }
      : { fill: "fill-destructive", stroke: "stroke-destructive" };
  };

  const flights = example.ranked.map((_, i) => {
    const order = ORDER[i]!;
    const launch = launchAt(order);
    const u = clamp((t - launch) / flight(order));
    const down = clamp((t - launch - flight(order)) / DROP);
    const at = u * POINTS;
    const k = Math.min(POINTS - 1, Math.floor(at));
    const x = X(lerp(WALKS[i]![k]!, WALKS[i]![k + 1]!, at - k));
    const y = Yt(u * BACKTEST_FUTURES.years);
    return { i, u, down, x, y };
  });
  const flying = flights.filter((flown) => flown.u > 0);

  return (
    <svg className="absolute inset-0 size-full overflow-visible">
      {/* Régua do valor final */}
      <Rule from={left} to={right} y={base} />
      {Array.from({ length: 7 }, (_, i) => i * 100).map((value) => (
        <g key={value}>
          <line x1={X(value)} x2={X(value)} y1={base} y2={base + 5} className="stroke-input" />
          <Figure.SvgText textAnchor="middle" x={X(value)} y={base + 18}>
            {value ? `${value} mil` : "0"}
          </Figure.SvgText>
        </g>
      ))}
      <Figure.SvgText kind="label" textAnchor="middle" x={(left + right) / 2} y={H - 4}>
        {`quanto você tem depois de ${BACKTEST_FUTURES.years} anos, em reais`}
      </Figure.SvgText>

      {/* Os anos descem pela figura enquanto os futuros correm */}
      {running > 0 ? (
        <g opacity={running}>
          {Array.from({ length: BACKTEST_FUTURES.years + 1 }, (_, year) => (
            <g key={year}>
              <Rule from={left} to={right} y={Yt(year)} />
              <Figure.SvgText kind="note" textAnchor="end" x={left - 6} y={Yt(year) + 4}>
                {year === 0 ? "hoje" : year === 1 ? "1 ano" : `${year} anos`}
              </Figure.SvgText>
            </g>
          ))}
          {flying.map(({ i, u, down, x, y }) => {
            const points = WALKS[i]!.slice(0, Math.ceil(u * POINTS)).map(
              (value, k) => `${X(value)},${Yt((k / POINTS) * BACKTEST_FUTURES.years)}`,
            );
            const named = i === example.named;
            return (
              <polyline
                key={i}
                points={[...points, `${x},${y}`].join(" ")}
                strokeLinejoin="round"
                strokeWidth={named ? 2 : 1.1}
                opacity={named ? 0.9 : down >= 1 ? 0.16 : 0.5}
                className={`fill-none ${tone(i).stroke}`}
              />
            );
          })}
          <circle cx={X(CAPITAL)} cy={top} r={5} className="fill-foreground" />
          <Plate x={X(CAPITAL) + 10} y={top + 6} anchor="start" tone="ink" scale={kick(t, 0.4)}>
            {thousands(CAPITAL)}
          </Plate>
        </g>
      ) : null}

      {flying.map(({ i, down, x, y }) => (
        <circle
          key={i}
          cx={lerp(x, column(i), glide(down, 0, 1))}
          cy={lerp(y, rest(i), down * down)}
          r={radius}
          className={tone(i).fill}
        />
      ))}

      {/* Passo 1: o futuro com nome, parado onde terminou */}
      {step === 0 && t >= landedAt(0) ? (
        <g opacity={settle(t, landedAt(0), 0.4) * running}>
          <line
            x1={column(example.named)}
            x2={column(example.named)}
            y1={rest(example.named) - radius}
            y2={peak + 2}
            className="stroke-foreground stroke-[1.5px]"
          />
          <Plate x={column(example.named)} y={peak + 8} tone="ink" scale={kick(t, landedAt(0))}>
            {`futuro 1: ${thousands(example.ranked[example.named]!.value)}`}
          </Plate>
        </g>
      ) : null}

      {step === 1 ? <Count t={t} width={W} X={X} peak={peak} /> : null}

      {/* Passo 3: o pior, os 10 piores e o do meio, marcados nas próprias bolinhas */}
      {step === 2
        ? [
            {
              i: 0,
              y: peak - 66,
              label: `o pior: ${thousands(example.worst)}`,
              tone: "danger",
              stroke: "stroke-destructive",
              at: MARKS[0],
            },
            {
              i: FUTURES / 10 - 1,
              y: peak - 38,
              label: `${FUTURES / 10} de ${FUTURES}: até ${thousands(example.tenth)}`,
              tone: "ink",
              stroke: "stroke-foreground",
              at: MARKS[1],
            },
            {
              i: FUTURES / 2 - 1,
              y: peak - 10,
              label: `metade: até ${thousands(example.median)}`,
              tone: "primary",
              stroke: "stroke-primary",
              at: MARKS[2],
            },
          ].map((mark) => {
            if (t < mark.at) return null;
            const x = column(mark.i);
            const y = rest(mark.i);
            // O selo abre para a esquerda da bolinha, ou para a direita quando falta lugar
            const fits = x - 16 - plateWidth(mark.label) >= 0;
            return (
              <g key={mark.i}>
                <line
                  x1={x}
                  x2={x}
                  y1={y - radius}
                  y2={lerp(y - radius, mark.y, glide(t, mark.at, 0.5))}
                  className={`stroke-[1.5px] ${mark.stroke}`}
                />
                <circle cx={x} cy={y} r={radius + 2.5} className={`fill-none stroke-2 ${mark.stroke}`} />
                <Pulse t={t} at={mark.at} x={x} y={y} className={mark.stroke} />
                <Plate
                  x={fits ? x - 16 : x + 16}
                  y={mark.y + 6}
                  anchor={fits ? "end" : "start"}
                  tone={mark.tone as PlateTone}
                  opacity={settle(t, mark.at + 0.3, 0.4)}
                  scale={kick(t, mark.at + 0.5)}
                >
                  {mark.label}
                </Plate>
              </g>
            );
          })
        : null}
    </svg>
  );
}

/** Passo 2: a contagem contra o CDI e a faixa em que o CDI dos futuros terminou. */
function Count({ t, width: W, X, peak }: { t: number; width: number; X: (value: number) => number; peak: number }) {
  const box = 268;
  const left = W - box - 4;
  const top = 4;
  const counted = glide(t, SWEEP.from, SWEEP.to - SWEEP.from);
  const median = settle(t, SWEEP.to + 0.3, 0.4);
  const range = peak - 6;
  const from = X(example.cdiLow);
  const to = X(example.cdiHigh);

  return (
    <>
      <g opacity={settle(t, READ + 0.1, 0.4)}>
        <Block x={left} y={top} width={box} height={112} radius={8} className="fill-card stroke-border" />
        <Bounce kind="huge" anchor="end" x={left + 46} y={top + 33} scale={kick(t, SWEEP.to)}>
          {Math.round(example.wins * counted)}
        </Bounce>
        <Figure.SvgText kind="title" x={left + 56} y={top + 23}>
          {`de ${FUTURES} passaram`}
        </Figure.SvgText>
        <Figure.SvgText kind="note" x={left + 56} y={top + 39}>
          do CDI do mesmo futuro
        </Figure.SvgText>
        <Bounce
          kind="big"
          anchor="end"
          x={left + 46}
          y={top + 62}
          scale={kick(t, SWEEP.to)}
          className="fill-destructive"
        >
          {Math.round((FUTURES - example.wins) * counted)}
        </Bounce>
        <Figure.SvgText kind="note" x={left + 56} y={top + 61}>
          ficaram atrás dele
        </Figure.SvgText>
        <Rule from={left + 12} to={left + box - 12} y={top + 73} opacity={median} />
        <g opacity={median}>
          <Figure.SvgText kind="note" x={left + 14} y={top + 90}>
            {`No futuro do meio, R$ ${Math.round(example.medianRatio * 100)}`}
          </Figure.SvgText>
          <Figure.SvgText kind="note" x={left + 14} y={top + 105}>
            para cada R$ 100 do CDI dele.
          </Figure.SvgText>
        </g>
      </g>
      <g opacity={settle(t, READ + 0.4, 0.4)}>
        <path d={`M${from},${range + 5}v-6H${to}v6`} className="fill-none stroke-foreground stroke-[1.5px]" />
        <Plate x={(from + to) / 2} y={range - 8} stroke="stroke-input">
          {`o CDI terminou entre ${example.cdiLow} e ${example.cdiHigh} mil`}
        </Plate>
      </g>
    </>
  );
}

/** Passo 4: à esquerda 20 futuros, à direita 100, cada lado rodado duas vezes. */
function Repeats({ t, width: W, height: H }: { t: number; width: number; height: number }) {
  const gap = 28;
  const panel = (W - gap) / 2;
  const base = H - 44;
  const drop = 196;
  const pitch = Math.min(((panel - 8) / 800) * WIDE_BIN, (base - drop) / WIDE_PEAK);
  const radius = pitch / 2 - 0.6;
  const ruler = 84;

  return (
    <svg className="absolute inset-0 size-full overflow-visible">
      <line x1={W / 2} x2={W / 2} y1={6} y2={H - 26} className="stroke-border" />
      {RAINS.map((rounds, side) => {
        const x = side * (panel + gap);
        const mid = x + panel / 2;
        const X = (value: number) => x + 4 + (value / 800) * (panel - 8);
        // A régua de "em cada 100" vai de 40 a 80
        const S = (share: number) => x + 22 + ((share - 40) / 40) * (panel - 44);
        const { starts, spread } = TURNS[side]!;
        const [endFirst, endSecond] = [starts[0] + spread + FALL, starts[1] + spread + FALL];
        const [first, second] = [rounds[0]!.share, rounds[1]!.share];
        const gapAt = endSecond + 0.3;
        const grown = lerp(S(first), S(second), glide(t, gapAt, 0.6));
        const say = gapAt + 0.6;
        const verdict = VERDICTS[side]!;
        const round = t < starts[1] ? 0 : 1;
        const leaving = round ? 1 : 1 - settle(t, starts[1] - 0.4, 0.35);
        const rain = rounds[round]!;

        return (
          <g key={side}>
            <Figure.SvgText kind="title" textAnchor="middle" x={mid} y={14}>
              {`${rain.net.length} futuros`}
            </Figure.SvgText>
            <Figure.SvgText kind="note" textAnchor="middle" x={mid} y={31}>
              de cada 100, quantos passaram do CDI
            </Figure.SvgText>
            <Rule from={S(40)} to={S(80)} y={ruler} />
            {[40, 50, 60, 70, 80].map((value) => (
              <g key={value}>
                <line x1={S(value)} x2={S(value)} y1={ruler - 3} y2={ruler + 3} className="stroke-input" />
                <Figure.SvgText textAnchor="middle" x={S(value)} y={ruler + 19}>
                  {value}
                </Figure.SvgText>
              </g>
            ))}
            <line
              x1={S(example.reference)}
              x2={S(example.reference)}
              y1={ruler - 14}
              y2={ruler + 8}
              className="stroke-foreground stroke-[1.5px] [stroke-dasharray:3_2]"
            />
            <Figure.SvgText kind="note" textAnchor="middle" x={mid} y={148}>
              {`tracejado: os ${example.referenceRuns} futuros juntos, ${example.reference}`}
            </Figure.SvgText>
            {t >= gapAt ? (
              <rect
                x={Math.min(S(first), grown)}
                y={ruler - 6}
                width={Math.abs(grown - S(first))}
                height={12}
                opacity={0.45}
                className={verdict.bar}
              />
            ) : null}

            {/* O resultado de cada rodada aparece quando a chuva dela termina, e o da primeira fica */}
            {t >= endFirst ? (
              <>
                <circle cx={S(first)} cy={ruler} r={5} className="fill-card stroke-foreground stroke-2" />
                <Pulse t={t} at={endFirst} x={S(first)} y={ruler} />
                <Plate
                  x={S(first)}
                  y={62}
                  stroke="stroke-input"
                  opacity={settle(t, endFirst, 0.4)}
                  scale={kick(t, endFirst + 0.2)}
                >
                  {`1ª rodada: ${first}`}
                </Plate>
              </>
            ) : null}
            {t >= endSecond ? (
              <>
                <circle cx={S(second)} cy={ruler} r={5} className="fill-foreground" />
                <Pulse t={t} at={endSecond} x={S(second)} y={ruler} />
                <Plate
                  x={S(second)}
                  y={126}
                  tone="ink"
                  opacity={settle(t, endSecond, 0.4)}
                  scale={kick(t, endSecond + 0.2)}
                >
                  {`2ª rodada: ${second}`}
                </Plate>
              </>
            ) : null}
            <Plate
              x={mid}
              y={178}
              tone={verdict.tone}
              opacity={settle(t, say, 0.4)}
              scale={kick(t, say + 0.3) * kick(t, END)}
            >
              {`mudou ${Math.abs(second - first)}: ${verdict.phrase}`}
            </Plate>

            {/* A chuva: o monte da primeira rodada sai antes de a segunda cair */}
            <Rule from={x} to={x + panel} y={base} />
            {[0, 400, 800].map((value) => (
              <g key={value}>
                <line x1={X(value)} x2={X(value)} y1={base} y2={base + 5} className="stroke-input" />
                <Figure.SvgText
                  textAnchor={value === 800 ? "end" : value ? "middle" : "start"}
                  x={X(value)}
                  y={base + 18}
                >
                  {value ? `${value} mil` : "0"}
                </Figure.SvgText>
              </g>
            ))}
            <g opacity={leaving}>
              {rain.net.map((value, i) => {
                const fallen = clamp((t - starts[round] - (rain.order[i]! / (rain.net.length - 1)) * spread) / FALL);
                if (fallen <= 0) return null;
                const color =
                  fallen < 1 ? "fill-muted-foreground/55" : value > rain.cdi[i]! ? "fill-primary" : "fill-destructive";
                return (
                  <circle
                    key={i}
                    cx={X(rain.bins[i]! * WIDE_BIN + WIDE_BIN / 2)}
                    cy={lerp(drop, base - radius - 1 - rain.stack[i]! * pitch, fallen * fallen)}
                    r={radius}
                    className={color}
                  />
                );
              })}
            </g>
            {t < starts[0] ? (
              <Figure.SvgText kind="note" textAnchor="middle" x={mid} y={base - 14}>
                a seguir
              </Figure.SvgText>
            ) : null}
          </g>
        );
      })}
      <Figure.SvgText kind="label" textAnchor="middle" x={W / 2} y={H - 6}>
        {`reais depois de ${BACKTEST_FUTURES.years} anos`}
      </Figure.SvgText>
    </svg>
  );
}
