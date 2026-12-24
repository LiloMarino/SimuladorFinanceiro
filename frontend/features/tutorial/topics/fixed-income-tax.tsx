import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { pathOf, type Point } from "../figure/plot";
import { SceneDot, ScenePill } from "../figure/scene-chart";
import { clamp, glide, kick, lerp, overshoot, settle } from "../figure/scene-math";
import { Block, Bounce, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { TAX_DAYS, TAX_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";
import {
  IOF_FREE_DAYS,
  iofRateAt,
  IR_BRACKETS,
  IR_FLOOR,
  STAGE_FI_APPLIED,
  stageClockAt,
} from "../stage/fake-fixed-income";

/** Os instantes da cena, em segundos. */
const AT = {
  own: 0.3,
  grow: 2.4,
  grown: 6.6,
  iof: 9.6,
  iofSaid: 10.6,
  shrink: 16,
  run: 18.6,
  gone: 25.8,
  back: 29.6,
  ir: 32,
  irSaid: 33,
  net: 37,
  later: 43,
  /** Quando o dia em cena chega a cada faixa do IR. */
  stops: [46, 49.4, 52.8, 56.2],
  year: 61,
  yearIr: 63.4,
  yearNet: 66.4,
  whole: 69.6,
} as const;

const GROW_FOR = 4;
const RUN_FOR = 7;
/** O instante em que as faixas do IR começam a acender. */
const STEPPING = AT.stops[0] - 0.6;

const QUOTES = new Map<number, ReturnType<typeof stageClockAt>>();

/** O resgate de tudo num dia, guardado: o gráfico lê centenas de dias a cada quadro. */
function taxAt(day: number) {
  const whole = Math.round(day);
  let quote = QUOTES.get(whole);
  if (!quote) QUOTES.set(whole, (quote = stageClockAt(whole)));
  return quote;
}

/** As partes do rendimento num dia fracionário; na virada de faixa do IR o valor salta junto com a alíquota. */
function partsAt(day: number) {
  const from = taxAt(Math.floor(day));
  const to = taxAt(Math.floor(day) + 1);
  const mix = (key: "yieldAmount" | "iof" | "incomeTax") =>
    from.incomeTaxRate !== to.incomeTaxRate ? from[key] : lerp(from[key], to[key], day - Math.floor(day));
  return { gross: mix("yieldAmount"), iof: mix("iof"), tax: mix("incomeTax") };
}

/** O dia em cena: anda até o 10º, vai ao 1º, corre até o 30º, volta ao 10º e depois percorre os prazos do IR. */
function dayAt(t: number) {
  const { early, late, year } = TAX_DAYS;
  if (t < AT.shrink + 0.6) return Math.max(0, glide(t, AT.grow, GROW_FOR) * early);
  if (t < AT.run) return lerp(early, 1, glide(t, AT.shrink + 0.6, 1));
  if (t < AT.back) return lerp(1, IOF_FREE_DAYS, clamp((t - AT.run) / RUN_FOR));
  if (t < AT.later + 1) return lerp(IOF_FREE_DAYS, early, glide(t, AT.back, 1.2));
  const stepped = AT.stops.reduce((day, at, index) => lerp(day, late[index]!, glide(t, at - 1, 1)), early as number);
  // A ida para um ano começa junto com o passo dela: o quadro final do passo anterior é a última faixa.
  return lerp(stepped, year, glide(t, AT.year, 1));
}

const dayName = (day: number) =>
  day < 45
    ? `${Math.max(0, Math.round(day))}º dia`
    : Math.round(day) === TAX_DAYS.year
      ? "um ano"
      : `${Math.round(day)} dias`;

const percent = (rate: number) => displayPercent(rate, 1, { trim: true });

const EARLY = taxAt(TAX_DAYS.early);
const EARLY_LEFT = EARLY.yieldAmount - EARLY.iof;
const YEAR = taxAt(TAX_DAYS.year);
/** As quatro faixas do IR: o último dia de cada uma e a alíquota. */
const BRACKETS = [...IR_BRACKETS, [Infinity, IR_FLOOR] as const];
const [FIRST, SECOND, THIRD] = IR_BRACKETS.map(([days]) => days) as [number, number, number];
const BRACKET_LABELS = [`até ${FIRST} dias`, `até ${SECOND}`, `até ${THIRD}`, `acima de ${THIRD}`];

const LINES: NarrationLines = [
  [0, `${displayMoneyWhole(STAGE_FI_APPLIED)} aplicados num CDB. Ele rende a cada dia útil.`],
  [AT.grown, `No ${TAX_DAYS.early}º dia, rendeu **${displayMoney(EARLY.yieldAmount)}**. Você resgata.`],
  [AT.iof, `O **IOF** leva ${percent(EARLY.iofRate)} do que rendeu: **${displayMoney(EARLY.iof)}**.`],
  [AT.shrink, `E em outro dia? No 1º, ele leva ${percent(iofRateAt(1))}…`],
  [AT.run, "…e a mordida encolhe a cada dia que passa."],
  [AT.gone, `Do **${IOF_FREE_DAYS}º dia** em diante, o IOF é zero.`],
  [AT.back, `De volta ao ${TAX_DAYS.early}º dia: ainda falta o **IR**, cobrado junto.`],
  [
    AT.ir,
    `Ele leva ${percent(EARLY.incomeTaxRate)} dos ${displayMoney(EARLY_LEFT)} que o IOF deixou: **${displayMoney(EARLY.incomeTax)}**.`,
  ],
  [AT.net, `Dos ${displayMoney(EARLY.yieldAmount)} que rendeu, ficam **${displayMoney(EARLY.kept)}**.`],
  [AT.later, `Depois do ${IOF_FREE_DAYS}º dia só existe o IR, e ele cai com o prazo.`],
  [AT.stops[0], `Até ${FIRST} dias: **${percent(BRACKETS[0]![1])}** do que rendeu.`],
  [AT.stops[1], `De ${FIRST + 1} a ${SECOND} dias: **${percent(BRACKETS[1]![1])}**.`],
  [AT.stops[2], `De ${SECOND + 1} a ${THIRD} dias: **${percent(BRACKETS[2]![1])}**.`],
  [AT.stops[3], `Acima de ${THIRD} dias: **${percent(IR_FLOOR)}**, e não cai mais.`],
  [AT.year, `Resgate com um ano: rendeu **${displayMoney(YEAR.yieldAmount)}**.`],
  [
    AT.yearIr,
    `Mais de ${SECOND} dias: o IR leva ${percent(YEAR.incomeTaxRate)} disso, **${displayMoney(YEAR.incomeTax)}**.`,
  ],
  [AT.yearNet, `Ficam **${displayMoney(YEAR.kept)}** do que rendeu.`],
  [AT.whole, `E os ${displayMoneyWhole(STAGE_FI_APPLIED)} voltam inteiros: o imposto só sai do rendimento.`],
];

/** O rendimento de um CDB dia a dia, a parte que o IOF e o IR levam e as faixas do prazo. */
export default function FixedIncomeTaxIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = TAX_TIMELINE[beat] ?? TAX_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Imposto da renda fixa: o rendimento crescendo dia a dia, o que o IOF e o IR levam dele e o IR por prazo"
    >
      {(size) => (
        <>
          <Growth t={t} {...size} />
          <Totals t={t} width={size.width} />
        </>
      )}
    </Narrated>
  );
}

