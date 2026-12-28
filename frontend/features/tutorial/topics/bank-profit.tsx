import { cn } from "@/shared/lib/utils";
import { displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { BankFront } from "../figure/bank-front";
import { Account, FlyingNote, NoteStrip, Person } from "../figure/bank-scene";
import { crowdSpot, MONEY, NEUTRAL_PERSON, type CrowdBox } from "../figure/bank-scene-tokens";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { ScenePill } from "../figure/scene-chart";
import { glide, kick, overshoot, settle, during } from "../figure/scene-math";
import { Block, Bounce, Hatch } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { BANK_PROFIT, BANK_RATES, bankProfitExample } from "../lib/bank-examples";
import { BANK_PROFIT_TIMELINE } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const { depositors, deposit, borrowers, loan, rate, unpaid } = BANK_PROFIT;
const { good, bad, paidEach, costEach, prices } = bankProfitExample();

const money = displayMoneyWhole;
const percent = (value: number) => displayPercent(value, 0);

/** Os instantes da cena, em segundos. */
const AT = {
  deposit: 3.8,
  promise: 8.4,
  lend: 13,
  charge: 18.6,
  back: 23.5,
  payOut: 28.2,
  spread: 33,
  cost: 37.8,
  profit: 42,
  bad: 46,
  short: 49.8,
  whole: 54,
  loss: 57.8,
  price: 61,
  high: 66,
  low: 72.5,
  close: 77.6,
} as const;

const LINES: NarrationLines = [
  [0, "Um banco pega dinheiro emprestado de umas pessoas e empresta a outras."],
  [
    AT.deposit,
    `${depositors} pessoas aplicam ${money(deposit)} cada num **CDB**, que é um empréstimo que você faz ao banco.`,
  ],
  [AT.promise, `São ${money(good.lent)}. Por eles, o banco **paga ${percent(BANK_RATES.paid)} ao ano**.`],
  [AT.lend, `O banco empresta esse dinheiro a ${borrowers} pessoas, **${money(loan)}** para cada uma.`],
  [AT.charge, `E cobra mais do que paga: **${percent(rate)} ao ano**.`],
  [AT.back, `**Um ano depois, todos pagam.** O dinheiro volta, com **${money(good.received)}** de juro.`],
  [AT.payOut, `Quem aplicou recebe o dinheiro de volta e mais **${money(good.paid)}** de juro.`],
  [
    AT.spread,
    `Sobram ${money(good.spread)}. É o **spread**: a diferença entre o juro que o banco cobra e o que ele paga.`,
  ],
  [AT.cost, `Dele sai o **custo de operar**, como salários e sistemas: ${money(good.cost)}.`],
  [AT.profit, `O resto é o lucro do banco: **${money(good.result)}**.`],
  [AT.bad, `**Num ano ruim**, ${unpaid} das ${borrowers} pessoas não paga nada. Isso é um **calote**.`],
  [AT.short, `O juro vem menor, ${money(bad.received)}, e faltam os **${money(bad.lost)}** que ela levou.`],
  [AT.whole, "Quem aplicou recebe tudo do mesmo jeito. O que falta sai do que era do banco."],
  [AT.loss, `Não bastou: **${money(-bad.result)}** de prejuízo. Um calote levou o lucro dos outros ${borrowers - 1}.`],
  [
    AT.price,
    `E que juro cobrar? A ${percent(prices.known.rate)}, cada empréstimo deixa **${money(prices.known.each)}** no banco.`,
  ],
  [
    AT.high,
    `A **${percent(prices.high.rate)}**, cada um deixa mais, ${money(prices.high.each)}. Só que apenas ${prices.high.borrowers} pessoas pegam.`,
  ],
  [
    AT.low,
    `A **${percent(prices.low.rate)}**, aparecem ${prices.low.borrowers} pessoas, mas cada uma só deixa ${money(prices.low.each)}.`,
  ],
  [AT.close, "Juro alto espanta gente, e juro baixo quase não deixa nada. O melhor preço fica **no meio**."],
];

const HATCH_ID = "bank-profit-missing";
/** Cada nota do balcão vale isto. */
const NOTE = 1_000;

/** O dinheiro que sai de quem aplica, passa pelo banco, vai a quem pega emprestado e volta com juro. */
export default function BankProfitIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = BANK_PROFIT_TIMELINE[beat] ?? BANK_PROFIT_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="O dinheiro de quem aplica passando pelo banco para quem pega emprestado, o juro que volta e o que sobra para o banco num ano sem calote e num ano com um calote"
    >
      {(size) => (
        <>
          <Hatch id={HATCH_ID} tone="danger" />
          {t < AT.price ? <Cycle t={t} {...size} /> : <Pricing t={t} {...size} />}
        </>
      )}
    </Narrated>
  );
}

