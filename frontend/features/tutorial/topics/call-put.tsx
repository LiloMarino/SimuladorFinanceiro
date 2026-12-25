import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { signedMoney } from "../figure/format";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { OptionScene, type OptionScript } from "../figure/option-scene";
import { CALL_PUT_TIMELINE } from "../lib/concept-examples";
import {
  callPays,
  callResult,
  OPTION_EXAMPLE,
  OPTION_HISTORY,
  OPTION_PATHS,
  putPays,
  putResult,
} from "../lib/derivative-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, call: CALL, put: PUT } = OPTION_EXAMPLE;
const ABOVE = OPTION_PATHS.above.at(-1)!;
const BETWEEN = OPTION_PATHS.between.at(-1)!;
const BELOW = OPTION_PATHS.below.at(-1)!;
const CALL_PAID = callPays(ABOVE, CALL.strike);
const PUT_PAID = putPays(BELOW, PUT.strike);
const CALL_COST = CALL.premium * SIZE;
const PUT_COST = PUT.premium * SIZE;

const money = displayMoneyWhole;
const [, RISE, MISS, MIRROR, FALL, MIDDLE] = CALL_PUT_TIMELINE.map((cue) => cue.start) as [
  number,
  number,
  number,
  number,
  number,
  number,
];

const LINES: NarrationLines = [
  [0, "Uma **opção** é um contrato sobre uma ação, com preço e data combinados."],
  [
    3.8,
    `A **call** é o direito de **comprar**: aqui, a ${money(CALL.strike)} daqui a um mês, o dia do **vencimento**.`,
  ],
  [8.8, `Custa ${displayMoney(CALL.premium)} por ação. Para ${SIZE} ações, ${money(CALL_COST)}: é o **prêmio**.`],
  [RISE, `A ação sobe e termina a ${money(ABOVE)}.`],
  [
    RISE + 4.2,
    `A call paga o que passou dos ${money(CALL.strike)}: ${money(CALL_PAID)} por ação, **${money(CALL_PAID * SIZE)}**.`,
  ],
  [RISE + 8, `Tirando o prêmio, você ganhou **${money(callResult(ABOVE))}**.`],
  [MISS, `Outro final: a ação termina a ${money(BETWEEN)}.`],
  [MISS + 4, `Subiu, mas não passou dos ${money(CALL.strike)}: a call vence **sem valor**.`],
  [MISS + 7.8, `Você perde o prêmio inteiro, **${money(CALL_COST)}**, e nada além dele.`],
  [MIRROR, `A **put** é o contrário: o direito de **vender**. Aqui, a ${money(PUT.strike)}.`],
  [MIRROR + 4.6, `O prêmio dela é de ${displayMoney(PUT.premium)} por ação: ${money(PUT_COST)}.`],
  [FALL, `A ação cai e termina a ${money(BELOW)}.`],
  [
    FALL + 4.2,
    `A put paga o que faltou para os ${money(PUT.strike)}: ${money(PUT_PAID)} por ação, **${money(PUT_PAID * SIZE)}**.`,
  ],
  [FALL + 8, `Tirando o prêmio, você ganhou **${money(putResult(BELOW))}**.`],
  [MIDDLE, `E se a ação ficar no meio, a ${money(BETWEEN)}?`],
  [
    MIDDLE + 4,
    `Ela não caiu até os ${money(PUT.strike)}: a put vence **sem valor**, e você perde os ${money(PUT_COST)}.`,
  ],
  [MIDDLE + 8.6, "A call ganha na alta; a put, na queda. No meio, cada uma perde só o prêmio."],
];

const CALL_RANGE = [22.6, 31.6] as const;
const PUT_RANGE = [17.2, 28.4] as const;

/** A conta de quem comprou a opção: o que ela paga menos o prêmio. */
const bought = (slot: 0 | 1, at: number, price: number, name: string, paid: number, cost: number, until?: number) => ({
  slot,
  at,
  ...(until === undefined ? {} : { until }),
  label: `a ${displayMoney(price)}`,
  mark: "dot" as const,
  terms: [
    { at: at + 0.4, text: signedMoney(paid), note: `a ${name} paga`, source: "measure" as const },
    { at: at + 3.2, text: signedMoney(-cost), note: "prêmio", source: "premium" as const },
  ],
  resultAt: at + 4.4,
  result: paid - cost,
});

