import { cn } from "@/shared/lib/utils";
import { displayMoney, displayMoneyWhole, displayNumber, displayPercent } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { signedMoney, signedNumber } from "../figure/format";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { OutcomePanels, type Outcome } from "../figure/option-story";
import { SceneDot, ScenePath, ScenePill } from "../figure/scene-chart";
import { glide, kick, lerp, lineScale, linear, settle, track } from "../figure/scene-math";
import { Block, Bounce, Coin, Hatch, Rule } from "../figure/shapes";
import { SvgText } from "../figure/svg-text";
import { FUTURES_SETTLEMENT_TIMELINE } from "../lib/concept-examples";
import {
  FUTURE_CLOSES,
  FUTURE_DAILY,
  FUTURE_EXAMPLE,
  FUTURE_GUARANTEE,
  FUTURE_VALUE,
  futurePoints,
  futureResult,
} from "../lib/derivative-examples";
import type { IllustrationProps } from "../lib/topics";

const { points: POINTS, pointValue: POINT_VALUE, cash: CASH, moves: MOVES, bet: BET, hedge: HEDGE } = FUTURE_EXAMPLE;
const FREE = CASH - FUTURE_GUARANTEE;
const BET_RESULT = futureResult(BET);
const HEDGE_RESULT = futureResult(HEDGE);
const EDGE = 0.1;
const TOTAL = FUTURE_DAILY.reduce((sum, daily) => sum + daily, 0);
const UNPAID_ID = "futures-unpaid";
const LOST_ID = "futures-lost";

const money = displayMoneyWhole;
const whole = (value: number) => displayNumber(value, 0);
const percent = (value: number) => displayPercent(value, 0);

const [, DAILY, WAGER, SEESAW, CLOSING] = FUTURES_SETTLEMENT_TIMELINE.map((cue) => cue.start) as [
  number,
  number,
  number,
  number,
  number,
];

/** Os instantes da cena, em segundos. */
const AT = {
  value: 5.4,
  guarantee: 10.4,
  free: 16.2,
  days: [DAILY + 5.4, DAILY + 10.4, DAILY + 15],
  total: DAILY + 19.6,
  up: WAGER + 4.6,
  share: WAGER + 9.8,
  down: WAGER + 13.6,
  sell: WAGER + 19,
  sold: SEESAW + 6,
  fall: SEESAW + 10.8,
  rise: SEESAW + 16.6,
  still: SEESAW + 22,
  wager: CLOSING + 8.6,
  shield: CLOSING + 13,
} as const;

const LINES: NarrationLines = [
  [0, `Um **contrato futuro** acompanha um preço. Aqui, o índice da bolsa, a ${whole(POINTS)} pontos.`],
  [AT.value - 0.4, `Cada ponto vale ${displayMoney(POINT_VALUE)}: o contrato é de **${money(FUTURE_VALUE)}**.`],
  [
    AT.guarantee - 0.4,
    `Você não paga esse valor. A corretora só prende uma **garantia** de ${percent(FUTURE_EXAMPLE.guaranteeRate)}: ${money(FUTURE_GUARANTEE)}.`,
  ],
  [AT.free - 0.4, `Do seu caixa de ${money(CASH)}, ficam livres ${money(FREE)}.`],
  [DAILY, "Você comprou 1 contrato. Todo dia, o que o índice andou passa pelo seu caixa: é o **ajuste diário**."],
  [AT.days[0] - 0.4, `Dia 1: subiu ${whole(MOVES[0])} pontos. Entram **${money(FUTURE_DAILY[0]!)}**.`],
  [AT.days[1] - 0.4, `Dia 2: caiu ${whole(-MOVES[1])} pontos. Saem **${money(-FUTURE_DAILY[1]!)}**.`],
  [AT.days[2] - 0.4, `Dia 3: mais ${whole(-MOVES[2])} de queda. Saem **${money(-FUTURE_DAILY[2]!)}**.`],
  [AT.total - 0.4, `Em 3 dias, **${signedMoney(TOTAL)}**. A perda sai na hora: deixe caixa sobrando.`],
  [WAGER, "O contrato serve para **apostar** com pouco dinheiro."],
  [AT.up - 0.4, `O índice sobe ${percent(BET)}: ${whole(futurePoints(BET))} pontos, **${signedMoney(BET_RESULT)}**.`],
  [AT.share, `São **${percent(BET_RESULT / FUTURE_GUARANTEE)}** da garantia, com o índice andando só ${percent(BET)}.`],
  [AT.down - 0.4, `Se ele cai ${percent(BET)}, a conta é a mesma, contra você: **${signedMoney(-BET_RESULT)}**.`],
  [AT.sell, "Quem espera a queda **vende** o contrato: ganha quando o índice cai e perde quando sobe."],
  [SEESAW, `Também serve para **proteger**. Você tem ${money(FUTURE_VALUE)} em ações que andam com o índice.`],
  [AT.sold - 0.4, "Você vende 1 contrato, do mesmo tamanho. Ele puxa para o lado contrário."],
  [
    AT.fall - 0.4,
    `O índice cai ${percent(HEDGE)}: as ações perdem ${money(HEDGE_RESULT)}, e o contrato ganha o mesmo.`,
  ],
  [AT.rise - 0.4, `Se ele sobe ${percent(HEDGE)}, as ações ganham, e o contrato perde.`],
  [AT.still, "O total não sai do lugar: a proteção segura a perda **e também o ganho**."],
  [CLOSING, `Os dois usos, com o índice indo de ${signedNumber(-EDGE * 100, 0)}% a ${signedNumber(EDGE * 100, 0)}%.`],
  [AT.wager, `Na aposta, ${percent(EDGE)} do índice viram ${money(futureResult(EDGE))}: dois terços da garantia.`],
  [AT.shield, "Na proteção, o resultado fica em R$ 0 para qualquer lado."],
];

