import { Badge } from "@/shared/components/ui/badge";
import { displayMoney } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { ClosingMarkets } from "../figure/market-panel";
import { useSceneClock } from "../figure/motion-core";
import { Narrated } from "../figure/narrated";
import { lerp, linear, overshoot, settle } from "../figure/scene-math";
import { Plate } from "../figure/shapes";
import { ChartGrid, DayDrop, PlotClip, SeriesLine, SignalMark, StretchResult } from "../figure/signal-chart";
import { chartScale, type ChartScale, signedChange } from "../figure/signal-scale";
import { SUMMARY_TIMELINE } from "../lib/concept-examples";
import { CLOSES, summaryReading, summaryScore, type Vote } from "../lib/indicator-examples";
import type { Signal } from "../lib/signal-trades";
import type { IllustrationProps } from "../lib/topics";

const { early, bottom, exit, call, top, gained, missed } = summaryReading();

const VOTE_LABEL = { buy: "Compra", neutral: "Neutro", sell: "Venda" } as const satisfies Record<Vote, string>;
const VOTE_BADGE = { buy: "success", neutral: "secondary", sell: "destructive" } as const satisfies Record<
  Vote,
  string
>;

const BANDS = [
  { label: "Venda forte", from: -100, to: -50, tone: "destructive" },
  { label: "Venda", from: -50, to: -20, tone: "warning" },
  { label: "Neutro", from: -20, to: 20, tone: "info" },
  { label: "Compra", from: 20, to: 50, tone: "success" },
  { label: "Compra forte", from: 50, to: 100, tone: "success" },
] as const;

const TICKS = [-100, -50, -20, 20, 50, 100].map((value) => ({ value, label: `${value}%` }));

const percent = (score: number) => `${Math.round(score * 100)}%`.replace("-", "−");
const bandOf = (score: number) => BANDS.find((band) => score * 100 >= band.from && score * 100 < band.to)!.label;

const CALL = summaryScore(call.day - 1);
const EARLY = summaryScore(early.day - 1);
const EXIT = summaryScore(exit.day - 1);
/** A conta da nota por extenso. */
const sum = ({ buys, sells, counted, score }: typeof CALL) => `(${buys} − ${sells}) ÷ ${counted} = ${percent(score)}`;

const [, B2, B3, B4, B5] = SUMMARY_TIMELINE.map((cue) => cue.start) as [number, number, number, number, number];

/** Os instantes da cena, em segundos. */
const AT = {
  votes: 2.4,
  score: B2 + 1,
  run: B3 + 0.8,
  gain: B3 + 4.4,
  fall: B4 + 3.6,
  exit: B4 + 7,
  missed: B4 + 10.4,
  late: B4 + 14.2,
};

const LINES: readonly (readonly [number, string])[] = [
  [0, `No dia ${call.day}, a ${displayMoney(call.price)}, cada indicador vota pela regra dele.`],
  [5.6, `**${CALL.buys}** compras, **${CALL.sells}** vendas, ${CALL.counted} votos.`],
  [B2, "Compras menos vendas, dividido por quem votou. O neutro conta na divisão."],
  [AT.score + 3.4, `${sum(CALL)}: **${bandOf(CALL.score)}**.`],
  [B3, `Do dia ${call.day} ao ${top.day}, de ${displayMoney(call.price)} a ${displayMoney(top.price)}.`],
  [AT.gain, `A ação subiu **${signedChange(gained.change)}**.`],
  [B4, `No dia ${early.day} deu **${bandOf(EARLY.score)}**, a ${displayMoney(early.price)}.`],
  [AT.fall, `E o preço ainda caiu, até ${displayMoney(bottom.price)}.`],
  [AT.exit, `No dia ${exit.day} deu **${bandOf(EXIT.score)}**, a ${displayMoney(exit.price)}, no começo da alta.`],
  [AT.missed, `Quem saiu ali ficou fora de **${signedChange(missed.change)}**.`],
  [AT.late, "A maioria dos votos vem de médias, e média chega atrasada."],
  [B5, "A nota é um retrato do dia: às vezes acerta, às vezes chega tarde."],
];

