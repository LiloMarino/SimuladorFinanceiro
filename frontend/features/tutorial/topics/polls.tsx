import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Uma pesquisa de intenção de voto: uma leitura por passo. */
export default function PollsIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Uma pesquisa de intenção de voto</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Intenção", value: "33 · 32 · 23", note: "UPR, FDS e PRL; 12 indecisos" },
          { label: "Votos válidos", value: "37,5%", note: "33 de 88, sem os indecisos" },
          { label: "Margem de erro", value: "±3", note: "30% é algo entre 27% e 33%" },
          {
            label: "Empate técnico",
            value: "36% × 33%",
            note: "Margem de ±3: 33 a 39 contra 30 a 36, as faixas se cobrem",
            tone: "danger",
          },
        ]}
      />
    </Figure.Frame>
  );
}
