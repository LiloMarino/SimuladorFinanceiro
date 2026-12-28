import { House, UserRound, type LucideIcon } from "lucide-react";
import { displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { BankFront } from "../figure/bank-front";
import { Banknote, FlyingNote, Person } from "../figure/bank-scene";
import { crowdSpot, MONEY, type CrowdBox } from "../figure/bank-scene-tokens";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { ScenePill, type PillTone } from "../figure/scene-chart";
import { clamp, glide, kick, lerp, linear, overshoot, settle } from "../figure/scene-math";
import { Block, Bounce } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { BASEL, baselExample } from "../lib/bank-examples";
import { BANK_BASEL_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { credit, weights, loss, minimum, critical, profit } = BASEL;
const { weighted, thick, thin } = baselExample();

const money = displayMoneyWhole;
const plain = (value: number) => displayNumber(value, 0);
/** O índice com uma casa, ou sem ela quando é redondo. */
const index = (value: number) => displayPercent(value, 1, { trim: true });

/** Os instantes da cena, em segundos. */
const AT = {
  deposits: 3.6,
  owner: 7.6,
  shield: 11.2,
  weigh: 14.5,
  house: 18.8,
  weighted: 23.6,
  ratio: 28,
  limits: 32.6,
  mattress: 37.5,
  thickFirst: 41.8,
  thickSecond: 46,
  thin: 50.5,
  thinFirst: 55,
  thinSecond: 59.6,
  calm: 64,
  gain: 68.8,
  close: 73.4,
} as const;

const LINES: NarrationLines = [
  [0, `Este banco emprestou **${money(credit)}**. De quem é esse dinheiro?`],
  [AT.deposits, `A maior parte, **${money(thick.deposits)}**, é de quem aplicou no banco.`],
  [
    AT.owner,
    `Os outros **${money(thick.capital)}** são dinheiro próprio do banco, posto pelos sócios: é o **patrimônio** dele.`,
  ],
  [AT.shield, "Quando alguém não paga, é o dinheiro próprio do banco que cobre."],
  [
    AT.weigh,
    `Nem todo empréstimo arrisca igual. Sem garantia, cada R$ 100 contam como **R$ ${weights.personal * 100}** de risco.`,
  ],
  [
    AT.house,
    `Com uma casa em garantia, contam como **R$ ${weights.mortgage * 100}**: se a pessoa não paga, o banco vende a casa.`,
  ],
  [
    AT.weighted,
    `Este banco só empresta sem garantia. O crédito dele, **pesado pelo risco**, é de **${money(weighted)}**.`,
  ],
  [
    AT.ratio,
    `O **índice de Basileia** é o patrimônio dividido pelo crédito pesado. Aqui, **${index(thick.indexes[0])}**.`,
  ],
  [AT.limits, `No Brasil, o mínimo é **${index(minimum)}**. Abaixo de **${index(critical)}**, a situação é crítica.`],
  [AT.mattress, "O dinheiro próprio do banco é um **colchão** entre o calote e o dinheiro de quem aplicou."],
  [
    AT.thickFirst,
    `Cai um calote de ${money(loss)}. O colchão afunda, e o índice vai a **${index(thick.indexes[1])}**.`,
  ],
  [
    AT.thickSecond,
    `Cai outro: **${index(thick.indexes[2])}**. O banco segue emprestando, e quem aplicou não perdeu nada.`,
  ],
  [
    AT.thin,
    `Outro banco emprestou os mesmos ${money(credit)} com só **${money(thin.capital)}** de dinheiro próprio: ${index(thin.indexes[0])}.`,
  ],
  [
    AT.thinFirst,
    `O mesmo calote leva o índice a **${index(thin.indexes[1])}**. Abaixo do mínimo, ele **para de emprestar**.`,
  ],
  [
    AT.thinSecond,
    `O segundo leva a **${index(thin.indexes[2])}**: ou o dono põe mais dinheiro, ou o Banco Central fecha o banco.`,
  ],
  [AT.calm, `Então por que ter um colchão fino? Num ano **sem calote**, cada banco lucra os mesmos ${money(profit)}.`],
  [
    AT.gain,
    `No grosso, são R$ ${plain(thick.perHundred)} para cada R$ 100 do próprio banco. No fino, **R$ ${plain(thin.perHundred)}**.`,
  ],
  [AT.close, "Emprestar mais com menos dinheiro próprio **rende mais** e **aguenta menos**."],
];

/** O dinheiro próprio do banco como um colchão que recebe os calotes, acima do dinheiro de quem aplicou. */
export default function BankBaselIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = BANK_BASEL_TIMELINE[beat] ?? BANK_BASEL_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="De quem é o dinheiro que o banco emprestou, a conta do índice de Basileia e dois bancos recebendo os mesmos calotes, um com muito e outro com pouco dinheiro próprio"
    >
      {(size) =>
        t < AT.weigh ? (
          <Sources t={t} {...size} />
        ) : t < AT.mattress ? (
          <Ratio t={t} {...size} />
        ) : (
          <Mattresses t={t} {...size} />
        )
      }
    </Narrated>
  );
}