const OUTCOMES: readonly Outcome[] = [
  { title: "Apostar na alta", result: (move) => futureResult(move / 100) },
  {
    title: "Proteger as ações",
    result: () => 0,
    limit: { value: 0, label: "ações + contrato", tone: "good", anchor: "start", from: -8 },
  },
];

/** O futuro do índice: a garantia, o acerto de cada dia no caixa e os dois usos dele, apostar e proteger. */
export default function FuturesSettlementIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = FUTURES_SETTLEMENT_TIMELINE[beat] ?? FUTURES_SETTLEMENT_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Um contrato futuro do índice: a garantia presa, o ajuste de cada dia no caixa, a aposta na alta e a proteção das ações"
    >
      {(size) => (
        <>
          <Hatch id={UNPAID_ID} tone="study" />
          <Hatch id={LOST_ID} tone="danger" />
          <Contract t={t} {...size} />
          <Days t={t} {...size} />
          <Wager t={t} {...size} />
          <Seesaw t={t} {...size} />
          <OutcomePanels
            t={t}
            at={CLOSING}
            outcomes={OUTCOMES}
            prices={[-EDGE * 100, EDGE * 100]}
            results={[-2_900, 2_900]}
            ticks={[-10, -5, 0, 5, 10]}
            tickLabel={(tick) => `${signedNumber(tick, 0)}%`}
            caption="quanto o índice andou"
            {...size}
          />
        </>
      )}
    </Narrated>
  );
}

type PartProps = { t: number; width: number; height: number };

/** A opacidade de uma parte da cena entre a entrada e a saída dela. */
const present = (t: number, from: number, to: number) => settle(t, from + (from ? 0.25 : 0)) * (1 - settle(t, to, 0.3));