/** O dia até onde o preço está desenhado. */
function head(t: number) {
  if (t < B3) return lerp(19, call.day, linear(t, 0, 2));
  if (t < B4) return lerp(call.day, top.day, linear(t, AT.run, 3.4));
  if (t < AT.exit) return lerp(early.day, bottom.day, linear(t, AT.fall, 1.8));
  if (t < AT.missed) return lerp(bottom.day, exit.day, linear(t, AT.exit, 0.9));
  return lerp(exit.day, top.day, linear(t, AT.missed, 3));
}

/** O dia dos votos: o da Compra forte e, nos erros, o do preço até a Venda, onde a votação para. */
function votingDay(t: number) {
  if (t < B4) return call.day;
  return t < AT.missed ? Math.floor(head(t)) : exit.day;
}

/** O Resumo técnico: os votos, a nota, o acerto, os dois erros e os dois lado a lado. */
export default function TechnicalSummaryIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = SUMMARY_TIMELINE[beat] ?? SUMMARY_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  const closing = t >= B5 + 0.2;

  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Os votos dos indicadores, a régua da nota e o preço da ação"
      above={
        <>
          {closing ? null : <Votes t={t} />}
          <Ruler t={t} closing={closing} />
        </>
      }
    >
      {(size) =>
        closing ? (
          <ClosingMarkets t={t} at={B5} closes={CLOSES} markets={MARKETS} {...size} />
        ) : (
          <Chart t={t} {...size} />
        )
      }
    </Narrated>
  );
}

/** Os votos dos sete indicadores, que entram um a um, e o ATR, que fica fora. */
function Votes({ t }: { t: number }) {
  const { votes } = summaryScore(votingDay(t) - 1);
  const lit = (index: number) => t >= AT.votes + index * 0.4;

  return (
    <div className="grid shrink-0 grid-cols-[repeat(4,auto)] gap-1.5">
      {votes.map((vote, index) => (
        <Figure.Part
          key={vote.name}
          lit={lit(index)}
          className="flex items-center justify-between gap-1 rounded-md border bg-card px-2 py-1.5 text-xs"
        >
          <span className="font-medium whitespace-nowrap">{vote.name}</span>
          {vote.vote === null ? (
            <span className="text-muted-foreground">sem pregões</span>
          ) : (
            <Badge variant={VOTE_BADGE[vote.vote]} size="sm">
              {VOTE_LABEL[vote.vote]}
            </Badge>
          )}
        </Figure.Part>
      ))}
      <Figure.Part
        lit={lit(votes.length)}
        className="flex items-center justify-between gap-1 rounded-md border border-dashed px-2 py-1.5 text-xs text-muted-foreground"
      >
        <span>ATR</span>
        <span>sem lado</span>
      </Figure.Part>
    </div>
  );
}

/** A régua da nota: a do dia em cena e, no fim, a dos dois dias comparados. */
function Ruler({ t, closing }: { t: number; closing: boolean }) {
  const now = summaryScore(votingDay(t) - 1);
  const scored = t >= AT.score;
  const markers = closing
    ? [
        { value: CALL.score * 100, label: `dia ${call.day}: ${percent(CALL.score)}` },
        { value: EXIT.score * 100, label: `dia ${exit.day}: ${percent(EXIT.score)}` },
      ]
    : scored
      ? [{ value: now.score * 100, label: sum(now) }]
      : [];

  return (
    <div className="shrink-0">
      <Figure.ScoreBar
        min={-100}
        max={100}
        ticks={TICKS}
        bands={BANDS.map((band) => ({ ...band, hit: !closing && scored && band.label === bandOf(now.score) }))}
        markers={markers}
      />
    </div>
  );
}

