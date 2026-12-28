import { CloudRain, Sun } from "lucide-react";
import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayPercent } from "@/shared/lib/utils/display";
import { BankFront, Person } from "../figure/bank-scene";
import { crowdSpot, MONEY, NEUTRAL_PERSON, type CrowdBox } from "../figure/bank-scene-tokens";
import { Figure } from "../figure/figure";
import { signedMoney } from "../figure/format";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { ScenePill } from "../figure/scene-chart";
import { glide, kick, lerp, overshoot, settle } from "../figure/scene-math";
import { Block, Bounce } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { BANK_GRADES, BANK_RATES, bankGradesExample } from "../lib/bank-examples";
import { BANK_GRADES_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { people, loan } = BANK_GRADES;
const EXAMPLE = bankGradesExample();
const A = { ...BANK_GRADES.good, ...{ example: EXAMPLE.good } };
const B = { ...BANK_GRADES.bad, ...{ example: EXAMPLE.bad } };

const money = displayMoneyWhole;
const percent = (value: number) => displayPercent(value, 0);

/** Os instantes da cena, em segundos. */
const AT = {
  good: 4.4,
  bad: 9.2,
  boom: 14.5,
  boomGood: 18,
  boomBad: 22,
  boomClose: 26.6,
  recession: 30,
  recessionGood: 33.6,
  recessionBad: 38,
  total: 43.5,
  why: 48.4,
  mix: 53.4,
} as const;

const LINES: NarrationLines = [
  [
    0,
    `Dois bancos pegam dinheiro a ${percent(BANK_RATES.paid)} e emprestam ${money(loan)} a cada uma de ${people} pessoas.`,
  ],
  [
    AT.good,
    "A **nota de crédito** diz quem costuma pagar. O primeiro só empresta à **nota A**, que quase sempre paga.",
  ],
  [
    AT.bad,
    `O segundo empresta à **nota B**, que falha mais. Para compensar, cobra **${percent(B.rate)}**, e não ${percent(A.rate)}.`,
  ],
  [AT.boom, "**Ano bom:** quase todo mundo tem emprego, e pouca gente deixa de pagar."],
  [
    AT.boomGood,
    `Na nota A, ${A.boom} não paga. Do juro saem o CDB, o custo e o calote: sobram **${money(A.example.boom.result)}**.`,
  ],
  [AT.boomBad, `Na nota B, ${B.boom} não pagam, mas o juro maior cobre e sobra: **${money(B.example.boom.result)}**.`],
  [AT.boomClose, "No ano bom, a nota ruim **rende mais**."],
  [AT.recession, "**Recessão:** a economia encolhe, gente perde o emprego e as parcelas atrasam."],
  [
    AT.recessionGood,
    `Na nota A, ${A.recession} não pagam. O banco ainda lucra **${money(A.example.recession.result)}**.`,
  ],
  [
    AT.recessionBad,
    `Na nota B, são **${B.recession}**. O calote passa do que o juro deixou: **${money(-B.example.recession.result)}** de prejuízo.`,
  ],
  [
    AT.total,
    `Nos dois anos somados, a nota A deixou **${money(A.example.total)}**. A nota B perdeu **${money(-B.example.total)}**.`,
  ],
  [AT.why, "O juro maior da nota ruim é o pagamento pelo risco. Ele só basta enquanto a recessão não chega."],
  [AT.mix, "Por isso a nota ruim costuma ser a **menor parte** do que um banco empresta."],
];

/** Dois bancos com clientes de notas diferentes, atravessando o mesmo ano bom e a mesma recessão. */
export default function BankCreditGradesIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = BANK_GRADES_TIMELINE[beat] ?? BANK_GRADES_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Dois bancos, um com clientes de nota A e outro de nota B, com quem deixou de pagar e o resultado de cada um no ano bom e na recessão"
    >
      {(size) => <Town t={t} {...size} />}
    </Narrated>
  );
}

type SizeProps = { t: number; width: number; height: number };
type BankEntry = typeof A | typeof B;

const COLUMN_GAP = 28;

