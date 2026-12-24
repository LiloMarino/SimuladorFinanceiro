import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf, pointsTo, valueAtIndex, type Point } from "../figure/plot";
import { SceneDot, ScenePath, ScenePill } from "../figure/scene-chart";
import { glide, kick, lerp, lineScale, linear, overshoot, settle, type PriceScale } from "../figure/scene-math";
import { Block, Bounce, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { PORTFOLIO_RETURNS, portfolioReturnsExample, YEAR_SESSIONS } from "../lib/analysis-examples";
import { PORTFOLIO_RETURNS_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const {
  pocket: POCKET,
  first: FIRST,
  contributionSession: CONTRIBUTION,
  riseAtContribution,
  yearRise,
  quarterRise,
  cdi: CDI,
} = PORTFOLIO_RETURNS;
const {
  share: SHARE,
  second: SECOND,
  bought,
  ana,
  beto,
  anaGain,
  betoGain,
  accumulated,
  quarters,
  annual,
} = portfolioReturnsExample();
const PRICE_AT_CONTRIBUTION = displayNumber(SHARE[CONTRIBUTION]!);
const CLOSING_PRICE = displayNumber(SHARE.at(-1)!);
const BOUGHT = displayNumber(bought, 0);

/** Os instantes da cena, em segundos. */
const AT = {
  ana: 3,
  beto: 6,
  run: 9.5,
  late: 15.2,
  go: 20.6,
  ends: 22.4,
  pocket: 26.6,
  why: 31.4,
  share: 34.6,
  more: 38,
  both: 42.6,
  year: 47.4,
  quarter: 50.6,
  rest: 53.6,
  yearSaid: 57,
} as const;

const RUN_FOR = 5;
const GO_FOR = 1.4;

const money = displayMoneyWhole;
const percent = (rate: number) => displayPercent(rate, 1, { trim: true });

const LINES: NarrationLines = [
  [0, `Ana e Beto compram as mesmas ações, com **${money(POCKET)}** do bolso cada um.`],
  [AT.ana, "**Ana** põe tudo no começo."],
  [AT.beto, `**Beto** começa com ${money(FIRST)} e guarda o resto.`],
  [AT.run, "O ano passa e as ações sobem."],
  [AT.late, `Com a alta já em ${percent(riseAtContribution)}, Beto põe os outros **${money(SECOND)}**.`],
  [AT.go, `Falta pouco: as ações fecham o ano em ${percent(yearRise)}.`],
  [AT.ends, `Ana termina com **${money(ana.at(-1)!)}**. Beto, com **${money(beto.at(-1)!)}**.`],
  [AT.pocket, `**Sobre o aportado**: Ana ganhou **${percent(anaGain)}** e Beto, **${percent(betoGain)}** do que pôs.`],
  [AT.why, "As ações foram as mesmas. O que mudou foi o dia do aporte."],
  [AT.share, "A **cota** mede só as ações. O aporte não mexe nela."],
  [
    AT.more,
    `Os ${money(SECOND)} compram mais cotas pelo preço do dia: ${displayNumber(SECOND, 0)} ÷ ${PRICE_AT_CONTRIBUTION} = ${BOUGHT}.`,
  ],
  [AT.both, `De 1,00 a ${CLOSING_PRICE}: **acumulado** de **+${percent(accumulated)}** para os dois.`],
  [AT.year, "O **anual** põe esse ritmo em um ano, para comparar prazos diferentes."],
  [AT.quarter, `Uma cota que subiu **${percent(quarterRise)} em 3 meses**…`],
  [AT.rest, "…e repete isso nos outros três trimestres…"],
  [AT.yearSaid, `…chega a **${percent(annual)}** no ano, menos que os ${percent(CDI)} do CDI.`],
];

const PEOPLE = [
  { name: "Ana", values: ana, first: POCKET, gain: anaGain, at: AT.ana, line: "stroke-primary", fill: "fill-primary" },
  { name: "Beto", values: beto, first: FIRST, gain: betoGain, at: AT.beto, line: "stroke-split", fill: "fill-split" },
] as const;

/** O dinheiro de duas pessoas sob o preço da cota, e um trimestre levado a um ano. */
export default function PortfolioReturnsIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PORTFOLIO_RETURNS_TIMELINE[beat] ?? PORTFOLIO_RETURNS_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Retornos: o preço da cota, o dinheiro de Ana e o de Beto no mesmo ano, e o retorno de um trimestre levado a um ano"
    >
      {(size) => (
        <>
          <Floors t={t} {...size} />
          <Year t={t} {...size} />
        </>
      )}
    </Narrated>
  );
}

