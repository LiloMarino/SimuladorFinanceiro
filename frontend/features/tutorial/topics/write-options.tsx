import { displayMoney, displayMoneyWhole, displayResult } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { signedMoney } from "../figure/format";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { OptionScene, type OptionScript } from "../figure/option-scene";
import { WRITE_OPTIONS_TIMELINE } from "../lib/concept-examples";
import {
  callPays,
  coveredResult,
  nakedResult,
  WRITE_EXAMPLE,
  WRITE_HISTORY,
  WRITE_PATHS,
} from "../lib/derivative-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, price: PRICE, strike: STRIKE, premium: PREMIUM } = WRITE_EXAMPLE;
const CALM = WRITE_PATHS.calm.at(-1)!;
const HIGH = WRITE_PATHS.rise.at(-1)!;
const FAR = WRITE_PATHS.surge.at(-1)!;
const EARNED = PREMIUM * SIZE;
const KEPT = (STRIKE - PRICE) * SIZE;

const money = displayMoneyWhole;
const owed = (price: number) => callPays(price, STRIKE);

const [, COVERED, RISE, NAKED, SURGE] = WRITE_OPTIONS_TIMELINE.map((cue) => cue.start) as [
  number,
  number,
  number,
  number,
  number,
];

const LINES: NarrationLines = [
  [0, "Em vez de comprar a call, você **vende**: recebe o prêmio e assume a conta."],
  [4.2, `Quem comprou de você pode comprar a ação a **${money(STRIKE)}** daqui a um mês.`],
  [8.8, `Por isso ele paga ${money(PREMIUM)} por ação: **${money(EARNED)}** entram na hora.`],
  [COVERED, `Venda **coberta**: você tem as ${SIZE} ações, e elas ficam presas até o vencimento.`],
  [COVERED + 4, `A ação termina a ${displayMoney(CALM)}, abaixo dos ${money(STRIKE)}: a call vence sem valor.`],
  [
    COVERED + 8.4,
    `As ações renderam ${money((CALM - PRICE) * SIZE)}. Com o prêmio, **${money(coveredResult(CALM))}**.`,
  ],
  [RISE, `Outro final: a ação dispara a ${money(HIGH)}.`],
  [
    RISE + 4.2,
    `O que passou dos ${money(STRIKE)} é de quem comprou: ${money(owed(HIGH))} por ação, **${money(owed(HIGH) * SIZE)}**.`,
  ],
  [
    RISE + 8.4,
    `Para você ficam ${money(KEPT)} da alta até ${money(STRIKE)} e o prêmio: **${money(coveredResult(HIGH))}**.`,
  ],
  [NAKED, "Venda **descoberta**: o mesmo contrato, mas você não tem as ações."],
  [NAKED + 3.8, `A ação vai aos mesmos ${money(HIGH)}.`],
  [
    NAKED + 7.2,
    `Os ${money(owed(HIGH) * SIZE)} saem do seu bolso. Com o prêmio, a perda é de **${money(-nakedResult(HIGH))}**.`,
  ],
  [SURGE, `E se ela for a ${money(FAR)}?`],
  [SURGE + 4.2, `São ${money(owed(FAR))} por ação. A perda vai a **${money(-nakedResult(FAR))}**.`],
  [SURGE + 8.4, "Quanto mais sobe, mais se perde. Por isso a corretora prende uma **garantia**."],
  [SURGE + 12.2, `Com as ações, o ganho para em ${money(coveredResult(FAR))}. Sem elas, a perda não tem limite.`],
];

const NEAR = [37.6, 48.8] as const;

/** A alta que passou do preço combinado, medida ao lado do vencimento. */
const beyond = (price: number, at: number, whose: string) => ({
  from: STRIKE,
  to: price,
  tone: "bad" as const,
  at,
  lines: [whose, `${displayMoney(owed(price))} × ${SIZE}`, `= ${money(owed(price) * SIZE)}`],
});

const taken = { from: STRIKE, to: FAR, tone: "danger", hatched: true } as const;

/** A conta de quem vendeu sem as ações, na linha de baixo. */
const naked = (at: number, price: number, until?: number) => ({
  slot: 1 as const,
  at,
  ...(until === undefined ? {} : { until }),
  label: "sem as ações",
  mark: "dashed" as const,
  terms: [
    { at: at + 0.4, text: signedMoney(-owed(price) * SIZE), note: "você paga", source: "measure" as const },
    { at: at + 1.6, text: signedMoney(EARNED), note: "prêmio", source: "premium" as const },
  ],
  resultAt: at + 2.8,
  result: nakedResult(price),
});