type SizeProps = { t: number; width: number; height: number };

/** Cada nota do crédito vale isto: são cem notas, e as do próprio banco se contam. */
const NOTE = 8_000;
const NOTES = credit / NOTE;
const DEPOSIT_NOTES = thick.deposits / NOTE;

/** De quem é o dinheiro que virou crédito: cem notas, contadas pela cor. */
function Sources({ t, width, height }: SizeProps) {
  const ground = Math.round(height * 0.4);
  const front = { width: Math.min(160, width * 0.29), height: Math.min(ground - 20, 180) };
  const middle = width / 2;
  const door = [middle, ground - 30] as const;
  const givers: CrowdBox = { x: 4, base: ground, columns: 5, rows: 2, cell: 31 };
  const owner = { x: width - 62, y: ground };
  const columns = 20;
  const cell = width / columns;
  const top = ground + 74;
  const row = Math.min(32, (height - top - 48) / (NOTES / columns));
  const arrived =
    DEPOSIT_NOTES * glide(t, AT.deposits + 0.9, 1.8) + (NOTES - DEPOSIT_NOTES) * glide(t, AT.owner + 0.9, 1.2);
  const shield = settle(t, AT.shield);

  return (
    <>
      <line x1={0} x2={width} y1={ground} y2={ground} strokeWidth={2} className="stroke-input" />
      <BankFront x={middle} base={ground} {...front} name="Banco" />
      {Array.from({ length: 10 }, (_, person) => (
        <Person
          key={person}
          {...crowdSpot(person, givers)}
          size={31}
          className={MONEY.deposit}
          opacity={settle(t, AT.deposits + person * 0.05)}
        />
      ))}
      <SvgText kind="strong" textAnchor="middle" x={givers.x + 78} y={ground + 19} opacity={settle(t, AT.deposits)}>
        quem aplicou
      </SvgText>
      {[-24, 24, 0].map((offset) => (
        <Person
          key={offset}
          x={owner.x + offset}
          y={owner.y}
          size={offset === 0 ? 48 : 40}
          className={MONEY.owner}
          opacity={settle(t, AT.owner)}
        />
      ))}
      <SvgText kind="strong" textAnchor="middle" x={owner.x} y={ground + 19} opacity={settle(t, AT.owner)}>
        os sócios
      </SvgText>
      {Array.from({ length: 12 }, (_, note) => {
        const { x, y } = crowdSpot(note % 10, givers);
        return (
          <FlyingNote
            key={note}
            t={t}
            at={AT.deposits + 0.4 + note * 0.1}
            from={[x, y - 24]}
            to={door}
            tone="deposit"
          />
        );
      })}
      {Array.from({ length: 5 }, (_, note) => (
        <FlyingNote
          key={note}
          t={t}
          at={AT.owner + 0.4 + note * 0.13}
          from={[owner.x, ground - 40]}
          to={door}
          tone="owner"
        />
      ))}

      {/* As cem notas emprestadas */}
      <SvgText kind="label" x={0} y={top - 10}>
        {`${money(credit)} emprestados, em notas de ${money(NOTE)}`}
      </SvgText>
      {Array.from({ length: NOTES }, (_, note) => {
        const owned = note >= DEPOSIT_NOTES;
        const x = (note % columns) * cell + 1;
        const y = top + Math.floor(note / columns) * row + 1;
        return (
          <g key={note}>
            <Banknote x={x} y={y} width={cell - 2} height={row - 2} tone="gone" />
            <Banknote
              x={x}
              y={y}
              width={cell - 2}
              height={row - 2}
              tone={owned ? "owner" : "deposit"}
              opacity={clamp(arrived - note) * (owned ? 1 : 1 - shield * 0.65)}
            />
          </g>
        );
      })}
      <g opacity={settle(t, AT.deposits + 1.6)}>
        <SvgText kind="value" x={0} y={top + row * 5 + 20} className="fill-primary text-[15px] font-bold">
          {money(thick.deposits)}
        </SvgText>
        <SvgText kind="note" x={0} y={top + row * 5 + 37}>
          de quem aplicou
        </SvgText>
      </g>
      <g opacity={settle(t, AT.owner + 1.4)}>
        <Bounce
          x={width}
          y={top + row * 5 + 20}
          anchor="end"
          scale={kick(t, AT.owner + 1.4, AT.shield + 0.2)}
          className="fill-split text-[15px] font-bold"
        >
          {money(thick.capital)}
        </Bounce>
        <SvgText kind="note" textAnchor="end" x={width} y={top + row * 5 + 37}>
          do próprio banco: o patrimônio
        </SvgText>
      </g>
    </>
  );
}