type ChartProps = { t: number; width: number; height: number };

const linePoints = (scale: PriceScale, values: readonly number[], at: number): Point[] =>
  pointsTo(values, at).map(([session, value]) => [scale.x(session), scale.y(value)] as const);

/** Três andares no mesmo tempo: o preço da cota em cima e o dinheiro de cada um embaixo. */
function Floors({ t, width, height }: ChartProps) {
  const live = 1 - settle(t, AT.year, 0.3);
  if (live <= 0) return null;

  const left = 58;
  const right = width - 154;
  const floor = (height - 22) / 3;
  const scale = (index: number, bottom: number, top: number) =>
    lineScale({ x: left, y: index * floor + 32, w: right - left, h: floor - 40, top, bottom, n: YEAR_SESSIONS });
  const price = scale(0, 0.97, 1.22);
  const rail = right + 16;
  const session = Math.max(
    0.01,
    linear(t, AT.run, RUN_FOR) * CONTRIBUTION + glide(t, AT.go, GO_FOR) * (YEAR_SESSIONS - CONTRIBUTION),
  );
  const contribution = price.x(CONTRIBUTION);
  const money2 = scale(2, 0, 25_000);

  return (
    <g opacity={live}>
      {/* Preço da cota */}
      <SvgText kind="strong" x={0} y={16} className="text-sm">
        Preço da cota, só as ações
      </SvgText>
      {[1, 1.1, 1.2].map((tick) => (
        <g key={tick}>
          <Rule from={left} to={right} y={price.y(tick)} />
          <SvgText textAnchor="end" x={left - 8} y={price.y(tick) + 4}>
            {displayNumber(tick)}
          </SvgText>
        </g>
      ))}
      <g opacity={t > AT.pocket && t < AT.share ? 0.35 : 1}>
        <ScenePath scale={price} values={SHARE} progress={session} className="stroke-success" width={3} />
        <SceneDot x={price.x(session)} y={price.y(valueAtIndex(SHARE, session))} r={5.5} className="fill-success" />
      </g>

      {PEOPLE.map((person, index) => (
        <Person
          key={person.name}
          t={t}
          index={index}
          session={session}
          scale={scale(index + 1, 0, 25_000)}
          nameY={(index + 1) * floor + 18}
          rail={rail}
        />
      ))}

      {/* Dia do aporte */}
      <line
        x1={contribution}
        x2={contribution}
        y1={price.box.y - 6}
        y2={money2.box.y + money2.box.h}
        strokeWidth={1.5}
        strokeDasharray="5 4"
        opacity={settle(t, AT.late) * 0.5}
        className="stroke-foreground"
      />
      <ScenePill
        x={contribution - 14}
        y={price.box.y + price.box.h - 6}
        tone="plain"
        anchor="end"
        size={13}
        opacity={settle(t, AT.late + 0.4)}
      >
        {`cota a ${PRICE_AT_CONTRIBUTION}`}
      </ScenePill>
      <ScenePill
        x={contribution - 14}
        y={money2.y(20_500)}
        tone="split"
        anchor="end"
        size={14}
        scale={overshoot(t, AT.more + 0.5)}
      >
        {`${BOUGHT} cotas novas`}
      </ScenePill>

      {/* Retorno acumulado */}
      <g opacity={settle(t, AT.both)}>
        <Bounce
          x={rail}
          y={price.box.y + 14}
          anchor="start"
          scale={kick(t, AT.both + 0.1)}
          className="fill-success text-[25px] font-bold"
        >
          {`+${percent(accumulated)}`}
        </Bounce>
        <SvgText kind="note" x={rail} y={price.box.y + 34} className="text-[13px] font-medium">
          acumulado,
        </SvgText>
        <SvgText kind="note" x={rail} y={price.box.y + 51} className="text-[13px] font-medium">
          para os dois
        </SvgText>
      </g>

      <SvgText x={left} y={height - 4}>
        começo
      </SvgText>
      <SvgText textAnchor="end" x={right} y={height - 4}>
        1 ano
      </SvgText>
    </g>
  );
}

