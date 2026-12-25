import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { OptionStory, OutcomePanels, type OptionChapter, type Outcome } from "../figure/option-story";
import { CALL_PUT_TIMELINE } from "../lib/concept-examples";
import { callPays, callResult, OPTION_EXAMPLE, OPTION_PATHS, putPays, putResult } from "../lib/derivative-examples";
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
const [, , SHORT_OF, MIRROR, CLOSING] = CALL_PUT_TIMELINE.map((cue) => cue.start) as [
  number,
  number,
  number,
  number,
  number,
];

/** Os instantes da cena, em segundos. */
const AT = {
  call: 4.6,
  expiry: 8.8,
  premium: 12.4,
  rise: 18,
  paid: 24,
  won: 30.2,
  miss: SHORT_OF + 1,
  worthless: SHORT_OF + 7.2,
  lost: SHORT_OF + 11.4,
  putPremium: MIRROR + 4.2,
  fall: MIRROR + 8.6,
  putPaid: MIRROR + 14.2,
  putWon: MIRROR + 20.4,
  middle: CLOSING + 8.4,
  most: CLOSING + 13.4,
} as const;

const LINES: NarrationLines = [
  [0, "Uma **opção** é um contrato sobre uma ação, com preço e data combinados."],
  [AT.call - 0.2, `A **call** é o direito de **comprar**: aqui, a ${money(CALL.strike)}.`],
  [AT.expiry - 0.2, "Ela vale para uma data, o **vencimento**: daqui a 1 mês."],
  [
    AT.premium,
    `Custa ${displayMoney(CALL.premium)} por ação. Para ${SIZE} ações, ${money(CALL_COST)}: é o **prêmio**.`,
  ],
  [AT.rise - 0.5, `A ação sobe e termina a ${money(ABOVE)}.`],
  [
    AT.paid,
    `A call paga o que passou dos ${money(CALL.strike)}: ${money(CALL_PAID)} por ação, **${money(CALL_PAID * SIZE)}**.`,
  ],
  [AT.won, `Com o prêmio na conta, você ganhou **${money(callResult(ABOVE))}**.`],
  [SHORT_OF, `Outro final: a ação termina a ${money(BETWEEN)}.`],
  [AT.worthless, `Subiu, mas não passou dos ${money(CALL.strike)}: a call vence **sem valor**.`],
  [AT.lost, `Você perde o prêmio inteiro, **${money(CALL_COST)}**, e nada além dele.`],
  [MIRROR, `A **put** é o espelho: o direito de **vender**. Aqui, a ${money(PUT.strike)}.`],
  [AT.putPremium, `O prêmio dela é de ${displayMoney(PUT.premium)} por ação: ${money(PUT_COST)}.`],
  [AT.fall - 0.4, `A ação cai e termina a ${money(BELOW)}.`],
  [
    AT.putPaid,
    `A put paga o que faltou para os ${money(PUT.strike)}: ${money(PUT_PAID)} por ação, **${money(PUT_PAID * SIZE)}**.`,
  ],
  [AT.putWon, `Com o prêmio na conta, você ganhou **${money(putResult(BELOW))}**.`],
  [CLOSING, "As duas lado a lado, com a ação terminando em cada preço."],
  [AT.middle, "A call ganha na alta; a put, na queda. No meio, as duas perdem o prêmio."],
  [AT.most, "Quem compra uma opção perde, no máximo, o que pagou por ela."],
];

const BAND = { top: 33, bottom: 16, ticks: [20, 25, 30] };

const BUY_CALL = {
  band: BAND,
  strike: CALL.strike,
  strikeLabel: `call: comprar a ${money(CALL.strike)}`,
  side: "above",
  areaTone: "good",
} as const;

const CHAPTERS: readonly OptionChapter[] = [
  {
    ...BUY_CALL,
    at: 0,
    run: AT.rise,
    runFor: 4.8,
    path: OPTION_PATHS.above,
    strikeAt: AT.call + 0.4,
    brackets: [
      {
        from: CALL.strike,
        to: ABOVE,
        at: AT.paid + 0.4,
        tone: "good",
        label: [`${money(CALL_PAID)} por ação`, "a call paga"],
      },
    ],
    terms: [
      { label: "prêmio", value: -CALL_COST, at: AT.premium + 1.8 },
      { label: "a call paga", value: CALL_PAID * SIZE, at: AT.paid + 3.6, paid: true },
    ],
    result: { label: "resultado", at: AT.won + 0.4 },
  },
  {
    ...BUY_CALL,
    at: SHORT_OF,
    run: AT.miss,
    runFor: 4.8,
    path: OPTION_PATHS.between,
    strikeAt: SHORT_OF,
    ending: { text: "sem valor", tone: "bad", at: AT.worthless + 0.4 },
    terms: [
      { label: "prêmio", value: -CALL_COST, at: SHORT_OF + 0.4 },
      { label: "a call paga", value: 0, at: AT.worthless + 1 },
    ],
    result: { label: "resultado", at: AT.lost + 0.4 },
  },
  {
    band: BAND,
    strike: PUT.strike,
    strikeLabel: `put: vender a ${money(PUT.strike)}`,
    side: "below",
    areaTone: "good",
    at: MIRROR,
    run: AT.fall,
    runFor: 4.8,
    path: OPTION_PATHS.below,
    strikeAt: MIRROR + 0.6,
    brackets: [
      {
        from: PUT.strike,
        to: BELOW,
        at: AT.putPaid + 0.4,
        tone: "good",
        label: [`${money(PUT_PAID)} por ação`, "a put paga"],
      },
    ],
    terms: [
      { label: "prêmio", value: -PUT_COST, at: AT.putPremium + 0.8 },
      { label: "a put paga", value: PUT_PAID * SIZE, at: AT.putPaid + 3.6, paid: true },
    ],
    result: { label: "resultado", at: AT.putWon + 0.4 },
  },
];

const OUTCOMES: readonly Outcome[] = [
  {
    title: "Comprou a call",
    result: callResult,
    bend: CALL.strike,
    limit: { value: -CALL_COST, label: `perde no máximo ${money(CALL_COST)}`, tone: "bad", anchor: "start", from: 19 },
  },
  {
    title: "Comprou a put",
    result: putResult,
    bend: PUT.strike,
    limit: { value: -PUT_COST, label: `perde no máximo ${money(PUT_COST)}`, tone: "bad", anchor: "end", from: 25 },
  },
];

/** A call e a put até o vencimento: quando pagam, quando vencem sem valor e o limite da perda de quem compra. */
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
      label="Preço da ação até o vencimento, com a call e a put, e o resultado de quem comprou cada uma"
    >
      {(size) => (
        <>
          <OptionStory
            t={t}
            chapters={CHAPTERS}
            expiry={{ label: "em 1 mês", at: AT.expiry }}
            leaves={CLOSING}
            {...size}
          />
          <OutcomePanels
            t={t}
            at={CLOSING}
            outcomes={OUTCOMES}
            prices={[17, 33]}
            results={[-140, 560]}
            ticks={[18, 21, 24, 27, 30]}
            {...size}
          />
        </>
      )}
    </Narrated>
  );
}