type SizeProps = { t: number; width: number; height: number };

/** O caminho do dinheiro em cima e, embaixo, o juro do ano em notas sobre o balcão. */
function Cycle({ t, width, height }: SizeProps) {
  const ground = Math.round(height * 0.45);
  const front = { width: Math.min(160, width * 0.29), height: Math.min(ground - 26, 195) };
  const middle = width / 2;
  const door = [middle, ground - 30] as const;
  const givers: CrowdBox = { x: 2, base: ground, columns: depositors, rows: 1, cell: 32 };
  const takers: CrowdBox = { x: width - 132, base: ground, columns: 5, rows: 5, cell: 26 };
  const giver = (index: number) => crowdSpot(index % depositors, givers);
  const taker = (index: number) => crowdSpot(index, takers);
  const second = t >= AT.bad;
  // No ano ruim, a última pessoa da grade não devolve nada
  const defaults = (index: number) => second && index >= borrowers - unpaid;
  const backAt = second ? AT.bad + 0.6 : AT.back + 0.6;
  const lentAt = (index: number) => AT.lend + 0.6 + index * 0.07;
  const inside =
    good.lent *
    (settle(t, AT.deposit + 1.2, 1.4) -
      glide(t, AT.lend + 0.6, 2) +
      (second ? 0 : glide(t, AT.back + 1, 2) - glide(t, AT.payOut + 0.4, 1.2)));

  return (
    <>
      <line x1={0} x2={width} y1={ground} y2={ground} strokeWidth={2} className="stroke-input" />
      <BankFront x={middle} base={ground} {...front} name="Banco" />

      {/* Quem aplicou */}
      {Array.from({ length: depositors }, (_, index) => (
        <Person
          key={index}
          {...giver(index)}
          size={32}
          className={MONEY.deposit}
          opacity={settle(t, 0.3 + index * 0.1)}
        />
      ))}
      <Label
        x={givers.x + 80}
        y={ground}
        opacity={settle(t, 0.4)}
        title="quem aplica"
        note={`${money(deposit)} cada`}
      />
      <ScenePill x={givers.x + 80} y={ground - 54} tone="info" scale={overshoot(t, AT.promise + 0.3)}>
        {`Paga ${percent(BANK_RATES.paid)} ao ano`}
      </ScenePill>

      {/* Quem pegou emprestado */}
      {Array.from({ length: borrowers }, (_, index) => {
        const paid = t >= backAt + index * 0.05;
        const tone = !paid
          ? t >= lentAt(index) + 0.8
            ? MONEY.deposit
            : NEUTRAL_PERSON
          : defaults(index)
            ? MONEY.lost
            : MONEY.gain;
        return (
          <Person key={index} {...taker(index)} size={26} className={tone} opacity={settle(t, 0.9 + index * 0.03)} />
        );
      })}
      <Label
        x={takers.x + 65}
        y={ground}
        opacity={settle(t, 0.9)}
        title="quem pega emprestado"
        note={`${money(loan)} cada`}
      />
      <ScenePill x={takers.x + 65} y={ground - 148} tone="good" scale={second ? 0 : overshoot(t, AT.charge + 0.3)}>
        {`Cobra ${percent(rate)} ao ano`}
      </ScenePill>

      {/* O dinheiro que está no banco */}
      <g opacity={settle(t, AT.deposit + 1.2) * (1 - settle(t, AT.payOut + 1.8, 0.4))}>
        <SvgText
          kind="value"
          textAnchor="middle"
          x={middle}
          y={ground + 20}
          className="fill-primary text-[15px] font-bold"
        >
          {money(Math.round(inside / NOTE) * NOTE)}
        </SvgText>
        <SvgText kind="note" textAnchor="middle" x={middle} y={ground + 37}>
          no banco
        </SvgText>
      </g>

      {/* Notas a caminho */}
      {Array.from({ length: depositors * 2 }, (_, index) => {
        const { x, y } = giver(index);
        return (
          <FlyingNote
            key={index}
            t={t}
            at={AT.deposit + 0.5 + index * 0.13}
            from={[x, y - 26]}
            to={door}
            tone="deposit"
            width={24}
          />
        );
      })}
      {Array.from({ length: borrowers }, (_, index) => {
        const { x, y } = taker(index);
        const spot = [x, y - 12] as const;
        return (
          <g key={index}>
            <FlyingNote t={t} at={lentAt(index)} from={door} to={spot} tone="deposit" />
            {defaults(index) ? null : (
              <>
                <FlyingNote t={t} at={backAt + index * 0.05} from={spot} to={door} tone="deposit" />
                <FlyingNote t={t} at={backAt + 0.25 + index * 0.05} from={spot} to={door} tone="gain" />
              </>
            )}
          </g>
        );
      })}
      {second ? (
        <ScenePill x={takers.x + 65} y={ground - 148} tone="bad" scale={overshoot(t, AT.bad + 1.6)}>
          {`${unpaid} não paga nada`}
        </ScenePill>
      ) : null}

      {t < AT.back ? <Principal t={t} width={width} height={height} ground={ground} /> : null}
      {second ? (
        <BadCounter t={t} width={width} height={height} ground={ground} giver={giver} />
      ) : (
        <GoodCounter t={t} width={width} height={height} ground={ground} giver={giver} />
      )}
    </>
  );
}