/** A balança do risco, a divisão que dá o índice e a régua com os dois limites. */
function Ratio({ t, width, height }: SizeProps) {
  const scaleY = height * 0.34;
  const dials = clamp((scaleY - 8) / 112, 1, 1.45);
  const sum = height * 0.5;
  const line = height * 0.735;
  const ruler = height - 46;
  const at = (value: number) => (value / 0.2) * width;
  const divided = settle(t, AT.ratio);
  const pointer = at(thick.indexes[0] * glide(t, AT.limits, 0.9));

  return (
    <>
      <Balance
        t={t}
        at={AT.weigh + 0.6}
        x={width * 0.25}
        base={scaleY}
        icon={UserRound}
        size={dials}
        title="sem garantia"
        weight={weights.personal}
      />
      <Balance
        t={t}
        at={AT.house + 0.3}
        x={width * 0.75}
        base={scaleY}
        icon={House}
        size={dials}
        title="com a casa em garantia"
        weight={weights.mortgage}
      />

      {/* O crédito pesado */}
      <g opacity={settle(t, AT.weighted + 0.4)}>
        <SvgText kind="strong" x={0} y={sum - 6} className="text-[13px]">
          crédito pesado pelo risco
        </SvgText>
        <SvgText kind="value" textAnchor="end" x={width} y={sum - 6} className="text-[15px] font-bold">
          {`${money(credit)} × ${displayPercent(weights.personal, 0)} = ${money(weighted)}`}
        </SvgText>
        <Block x={0.5} y={sum + 4} width={width - 1} height={26} radius={5} className="fill-none stroke-input" />
        <Block
          x={0}
          y={sum + 4}
          width={width * lerp(1, weights.personal, glide(t, AT.weighted + 1, 0.9))}
          height={26}
          radius={5}
          className="fill-expansion-bank"
        />
        <SvgText kind="value" x={10} y={sum + 21.5} className="fill-expansion-bank-foreground text-[13px]">
          {money(weighted)}
        </SvgText>
        <SvgText
          kind="note"
          textAnchor="middle"
          x={(width * (1 + weights.personal)) / 2}
          y={sum + 21}
          opacity={settle(t, AT.weighted + 1.8)}
        >
          não conta
        </SvgText>
      </g>

      {/* A divisão */}
      <g opacity={divided}>
        <SvgText
          kind="value"
          textAnchor="middle"
          x={width * 0.27}
          y={line - 9}
          className="fill-split text-lg font-bold"
        >
          {money(thick.capital)}
        </SvgText>
        <line x1={width * 0.1} x2={width * 0.44} y1={line} y2={line} strokeWidth={2} className="stroke-foreground" />
        <SvgText kind="value" textAnchor="middle" x={width * 0.27} y={line + 21} className="text-lg font-bold">
          {money(weighted)}
        </SvgText>
        <SvgText kind="value" textAnchor="middle" x={width * 0.51} y={line + 7} className="text-xl font-bold">
          =
        </SvgText>
        <Bounce
          x={width * 0.66}
          y={line + 11}
          scale={kick(t, AT.ratio + 0.9)}
          opacity={settle(t, AT.ratio + 0.8)}
          className="fill-split text-[34px] font-bold"
        >
          {index(thick.indexes[0])}
        </Bounce>
        <SvgText kind="strong" x={width * 0.78} y={line - 1} opacity={settle(t, AT.ratio + 0.8)}>
          índice de
        </SvgText>
        <SvgText kind="strong" x={width * 0.78} y={line + 15} opacity={settle(t, AT.ratio + 0.8)}>
          Basileia
        </SvgText>
      </g>

      {/* A régua dos limites */}
      <g opacity={settle(t, AT.limits)}>
        <Block x={0} y={ruler} width={at(critical)} height={16} className="fill-destructive/70" />
        <Block x={at(critical)} y={ruler} width={at(minimum) - at(critical)} height={16} className="fill-warning/50" />
        <Block x={at(minimum)} y={ruler} width={width - at(minimum)} height={16} className="fill-success/30" />
        <Block x={0} y={ruler + 5} width={pointer} height={6} className="fill-split" />
        <circle cx={pointer} cy={ruler + 8} r={7} strokeWidth={2} className="fill-split stroke-card" />
        <SvgText kind="value" textAnchor="middle" x={at(critical)} y={ruler + 34} className="fill-destructive">
          {index(critical)}
        </SvgText>
        <SvgText kind="note" textAnchor="end" x={at(critical) - 22} y={ruler + 34}>
          crítico abaixo de
        </SvgText>
        <SvgText kind="value" textAnchor="middle" x={at(minimum) + 6} y={ruler + 34}>
          {index(minimum)}
        </SvgText>
        <SvgText kind="note" x={at(minimum) + 34} y={ruler + 34}>
          o mínimo
        </SvgText>
        <SvgText kind="value" textAnchor="middle" x={pointer} y={ruler - 7} className="fill-split">
          este banco
        </SvgText>
      </g>
    </>
  );
}