/** O tamanho do contrato e o caixa, na mesma escala: a garantia é a mesma fatia nos dois. */
function Contract({ t, width, height }: PartProps) {
  const opacity = present(t, 0, DAILY);
  if (opacity <= 0) return null;
  const px = (amount: number) => (amount / FUTURE_VALUE) * width;
  const bar = Math.min(84, height * 0.19);
  const top = height * 0.36;
  const cashTop = height * 0.74;
  const drawn = glide(t, AT.value + 1.6, 1);
  const slice = glide(t, AT.guarantee + 1.2, 0.8);
  const locked = px(FUTURE_GUARANTEE);

  return (
    <g opacity={opacity}>
      {/* A conta do tamanho */}
      {[
        { text: whole(POINTS), label: "pontos do índice", x: width * 0.16, at: 0.8 },
        { text: displayMoney(POINT_VALUE), label: "por ponto", x: width * 0.5, at: AT.value },
        { text: money(FUTURE_VALUE), label: "tamanho do contrato", x: width * 0.83, at: AT.value + 1.2 },
      ].map(({ text, label, x, at }) => (
        <g key={label} opacity={settle(t, at)}>
          <Bounce kind="total" x={x} y={height * 0.12} scale={kick(t, at)}>
            {text}
          </Bounce>
          <SvgText textAnchor="middle" x={x} y={height * 0.12 + 22}>
            {label}
          </SvgText>
        </g>
      ))}
      <SvgText kind="big" textAnchor="middle" x={width * 0.335} y={height * 0.12} opacity={settle(t, AT.value)}>
        ×
      </SvgText>
      <SvgText kind="big" textAnchor="middle" x={width * 0.655} y={height * 0.12} opacity={settle(t, AT.value + 1.2)}>
        =
      </SvgText>

      {/* O contrato */}
      <SvgText kind="strong" x={0} y={top - 10} opacity={drawn}>
        1 contrato
      </SvgText>
      <Block x={0} y={top} width={width * drawn} height={bar} radius={6} fill={`url(#${UNPAID_ID})`} />
      <Block x={0} y={top} width={locked * slice} height={bar} radius={6} className="fill-primary" />
      <g opacity={settle(t, AT.guarantee + 0.6)}>
        <ScenePill x={(locked + width) / 2} y={top + bar / 2} tone="plain" size={13}>
          você não paga esta parte
        </ScenePill>
      </g>

      {/* O caixa */}
      <g opacity={settle(t, AT.guarantee + 1.6)}>
        <line
          x1={locked}
          x2={locked}
          y1={top + bar}
          y2={cashTop}
          className="stroke-primary stroke-[1.5] [stroke-dasharray:4_4]"
        />
        <SvgText kind="strong" x={locked + 10} y={(top + bar + cashTop) / 2 + 4} className="fill-primary text-[13px]">
          {`garantia: ${money(FUTURE_GUARANTEE)} presos`}
        </SvgText>
        <Block x={0} y={cashTop} width={locked} height={bar * 0.7} radius={6} className="fill-primary" />
      </g>
      <g opacity={settle(t, AT.free)}>
        <Block
          x={locked + 2}
          y={cashTop}
          width={px(FREE) * glide(t, AT.free, 0.8)}
          height={bar * 0.7}
          radius={6}
          className="fill-success"
        />
        <SvgText kind="strong" x={px(CASH) + 14} y={cashTop + bar * 0.35 + 5} className="fill-success text-[13px]">
          {`livres: ${money(FREE)}`}
        </SvgText>
        <SvgText x={0} y={cashTop + bar * 0.7 + 18}>
          {`seu caixa: ${money(CASH)}`}
        </SvgText>
      </g>
    </g>
  );
}

/** A coluna à direita do gráfico: o caixa nos dias e a garantia na aposta. */
const COLUMN = 118;

