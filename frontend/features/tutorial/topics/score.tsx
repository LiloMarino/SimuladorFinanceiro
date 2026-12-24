import { cn } from "@/shared/lib/utils";
import { displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf, type Point } from "../figure/plot";
import { SceneDot, ScenePath, ScenePill } from "../figure/scene-chart";
import { during, glide, kick, lerp, lineScale, linear, settle, type PriceScale } from "../figure/scene-math";
import { Block, Bounce, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { MATCH_SCORE, matchScoreExample, YEAR_SESSIONS } from "../lib/analysis-examples";
import { MATCH_SCORE_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { match, crashed, cdiLine, ibovespaLine } = matchScoreExample();
const POINTS = match.axes.map(Math.round);
const CRASH_POINTS = crashed.axes.map(Math.round);
const total = (points: readonly number[]) => points.reduce((sum, value) => sum + value, 0);
const END = match.line.at(-1)!;

const whole = (rate: number) => displayPercent(rate, 0);
const share = (rate: number) => displayPercent(rate, 1, { trim: true });
const ratio = (value: number) => displayNumber(value, 2);

/** Os instantes da cena, em segundos. */
const AT = {
  run: 0.6,
  runFor: 4.6,
  ret: 6,
  retPts: 9.4,
  risk: 13,
  under: 15.4,
  riskPts: 18.6,
  cons: 22.2,
  above: 24.6,
  consPts: 27.4,
  eff: 31,
  effPts: 34,
  sum: 38,
  crash: 43,
  crashPts: 46.6,
  read: 51.4,
} as const;

const LINES: NarrationLines = [
  [0, "Uma partida de um ano. A nota lê esta linha de quatro jeitos."],
  [
    AT.ret,
    `**Retorno**: rendeu ${whole(match.total)}, contra ${share(MATCH_SCORE.cdi)} do CDI e ${share(MATCH_SCORE.ibovespa)} do Ibovespa.`,
  ],
  [AT.retPts, `Ganhar com folga dos dois passa de 100: **${POINTS[0]} pontos**.`],
  [AT.risk, `**Risco**: a maior queda foi de ${whole(match.drawdown)}…`],
  [AT.under, `…e levou ${match.under} pregões para voltar ao topo.`],
  [AT.riskPts, `Com o balanço e o pior mês na conta: **${POINTS[1]} pontos**.`],
  [AT.cons, `**Consistência**: ${match.positive} dos 12 meses fecharam no positivo.`],
  [AT.above, `Em ${match.above} deles, o ganho passou do CDI.`],
  [AT.consPts, `São **${POINTS[2]} pontos**.`],
  [AT.eff, "**Eficiência**: quanto ela ganhou para cada ponto de balanço."],
  [AT.effPts, `Sharpe de ${ratio(match.sharpe)} e Sortino de ${ratio(match.sortino)}: **${POINTS[3]} pontos**.`],
  [AT.sum, `A soma é a nota: ${POINTS.join(" + ")} = **${total(POINTS)}**.`],
  [AT.crash, `E se a queda do meio fosse de **${whole(crashed.drawdown)}**, com o mesmo fim?`],
  [AT.crashPts, `O risco cai de ${POINTS[1]} para **${CRASH_POINTS[1]}**, e a nota vai a **${total(CRASH_POINTS)}**.`],
  [AT.read, "Perto de **100 em cada eixo** é bom: 400 é bom em tudo."],
];

const AXES = [
  { name: "Retorno", at: AT.ret, pointsAt: AT.retPts, fill: "fill-primary" },
  { name: "Risco", at: AT.risk, pointsAt: AT.riskPts, fill: "fill-destructive" },
  { name: "Consistência", at: AT.cons, pointsAt: AT.consPts, fill: "fill-success" },
  { name: "Eficiência", at: AT.eff, pointsAt: AT.effPts, fill: "fill-split" },
] as const;

/** A linha de uma partida lida pelos quatro eixos da nota, e a mesma partida com uma queda funda no meio. */
export default function ScoreIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = MATCH_SCORE_TIMELINE[beat] ?? MATCH_SCORE_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="A nota da partida: a linha da carteira lida por retorno, risco, consistência e eficiência, e a soma dos pontos"
    >
      {(size) => (
        <>
          <MatchLine t={t} {...size} />
          <Bars t={t} {...size} />
        </>
      )}
    </Narrated>
  );
}