function Label({ x, y, opacity, title, note }: { x: number; y: number; opacity: number; title: string; note: string }) {
  return (
    <g opacity={opacity}>
      <SvgText kind="strong" textAnchor="middle" x={x} y={y + 19}>
        {title}
      </SvgText>
      <SvgText kind="note" textAnchor="middle" x={x} y={y + 36}>
        {note}
      </SvgText>
    </g>
  );
}

type CounterProps = SizeProps & { ground: number; giver: (index: number) => { x: number; y: number } };

/** O juro que sai do balcão, nota por nota, para quem aplicou. */
function InterestPaid({
  t,
  at,
  y,
  cell,
  giver,
}: { t: number; at: number; y: number; cell: number } & Pick<CounterProps, "giver">) {
  return Array.from({ length: good.paid / NOTE }, (_, index) => {
    const { x, y: feet } = giver(index);
    return (
      <FlyingNote
        key={index}
        t={t}
        at={at + index * 0.09}
        from={[(index + 0.5) * cell, y + 12]}
        to={[x, feet - 14]}
        tone="gain"
        width={cell - 4}
      />
    );
  });
}

const NOTE_HEIGHT = 24;

/** O dinheiro de quem aplicou, em notas do tamanho de cada empréstimo, e o juro de cada lado. */
function Principal({ t, width, height, ground }: SizeProps & { ground: number }) {
  const cell = width / borrowers;
  const top = ground + (height - ground) * 0.27;
  const strip = top + 10;
  const arrived = settle(t, AT.deposit + 1.2, 1.4) * borrowers;
  const left = glide(t, AT.lend + 0.6, 2) * borrowers;
  const row = Math.min(38, (height - strip - NOTE_HEIGHT) / 3.4);
  const rates = [
    { at: AT.promise + 0.6, label: "o banco paga", rate: BANK_RATES.paid, interest: good.paid, tone: MONEY.deposit },
    { at: AT.charge + 0.6, label: "o banco cobra", rate, interest: good.received, tone: MONEY.gain },
  ];
  return (
    <g opacity={settle(t, AT.deposit + 1)}>
      <SvgText kind="label" x={0} y={top}>
        {`O dinheiro no banco, em notas de ${money(loan)}`}
      </SvgText>
      <NoteStrip
        x={0}
        y={strip}
        cell={cell}
        height={NOTE_HEIGHT}
        segments={[
          { from: 0, to: left, tone: "gone" },
          { from: left, to: Math.max(left, arrived), tone: "deposit" },
        ]}
      />
      <SvgText kind="note" textAnchor="middle" x={width / 2} y={strip + 16} opacity={settle(t, AT.lend + 2.6)}>
        está com quem pegou emprestado
      </SvgText>
      {rates.map(({ at, label, rate: yearly, interest, tone }, index) => (
        <g key={label} opacity={settle(t, at)}>
          <SvgText kind="strong" x={0} y={strip + NOTE_HEIGHT + row * (index + 1)} className="text-[13px]">
            {label}
          </SvgText>
          <SvgText
            kind="value"
            textAnchor="end"
            x={width}
            y={strip + NOTE_HEIGHT + row * (index + 1)}
            className={cn("text-[15px] font-bold", tone)}
          >
            {`${money(good.lent)} × ${percent(yearly)} = ${money(interest)} por ano`}
          </SvgText>
        </g>
      ))}
    </g>
  );
}