/** O andar de uma pessoa: o dinheiro dela, o que saiu do bolso e, à direita, o fim do ano. */
function Person({
  t,
  index,
  session,
  scale,
  nameY,
  rail,
}: {
  t: number;
  index: number;
  session: number;
  scale: PriceScale;
  nameY: number;
  rail: number;
}) {
  const person = PEOPLE[index]!;
  const late = index === 1;
  // O segundo aporte sobe aos poucos a linha do dinheiro e a do que saiu do bolso
  const added = late ? glide(t, AT.late + 0.3, 0.9) : 1;
  const values = late
    ? person.values.map((value, at) => (at >= CONTRIBUTION ? lerp(FIRST * SHARE[at]!, value, added) : value))
    : person.values;
  const paid = SHARE.map((_, at) => (late && at >= CONTRIBUTION ? lerp(FIRST, POCKET, added) : person.first));
  const points = linePoints(scale, values, session);
  const { x: left, y: top, w, h } = scale.box;
  const baseline = top + h;
  const dimmed = t > AT.both ? 0.45 : 1;
  const described = !late
    ? `${money(POCKET)} no começo`
    : t >= AT.late
      ? `${money(FIRST)} no começo e ${money(SECOND)} no fim`
      : `${money(FIRST)} no começo`;

  return (
    <g opacity={settle(t, person.at) * dimmed}>
      <SvgText kind="strong" x={0} y={nameY} className={cn("text-[15px] font-bold", person.fill)}>
        {person.name}
        <tspan dx={8} className="fill-muted-foreground text-[13px] font-medium">
          {described}
        </tspan>
      </SvgText>
      {[0, 10_000, 20_000].map((tick) => (
        <g key={tick}>
          <Rule from={left} to={left + w} y={scale.y(tick)} />
          <SvgText textAnchor="end" x={left - 8} y={scale.y(tick) + 4}>
            {tick ? `${tick / 1000} mil` : "0"}
          </SvgText>
        </g>
      ))}
      <path
        d={`${pathOf([...points, [points.at(-1)![0], baseline], [left, baseline]])} Z`}
        className={person.fill}
        opacity={0.13}
      />
      <ScenePath scale={scale} values={values} progress={session} className={person.line} width={3} />
      <g opacity={0.7}>
        <ScenePath scale={scale} values={paid} progress={session} dash="5 4" width={1.5} />
      </g>
      <SceneDot
        x={scale.x(session)}
        y={scale.y(valueAtIndex(values, session))}
        scale={overshoot(t, person.at + 0.3)}
        r={5.5}
        className={person.fill}
      />
      {late ? (
        <ScenePill
          x={scale.x(CONTRIBUTION) - 14}
          y={scale.y(9_500)}
          tone="split"
          anchor="end"
          size={14}
          scale={overshoot(t, AT.late + 0.8)}
        >
          {`+${money(SECOND)}`}
        </ScenePill>
      ) : null}

      <g opacity={settle(t, AT.ends + index * 0.4)}>
        <Bounce x={rail} y={top + 12} anchor="start" scale={kick(t, AT.ends + 0.2)} className="text-[19px] font-bold">
          {money(person.values.at(-1)!)}
        </Bounce>
      </g>
      <g opacity={settle(t, AT.pocket + index * 0.8)}>
        <Bounce
          x={rail}
          y={top + 42}
          anchor="start"
          scale={kick(t, AT.pocket + 0.1 + index * 0.8)}
          className={cn("text-[23px] font-bold", person.fill)}
        >
          {`+${percent(person.gain)}`}
        </Bounce>
        <SvgText kind="note" x={rail} y={top + 61} className="text-[13px] font-medium">
          sobre o aportado
        </SvgText>
      </g>
    </g>
  );
}

