import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const MAX = 0.1;
const TICKS = [0, 0.05, 0.1];
const CDI = 0.06;

const percent = (value: number) => `${Math.round(value * 100)}%`;

/** O retorno do ano de duas carteiras contra o CDI: uma acima, outra positiva mas abaixo. */
export default function CdiBenchmarkIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Retorno no ano</Figure.Heading>
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={percent}
        columns={[
          {
            id: "cdi",
            label: "CDI",
            note: <b className="font-mono">6%</b>,
            lit: step === 0 || step === 3,
            segments: [{ value: CDI, tone: "base" }],
          },
          {
            id: "a",
            label: "Carteira A",
            note: <b className="font-mono">8%: 2 pontos acima</b>,
            shown: step >= 1,
            lit: step === 1 || step === 3,
            segments: [
              { value: CDI, tone: "base" },
              { value: 0.02, tone: "strong", text: "+2" },
            ],
          },
          {
            id: "b",
            label: "Carteira B",
            note: <b className="font-mono text-destructive">5%: 1 ponto abaixo</b>,
            shown: step >= 2,
            lit: step >= 2,
            segments: [
              { value: 0.05, tone: "base" },
              { value: 0.01, tone: "lost", text: "−1" },
            ],
          },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "base", label: "O que o CDI daria" },
          { swatch: "strong", label: "Acima do CDI" },
          { swatch: "lost", label: "O que faltou para o CDI" },
        ]}
      />
    </Figure.Frame>
  );
}