/** Uma balança com R$ 100 de crédito em cima: o mostrador diz quanto deles conta como risco. */
function Balance({
  t,
  at,
  x,
  base,
  icon: Icon,
  title,
  weight,
  size,
}: {
  t: number;
  at: number;
  size: number;
  x: number;
  base: number;
  icon: LucideIcon;
  title: string;
  weight: number;
}) {
  const landed = overshoot(t, at + 0.3, 0.7);
  const reading = Math.round(weight * 100 * settle(t, at + 0.9, 0.7));
  const dial = 52;
  return (
    <g opacity={settle(t, at)} transform={`translate(${x * (1 - size)},${base * (1 - size)}) scale(${size})`}>
      <g transform={`translate(0,${(1 - landed) * -26})`}>
        <Icon x={x - 58} y={base - dial - 44} width={30} height={30} className="text-secondary-foreground" />
        <Block x={x - 20} y={base - dial - 40} width={72} height={26} radius={3} className={MONEY.deposit} />
        <SvgText
          kind="value"
          textAnchor="middle"
          x={x + 16}
          y={base - dial - 22.5}
          className="fill-primary-foreground text-[13px]"
        >
          R$ 100
        </SvgText>
      </g>
      <Block x={x - 72} y={base - dial - 11} width={144} height={6} radius={3} className="fill-expansion-bank" />
      <Block x={x - 6} y={base - dial - 6} width={12} height={8} className="fill-expansion-bank" />
      <Block x={x - 56} y={base - dial} width={112} height={dial} radius={8} className="fill-expansion-bank-strong" />
      <Block x={x - 44} y={base - dial + 9} width={88} height={34} radius={5} className="fill-card" />
      <SvgText kind="value" textAnchor="middle" x={x} y={base - dial + 32} className="text-lg font-bold">
        {`R$ ${reading}`}
      </SvgText>
      <SvgText kind="strong" textAnchor="middle" x={x} y={base + 18} className="text-[13px]">
        {title}
      </SvgText>
    </g>
  );
}

interface Cushioned {
  title: string;
  bank: typeof thick;
  shown: number;
  hits: readonly [number, number];
  /** A situação do banco a cada instante. */
  states: readonly (readonly [number, string, PillTone])[];
  verdict: string;
  verdictTone: PillTone;
}

