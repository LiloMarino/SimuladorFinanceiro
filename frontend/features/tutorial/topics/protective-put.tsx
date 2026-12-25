import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { OptionStory, OutcomePanels, type OptionChapter, type Outcome } from "../figure/option-story";
import { PROTECTIVE_PUT_TIMELINE } from "../lib/concept-examples";
import { HEDGE_EXAMPLE, HEDGE_PATHS, hedgedResult, putPays, sharesResult } from "../lib/derivative-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, price: PRICE, strike: STRIKE, premium: PREMIUM } = HEDGE_EXAMPLE;
const LOW = HEDGE_PATHS.fall.at(-1)!;
const HIGH = HEDGE_PATHS.rise.at(-1)!;
const PAID = putPays(LOW, STRIKE);
const COST = PREMIUM * SIZE;
const WORST = hedgedResult(LOW);

const money = displayMoneyWhole;
const [, , , RISE, CLOSING] = PROTECTIVE_PUT_TIMELINE.map((cue) => cue.start) as [
  number,
  number,
  number,
  number,
  number,
];

/** Os instantes da cena, em segundos. */
const AT = {
  put: 4,
  expiry: 8.4,
  premium: 12.2,
  fall: 17.6,
  lost: 23,
  own: 28.4,
  paid: 30.4,
  parked: 37,
  rise: RISE + 1,
  worthless: RISE + 7.6,
  kept: RISE + 11.6,
  limit: CLOSING + 8,
  cost: CLOSING + 12.6,
} as const;

const LINES: NarrationLines = [
  [0, `Você tem **${SIZE} ações** a ${money(PRICE)}: são ${money(PRICE * SIZE)}.`],
  [AT.put, `Uma **put** é o direito de vender por um preço combinado: aqui, ${money(STRIKE)}.`],
  [AT.expiry, "Ela vale para uma data, o **vencimento**: daqui a 2 meses."],
  [AT.premium, `Custa ${money(PREMIUM)} por ação. Para as ${SIZE}, ${money(COST)}: é o **prêmio**.`],
  [AT.fall - 0.6, `A ação cai e termina a ${money(LOW)}.`],
  [AT.lost, `Só com as ações, você perderia **${money(-sharesResult(LOW))}**.`],
  [AT.own - 0.4, `Com a put, só os primeiros ${money(PRICE - STRIKE)} de queda são seus.`],
  [AT.paid, `Dali para baixo, a put paga: ${money(PAID)} por ação, **${money(PAID * SIZE)}**.`],
  [AT.parked - 0.4, `Com o prêmio na conta, a perda parou em **${money(-WORST)}**.`],
  [RISE, `Outro final: a ação sobe a ${money(HIGH)}.`],
  [AT.worthless, `Vender a ${money(STRIKE)} não interessa mais: a put vence **sem valor**.`],
  [AT.kept, `Do ganho de ${money(sharesResult(HIGH))} sai o prêmio: ficam **${money(hedgedResult(HIGH))}**.`],
  [CLOSING, "Os dois lados, com a ação terminando em cada preço."],
  [AT.limit, `Sem a put, a perda segue a queda. Com ela, para em **${money(-WORST)}**.`],
  [AT.cost, `Em troca, os ${money(COST)} saem do bolso mesmo quando nada acontece.`],
];

const BAND = { top: 48, bottom: 28, ticks: [30, 35, 40, 45] };

const COMMON = {
  band: BAND,
  strike: STRIKE,
  strikeLabel: `put: vender a ${money(STRIKE)}`,
  side: "below",
  areaTone: "good",
} as const;

const CHAPTERS: readonly OptionChapter[] = [
  {
    ...COMMON,
    at: 0,
    run: AT.fall,
    runFor: 4.8,
    path: HEDGE_PATHS.fall,
    strikeAt: AT.put + 0.6,
    tag: { text: `${SIZE} ações suas`, tone: "plain", at: 0.6 },
    brackets: [
      { from: PRICE, to: STRIKE, at: AT.own, tone: "bad", label: [`${money(PRICE - STRIKE)}: seus`] },
      { from: STRIKE, to: LOW, at: AT.paid + 0.4, tone: "good", label: [`${money(PAID)} por ação`, "a put paga"] },
    ],
    terms: [
      { label: "prêmio", value: -COST, at: AT.premium + 1.6 },
      { label: "ações", value: sharesResult(LOW), at: AT.lost + 0.4 },
      { label: "a put paga", value: PAID * SIZE, at: AT.paid + 3.4, paid: true },
    ],
    result: { label: "resultado", at: AT.parked },
  },
  {
    ...COMMON,
    at: RISE,
    run: AT.rise,
    runFor: 4.8,
    path: HEDGE_PATHS.rise,
    strikeAt: RISE,
    tag: { text: `${SIZE} ações suas`, tone: "plain", at: RISE + 0.2 },
    terms: [
      { label: "prêmio", value: -COST, at: RISE + 0.4 },
      { label: "ações", value: sharesResult(HIGH), at: AT.rise + 5.2 },
      { label: "a put paga", value: putPays(HIGH, STRIKE) * SIZE, at: AT.worthless + 0.6 },
    ],
    result: { label: "resultado", at: AT.kept + 0.6 },
  },
];

const OUTCOMES: readonly Outcome[] = [
  { title: "Só as ações", result: sharesResult },
  {
    title: "Ações com a put",
    result: hedgedResult,
    bend: STRIKE,
    limit: { value: WORST, label: "a perda para aqui", tone: "bad", anchor: "start", from: 30 },
  },
];

/** A put como seguro: a queda para de doer no preço combinado, e na alta o prêmio é o custo. */
export default function ProtectivePutIllustration({ beat, still = false }: IllustrationProps) {
  return (
    <Figure.Frame still={still}>
      <Scene beat={beat} />
    </Figure.Frame>
  );
}

function Scene({ beat }: { beat: number }) {
  const now = PROTECTIVE_PUT_TIMELINE[beat] ?? PROTECTIVE_PUT_TIMELINE[0];
  const t = useSceneClock(now.start, now.until);
  return (
    <Narrated
      t={t}
      lines={LINES}
      label={`Preço da ação até o vencimento, com a put de ${money(STRIKE)}, e o resultado com e sem ela na queda e na alta`}
    >
      {(size) => (
        <>
          <OptionStory
            t={t}
            chapters={CHAPTERS}
            expiry={{ label: "em 2 meses", at: AT.expiry + 0.4 }}
            leaves={CLOSING}
            {...size}
          />
          <OutcomePanels
            t={t}
            at={CLOSING}
            outcomes={OUTCOMES}
            prices={[27, 49]}
            results={[-1_300, 900]}
            ticks={[30, 35, 40, 45]}
            {...size}
          />
        </>
      )}
    </Narrated>
  );
}