/** O ano bom: 17 notas de juro, das quais 12 vão para quem aplicou, 1,5 paga o custo e o resto é lucro. */
function GoodCounter({ t, width, height, ground, giver }: CounterProps) {
  const cell = width / (good.received / NOTE);
  const top = ground + (height - ground) * 0.27;
  const strip = top + 10;
  const arrived = settle(t, AT.back + 2.4, 1) * (good.received / NOTE);
  const paid = good.paid / NOTE;
  const costEnd = paid + good.cost / NOTE;
  const left = t >= AT.payOut + 0.5;
  const cost = t >= AT.cost + 0.4;
  const profit = t >= AT.profit;
  const spread = during(t, AT.spread, AT.cost + 0.2, 0.4);
  if (arrived <= 0) return null;

  return (
    <>
      <SvgText kind="label" x={0} y={top}>
        {`O juro do ano, em notas de ${money(NOTE)}`}
      </SvgText>
      <NoteStrip
        x={0}
        y={strip}
        cell={cell}
        height={NOTE_HEIGHT}
        segments={[
          { from: 0, to: Math.min(paid, arrived), tone: left ? "gone" : "gain" },
          ...(cost
            ? ([
                { from: paid, to: costEnd, tone: "cost" },
                { from: costEnd, to: arrived, tone: "gain" },
              ] as const)
            : ([{ from: paid, to: Math.max(paid, arrived), tone: "gain" }] as const)),
        ]}
      />
      <InterestPaid t={t} at={AT.payOut + 0.5} y={strip} cell={cell} giver={giver} />
      <SvgText kind="note" textAnchor="middle" x={(paid / 2) * cell} y={strip + 16} opacity={settle(t, AT.payOut + 2)}>
        foram para quem aplicou
      </SvgText>

      {/* Spread */}
      <g opacity={spread}>
        <path
          d={`M${paid * cell + 2},${strip + 30} v6 H${width - 2} v-6`}
          strokeWidth={2}
          className="fill-none stroke-success"
        />
        <SvgText
          kind="value"
          textAnchor="middle"
          x={((paid + good.received / NOTE) / 2) * cell}
          y={strip + 53}
          className="fill-success text-sm font-bold"
        >
          {`spread ${money(good.spread)}`}
        </SvgText>
      </g>
      <g opacity={profit ? settle(t, AT.profit) : 0}>
        <SvgText
          kind="strong"
          textAnchor="middle"
          x={((costEnd + good.received / NOTE) / 2) * cell}
          y={strip + 42}
          className="fill-success"
        >
          lucro
        </SvgText>
      </g>
      <SvgText
        kind="strong"
        textAnchor="middle"
        x={((paid + costEnd) / 2) * cell}
        y={strip + 42}
        className="fill-warning"
        opacity={settle(t, AT.cost + 0.5)}
      >
        custo
      </SvgText>

      <Account
        t={t}
        width={width}
        y={height - 24}
        terms={[
          { at: AT.back + 2.8, value: good.received, note: "juro recebido", tone: "gain" },
          { at: AT.payOut + 1.4, value: -good.paid, note: "juro pago" },
          { at: AT.cost + 0.6, value: -good.cost, note: "custo", tone: "cost" },
        ]}
        result={{ at: AT.profit + 0.3, value: good.result }}
      />
    </>
  );
}