function Town({ t, width, height }: SizeProps) {
  const ground = Math.round(Math.min(height * 0.33, 215));
  const rain = glide(t, AT.recession, 1);
  const sun = settle(t, AT.boom, 0.7) * (1 - rain);
  const column = (width - COLUMN_GAP) / 2;

  return (
    <>
      {/* O tempo lá fora */}
      <Block x={0} y={0} width={width} height={ground} radius={10} className="fill-info-soft" />
      <Block
        x={0}
        y={0}
        width={width}
        height={ground}
        radius={10}
        className="fill-muted-foreground/35"
        opacity={rain}
      />
      {rain > 0
        ? Array.from({ length: 34 }, (_, drop) => {
            const x = ((drop * 61) % 97) / 97;
            const y = (((drop * 37) % 89) / 89 + t * 0.9) % 1;
            // As gotas somem atrás do que está escrito no céu
            const label = x > 0.42 && x < 0.58 ? y < 0.36 : x % 0.53 > 0.28 && y > 0.52;
            return label ? null : (
              <line
                key={drop}
                x1={4 + x * width}
                x2={1 + x * width}
                y1={y * (ground - 12)}
                y2={y * (ground - 12) + 9}
                opacity={rain * 0.6}
                className="stroke-info"
              />
            );
          })
        : null}
      <g opacity={sun}>
        <Sun x={width / 2 - 15} y={8} width={30} height={30} className="text-warning" />
        <SvgText kind="strong" textAnchor="middle" x={width / 2} y={56}>
          ano bom
        </SvgText>
      </g>
      <g opacity={rain}>
        <CloudRain x={width / 2 - 15} y={8} width={30} height={30} className="text-foreground" />
        <SvgText kind="strong" textAnchor="middle" x={width / 2} y={56}>
          recessão
        </SvgText>
      </g>
      <line x1={0} x2={width} y1={ground} y2={ground} strokeWidth={2} className="stroke-input" />

      <GradeBank
        t={t}
        x={0}
        width={column}
        height={height}
        ground={ground}
        entry={A}
        shown={AT.good}
        boom={AT.boomGood}
        recession={AT.recessionGood}
      />
      <GradeBank
        t={t}
        x={width - column}
        width={column}
        height={height}
        ground={ground}
        entry={B}
        shown={AT.bad}
        boom={AT.boomBad}
        recession={AT.recessionBad}
      />
    </>
  );
}

