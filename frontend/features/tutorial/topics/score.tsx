import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const AXES = [
  { id: "return", label: "Retorno", points: 120 },
  { id: "risk", label: "Risco", points: 60 },
  { id: "consistency", label: "Consistência", points: 75 },
  { id: "efficiency", label: "Eficiência", points: 55 },
] as const;

/** Os quatro eixos da nota e a soma; depois, a nota de cada fim de mês. */
export default function ScoreIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Os quatro eixos da nota</Figure.Heading>
      <Figure.Readout
        items={[
          { label: "Nota", value: step >= 1 ? "310" : "—", note: "120 + 60 + 75 + 55", lit: step >= 1 && step < 3 },
          { label: "Fim de cada mês", value: "280 → 310 → 295", note: "Março, abril e maio", lit: step === 3 },
        ]}
      />
      <Figure.Columns
        max={150}
        ticks={[0, 50, 100, 150]}
        format={String}
        columns={AXES.map((axis) => ({
          id: axis.id,
          label: axis.label,
          note: <b className="font-mono">{axis.points}</b>,
          lit: step !== 3,
          segments:
            axis.points > 100
              ? [
                  { value: 100, tone: "base" as const },
                  { value: axis.points - 100, tone: "strong" as const },
                ]
              : [{ value: axis.points, tone: "base" as const }],
        }))}
      />
      <Figure.Legend
        items={[
          { swatch: "base", label: "Até 100: ~100 por eixo é bom" },
          { swatch: "strong", label: "Acima de 100: retorno e eficiência passam" },
        ]}
      />
    </Figure.Frame>
  );
}