/** O índice em três fechamentos, e cada um deles entrando ou saindo do caixa. */
function Days({ t, width, height }: PartProps) {
  const opacity = present(t, DAILY, WAGER);
  if (opacity <= 0) return null;

  const ledger = 64;
  const scale = lineScale({
    x: 56,
    y: 30,
    w: width - COLUMN - 56 - 34,
    h: height - 30 - ledger - 24,
    top: 131_600,
    bottom: 127_200,
    n: MOVES.length,
  });
  const { box } = scale;
  const floor = box.y + box.h;
  const progress = AT.days.reduce((sum, at) => sum + glide(t, at, 1.2), 0);
  const free = track(t, [
    [0, FREE],
    ...AT.days.flatMap((at, day) => {
      const before = FREE + FUTURE_DAILY.slice(0, day).reduce((sum, daily) => sum + daily, 0);
      return [
        [at + 2.2, before],
        [at + 3, before + FUTURE_DAILY[day]!],
      ] as const;
    }),
  ]);

  const right = width - COLUMN;
  const base = height - ledger - 24;
  const px = (amount: number) => (amount / 8_200) * (base - 30);
  const lockedTop = base - px(FUTURE_GUARANTEE);
  const freeTop = lockedTop - px(free);
  const day = (index: number) => scale.x(index + 0.5);

  return (
    <g opacity={opacity}>
      {[128_000, 129_000, 130_000, 131_000].map((tick) => (
        <g key={tick}>
          <Rule from={box.x} to={box.x + box.w} y={scale.y(tick)} />
          <SvgText textAnchor="end" x={box.x - 6} y={scale.y(tick) + 4}>
            {whole(tick)}
          </SvgText>
        </g>
      ))}
      <Rule
        from={box.x}
        to={box.x + box.w}
        y={scale.y(POINTS)}
        className="stroke-primary stroke-[1.5] [stroke-dasharray:6_4]"
      />
      <SvgText kind="strong" x={box.x} y={16}>
        o índice, no fechamento
      </SvgText>

      {/* Os dias */}
      {MOVES.map((move, index) => {
        const at = AT.days[index]!;
        const shown = settle(t, at + 1);
        const daily = FUTURE_DAILY[index]!;
        const gain = daily > 0;
        const tone = gain ? "fill-success" : "fill-destructive";
        const spot = [day(index), floor + 44] as const;
        const pocket = [right + COLUMN / 2, (freeTop + lockedTop) / 2] as const;
        return (
          <g key={move}>
            <Block
              x={scale.x(index) + 2}
              y={box.y}
              width={box.w / MOVES.length - 4}
              height={box.h}
              radius={4}
              className={gain ? "fill-success/10" : "fill-destructive/10"}
              opacity={shown}
            />
            <SvgText kind="strong" textAnchor="middle" x={day(index)} y={floor + 18}>
              {`dia ${index + 1}`}
            </SvgText>
            <g opacity={shown}>
              <SvgText textAnchor="middle" x={day(index)} y={floor + 36}>
                {`${signedNumber(move, 0)} pontos`}
              </SvgText>
              <Bounce x={day(index)} y={floor + 58} scale={kick(t, at + 1)} className={`${tone} text-[15px] font-bold`}>
                {signedMoney(daily)}
              </Bounce>
            </g>
            <Coin t={t} at={at + 1.9} from={gain ? spot : pocket} to={gain ? pocket : spot} className={tone}>
              {money(Math.abs(daily))}
            </Coin>
          </g>
        );
      })}
      <ScenePath scale={scale} values={FUTURE_CLOSES} progress={progress} />
      {FUTURE_CLOSES.map((close, index) =>
        progress >= index ? (
          <SceneDot key={close} x={scale.x(index)} y={scale.y(close)} r={5.5} className="fill-foreground" />
        ) : null,
      )}

      {/* O caixa */}
      <Block x={right} y={lockedTop} width={COLUMN} height={base - lockedTop} radius={6} className="fill-primary" />
      <SvgText
        kind="strong"
        textAnchor="middle"
        x={right + COLUMN / 2}
        y={(lockedTop + base) / 2 - 3}
        className="fill-primary-foreground text-[13px]"
      >
        garantia
      </SvgText>
      <SvgText
        kind="value"
        textAnchor="middle"
        x={right + COLUMN / 2}
        y={(lockedTop + base) / 2 + 16}
        className="fill-primary-foreground text-sm font-bold"
      >
        {money(FUTURE_GUARANTEE)}
      </SvgText>
      <Block
        x={right}
        y={freeTop}
        width={COLUMN}
        height={lockedTop - freeTop - 2}
        radius={6}
        className="fill-success"
      />
      <SvgText
        kind="strong"
        textAnchor="middle"
        x={right + COLUMN / 2}
        y={(freeTop + lockedTop) / 2 - 3}
        className="fill-primary-foreground text-[13px]"
      >
        caixa livre
      </SvgText>
      <Bounce
        x={right + COLUMN / 2}
        y={(freeTop + lockedTop) / 2 + 17}
        scale={kick(t, ...AT.days.map((at) => at + 2.6))}
        className="fill-primary-foreground text-base font-bold"
      >
        {money(free)}
      </Bounce>
      <g opacity={settle(t, AT.total)}>
        <SvgText textAnchor="middle" x={right + COLUMN / 2} y={floor + 24}>
          em 3 dias
        </SvgText>
        <Bounce
          kind="total"
          x={right + COLUMN / 2}
          y={floor + 52}
          scale={kick(t, AT.total)}
          className="fill-destructive"
        >
          {signedMoney(TOTAL)}
        </Bounce>
      </g>
    </g>
  );
}

const WAGER_UP = [0, 0.8, 0.4, 1.9, 2.7, 2.2, 3.8, 4.4, 5.3, 6].map((step) => step / 100);
const WAGER_DOWN = [0, -0.6, 0.3, -1.4, -2.8, -2.3, -3.5, -4.9, -5.2, -6].map((step) => step / 100);