type ChartProps = { t: number; width: number; height: number };

/** A linha da partida, com o pedaço que cada eixo lê aceso. */
function MatchLine({ t, width, height }: ChartProps) {
  const top = 12;
  const base = height * 0.5;
  const scale = lineScale({
    x: 46,
    y: top,
    w: width - 138,
    h: base - top,
    top: 1.33,
    bottom: 0.76,
    n: YEAR_SESSIONS,
  });
  const right = scale.box.x + scale.box.w;
  const crash = glide(t, AT.crash + 0.4, 1.4);
  const run = linear(t, AT.run, AT.runFor) * YEAR_SESSIONS;
  const line = crash > 0 ? match.line.map((value, session) => lerp(value, crashed.line[session]!, crash)) : match.line;

  return (
    <>
      {[0.8, 1, 1.2].map((level) => (
        <g key={level}>
          <Rule from={scale.box.x} to={right} y={scale.y(level)} />
          <SvgText textAnchor="end" x={scale.box.x - 8} y={scale.y(level) + 4}>
            {`${level < 1 ? "−" : level > 1 ? "+" : ""}${whole(Math.abs(level - 1))}`}
          </SvgText>
        </g>
      ))}
      <Months t={t} scale={scale} top={top} base={base} />
      <Risk t={t} scale={scale} line={line} top={top} base={base} />
      <Return t={t} scale={scale} />
      <Efficiency t={t} scale={scale} />
      {crash > 0 ? (
        <ScenePath
          scale={scale}
          values={match.line}
          progress={YEAR_SESSIONS}
          className="stroke-input"
          width={2}
          dash="4 4"
        />
      ) : null}
      <ScenePath scale={scale} values={line} progress={Math.max(0.01, run)} />
      {run < YEAR_SESSIONS ? (
        <SceneDot x={scale.x(run)} y={scale.y(line[Math.round(run)]!)} r={5} className="fill-foreground" />
      ) : null}
      <SvgText
        kind="value"
        x={right + 14}
        y={scale.y(END) + 6}
        opacity={settle(t, AT.run + AT.runFor)}
        className="text-lg font-bold"
      >
        {`+${whole(match.total)}`}
      </SvgText>
    </>
  );
}

type LayerProps = { t: number; scale: PriceScale };

/** Os 12 meses atrás da linha: verdes os positivos, mais fortes os que passaram do CDI. */
function Months({ t, scale, top, base }: LayerProps & { top: number; base: number }) {
  const live = during(t, AT.cons, AT.eff, 0.4);
  if (live <= 0) return null;
  const month = YEAR_SESSIONS / 12;
  const width = scale.x(month) - scale.x(0) - 2;

  return (
    <g opacity={live}>
      {match.calendar.map(({ positive, aboveCdi }, index) => {
        const x = scale.x(index * month) + 1;
        const shown = settle(t, AT.cons + 0.2 + index * 0.12);
        const stressed = settle(t, AT.above + index * 0.06);
        const strength = aboveCdi ? lerp(0.16, 0.3, stressed) : 0.16;
        return (
          <g key={index}>
            <Block
              x={x}
              y={top}
              width={width}
              height={base - top}
              radius={3}
              className={positive ? "fill-success" : "fill-destructive"}
              opacity={shown * (positive ? strength : 0.2)}
            />
            {aboveCdi ? (
              <SvgText
                kind="strong"
                textAnchor="middle"
                x={x + width / 2}
                y={base - 8}
                opacity={stressed}
                className="fill-success text-sm font-bold"
              >
                ✓
              </SvgText>
            ) : null}
          </g>
        );
      })}
    </g>
  );
}