const SCRIPT: OptionScript = {
  history: WRITE_HISTORY,
  horizon: "um mês",
  opening: [37.6, 42.6],
  contracts: [
    {
      from: 3.8,
      at: 4.6,
      fold: COVERED,
      range: [34.6, 44],
      strike: STRIKE,
      side: "above",
      label: `call vendida a ${displayMoney(STRIKE)}`,
      title: "Direito de comprar",
      name: "Call: você vende o direito",
      namedAt: 5.8,
      terms: [
        { label: "ações", value: String(SIZE) },
        { label: "preço combinado", value: displayMoney(STRIKE) },
        { label: "vencimento", value: "em um mês" },
      ],
      premium: { at: 9, sum: `${displayMoney(PREMIUM)} × ${SIZE} =`, total: money(EARNED), flow: "earns" },
    },
  ],
  endings: [
    {
      at: COVERED,
      run: COVERED + 4,
      runFor: 3,
      path: WRITE_PATHS.calm,
      range: [38.5, 43],
      fromToday: true,
      areas: [{ from: PRICE, to: STRIKE, tone: "success" }],
      measures: [
        {
          from: PRICE,
          to: CALM,
          tone: "good",
          at: COVERED + 8.4,
          lines: [displayResult(CALM - PRICE), "por ação"],
        },
      ],
      expires: { at: COVERED + 7.4, text: "a call vence sem valor" },
      tag: { at: COVERED + 0.8, text: `suas ${SIZE} ações, presas`, tone: "info" },
    },
    {
      at: RISE,
      run: RISE + 1,
      runFor: 3,
      path: WRITE_PATHS.rise,
      range: NEAR,
      fromToday: true,
      areas: [{ from: PRICE, to: STRIKE, tone: "success" }, taken],
      measures: [
        beyond(HIGH, RISE + 4.4, "de quem comprou"),
        {
          from: PRICE,
          to: STRIKE,
          tone: "good",
          at: RISE + 8.4,
          lines: ["fica com você", `${displayMoney(STRIKE - PRICE)} × ${SIZE}`, `= ${money(KEPT)}`],
        },
      ],
      grip: RISE + 4.4,
      tag: { at: RISE + 0.2, text: `suas ${SIZE} ações, presas`, tone: "info" },
    },
    {
      at: NAKED,
      run: NAKED + 3.8,
      runFor: 3,
      path: WRITE_PATHS.rise,
      range: NEAR,
      areas: [taken],
      measures: [beyond(HIGH, NAKED + 7.2, "você paga")],
      tag: { at: NAKED + 0.8, text: "você não tem as ações", tone: "bad" },
    },
    {
      at: SURGE,
      run: SURGE + 1,
      runFor: 3,
      path: WRITE_PATHS.surge,
      range: [36, 62],
      areas: [taken],
      measures: [beyond(FAR, SURGE + 4.4, "você paga")],
      tag: { at: SURGE + 8.8, text: "garantia presa", tone: "info" },
    },
  ],
  sums: [
    {
      slot: 0,
      at: COVERED + 8.8,
      until: NAKED,
      label: `a ${displayMoney(CALM)}`,
      mark: "dot",
      terms: [
        { at: COVERED + 9.4, text: signedMoney((CALM - PRICE) * SIZE), note: "alta das ações", source: "measure" },
        { at: COVERED + 10.6, text: signedMoney(EARNED), note: "prêmio", source: "premium" },
      ],
      resultAt: COVERED + 11.8,
      result: coveredResult(CALM),
    },
    {
      slot: 1,
      at: RISE + 8.8,
      until: NAKED,
      label: `a ${displayMoney(HIGH)}`,
      mark: "dot",
      terms: [
        { at: RISE + 9.4, text: signedMoney(KEPT), note: `alta até ${displayMoney(STRIKE)}`, source: "measure" },
        { at: RISE + 10.6, text: signedMoney(EARNED), note: "prêmio", source: "premium" },
      ],
      resultAt: RISE + 11.8,
      result: coveredResult(HIGH),
    },
    {
      slot: 0,
      at: NAKED + 1.6,
      label: "com as ações",
      mark: "solid",
      terms: [
        { at: NAKED + 1.6, text: signedMoney(KEPT), note: `alta até ${displayMoney(STRIKE)}` },
        { at: NAKED + 1.6, text: signedMoney(EARNED), note: "prêmio" },
      ],
      resultAt: NAKED + 1.6,
      result: coveredResult(HIGH),
    },
    naked(NAKED + 7.8, HIGH, SURGE),
    naked(SURGE + 5, FAR),
  ],
};

/** Vender a call com e sem as ações: o prêmio é o mesmo, e só quem tem as ações paga a alta com elas. */
export default function WriteOptionsIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = WRITE_OPTIONS_TIMELINE[beat] ?? WRITE_OPTIONS_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label={`Preço da ação até o vencimento, com a call de ${money(STRIKE)} vendida, e a conta de quem tem e de quem não tem as ações`}
    >
      {(size) => <OptionScene t={t} script={SCRIPT} {...size} />}
    </Narrated>
  );
}
