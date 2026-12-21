import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** A renda num setor de R$ 6.000: uma leitura por passo. */
export default function SectorExperienceIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>A renda num setor de R$ 6.000</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Júnior", value: "R$ 5.100", note: "0,85× no primeiro mês" },
          { label: "6 meses", value: "R$ 5.550", note: "No meio da subida" },
          { label: "Sênior", value: "R$ 6.000", note: "1,00× depois de 12 meses" },
          { label: "Concurso a 18%", value: "63% em 5 tentativas", note: "A chance vale por inscrição" },
        ]}
      />
    </Figure.Frame>
  );
}