/** O rendimento repartido em cores sobre o dinheiro aplicado, com o dia do resgate em destaque. */
function Growth({ t, width, height }: { t: number; width: number; height: number }) {
  const left = 58;
  const right = width - 14;
  const strip = 38;
  const base = height - strip - 34;
  const zoom = glide(t, AT.later, 1.4);
  const top = lerp(74, 124, zoom);
  const lastDay = Math.exp(lerp(Math.log(33), Math.log(840), zoom));
  const ceiling = Math.exp(lerp(Math.log(46), Math.log(1360), zoom));
  const x = (day: number) => left + (day / lastDay) * (right - left);
  const y = (value: number) => base - (value / ceiling) * (base - top);

  const day = dayAt(t);
  const quote = taxAt(day);
  const reach = t < AT.back ? day : t < AT.later ? IOF_FREE_DAYS : Math.max(IOF_FREE_DAYS, lastDay);
  const dimmed = settle(t, AT.back + 0.2, 0.6) * (1 - settle(t, AT.later + 0.4, 0.6));
  const iofOn = settle(t, AT.iof + 0.3);
  const taxOn = settle(t, AT.ir + 0.2);
  const afterIof = (parts: ReturnType<typeof partsAt>) => parts.gross - parts.iof * iofOn;
  const afterTax = (parts: ReturnType<typeof partsAt>) => afterIof(parts) - parts.tax * taxOn * (iofOn > 0.99 ? 1 : 0);
  const samples = Array.from({ length: 151 }, (_, index) => {
    const at = (reach * index) / 150;
    return { at, parts: partsAt(at) };
  });
  const line = (valueOf: (parts: ReturnType<typeof partsAt>) => number): Point[] =>
    samples.map(({ at, parts }) => [x(at), y(valueOf(parts))] as const);
  const area = (
    floor: (parts: ReturnType<typeof partsAt>) => number,
    roof: (parts: ReturnType<typeof partsAt>) => number,
  ) => `${pathOf([...line(roof), ...line(floor).reverse()])} Z`;
  const gross = (parts: ReturnType<typeof partsAt>) => parts.gross;

  const close = zoom < 0.5;
  const values = close ? [10, 20, 30, 40] : [400, 800, 1200];
  const days = close ? [1, 5, 10, 15, 20, 25, 30] : [FIRST, SECOND, THIRD];
  const own = settle(t, AT.own, 0.7);
  return (
    <g>
      {/* Escala */}
      <g opacity={Math.abs(zoom - 0.5) * 2}>
        {values.map((value) => (
          <g key={value}>
            <Rule from={left} to={right} y={y(value)} />
            <SvgText textAnchor="end" x={left - 8} y={y(value) + 4}>
              {displayMoneyWhole(value)}
            </SvgText>
          </g>
        ))}
        {days.map((tick) => (
          <SvgText key={tick} textAnchor="middle" x={x(tick)} y={height - 8}>
            {`${tick}${close && tick === 1 ? "º dia" : close ? "º" : " dias"}`}
          </SvgText>
        ))}
      </g>

      {/* Rendimento repartido */}
      {reach > 0 ? (
        <g>
          <g opacity={1 - dimmed * 0.7}>
            <path d={area(() => 0, afterTax)} className="fill-success/30" />
            <path d={area(afterTax, afterIof)} className="fill-warning/85" />
            <path d={area(afterIof, gross)} className="fill-destructive/80" />
          </g>
          <path d={pathOf(line(gross))} className="fill-none stroke-foreground stroke-[2.5]" strokeLinejoin="round" />
        </g>
      ) : null}

      {/* Dinheiro aplicado */}
      <g opacity={own}>
        <Block
          x={left}
          y={base + 2}
          width={(right - left) * own}
          height={strip - 6}
          radius={6}
          className="fill-primary"
        />
        <Bounce
          x={(left + right) / 2}
          y={base + 2 + strip / 2 + 1}
          scale={kick(t, AT.whole + 0.2)}
          kind="title"
          className="fill-primary-foreground"
        >
          {`${displayMoneyWhole(STAGE_FI_APPLIED)} aplicados`}
        </Bounce>
      </g>

      <Redemption t={t} day={day} reach={reach} width={width} base={base} x={x} y={y} />
      {t >= AT.shrink + 1.4 && t < AT.back ? (
        <ScenePill
          x={x(16)}
          y={top + 10}
          tone={quote.days >= IOF_FREE_DAYS ? "good" : "bad"}
          scale={kick(t, AT.gone)}
          size={15}
        >
          {quote.days >= IOF_FREE_DAYS ? "IOF: zero" : `IOF no ${quote.days}º dia: ${percent(quote.iofRate)}`}
        </ScenePill>
      ) : null}
    </g>
  );
}