/** O ano ruim: o que sobra do juro vai tapar o buraco do empréstimo que não voltou, e não chega. */
function BadCounter({ t, width, height, ground, giver }: CounterProps) {
  const cell = width / (good.received / NOTE);
  const top = ground + (height - ground) * 0.27;
  const strip = top + 10;
  const hole = strip + NOTE_HEIGHT + (height - ground) * 0.11;
  const paid = good.paid / NOTE;
  const costEnd = paid + bad.cost / NOTE;
  const received = bad.received / NOTE;
  const arrived = settle(t, AT.bad + 2, 1) * received;
  const holeSize = bad.lost / NOTE;
  const holeX = width - holeSize * cell;
  const kept = received - costEnd;
  const left = t >= AT.whole + 0.4;
  const moved = glide(t, AT.loss + 0.2, 1);
  if (arrived <= 0) return null;

  return (
    <>
      <SvgText kind="label" x={0} y={top}>
        {`O juro do ano, em notas de ${money(NOTE)}`}
      </SvgText>
      <NoteStrip
        x={0}
        y={strip}
        cell={cell}
        height={NOTE_HEIGHT}
        segments={[
          { from: 0, to: Math.min(paid, arrived), tone: left ? "gone" : "gain" },
          ...(left
            ? ([
                { from: paid, to: costEnd, tone: "cost" },
                { from: costEnd, to: received, tone: moved > 0 ? "gone" : "gain" },
              ] as const)
            : ([{ from: paid, to: Math.max(paid, arrived), tone: "gain" }] as const)),
        ]}
      />
      <InterestPaid t={t} at={AT.whole + 0.4} y={strip} cell={cell} giver={giver} />
      <SvgText kind="note" textAnchor="middle" x={(paid / 2) * cell} y={strip + 16} opacity={settle(t, AT.whole + 2)}>
        foram para quem aplicou
      </SvgText>

      {/* O buraco do empréstimo que não voltou */}
      <g opacity={settle(t, AT.short + 0.4)}>
        <SvgText kind="label" textAnchor="end" x={holeX - 10} y={hole + 11}>
          falta devolver a quem aplicou
        </SvgText>
        <SvgText
          kind="value"
          textAnchor="end"
          x={holeX - 10}
          y={hole + 27}
          className="fill-destructive text-sm font-bold"
        >
          {money(bad.lost)}
        </SvgText>
        <Block
          x={holeX}
          y={hole}
          width={holeSize * cell}
          height={NOTE_HEIGHT + 6}
          radius={4}
          fill={`url(#${HATCH_ID})`}
          className="stroke-destructive"
        />
      </g>
      {moved > 0 ? (
        <NoteStrip
          x={costEnd * cell + (holeX - costEnd * cell) * moved}
          y={strip + (hole + 3 - strip) * moved}
          cell={cell}
          height={NOTE_HEIGHT}
          segments={[{ from: 0, to: kept, tone: "gain" }]}
        />
      ) : null}

      <Account
        t={t}
        width={width}
        y={height - 24}
        terms={[
          { at: AT.short + 0.2, value: bad.received, note: "juro recebido", tone: "gain" },
          { at: AT.whole + 1.4, value: -bad.paid, note: "juro pago" },
          { at: AT.whole + 1.8, value: -bad.cost, note: "custo", tone: "cost" },
          { at: AT.loss + 0.4, value: -bad.lost, note: "calote", tone: "lost" },
        ]}
        result={{ at: AT.loss + 1.4, value: bad.result }}
      />
    </>
  );
}

const PRICE_ROWS = [
  { at: AT.price, price: prices.known },
  { at: AT.high, price: prices.high },
  { at: AT.low, price: prices.low },
] as const;

