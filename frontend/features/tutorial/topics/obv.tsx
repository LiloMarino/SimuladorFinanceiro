import { Figure } from "../figure/figure";
import { OBV, PHASES, SPIKE_DAY } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";
import { PricePanel } from "./indicator-price";
import { closeMark, upTo } from "./indicator-marks";

// Passos do texto (índices de `steps` em topics.ts)
const WHAT = 0;
const HIT = 2;
const MISS = 3;

/** Até onde o eixo vai desenhado em cada trecho: a queda, a queda, a alta e os 70 pregões. */
const REVEALED = [upTo(PHASES.bottom + 1), upTo(PHASES.bottom + 1), upTo(PHASES.top + 1), 1];

const millions = (value: number) => `${Math.round(value).toLocaleString("pt-BR")} mi`;

/** O saldo de volume embaixo do preço: descendo na queda, subindo junto com a alta e o salto de um pregão só no fim. */
export default function ObvIllustration({ step }: IllustrationProps) {
  const reveal = REVEALED[step] ?? 1;
  const at = (index: number) => OBV[index] ?? 0;
  return (
    <Figure.Frame>
      <Figure.Heading>Fechamento de 70 pregões e o OBV, em milhões de ações</Figure.Heading>
      <PricePanel
        reveal={reveal}
        marks={[closeMark(SPIKE_DAY + 1, "dia 63: 40 mi de ações", step === MISS, { anchor: "end", lift: 16 })]}
      />
      <Figure.Lines
        points={OBV.length}
        yMin={-100}
        yMax={350}
        yTicks={[0, 150, 300]}
        formatY={millions}
        series={[{ id: "obv", values: OBV, tone: "ink", reveal }]}
        marks={[
          {
            x: PHASES.bottom,
            value: at(PHASES.bottom),
            label: millions(at(PHASES.bottom)),
            lit: step === WHAT,
            below: true,
          },
          {
            x: PHASES.rallyStart - 1,
            value: at(PHASES.rallyStart - 1),
            label: millions(at(PHASES.rallyStart - 1)),
            lit: step === HIT,
            below: true,
          },
          { x: PHASES.top, value: at(PHASES.top), label: millions(at(PHASES.top)), lit: step === HIT, anchor: "end" },
          {
            x: SPIKE_DAY,
            value: at(SPIKE_DAY),
            label: `salto: ${millions(at(SPIKE_DAY))}`,
            lit: step === MISS,
            anchor: "end",
          },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "Fechamento" },
          { swatch: "ink", label: "OBV: volume dos dias de alta menos o dos de baixa" },
        ]}
      />
    </Figure.Frame>
  );
}