/** Do topo ao fundo da maior queda, e o tempo que a linha passou abaixo desse topo. */
function Risk({ t, scale, line, top, base }: LayerProps & { line: readonly number[]; top: number; base: number }) {
  const again = settle(t, AT.crash + 1);
  const live = Math.max(during(t, AT.risk, AT.cons, 0.4), again);
  if (live <= 0) return null;
  const read = glide(t, AT.crash + 0.4, 1.4) > 0.5 ? crashed : match;
  const fromX = scale.x(read.top);
  const lowX = scale.x(read.low);
  const backX = scale.x(read.back);
  const peakY = scale.y(line[read.top]!);
  const lowY = scale.y(line[read.low]!);
  const waited = again > 0 ? 1 : glide(t, AT.under, 1);
  const toX = lerp(lowX, backX, waited);

  return (
    <g opacity={live}>
      <Block
        x={fromX}
        y={top}
        width={toX - fromX}
        height={base - top}
        radius={3}
        className="fill-destructive"
        opacity={0.1}
      />
      <line
        x1={fromX}
        x2={toX}
        y1={peakY}
        y2={peakY}
        strokeWidth={1.5}
        strokeDasharray="5 4"
        className="stroke-destructive"
      />
      <path
        d={`M${lowX},${peakY}V${lowY - 7}M${lowX - 5},${lowY - 13}L${lowX},${lowY - 6}L${lowX + 5},${lowY - 13}`}
        strokeWidth={2.5}
        className="fill-none stroke-destructive"
      />
      <ScenePill x={lowX - 12} y={lowY + 6} tone="bad" anchor="end" size={14.5}>
        {`−${whole(read.drawdown)}`}
      </ScenePill>
      <SvgText
        kind="label"
        halo
        textAnchor="middle"
        x={backX + 8}
        y={base - 8}
        opacity={waited}
        className="fill-destructive text-[13.5px]"
      >
        {`${read.under} pregões abaixo do topo`}
      </SvgText>
    </g>
  );
}

/** O CDI e o Ibovespa do ano, com o quanto a carteira ficou acima do CDI marcado no fim. */
function Return({ t, scale }: LayerProps) {
  const live = during(t, AT.ret, AT.risk, 0.4);
  if (live <= 0) return null;
  const drawn = glide(t, AT.ret, 1) * YEAR_SESSIONS;
  const right = scale.box.x + scale.box.w;
  const cdiY = scale.y(1 + MATCH_SCORE.cdi);

  return (
    <g opacity={live}>
      <ScenePath scale={scale} values={cdiLine} progress={drawn} width={2} dash="5 4" />
      <ScenePath
        scale={scale}
        values={ibovespaLine}
        progress={drawn}
        className="stroke-muted-foreground"
        width={2}
        dash="2 4"
      />
      <line x1={right + 5} x2={right + 5} y1={scale.y(END)} y2={cdiY} strokeWidth={6} className="stroke-success" />
      <SvgText kind="strong" x={right + 14} y={cdiY - 2} className="text-[13px]">
        {`CDI ${share(MATCH_SCORE.cdi)}`}
      </SvgText>
      <SvgText kind="note" x={right + 14} y={scale.y(1 + MATCH_SCORE.ibovespa) + 13} className="text-[13px]">
        {`Ibov ${share(MATCH_SCORE.ibovespa)}`}
      </SvgText>
    </g>
  );
}

const SPREAD = 0.085;
const QUARTERS = [0, 63, 126, 189, 252];

/** A subida reta do começo ao fim e a faixa de balanço em volta dela. */
function Efficiency({ t, scale }: LayerProps) {
  const live = during(t, AT.eff, AT.sum, 0.4);
  if (live <= 0) return null;
  const along = (offset: number): Point[] =>
    QUARTERS.map((session) => [scale.x(session), scale.y(END ** (session / YEAR_SESSIONS) + offset)]);

  return (
    <g opacity={live}>
      <path
        d={`${pathOf([...along(SPREAD), ...along(-SPREAD).reverse()])}Z`}
        opacity={0.14 * glide(t, AT.eff, 0.8)}
        className="fill-split"
      />
      <path d={pathOf(along(0))} strokeWidth={2.5} strokeDasharray="7 5" className="fill-none stroke-split" />
      <SvgText
        kind="strong"
        halo
        x={scale.x(30)}
        y={scale.y(1.25)}
        opacity={settle(t, AT.eff + 0.8)}
        className="fill-split text-[13.5px]"
      >
        o ganho: a subida
      </SvgText>
      <SvgText
        kind="strong"
        halo
        textAnchor="end"
        x={scale.x(248)}
        y={scale.y(0.96)}
        opacity={settle(t, AT.eff + 1.6)}
        className="fill-split text-[13.5px]"
      >
        o balanço: o quanto se afasta dela
      </SvgText>
    </g>
  );
}

