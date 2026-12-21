import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const MAX = 1_600_000;
const TICKS = [0, 500_000, 1_000_000, 1_500_000];
const thousands = (value: number) => (value === 0 ? "0" : `${(value / 1_000_000).toLocaleString("pt-BR")} mi`);

/** Onde o patrimônio está, quanto falta e quando chega no ritmo dos últimos 12 meses. */
export default function GoalForecastIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Meta de R$ 1.500.000</Figure.Heading>
      <Figure.Readout
        items={[
          { label: "% da meta", value: "62%", lit: step === 0 },
          {
            label: "Ritmo de 12 meses",
            value: "R$ 10.000 por mês",
            note: "Ganhou R$ 120.000 em um ano",
            lit: step === 1,
          },
          { label: "Chega em", value: "57 meses", note: "R$ 570.000 ÷ R$ 10.000", lit: step >= 2 },
        ]}
      />
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={thousands}
        columns={[
          {
            id: "goal",
            label: "Hoje",
            note: <b className="font-mono">R$ 930.000</b>,
            segments: [
              { value: 930_000, tone: "strong" },
              { value: 570_000, tone: "lost", text: "falta R$ 570 mil" },
            ],
          },
        ]}
      />
    </Figure.Frame>
  );
}