/** Um banco, os cem clientes dele e a conta de cada ano. */
function GradeBank({
  t,
  x,
  width,
  height,
  ground,
  entry,
  shown,
  boom,
  recession,
}: SizeProps & { x: number; ground: number; entry: BankEntry; shown: number; boom: number; recession: number }) {
  const center = x + width / 2;
  const columns = 20;
  const cell = width / columns;
  const crowd: CrowdBox = { x, base: ground + 22 + cell * 5, columns, rows: 5, cell };
  const lent = settle(t, shown, 0.6);
  const inRecession = t >= recession;
  const settled = inRecession ? recession : boom;
  // Na virada para a recessão, todos voltam a dever antes de a conta nova começar
  const counted = t >= boom && !(t >= AT.recession && t < recession);
  const failing = inRecession ? entry.recession : entry.boom;
  const year = inRecession ? entry.example.recession : entry.example.boom;
  const fixed = -(year.paid + year.cost);
  const waiting = t >= AT.recession && t < recession ? 1 - settle(t, AT.recession, 0.4) : 1;
  const top = crowd.base + 40;
  const line = Math.min(31, (height - top) / 7.4);
  const memory = top + line * 3 + 10;

  const rows = [
    { label: "juro recebido", value: year.received, tone: "" },
    { label: "CDB e custo", value: fixed, tone: "" },
    { label: `calote de ${failing}`, value: -year.lost, tone: MONEY.lost },
  ];
  const plan = [
    { label: "emprestou", value: money(people * loan) },
    { label: "juro, se todos pagarem", value: money(entry.example.full) },
    { label: "CDB e custo", value: money(-fixed) },
  ];
  const years = [
    { label: "ano bom", value: entry.example.boom.result, at: boom + 2.2 },
    { label: "recessão", value: entry.example.recession.result, at: recession + 2.2 },
    { label: "os dois anos", value: entry.example.total, at: AT.total + 0.3 },
  ];

  return (
    <g>
      <BankFront
        x={center - width * 0.15}
        base={ground}
        width={Math.min(108, width * 0.5)}
        height={Math.min(ground - 14, 138)}
        name={`Nota ${entry.grade}`}
      />
      <Bounce
        x={center + width * 0.27}
        y={ground - 32}
        scale={kick(t, shown + 0.5)}
        opacity={lent}
        className="fill-success text-[24px] font-bold"
      >
        {percent(entry.rate)}
      </Bounce>
      <SvgText kind="strong" textAnchor="middle" x={center + width * 0.27} y={ground - 13} opacity={lent}>
        ao ano
      </SvgText>

      {/* Os cem clientes */}
      {Array.from({ length: people }, (_, person) => {
        // Quem falha fica espalhado pela grade, sempre nos mesmos lugares
        const order = (person * 37 + 11) % people;
        const failed = counted && order < failing && t >= settled + 0.3 + order * 0.08;
        const paid = counted && order >= failing && t >= settled + 0.3 + (order % 20) * 0.03;
        return (
          <Person
            key={person}
            {...crowdSpot(person, crowd)}
            size={cell + 1.5}
            className={failed ? MONEY.lost : paid ? MONEY.gain : lent > 0 ? MONEY.deposit : NEUTRAL_PERSON}
            opacity={lerp(0.35, 1, lent)}
          />
        );
      })}
      <SvgText
        kind="label"
        textAnchor="middle"
        x={center}
        y={crowd.base + 18}
        className={counted ? "fill-destructive font-semibold" : ""}
        opacity={lent}
      >
        {counted ? `${failing} ${failing === 1 ? "não paga" : "não pagam"}` : `${people} pessoas, ${money(loan)} cada`}
      </SvgText>

      {/* O que o banco espera antes de o primeiro ano começar */}
      {t < boom
        ? plan.map(({ label, value }, index) => (
            <g key={label} opacity={settle(t, shown + 1.2 + index * 0.5, 0.3)}>
              <SvgText kind="label" x={x + 6} y={top + line * (index + 0.6)}>
                {label}
              </SvgText>
              <SvgText
                kind="value"
                textAnchor="end"
                x={x + width - 6}
                y={top + line * (index + 0.6)}
                className="text-[13px]"
              >
                {value}
              </SvgText>
            </g>
          ))
        : null}

      {/* A conta do ano em cena */}
      {rows.map(({ label, value, tone }, index) => (
        <g key={index} opacity={settle(t, settled + 0.8 + index * 0.4, 0.3) * waiting}>
          <SvgText kind="label" x={x + 6} y={top + line * (index + 0.6)}>
            {label}
          </SvgText>
          <SvgText
            kind="value"
            textAnchor="end"
            x={x + width - 6}
            y={top + line * (index + 0.6)}
            className={cn("text-[13px]", tone)}
          >
            {signedMoney(value)}
          </SvgText>
        </g>
      ))}

      {/* O que ficou de cada ano */}
      {years.map(({ label, value, at }, index) => {
        const y = memory + index * (line + 5);
        const last = index === 2;
        return (
          <g key={label} opacity={settle(t, at, 0.4)}>
            <Block
              x={x}
              y={y}
              width={width}
              height={line + 2}
              radius={5}
              className={value >= 0 ? "fill-success-soft" : "fill-destructive-soft"}
            />
            <SvgText kind="strong" x={x + 6} y={y + line / 2 + 5}>
              {label}
            </SvgText>
            <Bounce
              x={x + width - 6}
              y={y + line / 2 + 6}
              anchor="end"
              scale={index === 2 ? kick(t, at + 0.1, AT.mix) : kick(t, at + 0.1, AT.why)}
              className={cn("font-bold", last ? "text-base" : "text-sm", value >= 0 ? MONEY.gain : MONEY.lost)}
            >
              {signedMoney(value)}
            </Bounce>
          </g>
        );
      })}
      {entry === B && t >= AT.boomClose && t < AT.recession ? (
        <ScenePill x={center} y={memory + (line + 5) * 1.5} tone="good" scale={overshoot(t, AT.boomClose + 0.2)}>
          Rendeu mais
        </ScenePill>
      ) : null}
    </g>
  );
}
