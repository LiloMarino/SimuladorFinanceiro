import { displayNumber } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { PHASES, STOCHASTIC } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";
import { PricePanel } from "./indicator-price";
import { closeMark, upTo } from "./indicator-marks";

// Passos do texto (índices de `steps` em topics.ts)
const WHAT = 0;
const RULE = 1;
const HIT = 2;
const MISS = 3;

const BOTTOM = PHASES.bottom;
/** Os três pregões do fim de lado em que o %K pula de um lado para o outro. */
const FLIPS = [65, 66, 67];

/** Até onde o eixo vai desenhado em cada trecho: a queda, a volta e os 70 pregões. */
const REVEALED = [upTo(BOTTOM + 1), upTo(BOTTOM + 1), upTo(40), 1];

/** O %K embaixo do preço: colado em 0 no fundo antes da volta, e pulando de 14 a 52 e a 14 no fim de lado. */
export default function StochasticIllustration({ step }: IllustrationProps) {
  const reveal = REVEALED[step] ?? 1;
  return (
    <Figure.Frame>
      <Figure.Heading>Fechamento de 70 pregões e o Estocástico 14, 3</Figure.Heading>
      <PricePanel
        reveal={reveal}
        marks={[
          closeMark(BOTTOM + 1, "R$ 24,30", step === WHAT || step === HIT, { below: true }),
          closeMark(40, "R$ 28,60", step === HIT, { anchor: "end" }),
        ]}
      />
      <Figure.Lines
        points={STOCHASTIC.k.length}
        yMin={0}
        yMax={100}
        yTicks={[0, 50, 100]}
        formatY={(value) => String(value)}
        series={[
          { id: "k", values: STOCHASTIC.k, tone: "ink", reveal },
          { id: "d", values: STOCHASTIC.d, tone: "muted", dashed: true, reveal, lit: step === WHAT },
        ]}
        refs={[
          { value: 80, label: "80: sobrecomprado", lit: step >= RULE, tone: "muted" },
          { value: 20, label: "20: sobrevendido", lit: step >= RULE, tone: "muted" },
        ]}
        marks={[
          {
            x: BOTTOM,
            value: STOCHASTIC.k[BOTTOM] ?? 0,
            label: displayNumber(STOCHASTIC.k[BOTTOM] ?? 0, 1),
            lit: step === WHAT || step === HIT,
            lift: 18,
          },
          ...FLIPS.map((index) => ({
            x: index,
            value: STOCHASTIC.k[index] ?? 0,
            label: displayNumber(STOCHASTIC.k[index] ?? 0, 1),
            lit: step === MISS,
            below: (STOCHASTIC.k[index] ?? 0) < 50,
            anchor:
              index === FLIPS[0] ? ("end" as const) : index === FLIPS[2] ? ("start" as const) : ("middle" as const),
          })),
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "Fechamento" },
          { swatch: "ink", label: "%K (14 pregões)" },
          { swatch: "muted", label: "%D (média de 3 do %K)" },
        ]}
      />
    </Figure.Frame>
  );
}
