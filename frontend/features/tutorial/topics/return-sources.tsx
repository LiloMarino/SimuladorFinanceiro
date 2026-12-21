import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const MAX = 15_000;
const TICKS = [0, 5_000, 10_000, 15_000];
const thousands = (value: number) => (value === 0 ? "0" : `${value / 1000} mil`);

/** Os R$ 12.480 de retorno separados em proventos, juro da renda fixa, valorização e o que saiu em custos. */
export default function ReturnSourcesIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>R$ 12.480 de retorno sobre R$ 100.000 aportados</Figure.Heading>
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={thousands}
        columns={[
          {
            id: "in",
            label: "Entrou",
            note: <b className="font-mono">R$ 13.940</b>,
            lit: step !== 0,
            shown: step >= 1,
            segments: [
              { value: 2_340, tone: "strong", text: "Proventos" },
              { value: 3_100, tone: "base", text: "Renda fixa" },
              { value: step >= 2 ? 8_500 : 0, tone: "base", text: "Valorização" },
            ],
          },
          {
            id: "out",
            label: "Saiu",
            note: <b className="font-mono text-destructive">−R$ 1.460</b>,
            shown: step >= 2,
            lit: step === 2,
            segments: [{ value: 1_460, tone: "lost", text: "IR e juros" }],
          },
          {
            id: "total",
            label: "Retorno",
            note: <b className="font-mono">R$ 12.480</b>,
            lit: step === 0 || step === 3,
            segments: [
              { value: 2_340, tone: "strong", text: "19%" },
              { value: 10_140, tone: "base" },
            ],
          },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "Proventos: 19% do resultado" },
          { swatch: "lost", label: "Imposto, juro de dívida e campanha" },
        ]}
      />
    </Figure.Frame>
  );
}