const LABEL_WIDTH = 112;

/** Uma barra por eixo, cada uma com a marca de 100, e a soma ao lado. */
function Bars({ t, width, height }: ChartProps) {
  const top = height * 0.57;
  const row = (height - top - 34) / 4;
  const thick = row - 12;
  const x = (points: number) => LABEL_WIDTH + (points / 130) * (width - LABEL_WIDTH - 150);
  const hundred = x(100);
  const sum = AXES.map((_, index) =>
    Math.round(lerp(match.axes[index]!, crashed.axes[index]!, glide(t, AT.crashPts, 1))),
  );
  const read = t >= AT.read;

  return (
    <>
      <line
        x1={hundred}
        x2={hundred}
        y1={top - 4}
        y2={top + row * 4}
        strokeWidth={1.5}
        strokeDasharray="4 4"
        opacity={settle(t, AT.retPts)}
        className="stroke-foreground"
      />
      <Bounce
        x={hundred}
        y={top + row * 4 + 20}
        scale={kick(t, AT.read + 0.1)}
        opacity={settle(t, AT.retPts)}
        className={cn("text-[13.5px]", read ? "font-sans font-bold" : "font-medium")}
      >
        {read ? "100: bom" : "100"}
      </Bounce>
      {AXES.map((axis, index) => {
        const y = top + index * row;
        const full = lerp(match.axes[index]!, crashed.axes[index]!, glide(t, AT.crashPts, 1));
        const value = full * glide(t, axis.pointsAt, 1);
        const reading = t >= axis.at && t < (AXES[index + 1]?.at ?? AT.sum);
        const hit = index === 1 && t >= AT.crash;
        const lit = reading || hit;
        const faded = t >= AT.crash && !hit && !read;
        return (
          <g key={axis.name}>
            <SvgText
              kind="strong"
              x={0}
              y={y + thick / 2 + 5}
              className={cn("text-[14.5px]", lit ? cn(axis.fill, "font-bold") : t < axis.at && "fill-muted-foreground")}
            >
              {axis.name}
            </SvgText>
            <Block
              x={LABEL_WIDTH}
              y={y}
              width={x(130) - LABEL_WIDTH}
              height={thick}
              radius={5}
              className="fill-muted"
              opacity={0.7}
            />
            <Block
              x={LABEL_WIDTH}
              y={y}
              width={x(value) - LABEL_WIDTH}
              height={thick}
              radius={5}
              className={axis.fill}
              opacity={faded ? 0.45 : 0.9}
            />
            {hit ? (
              <Block
                x={x(value)}
                y={y}
                width={x(match.axes[index]!) - x(value)}
                height={thick}
                radius={4}
                className="fill-none stroke-destructive [stroke-dasharray:4_3]"
                opacity={glide(t, AT.crashPts, 1)}
              />
            ) : null}
            <Bounce
              x={x(130) + 12}
              y={y + thick / 2 + 6}
              anchor="start"
              scale={hit ? kick(t, AT.crashPts + 0.9) : 1}
              opacity={settle(t, axis.pointsAt)}
              className="text-lg font-bold"
            >
              {String(Math.round(value))}
            </Bounce>
          </g>
        );
      })}
      <g opacity={settle(t, AT.sum)}>
        <SvgText kind="note" textAnchor="end" x={width} y={top + row * 1.7} className="text-[15px] font-medium">
          nota
        </SvgText>
        <Bounce
          x={width}
          y={top + row * 1.7 + 38}
          anchor="end"
          scale={kick(t, AT.sum + 0.2, AT.crashPts + 0.9)}
          className="text-[38px] font-bold"
        >
          {String(total(sum))}
        </Bounce>
      </g>
    </>
  );
}