/** O preço, com o dia de cada nota citada. */
function Chart({ t, width, height }: { t: number; width: number; height: number }) {
  const scale = chartScale(
    { left: 34, right: width - 8, top: 12, bottom: height - 26 },
    { x0: 18.5, x1: 58, y0: 22, y1: 40.5 },
  );
  const day = head(t);
  const wrong = t >= B4;
  const pills = wrong
    ? [early.day, ...(t >= AT.exit + 0.9 ? [exit.day] : []), ...(day >= top.day ? [top.day] : [])]
    : [call.day, ...(day >= top.day ? [top.day] : [])];

  return (
    <g>
      <ChartGrid scale={scale} lastDay={CLOSES.length} pills={t >= 2 ? pills : []} />
      <PlotClip scale={scale}>
        <SeriesLine scale={scale} values={CLOSES} to={day} width={2.4} className="stroke-foreground" />
      </PlotClip>

      {!wrong && t >= 2 ? <Call t={t} at={2} scale={scale} signal={call} side="buy" text={bandOf(CALL.score)} /> : null}
      {wrong ? (
        <>
          <Call t={t} at={B4 + 0.4} scale={scale} signal={early} side="buy" text={bandOf(EARLY.score)} />
          <Call t={t} at={AT.exit + 0.9} scale={scale} signal={exit} side="sell" text={bandOf(EXIT.score)} />
          {t >= AT.fall + 1.8 ? (
            <Plate x={scale.X(bottom.day)} y={scale.Y(bottom.price) + 22} scale={overshoot(t, AT.fall + 1.8)}>
              {displayMoney(bottom.price)}
            </Plate>
          ) : null}
        </>
      ) : null}
      {day >= top.day ? (
        <g>
          <DayDrop scale={scale} day={top.day} value={top.price} />
          <circle cx={scale.X(top.day)} cy={scale.Y(top.price)} r={4.5} className="fill-foreground" />
          <Plate x={scale.X(top.day) - 9} y={scale.Y(top.price) + 1} anchor="end">
            {displayMoney(top.price)}
          </Plate>
        </g>
      ) : null}

      <StretchResult
        x={scale.X(27)}
        y={scale.box.top + 22}
        change={gained.change}
        note={`${displayMoney(call.price)} a ${displayMoney(top.price)}`}
        scale={overshoot(t, AT.gain)}
        opacity={settle(t, AT.gain) * (1 - settle(t, B4, 0.3))}
      />
      {wrong && t >= AT.missed + 2.8 ? (
        <Plate x={scale.X(40)} y={scale.box.top + 20} tone="ink" scale={overshoot(t, AT.missed + 2.8)}>
          {`ficou de fora: ${signedChange(missed.change)}`}
        </Plate>
      ) : null}
    </g>
  );
}

/** O sinal de um dia no preço, com a nota dele. */
function Call({
  t,
  at,
  scale,
  signal,
  side,
  text,
}: {
  t: number;
  at: number;
  scale: ChartScale;
  signal: Signal;
  side: "buy" | "sell";
  text: string;
}) {
  if (t < at) return null;

  return (
    <g>
      <DayDrop scale={scale} day={signal.day} value={signal.price} progress={settle(t, at, 0.5)} />
      <SignalMark scale={scale} day={signal.day} value={signal.price} side={side} size={overshoot(t, at)} />
      <Plate
        x={scale.X(signal.day) + (side === "buy" ? -10 : 10)}
        y={scale.Y(signal.price) - 12}
        anchor={side === "buy" ? "end" : "start"}
        scale={overshoot(t, at + 0.2)}
      >
        {`${text} · ${displayMoney(signal.price)}`}
      </Plate>
    </g>
  );
}

const CAM = { x0: 24, x1: 58, y0: 22, y1: 40 };

const MARKETS = [
  { title: `Compra forte no dia ${call.day}`, trades: gained.trades, from: early.day, cam: CAM },
  { title: `Venda no dia ${exit.day}`, trades: missed.trades, from: early.day, cam: CAM, missed: true },
];