/** A coluna do dia em cena e, no 10º, as etiquetas de cada imposto. */
function Redemption({
  t,
  day,
  reach,
  width,
  base,
  x,
  y,
}: {
  t: number;
  day: number;
  reach: number;
  width: number;
  base: number;
  x: (day: number) => number;
  y: (value: number) => number;
}) {
  const live = settle(t, AT.grow);
  if (live <= 0 || day <= 0.4) return null;

  const quote = taxAt(day);
  const parts = partsAt(day);
  const iofOn = settle(t, AT.iof + 0.3);
  const taxOn = settle(t, AT.ir + 0.2);
  const at = x(day);
  const yGross = y(parts.gross);
  const yIof = y(parts.gross - parts.iof * iofOn);
  const yTax = y(parts.gross - parts.iof * iofOn - parts.tax * taxOn * (iofOn > 0.99 ? 1 : 0));
  const name = `${dayName(day)}: ${displayMoney(quote.yieldAmount)}`;
  const nameWidth = name.length * 7.6;
  const before = reach > day + 1 || at > width * 0.6;
  const beside = before ? at - 14 : at + 14;
  const pill = at + 14;
  const early = Math.round(day) === TAX_DAYS.early;
  return (
    <g opacity={live}>
      <Block x={at - 6.5} y={yTax} width={13} height={base - yTax} className="fill-success" />
      <Block x={at - 6.5} y={yIof} width={13} height={yTax - yIof} className="fill-warning" />
      <Block x={at - 6.5} y={yGross} width={13} height={yIof - yGross} className="fill-destructive" />
      <SceneDot x={at} y={yGross} r={5} className="fill-foreground" />
      <SvgText
        kind="title"
        halo
        textAnchor={before ? "end" : "start"}
        x={before ? Math.max(beside, nameWidth + 2) : beside}
        y={before && beside < nameWidth ? yGross - 26 : yGross - 12}
        className="text-sm font-bold"
      >
        {name}
      </SvgText>
      {early ? (
        <>
          <ScenePill
            x={pill}
            y={(yGross + yIof) / 2 + 2}
            tone="bad"
            anchor="start"
            scale={t > AT.shrink && t < AT.back ? 0 : overshoot(t, t < AT.shrink ? AT.iofSaid : AT.back + 1.1)}
          >
            {`IOF ${percent(EARLY.iofRate)}: ${displayMoney(EARLY.iof)}`}
          </ScenePill>
          <ScenePill
            x={pill}
            y={Math.min(yIof + 18, base - 15)}
            tone="good"
            anchor="start"
            opacity={settle(t, AT.back + 1.4, 0.3) * (1 - settle(t, AT.ir - 0.2, 0.3))}
          >
            {`sobram ${displayMoney(EARLY_LEFT)}`}
          </ScenePill>
          <ScenePill
            x={pill}
            y={Math.min(yTax + 18, base - 15)}
            tone="plain"
            anchor="start"
            scale={overshoot(t, AT.irSaid) * (1 - settle(t, AT.later, 0.3))}
          >
            {`IR ${percent(EARLY.incomeTaxRate)}: ${displayMoney(EARLY.incomeTax)}`}
          </ScenePill>
        </>
      ) : null}
    </g>
  );
}

