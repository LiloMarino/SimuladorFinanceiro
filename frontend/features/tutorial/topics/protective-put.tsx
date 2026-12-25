import { displayMoney, displayMoneyWhole, displayResult } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { signedMoney } from "../figure/format";
import { useSceneClock } from "../figure/motion-core";
import { Narrated, type NarrationLines } from "../figure/narrated";
import { OptionScene, type OptionScript } from "../figure/option-scene";
import { PROTECTIVE_PUT_TIMELINE } from "../lib/concept-examples";
import { HEDGE_EXAMPLE, HEDGE_HISTORY, HEDGE_PATHS, hedgeOutcome } from "../lib/derivative-examples";
import type { IllustrationProps } from "../lib/topics";

const { size: SIZE, price: PRICE, strike: STRIKE, premium: PREMIUM } = HEDGE_EXAMPLE;
const LOW = HEDGE_PATHS.fall.at(-1)!;
const HIGH = HEDGE_PATHS.rise.at(-1)!;
const FELL = hedgeOutcome(LOW);
const ROSE = hedgeOutcome(HIGH);

const money = displayMoneyWhole;
const COST = money(FELL.cost);
const [, PAY, FALL, COVER, RISE] = PROTECTIVE_PUT_TIMELINE.map((cue) => cue.start) as [
  number,
  number,
  number,
  number,
  number,
];

const LINES: NarrationLines = [
  [0, `Você tem ${SIZE} ações, a ${displayMoney(PRICE)} cada. Quer ficar com elas, mas teme uma queda.`],
  [4.4, `Dá para combinar hoje um preço de venda, ${displayMoney(STRIKE)}, para daqui a dois meses: o **vencimento**.`],
  [9.8, "Esse direito de vender por um preço combinado chama-se **put**. Usar ou não é escolha sua."],
  [PAY, `A put custa ${displayMoney(PREMIUM)} por ação. O total, ${COST}, é o **prêmio**: pago hoje, não volta.`],
  [PAY + 5, "É como o seguro do carro: paga antes e só usa se precisar."],
  [FALL, `Primeiro caso: a ação cai e chega ao vencimento a ${displayMoney(LOW)}.`],
  [
    FALL + 4.4,
    `Sem a put, cada ação perde ${displayMoney(PRICE - LOW)}. Nas ${SIZE}, são **${money(-FELL.without)}** de perda.`,
  ],
  [
    COVER,
    `Com a put, você vende a ${displayMoney(STRIKE)} o que vale ${displayMoney(LOW)}. A queda abaixo disso não é mais sua.`,
  ],
  [
    COVER + 4.8,
    `Para você ficam os ${money(-FELL.kept)} da queda até ${displayMoney(STRIKE)} e os ${COST} do seguro: **${money(-FELL.withPut)}**.`,
  ],
  [COVER + 10.2, `Se a ação cair ainda mais, a put paga mais. A sua perda continua em ${money(-FELL.withPut)}.`],
  [RISE, `Segundo caso, com a mesma put: a ação sobe a ${displayMoney(HIGH)}.`],
  [
    RISE + 4.4,
    `Ninguém vende por ${displayMoney(STRIKE)} o que vale ${displayMoney(HIGH)}. Você não usa a put, e ela vence sem valor.`,
  ],
  [RISE + 8.6, `Sem a put, você ganharia ${money(ROSE.without)}. Com ela, sai o seguro: **${money(ROSE.withPut)}**.`],
  [RISE + 14, `O seguro custa ${COST} nos dois casos. Vale quando uma perda grande faria falta.`],
];

