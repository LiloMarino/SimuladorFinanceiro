import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { OptionStory, OutcomePanels, type OptionChapter, type Outcome } from "../figure/option-story";
import { sceneMoney } from "../figure/scene-math";
import { WRITE_OPTIONS_TIMELINE } from "../lib/concept-examples";
import { callPays, coveredResult, nakedResult, WRITE_EXAMPLE, WRITE_PATHS } from "../lib/derivative-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, price: PRICE, strike: STRIKE, premium: PREMIUM } = WRITE_EXAMPLE;
const CALM = WRITE_PATHS.calm.at(-1)!;
const HIGH = WRITE_PATHS.rise.at(-1)!;
const FAR = WRITE_PATHS.surge.at(-1)!;
const EARNED = PREMIUM * SIZE;

const money = displayMoneyWhole;
const owed = (price: number) => callPays(price, STRIKE);
const shares = (price: number) => (price - PRICE) * SIZE;

const [, COVERED, RISE, NAKED, SURGE, CLOSING] = WRITE_OPTIONS_TIMELINE.map((cue) => cue.start) as [
  number,
  number,
  number,
  number,
  number,
  number,
];

/** Os instantes da cena, em segundos. */
const AT = {
  strike: 5,
  premium: 9.6,
  locked: COVERED + 0.6,
  calm: COVERED + 4.6,
  worthless: COVERED + 10,
  calmSum: COVERED + 14,
  rise: RISE + 1,
  owed: RISE + 7.4,
  riseSum: RISE + 13.8,
  naked: NAKED + 4.4,
  nakedOwed: NAKED + 10,
  nakedSum: NAKED + 15.4,
  surge: SURGE + 1,
  surgeOwed: SURGE + 6.6,
  surgeSum: SURGE + 11,
  guarantee: SURGE + 14.6,
  capped: CLOSING + 8.4,
  open: CLOSING + 13,
} as const;

const LINES: NarrationLines = [
  [0, "Em vez de comprar a call, você **vende**: recebe o prêmio e assume a conta."],
  [AT.strike - 0.4, `Quem comprou de você pode comprar a ação a **${money(STRIKE)}** daqui a 1 mês.`],
  [AT.premium - 0.4, `Por isso ele paga ${money(PREMIUM)} por ação: **${money(EARNED)}** entram na hora.`],
  [COVERED, `Venda **coberta**: você tem as ${SIZE} ações. Elas ficam presas até o vencimento.`],
  [AT.calm, `A ação termina a ${displayMoney(CALM)}, abaixo dos ${money(STRIKE)}.`],
  [AT.worthless, "A call vence sem valor. O prêmio é todo seu."],
  [AT.calmSum, `Com o ganho das ações, **${money(coveredResult(CALM))}**.`],
  [RISE, `Outro final: a ação dispara a ${money(HIGH)}.`],
  [
    AT.owed,
    `O que passou dos ${money(STRIKE)} é de quem comprou: ${money(owed(HIGH))} por ação, **${money(owed(HIGH) * SIZE)}**.`,
  ],
  [AT.riseSum - 0.4, `As ações pagam essa conta, e ainda sobram **${money(coveredResult(HIGH))}**.`],
  [NAKED, "Venda **descoberta**: o mesmo contrato, mas você não tem as ações."],
  [AT.naked, `A ação vai aos mesmos ${money(HIGH)}.`],
  [AT.nakedOwed, `Os ${money(owed(HIGH) * SIZE)} agora saem do seu bolso.`],
  [AT.nakedSum - 0.4, `O prêmio não cobre: perda de **${money(-nakedResult(HIGH))}**.`],
  [SURGE, `E se ela for a ${money(FAR)}?`],
  [AT.surgeOwed, `São ${money(owed(FAR))} por ação. A perda vai a **${money(-nakedResult(FAR))}**.`],
  [AT.guarantee - 0.2, "Quanto mais sobe, mais se perde. Por isso a corretora prende uma **garantia**."],
  [CLOSING, "Os dois lados, com a ação terminando em cada preço."],
  [AT.capped, `Coberta: o ganho para em ${money(coveredResult(STRIKE))}, e a queda das ações continua sendo sua.`],
  [AT.open, `Descoberta: ganha no máximo ${money(EARNED)}, e a perda não tem limite.`],
];

const NEAR = { top: 50, bottom: 37, ticks: [40, 45] };

const SOLD_CALL = {
  band: NEAR,
  strike: STRIKE,
  strikeLabel: `call vendida: ${money(STRIKE)}`,
  side: "above",
  areaTone: "bad",
} as const;