type Term = {
  label: string;
  value: number;
  className: string;
  /** Quando a parcela entra e quando ela repica. */
  at: number;
  beat: number;
};

/** A conta do resgate numa linha: cada parcela entra quando a fala a diz, com a alíquota e sobre quanto ela incide. */
function Equation({
  t,
  width,
  y,
  parts,
  terms,
}: {
  t: number;
  width: number;
  y: number;
  parts: readonly number[];
  terms: readonly Term[];
}) {
  return terms.map((term, index) => {
    const span = parts[index]! * width;
    const start = parts.slice(0, index).reduce((sum, part) => sum + part, 0) * width;
    const shown = settle(t, term.at);
    return (
      <g key={index} opacity={shown}>
        <SvgText kind="label" textAnchor="middle" x={start + span / 2} y={y} className="text-[13px]">
          {term.label}
        </SvgText>
        <Bounce
          x={start + span / 2}
          y={y + 25}
          scale={kick(t, term.beat)}
          className={cn("text-[21px] font-bold", term.className)}
        >
          {displayNumber(term.value)}
        </Bounce>
        {index > 0 ? (
          <SvgText textAnchor="middle" x={start} y={y + 24} className="text-xl">
            {index === terms.length - 1 ? "=" : "−"}
          </SvgText>
        ) : null}
      </g>
    );
  });
}