const SCRIPT: OptionScript = {
  history: OPTION_HISTORY,
  horizon: "um mês",
  opening: [22.6, 27.6],
  contracts: [
    {
      from: 3.4,
      at: 4.2,
      fold: RISE,
      range: [20.2, 29.2],
      strike: CALL.strike,
      side: "above",
      label: `call de ${displayMoney(CALL.strike)}`,
      title: "Direito de comprar",
      name: "Call: o direito de comprar",
      namedAt: 5.4,
      terms: [
        { label: "ações", value: String(SIZE) },
        { label: "preço combinado", value: displayMoney(CALL.strike) },
        { label: "vencimento", value: "em um mês" },
      ],
      premium: { at: 9, sum: `${displayMoney(CALL.premium)} × ${SIZE} =`, total: money(CALL_COST), flow: "pays" },
    },
    {
      from: MIRROR,
      at: MIRROR + 0.8,
      fold: FALL,
      range: [15.8, 26.2],
      strike: PUT.strike,
      side: "below",
      label: `put de ${displayMoney(PUT.strike)}`,
      title: "Direito de vender",
      name: "Put: o direito de vender",
      namedAt: MIRROR + 2,
      terms: [
        { label: "ações", value: String(SIZE) },
        { label: "preço combinado", value: displayMoney(PUT.strike) },
        { label: "vencimento", value: "em um mês" },
      ],
      premium: {
        at: MIRROR + 4.8,
        sum: `${displayMoney(PUT.premium)} × ${SIZE} =`,
        total: money(PUT_COST),
        flow: "pays",
      },
    },
  ],
  endings: [
    {
      at: RISE,
      run: RISE + 1,
      runFor: 3,
      path: OPTION_PATHS.above,
      range: CALL_RANGE,
      areas: [{ from: CALL.strike, to: ABOVE, tone: "success", hatched: true }],
      measures: [
        {
          from: CALL.strike,
          to: ABOVE,
          tone: "good",
          at: RISE + 4.4,
          lines: ["a call paga", `${displayMoney(CALL_PAID)} × ${SIZE}`, `= ${money(CALL_PAID * SIZE)}`],
        },
      ],
    },
    {
      at: MISS,
      run: MISS + 0.9,
      runFor: 3,
      path: OPTION_PATHS.between,
      range: CALL_RANGE,
      expires: { at: MISS + 4.4, text: "a call vence sem valor" },
    },
    {
      at: FALL,
      run: FALL + 1,
      runFor: 3,
      path: OPTION_PATHS.below,
      range: PUT_RANGE,
      areas: [{ from: PUT.strike, to: BELOW, tone: "success", hatched: true }],
      measures: [
        {
          from: PUT.strike,
          to: BELOW,
          tone: "good",
          at: FALL + 4.4,
          lines: ["a put paga", `${displayMoney(PUT_PAID)} × ${SIZE}`, `= ${money(PUT_PAID * SIZE)}`],
        },
      ],
    },
    {
      at: MIDDLE,
      run: MIDDLE + 0.9,
      runFor: 3,
      path: OPTION_PATHS.between,
      range: PUT_RANGE,
      expires: { at: MIDDLE + 4.4, text: "a put vence sem valor" },
    },
  ],
  sums: [
    bought(0, RISE + 5.4, ABOVE, "call", CALL_PAID * SIZE, CALL_COST, MIRROR),
    bought(1, MISS + 5, BETWEEN, "call", 0, CALL_COST, MIRROR),
    bought(0, FALL + 5.4, BELOW, "put", PUT_PAID * SIZE, PUT_COST),
    bought(1, MIDDLE + 4.8, BETWEEN, "put", 0, PUT_COST),
  ],
};

/** A call e a put, do contrato ao vencimento: quando pagam, quando vencem sem valor e a conta de cada final. */
export default function CallPutIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = CALL_PUT_TIMELINE[beat] ?? CALL_PUT_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label="Preço da ação até o vencimento, com a call e depois a put, e a conta de quem comprou em cada final"
    >
      {(size) => <OptionScene t={t} script={SCRIPT} {...size} />}
    </Narrated>
  );
}
