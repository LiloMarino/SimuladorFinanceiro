import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

// Sobe até o pico de R$ 15 mil, cai 20% até R$ 12 mil e leva meio ano para voltar
const VALUES = [10_000, 11_800, 13_400, 15_000, 13_900, 12_600, 12_000, 12_500, 13_200, 13_900, 14_400, 15_000, 15_600];
const PEAK = 3;
const BOTTOM = 6;
const BACK = 11;
const REVEAL = [PEAK / (VALUES.length - 1), BOTTOM / (VALUES.length - 1), BOTTOM / (VALUES.length - 1), 1];

const thousands = (value: number) => `${value / 1000} mil`;

/** O patrimônio até o pico, a queda de 20% até o fundo e o caminho de volta ao topo. */
export default function DrawdownIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Patrimônio ao longo da partida</Figure.Heading>
      <Figure.Readout
        items={[
          {
            label: "Queda máxima",
            value: step >= 1 ? "20%" : "—",
            note: "De R$ 15.000 a R$ 12.000",
            tone: "danger",
            lit: step === 1 || step === 2,
          },
          {
            label: "Maior tempo abaixo do pico",
            value: step >= 3 ? "126 pregões" : "—",
            note: "Meio ano até voltar ao topo",
            lit: step === 3,
          },
        ]}
      />
      <div className="min-h-0 flex-1">
        <Figure.Lines
          points={VALUES.length}
          yMin={9_000}
          yMax={16_500}
          yTicks={[10_000, 12_000, 15_000]}
          formatY={thousands}
          series={[{ id: "networth", values: VALUES, tone: "strong", reveal: REVEAL[step] ?? 1 }]}
          refs={[{ value: 15_000, label: "Pico", lit: true, ...(step === 2 ? { hatch: "below" as const } : {}) }]}
          marks={[
            { x: PEAK, value: 15_000, label: "Pico", lit: step === 0 },
            { x: BOTTOM, value: 12_000, label: "−20%", lit: step >= 1, below: true },
            { x: BACK, value: 15_000, label: "De volta ao topo", lit: step === 3, anchor: "end" },
          ]}
        />
      </div>
    </Figure.Frame>
  );
}