/** O topo da cena: a conta do 10º dia e, depois do 30º, as faixas do IR com a conta do prazo em cena. */
function Totals({ t, width }: { t: number; width: number }) {
  const early = (from: { grown: number; iofSaid: number; irSaid: number; net: number }): Term[] => [
    { label: "rendeu", value: EARLY.yieldAmount, className: "fill-foreground", at: from.grown, beat: from.grown },
    {
      label: `IOF: ${percent(EARLY.iofRate)} de ${displayNumber(EARLY.yieldAmount)}`,
      value: EARLY.iof,
      className: "fill-destructive",
      at: from.iofSaid,
      beat: from.iofSaid,
    },
    {
      label: `IR: ${percent(EARLY.incomeTaxRate)} de ${displayNumber(EARLY_LEFT)}`,
      value: EARLY.incomeTax,
      className: "fill-warning",
      at: from.irSaid,
      beat: from.irSaid,
    },
    { label: "fica", value: EARLY.kept, className: "fill-success", at: from.net, beat: from.net },
  ];
  const quote = taxAt(dayAt(t));
  const late: Term[] = [
    { label: "rendeu", value: quote.yieldAmount, className: "fill-foreground", at: STEPPING, beat: AT.year },
    {
      label: `IR: ${percent(quote.incomeTaxRate)} de ${displayNumber(quote.yieldAmount)}`,
      value: quote.incomeTax,
      className: "fill-warning",
      at: STEPPING,
      beat: AT.yearIr,
    },
    { label: "fica", value: quote.kept, className: "fill-success", at: STEPPING, beat: AT.yearNet },
  ];
  const first = 1 - settle(t, AT.shrink, 0.3);
  const again = settle(t, AT.back + 0.4) * (1 - settle(t, AT.later, 0.3));
  const short = [0.19, 0.31, 0.31, 0.19];
  return (
    <g>
      {first > 0 ? (
        <g opacity={first}>
          <Equation
            t={t}
            width={width}
            y={18}
            parts={short}
            terms={early({ grown: AT.grown, iofSaid: AT.iofSaid, irSaid: Infinity, net: Infinity })}
          />
        </g>
      ) : null}
      {again > 0 ? (
        <g opacity={again}>
          <Equation
            t={t}
            width={width}
            y={18}
            parts={short}
            terms={early({ grown: 0, iofSaid: 0, irSaid: AT.irSaid, net: AT.net + 0.3 })}
          />
        </g>
      ) : null}
      <Brackets t={t} width={width} />
      {t >= AT.later ? <Equation t={t} width={width} y={76} parts={[0.27, 0.46, 0.27]} terms={late} /> : null}
    </g>
  );
}

/** As quatro faixas do IR, com a do prazo em cena acesa. */
function Brackets({ t, width }: { t: number; width: number }) {
  const shown = settle(t, AT.later + 0.6);
  if (shown <= 0) return null;
  const cell = (width - 18) / 4;
  const day = dayAt(t);
  const current = t < STEPPING ? -1 : BRACKETS.findIndex(([days]) => day <= days);
  return (
    <g opacity={shown}>
      {BRACKETS.map(([, rate], index) => {
        const at = index * (cell + 6);
        const lit = index === current;
        return (
          <g key={index}>
            <Block
              x={at + 0.5}
              y={0.5}
              width={cell - 1}
              height={51}
              radius={8}
              className={lit ? "fill-warning-soft stroke-warning" : "fill-card stroke-border"}
            />
            <SvgText kind="label" textAnchor="middle" x={at + cell / 2} y={18}>
              {BRACKET_LABELS[index]}
            </SvgText>
            <Bounce
              x={at + cell / 2}
              y={41}
              scale={lit ? kick(t, AT.stops[index]!, AT.yearIr) : 1}
              className={cn("text-[19px] font-bold", !lit && "fill-muted-foreground")}
            >
              {percent(rate)}
            </Bounce>
          </g>
        );
      })}
    </g>
  );
}