const owedBracket = (price: number, at: number) => ({
  from: STRIKE,
  to: price,
  at,
  tone: "bad" as const,
  label: [`${money(owed(price))} por ação`, "de quem comprou"],
});

const CHAPTERS: readonly OptionChapter[] = [
  {
    ...SOLD_CALL,
    at: 0,
    run: AT.calm + 0.4,
    runFor: 4.4,
    path: WRITE_PATHS.calm,
    strikeAt: AT.strike,
    tag: { text: `suas ${SIZE} ações, presas`, tone: "info", at: AT.locked },
    ending: { text: "sem valor", tone: "good", at: AT.worthless + 0.4 },
    terms: [
      { label: "prêmio", value: EARNED, at: AT.premium },
      { label: "ações", value: shares(CALM), at: AT.calm + 5 },
      { label: "a call leva", value: -owed(CALM) * SIZE, at: AT.worthless + 1 },
    ],
    result: { label: "resultado", at: AT.calmSum + 0.4 },
  },
  {
    ...SOLD_CALL,
    at: RISE,
    run: AT.rise,
    runFor: 4.8,
    path: WRITE_PATHS.rise,
    strikeAt: RISE,
    tag: { text: `suas ${SIZE} ações, presas`, tone: "info", at: RISE + 0.2 },
    brackets: [owedBracket(HIGH, AT.owed + 0.4)],
    terms: [
      { label: "prêmio", value: EARNED, at: RISE + 0.4 },
      { label: "ações", value: shares(HIGH), at: AT.rise + 5.2 },
      { label: "a call leva", value: -owed(HIGH) * SIZE, at: AT.owed + 3.6, paid: true },
    ],
    result: { label: "resultado", at: AT.riseSum },
  },
  {
    ...SOLD_CALL,
    at: NAKED,
    run: AT.naked + 0.2,
    runFor: 4.8,
    path: WRITE_PATHS.rise,
    strikeAt: NAKED,
    tag: { text: "você não tem as ações", tone: "bad", at: NAKED + 0.8 },
    brackets: [owedBracket(HIGH, AT.nakedOwed + 0.2)],
    terms: [
      { label: "prêmio", value: EARNED, at: NAKED + 1.4 },
      { label: "a call leva", value: -owed(HIGH) * SIZE, at: AT.nakedOwed + 3, paid: true },
    ],
    result: { label: "resultado", at: AT.nakedSum },
  },
  {
    ...SOLD_CALL,
    band: { top: 64, bottom: 35, ticks: [40, 50, 60] },
    at: SURGE,
    run: AT.surge,
    runFor: 4.8,
    path: WRITE_PATHS.surge,
    strikeAt: SURGE,
    strikeLabelAtEnd: true,
    tag: { text: "garantia presa", tone: "info", at: AT.guarantee + 0.6 },
    brackets: [owedBracket(FAR, AT.surgeOwed)],
    terms: [
      { label: "prêmio", value: EARNED, at: SURGE + 0.4 },
      { label: "a call leva", value: -owed(FAR) * SIZE, at: AT.surgeOwed + 2.8, paid: true },
    ],
    result: { label: "resultado", at: AT.surgeSum },
  },
];

const OUTCOMES: readonly Outcome[] = [
  {
    title: "Coberta",
    result: coveredResult,
    bend: STRIKE,
    limit: {
      value: coveredResult(STRIKE),
      label: `para em ${sceneMoney(coveredResult(STRIKE))}`,
      tone: "good",
      anchor: "end",
      from: 44,
    },
  },
  {
    title: "Descoberta",
    result: nakedResult,
    bend: STRIKE,
    limit: { value: EARNED, label: `no máximo ${money(EARNED)}`, tone: "good", anchor: "start", from: 35 },
  },
];

/** Vender a call com e sem as ações: o prêmio é o ganho dos dois, e só quem tem as ações paga a alta com elas. */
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
      label={`Preço da ação até o vencimento, com a call de ${money(STRIKE)} vendida, e o resultado com e sem as ações`}
    >
      {(size) => (
        <>
          <OptionStory
            t={t}
            chapters={CHAPTERS}
            expiry={{ label: "em 1 mês", at: AT.strike + 0.6 }}
            leaves={CLOSING}
            {...size}
          />
          <OutcomePanels
            t={t}
            at={CLOSING}
            outcomes={OUTCOMES}
            prices={[34, 60]}
            results={[-1_800, 600]}
            ticks={[35, 40, 45, 50, 55]}
            {...size}
          />
        </>
      )}
    </Narrated>
  );
}