const BANKS: readonly [Cushioned, Cushioned] = [
  {
    title: "Colchão grosso",
    bank: thick,
    shown: AT.mattress,
    hits: [AT.thickFirst + 0.6, AT.thickSecond + 0.4],
    states: [[AT.thickFirst + 1.6, "Segue emprestando", "good"]],
    verdict: "Aguentou os dois calotes",
    verdictTone: "good",
  },
  {
    title: "Colchão fino",
    bank: thin,
    shown: AT.thin + 0.4,
    hits: [AT.thinFirst + 0.5, AT.thinSecond + 0.4],
    states: [
      [AT.thinFirst + 1.8, "Parou de emprestar", "bad"],
      [AT.thinSecond + 1.6, "O Banco Central intervém", "bad"],
    ],
    verdict: "Parou no primeiro calote",
    verdictTone: "bad",
  },
];

const FALL = 0.8;
const GAP = 92;

/** Os dois colchões na mesma régua: os calotes caem do alto, e o que afunda é o dinheiro próprio do banco. */
function Mattresses({ t, width, height }: SizeProps) {
  const column = (width - GAP) / 2;
  const floor = height - 62;
  const unit = (floor - 150) / 0.17;
  const y = (value: number) => floor - value * unit;
  const apart = glide(t, AT.thin, 0.8);
  const calm = glide(t, AT.calm + 0.2, 0.9);
  const labels = lerp(width / 2 + column / 2 + GAP / 2, width / 2, apart);
  const limits = settle(t, AT.mattress + 1);

  return (
    <>
      {BANKS.map((entry, position) => {
        const x = position ? width - column : lerp((width - column) / 2, 0, apart);
        const { bank, hits } = entry;
        const [start, first, second] = bank.indexes;
        const landings = hits.map((hit) => hit + FALL);
        const fallen = landings.map((landing) => glide(t, landing, 0.5));
        const now = lerp(lerp(lerp(start, first, fallen[0]!), second, fallen[1]!), start, calm);
        const lost = loss * (fallen[0]! + fallen[1]!) * (1 - calm);
        // O colchão cede no impacto e volta
        const dip = landings.reduce((total, landing) => {
          const since = t - landing;
          return since > 0 && since < 0.7 ? total + Math.sin((since / 0.7) * Math.PI) * 9 : total;
        }, 0);
        const top = y(now) + dip;
        const center = x + column / 2;
        const state = entry.states.filter(([at]) => t >= at).at(-1);
        const danger = now < critical ? "fill-destructive" : now < minimum ? "fill-warning" : "fill-split";
        return (
          <g key={entry.title} opacity={settle(t, entry.shown)}>
            <SvgText kind="strong" textAnchor="middle" x={center} y={14} className="text-sm font-bold">
              {entry.title}
            </SvgText>
            <Bounce
              x={center}
              y={46}
              scale={kick(t, landings[0]! + 0.4, landings[1]! + 0.4)}
              className={`text-[26px] font-bold ${danger}`}
            >
              {index(now)}
            </Bounce>
            {state && t < AT.calm ? (
              <ScenePill x={center} y={68} tone={state[2]} scale={overshoot(t, state[0])}>
                {state[1]}
              </ScenePill>
            ) : null}
            {t >= AT.gain ? (
              <ScenePill x={center} y={68} tone="good" scale={overshoot(t, AT.gain + 0.2 + position * 1.6)}>
                {`Rende R$ ${plain(bank.perHundred)} por R$ 100`}
              </ScenePill>
            ) : null}

            {/* Quem aplicou, embaixo de tudo */}
            <Block x={x} y={floor} width={column} height={40} radius={4} className="fill-primary" />
            <SvgText
              kind="value"
              textAnchor="middle"
              x={center}
              y={floor + 25}
              className="fill-primary-foreground text-[15px] font-bold"
            >
              {money(bank.deposits)}
            </SvgText>
            <SvgText kind="strong" textAnchor="middle" x={center} y={floor + 57}>
              de quem aplicou
            </SvgText>

            <Mattress x={x} top={top} width={column} height={floor - top} spread={dip} />
            <SvgText
              kind="value"
              textAnchor="middle"
              x={center}
              y={floor - 52}
              className="fill-primary-foreground text-[17px] font-bold"
            >
              {money(Math.round((bank.capital - lost) / 100) * 100)}
            </SvgText>
            <SvgText kind="strong" textAnchor="middle" x={center} y={floor - 36} className="fill-primary-foreground">
              do próprio banco
            </SvgText>

            {hits.map((hit, order) => (
              <Crate key={hit} t={t} at={hit} x={center} from={84} to={y(order ? first : start)} />
            ))}

            {/* O lucro do ano sem calote */}
            {t >= AT.calm ? (
              <g opacity={settle(t, AT.calm + 1)}>
                <Block
                  x={center - 52}
                  y={lerp(top - 60, top - 33, settle(t, AT.calm + 1, 0.6))}
                  width={104}
                  height={28}
                  radius={3}
                  className={MONEY.gain}
                />
                <SvgText
                  kind="value"
                  textAnchor="middle"
                  x={center}
                  y={lerp(top - 60, top - 33, settle(t, AT.calm + 1, 0.6)) + 19}
                  className="fill-primary-foreground text-sm font-bold"
                >
                  {`+${money(profit)}`}
                </SvgText>
              </g>
            ) : null}
            {t >= AT.close ? (
              <ScenePill
                x={center}
                y={floor - 17}
                tone={entry.verdictTone}
                scale={overshoot(t, AT.close + 0.4 + position * 0.6)}
              >
                {entry.verdict}
              </ScenePill>
            ) : null}
          </g>
        );
      })}

      {/* Os dois limites, na mesma altura para os dois bancos */}
      {[
        { value: minimum, label: "mínimo", tone: "stroke-foreground", text: "" },
        { value: critical, label: "crítico", tone: "stroke-destructive", text: "fill-destructive" },
      ].map(({ value, label, tone, text }) => (
        <g key={label} opacity={limits}>
          {["stroke-background", tone].map((stroke, layer) => (
            <line
              key={stroke}
              x1={lerp((width - column) / 2, 0, apart)}
              x2={lerp((width + column) / 2 + 12, width, apart)}
              y1={y(value)}
              y2={y(value)}
              strokeWidth={layer ? 2 : 5}
              strokeDasharray={layer ? "6 4" : undefined}
              className={stroke}
            />
          ))}
          <rect x={labels - 32} y={y(value) - 16} width={64} height={32} className="fill-background" />
          <SvgText kind="strong" textAnchor="middle" x={labels} y={y(value) - 2} className={text}>
            {label}
          </SvgText>
          <SvgText kind="value" textAnchor="middle" x={labels} y={y(value) + 13} className={text}>
            {index(value)}
          </SvgText>
        </g>
      ))}
    </>
  );
}