/** A placa do juro na porta, a gente que aparece a cada preço e o lucro de cada um. */
function Pricing({ t, width, height }: SizeProps) {
  const ground = Math.round(height * 0.45);
  const front = { width: Math.min(140, width * 0.27), height: Math.min(ground - 26, 150) };
  const current = PRICE_ROWS.filter(({ at }) => t >= at + (at === AT.price ? 0 : 0.6)).at(-1)!;
  const count = PRICE_ROWS.slice(1).reduce(
    (people, { at, price }) => people + (price.borrowers - people) * glide(t, at + 0.6, 1.4),
    prices.known.borrowers,
  );
  const columns = 14;
  const left = front.width + 34;
  const cell = (width - left) / columns;
  const crowd: CrowdBox = { x: left, base: ground, columns, rows: 3, cell };
  const table = ground + (height - ground) * 0.17;
  const row = Math.min(58, (height - table - 16) / PRICE_ROWS.length);
  const best = settle(t, AT.close);

  return (
    <>
      <line x1={0} x2={width} y1={ground} y2={ground} strokeWidth={2} className="stroke-input" />
      <BankFront x={front.width / 2 + 4} base={ground} {...front} name="Banco" />
      <Bounce
        x={left + 4}
        y={ground - cell * 3 - 34}
        anchor="start"
        scale={kick(t, AT.price + 0.1, AT.high + 0.7, AT.low + 0.7)}
        className="fill-success text-[26px] font-bold"
      >
        {percent(current.price.rate)}
      </Bounce>
      <SvgText kind="label" x={left + 66} y={ground - cell * 3 - 34} className="text-[13px]">
        ao ano
      </SvgText>
      <SvgText kind="label" textAnchor="end" x={width} y={ground - cell * 3 - 34} className="text-[13px]">
        {`${Math.round(count)} pessoas pegam`}
      </SvgText>
      {Array.from({ length: prices.low.borrowers }, (_, index) => (
        <Person
          key={index}
          x={crowdSpot(index, crowd).x}
          y={ground - Math.floor(index / columns) * cell}
          size={cell}
          className={MONEY.deposit}
          opacity={Math.max(0, Math.min(1, count - index))}
        />
      ))}

      {/* Cabeçalho da conta */}
      <SvgText kind="note" x={8} y={table}>
        juro
      </SvgText>
      <SvgText kind="note" x={64} y={table}>
        {`de cada ${money(loan)}: juro − CDB − custo`}
      </SvgText>
      <SvgText kind="note" textAnchor="end" x={width - 8} y={table}>
        lucro
      </SvgText>
      {PRICE_ROWS.map(({ at, price }, index) => {
        const y = table + 8 + index * row;
        const winner = index === 0 ? best : 0;
        return (
          <g key={price.rate} opacity={settle(t, at + 0.4)}>
            <Block x={0} y={y} width={width} height={row - 6} radius={6} className="fill-card stroke-border" />
            <Block
              x={0}
              y={y}
              width={width}
              height={row - 6}
              radius={6}
              className="fill-success-soft stroke-success"
              opacity={winner}
            />
            <SvgText kind="value" x={8} y={y + row / 2 + 2} className="fill-success text-[15px] font-bold">
              {percent(price.rate)}
            </SvgText>
            <SvgText kind="value" x={64} y={y + row / 2 + 2} className="text-[13px]">
              {`${displayNumber(price.interest, 0)} − ${paidEach} − ${costEach} = ${money(price.each)}`}
            </SvgText>
            <SvgText
              kind="value"
              x={width * 0.615}
              y={y + row / 2 + 2}
              className="text-[13px]"
              opacity={settle(t, at + 1.8)}
            >
              {`× ${price.borrowers}`}
            </SvgText>
            <Bounce
              x={width - 8}
              y={y + row / 2 + 2}
              anchor="end"
              scale={kick(t, at + 2.4)}
              opacity={settle(t, at + 2.3)}
              className="fill-success text-base font-bold"
            >
              {money(price.result)}
            </Bounce>
          </g>
        );
      })}
    </>
  );
}