/** As contas dos dois lados: `without` sem a put e `insured` com ela. */
const without = (at: number, move: number, note: string, result: number, until?: number) => ({
  slot: 0 as const,
  at,
  ...(until === undefined ? {} : { until }),
  label: "sem a put",
  mark: "dashed" as const,
  terms: [
    { at: at + 0.6, text: displayResult(move), note, source: "measure" as const },
    { at: at + 1.4, text: `× ${SIZE} ações` },
  ],
  resultAt: at + 2,
  result,
});
const insured = (at: number, kept: number, note: string, result: number, until?: number) => ({
  slot: 1 as const,
  at,
  ...(until === undefined ? {} : { until }),
  label: "com a put",
  mark: "solid" as const,
  terms: [
    { at: at + 0.4, text: signedMoney(kept), note, source: "measure" as const },
    { at: at + 1.4, text: signedMoney(-FELL.cost), note: "seguro", source: "premium" as const },
  ],
  resultAt: at + 2.4,
  result,
});

const SCRIPT: OptionScript = {
  history: HEDGE_HISTORY,
  horizon: "dois meses",
  opening: [36.4, 42.4],
  contracts: [
    {
      from: 4.4,
      at: 5.4,
      fold: FALL,
      range: [28.6, 42.6],
      strike: STRIKE,
      side: "below",
      label: `put de ${displayMoney(STRIKE)}`,
      title: "Direito de vender",
      name: "Put: o direito de vender",
      namedAt: 10,
      terms: [
        { label: "suas ações", value: String(SIZE) },
        { label: "preço combinado", value: displayMoney(STRIKE) },
        { label: "vencimento", value: "em dois meses" },
      ],
      premium: { at: PAY + 0.4, sum: `${displayMoney(PREMIUM)} × ${SIZE} =`, total: COST, flow: "pays" },
    },
  ],
  endings: [
    {
      at: FALL,
      run: FALL + 1,
      runFor: 3,
      path: HEDGE_PATHS.fall,
      range: [28.6, 42.6],
      fromToday: true,
      areas: [
        { from: PRICE, to: STRIKE, tone: "danger" },
        { from: STRIKE, to: LOW, tone: "danger", until: COVER + 0.4 },
        { from: STRIKE, to: LOW, tone: "success", hatched: true, at: COVER + 0.4 },
      ],
      measures: [
        {
          from: PRICE,
          to: LOW,
          tone: "bad",
          at: FALL + 4.6,
          until: COVER + 0.4,
          lines: [displayResult(LOW - PRICE), "por ação"],
        },
        {
          from: PRICE,
          to: STRIKE,
          tone: "bad",
          at: COVER + 0.4,
          lines: ["fica com você", `${displayMoney(PRICE - STRIKE)} × ${SIZE}`, `= ${money(-FELL.kept)}`],
        },
        {
          from: STRIKE,
          to: LOW,
          tone: "good",
          at: COVER + 0.4,
          lines: ["a put paga", `${displayMoney(STRIKE - LOW)} × ${SIZE}`, `= ${money(FELL.paid)}`],
        },
      ],
      grip: COVER + 0.2,
    },
    {
      at: RISE,
      run: RISE + 1,
      runFor: 3,
      path: HEDGE_PATHS.rise,
      range: [33.4, 47.4],
      fromToday: true,
      areas: [{ from: PRICE, to: HIGH, tone: "success" }],
      measures: [
        {
          from: PRICE,
          to: HIGH,
          tone: "good",
          at: RISE + 8.2,
          lines: [displayResult(HIGH - PRICE), "por ação"],
        },
      ],
      expires: { at: RISE + 4.8, text: "a put vence sem valor" },
    },
  ],
  sums: [
    without(FALL + 5, LOW - PRICE, "queda por ação", FELL.without, RISE),
    insured(COVER + 5, FELL.kept, `queda até ${displayMoney(STRIKE)}`, FELL.withPut, RISE),
    without(RISE + 8.6, HIGH - PRICE, "alta por ação", ROSE.without),
    insured(RISE + 11, ROSE.kept, "alta inteira", ROSE.withPut),
  ],
};

/** A figura da put como piso: o contrato, a queda e a alta, com a conta de cada final. */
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
      label={`Gráfico do preço da ação com a put como um piso em ${displayMoney(STRIKE)}, e o resultado com e sem ela quando a ação cai e quando sobe`}
    >
      {(size) => <OptionScene t={t} script={SCRIPT} {...size} />}
    </Narrated>
  );
}