/** O colchão do banco, com as costuras; cede para os lados quando o calote bate. */
function Mattress({
  x,
  top,
  width,
  height,
  spread,
}: {
  x: number;
  top: number;
  width: number;
  height: number;
  spread: number;
}) {
  const seams = Math.max(1, Math.round(height / 34));
  const side = spread * 0.35;
  return (
    <g>
      <Block
        x={x - side}
        y={top}
        width={width + side * 2}
        height={height - 2}
        radius={14}
        className="fill-split stroke-split-mark"
      />
      {/* A última faixa fica lisa, com o valor escrito nela */}
      {Array.from({ length: seams - 1 }, (_, seam) =>
        ((seams - 1 - seam) / seams) * height < 70 ? null : (
          <line
            key={seam}
            x1={x + 8}
            x2={x + width - 8}
            y1={top + ((seam + 1) / seams) * height}
            y2={top + ((seam + 1) / seams) * height}
            strokeDasharray="5 4"
            opacity={0.4}
            className="stroke-card"
          />
        ),
      )}
      {[0.12, 0.88].flatMap((across) =>
        Array.from({ length: seams }, (_, row) => (
          <circle
            key={`${across}-${row}`}
            cx={x + width * across}
            cy={top + ((row + 0.5) / seams) * height}
            r={3}
            opacity={0.5}
            className="fill-card"
          />
        )),
      )}
    </g>
  );
}

/** O calote como um peso que cai do alto e some dentro do colchão. */
function Crate({ t, at, x, from, to }: { t: number; at: number; x: number; from: number; to: number }) {
  if (t < at) return null;
  const fall = linear(t, at, FALL);
  const sunk = glide(t, at + FALL, 0.6);
  const size = 34;
  const y = lerp(from, to - size, fall * fall) + sunk * size;
  if (sunk >= 1) return null;
  return (
    <g opacity={(1 - sunk) * clamp((t - at) * 6)}>
      <Block x={x - 74} y={y} width={148} height={size} radius={5} className="fill-destructive" />
      <SvgText
        kind="value"
        textAnchor="middle"
        x={x}
        y={y + 22}
        className="fill-primary-foreground text-[13px] font-bold"
      >
        {`calote ${money(loss)}`}
      </SvgText>
    </g>
  );
}
