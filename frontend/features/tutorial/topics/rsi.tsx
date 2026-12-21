import { displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { PHASES, RSI } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";
import { PricePanel } from "./indicator-price";
import { closeMark, upTo } from "./indicator-marks";

// Passos do texto (índices de `steps` em topics.ts)
const WHAT = 0;
const RULE = 1;
const HIT = 2;
const MISS = 3;

const BOTTOM_DAY = PHASES.bottom + 1;
const OVERBOUGHT_DAY = 43;

/** Até onde o eixo vai desenhado em cada trecho: a queda, a volta e os 70 pregões. */
const REVEALED = [upTo(BOTTOM_DAY), upTo(BOTTOM_DAY), upTo(40), 1];

/** O IFR embaixo do preço: o fundo abaixo de 30 que antecede a volta e a alta que fica semanas acima de 70. */
export default function RsiIllustration({ step }: IllustrationProps) {
  const reveal = REVEALED[step] ?? 1;
  return (
    <Figure.Frame>
      <Figure.Heading>Fechamento de 70 pregões e o IFR de 14 pregões</Figure.Heading>
      <PricePanel
        reveal={reveal}
        marks={[
          closeMark(BOTTOM_DAY, "R$ 24,30", step === HIT, { below: true }),
          closeMark(40, "R$ 28,60", step === HIT, { anchor: "end" }),
          closeMark(OVERBOUGHT_DAY, "R$ 30,90", step === MISS, { anchor: "end", lift: 14 }),
          closeMark(PHASES.top + 1, "R$ 38,50", step === MISS),
        ]}
      />
      <Figure.Lines
        points={RSI.length}
        yMin={0}
        yMax={100}
        yTicks={[0, 50, 100]}
        formatY={(value) => String(value)}
        series={[{ id: "rsi", values: RSI, tone: "ink", reveal }]}
        refs={[
          { value: 70, label: "70: sobrecomprado", lit: step >= RULE, tone: "muted" },
          { value: 30, label: "30: sobrevendido", lit: step >= RULE, tone: "muted" },
        ]}
        marks={[
          {
            x: PHASES.bottom,
            value: RSI[PHASES.bottom] ?? 0,
            label: displayNumber(RSI[PHASES.bottom] ?? 0, 1),
            lit: step === WHAT || step === HIT,
            below: true,
          },
          {
            x: OVERBOUGHT_DAY - 1,
            value: RSI[OVERBOUGHT_DAY - 1] ?? 0,
            label: `dia ${OVERBOUGHT_DAY}: passou de 70`,
            lit: step === MISS,
            anchor: "end",
          },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "Fechamento" },
          { swatch: "ink", label: "IFR 14" },
        ]}
      />
    </Figure.Frame>
  );
}