/** Um trimestre medido e três repetidos, contra o CDI do ano. */
function Year({ t, width, height }: ChartProps) {
  const opacity = settle(t, AT.year + 0.3);
  if (opacity <= 0) return null;

  const left = 52;
  const right = width - 92;
  const scale = lineScale({
    x: left,
    y: 46,
    w: right - left,
    h: height - 86,
    top: 1.112,
    bottom: 1,
    n: 4,
  });
  const first = glide(t, AT.quarter, 1);
  const drawn = first + glide(t, AT.rest, 2.4) * 3;
  const cdiLine = scale.y(1 + CDI);
  const reached = scale.y(quarters.at(-1)!);

  return (
    <g opacity={opacity}>
      <SvgText kind="strong" x={0} y={18} className="text-sm">
        Cota
      </SvgText>
      {[1, 1.02, 1.04, 1.06, 1.08, 1.1].map((tick) => (
        <g key={tick}>
          <Rule from={left} to={right} y={scale.y(tick)} />
          <SvgText textAnchor="end" x={left - 8} y={scale.y(tick) + 4}>
            {displayNumber(tick)}
          </SvgText>
        </g>
      ))}
      {["começo", "3 meses", "6 meses", "9 meses", "1 ano"].map((label, quarter) => (
        <SvgText key={label} textAnchor={quarter ? "middle" : "start"} x={scale.x(quarter)} y={height - 14}>
          {label}
        </SvgText>
      ))}
      <Block
        x={left}
        y={scale.box.y}
        width={scale.x(1) - left}
        height={scale.box.h}
        className="fill-success-soft"
        opacity={first * 0.7}
      />
      <ScenePath scale={scale} values={quarters} progress={drawn} className="stroke-success" width={3} dash="7 6" />
      <ScenePath scale={scale} values={quarters} progress={Math.min(drawn, 1)} className="stroke-success" width={4} />
      {quarters.slice(1).map((value, index) => {
        const quarter = index + 1;
        const shown = overshoot(t, quarter === 1 ? AT.quarter + 0.9 : AT.rest + 0.5 + index * 0.62);
        return (
          <g key={quarter}>
            <SceneDot x={scale.x(quarter)} y={scale.y(value)} scale={shown} className="fill-success" />
            <ScenePill
              x={(scale.x(index) + scale.x(quarter)) / 2}
              y={scale.y((quarters[index]! + value) / 2) - 24}
              tone={quarter === 1 ? "good" : "plain"}
              scale={shown}
              size={13.5}
            >
              {`+${percent(quarterRise)}`}
            </ScenePill>
          </g>
        );
      })}
      <g opacity={settle(t, AT.yearSaid)}>
        <line
          x1={left}
          x2={right}
          y1={cdiLine}
          y2={cdiLine}
          strokeWidth={1.5}
          strokeDasharray="5 4"
          className="stroke-foreground"
        />
        <SvgText kind="strong" x={left + 8} y={cdiLine - 9} className="text-[13.5px]">
          CDI no ano
        </SvgText>
        <SvgText kind="value" x={right + 12} y={cdiLine + 5} className="text-[17px] font-bold">
          {`+${percent(CDI)}`}
        </SvgText>
        <Bounce
          x={right + 12}
          y={reached + 7}
          anchor="start"
          scale={kick(t, AT.yearSaid + 0.1)}
          className="fill-success text-[21px] font-bold"
        >
          {`+${percent(annual)}`}
        </Bounce>
      </g>
    </g>
  );
}