/** A aposta: o índice anda 6% para cada lado, e a garantia cresce ou é comida em 40%. */
function Wager({ t, width, height }: PartProps) {
  const opacity = present(t, WAGER, SEESAW);
  if (opacity <= 0) return null;

  const scale = lineScale({
    x: 44,
    y: 26,
    w: width - COLUMN - 44 - 104,
    h: height - 52,
    top: 0.075,
    bottom: -0.075,
    n: WAGER_UP.length - 1,
  });
  const { box } = scale;
  const right = width - COLUMN;
  const base = height - 40;
  const px = (amount: number) => (amount / (FUTURE_GUARANTEE + BET_RESULT)) * (base - 76);
  const guaranteeTop = base - px(FUTURE_GUARANTEE);
  const up = linear(t, AT.up, 3);
  const down = linear(t, AT.down, 3);
  const move = down > 0 ? -BET * down : BET * up;
  // Quem vende tem o mesmo resultado de quem compra, com o sinal trocado
  const side = lerp(1, -1, glide(t, AT.sell + 1.6, 1.2));
  const sold = side < 0;
  const change = futureResult(move) * side;
  const steps = WAGER_UP.length - 1;
  const turned = settle(t, AT.down, 0.4);
  const end = box.x + box.w;
  const center = right + COLUMN / 2;
  const shown = settle(t, AT.up + 0.3);

  return (
    <g opacity={opacity}>
      <SvgText kind="strong" x={box.x} y={14}>
        o índice
      </SvgText>
      {[BET, 0, -BET].map((tick) => (
        <g key={tick}>
          <Rule
            from={box.x}
            to={end}
            y={scale.y(tick)}
            className={tick ? "stroke-border" : "stroke-muted-foreground stroke-[1.5]"}
          />
          <SvgText textAnchor="end" x={box.x - 6} y={scale.y(tick) + 4}>
            {`${signedNumber(tick * 100, 0)}%`}
          </SvgText>
        </g>
      ))}
      <g opacity={1 - turned * 0.55}>
        <ScenePath
          scale={scale}
          values={WAGER_UP}
          progress={up * steps}
          className={sold ? "stroke-destructive" : "stroke-success"}
        />
      </g>
      <ScenePath
        scale={scale}
        values={WAGER_DOWN}
        progress={down * steps}
        className={sold ? "stroke-success" : "stroke-destructive"}
      />
      <SceneDot x={box.x} y={scale.y(0)} className="fill-foreground" />
      <g opacity={settle(t, AT.up + 3) * (1 - turned * 0.4)}>
        <Bounce
          kind="big"
          anchor="start"
          x={end + 8}
          y={scale.y(BET) + 5}
          scale={kick(t, AT.up + 3, AT.sell + 2.2)}
          className={cn(sold ? "fill-destructive" : "fill-success", "text-[15px]")}
        >
          {signedMoney(sold ? -BET_RESULT : BET_RESULT)}
        </Bounce>
      </g>
      <g opacity={settle(t, AT.down + 3)}>
        <Bounce
          kind="big"
          anchor="start"
          x={end + 8}
          y={scale.y(-BET) + 5}
          scale={kick(t, AT.down + 3, AT.sell + 2.2)}
          className={cn(sold ? "fill-success" : "fill-destructive", "text-[15px]")}
        >
          {signedMoney(sold ? BET_RESULT : -BET_RESULT)}
        </Bounce>
      </g>

      {/* A garantia, com o ganho em cima dela ou a perda tirada dela */}
      <Block
        x={right}
        y={guaranteeTop}
        width={COLUMN}
        height={base - guaranteeTop}
        radius={6}
        className="fill-primary"
      />
      <Block
        x={right}
        y={guaranteeTop - px(Math.max(0, change))}
        width={COLUMN}
        height={px(Math.max(0, change)) - 2}
        radius={6}
        className="fill-success"
      />
      <Block x={right} y={guaranteeTop} width={COLUMN} height={px(Math.max(0, -change))} className="fill-card" />
      <Block
        x={right}
        y={guaranteeTop}
        width={COLUMN}
        height={px(Math.max(0, -change))}
        radius={6}
        fill={`url(#${LOST_ID})`}
      />
      <SvgText kind="strong" textAnchor="middle" x={center} y={base + 20}>
        {`garantia: ${money(FUTURE_GUARANTEE)}`}
      </SvgText>
      <Bounce
        kind="total"
        x={center}
        y={guaranteeTop - px(Math.max(0, change)) - 12}
        opacity={shown}
        scale={kick(t, AT.share, AT.down + 3, AT.sell + 2.8)}
        className={change < 0 ? "fill-destructive" : "fill-success"}
      >
        {`${signedNumber((change / FUTURE_GUARANTEE) * 100, 0)}%`}
      </Bounce>
      <ScenePill x={end} y={13} anchor="end" tone={sold ? "dark" : "info"} scale={kick(t, AT.sell + 2.2)}>
        {sold ? "você vendeu" : "você comprou"}
      </ScenePill>
    </g>
  );
}

/** A proteção: as ações de um lado, o contrato vendido do outro, e o total parado no meio. */
function Seesaw({ t, width, height }: PartProps) {
  const opacity = present(t, SEESAW, CLOSING);
  if (opacity <= 0) return null;

  const move = track(t, [
    [AT.fall, 0],
    [AT.fall + 2, -HEDGE],
    [AT.rise, -HEDGE],
    [AT.rise + 2.4, HEDGE],
  ]);
  const result = futureResult(move);
  const sold = settle(t, AT.sold);
  const center = width / 2;
  const arm = width * 0.31;
  const pivot = height * 0.68;
  const angle = (move / HEDGE) * 13;
  const lift = Math.sin((angle * Math.PI) / 180) * arm;
  const moving = settle(t, AT.fall + 0.3);
  const box = { width: 142, height: Math.min(76, height * 0.17) };
  const base = height - 20;

  const sides = [
    { name: "suas ações", x: center - arm, y: pivot - lift, value: result, fill: "fill-primary", shown: 1 },
    {
      name: "contrato vendido",
      x: center + arm,
      y: pivot + lift,
      value: -result,
      fill: "fill-foreground",
      shown: sold,
    },
  ];

  return (
    <g opacity={opacity}>
      {/* O índice e o total */}
      <g opacity={moving}>
        <ScenePill x={center} y={20} tone={move < 0 ? "bad" : "good"} size={14}>
          {`índice ${signedNumber(move * 100, 0)}%`}
        </ScenePill>
      </g>
      <g opacity={settle(t, AT.fall + 2.2)}>
        <SvgText kind="strong" textAnchor="middle" x={center} y={height * 0.3}>
          juntos
        </SvgText>
        <Bounce kind="total" x={center} y={height * 0.3 + 28} scale={kick(t, AT.fall + 2.2, AT.still)}>
          {money(0)}
        </Bounce>
      </g>

      {/* A gangorra */}
      <path
        d={`M${center},${pivot} L${center - 34},${base} L${center + 34},${base} Z`}
        className="fill-muted-foreground/35"
      />
      <Rule from={width * 0.12} to={width * 0.88} y={base} className="stroke-muted-foreground stroke-[1.5]" />
      <line
        x1={center - arm - 40}
        x2={center + arm + 40}
        y1={pivot}
        y2={pivot}
        transform={`rotate(${-angle} ${center} ${pivot})`}
        strokeLinecap="round"
        className="stroke-foreground stroke-[7]"
      />
      <circle cx={center} cy={pivot} r={7} className="fill-card stroke-foreground stroke-2" />

      {sides.map(({ name, x, y, value, fill, shown }) => {
        const bottom = y - 5 - (1 - shown) * 40;
        const top = bottom - box.height;
        return (
          <g key={name} opacity={shown} transform={`rotate(${-angle} ${x} ${bottom})`}>
            <Block x={x - box.width / 2} y={top} width={box.width} height={box.height} radius={8} className={fill} />
            <SvgText
              kind="strong"
              textAnchor="middle"
              x={x}
              y={top + box.height / 2 - 4}
              className="fill-primary-foreground text-[13px]"
            >
              {name}
            </SvgText>
            <SvgText
              kind="value"
              textAnchor="middle"
              x={x}
              y={top + box.height / 2 + 16}
              className="fill-primary-foreground text-sm font-bold"
            >
              {money(FUTURE_VALUE)}
            </SvgText>
            <Bounce
              kind="total"
              x={x}
              y={top - 14}
              opacity={moving}
              className={value < 0 ? "fill-destructive" : "fill-success"}
            >
              {signedMoney(value)}
            </Bounce>
          </g>
        );
      })}
    </g>
  );
}
