import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** A carreira com renda base de R$ 3.000: uma leitura por passo. */
export default function FirstJobIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>A carreira com renda base de R$ 3.000</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Primeiro dia", value: "R$ 2.550", note: "0,85× a renda base" },
          { label: "Fim sem degrau", value: "R$ 3.900", note: "1,3× depois de 10 anos" },
          { label: "Fim com especialização", value: "R$ 4.800", note: "1,6× a renda base" },
          { label: "Morando com os pais", value: "R$ 960 de despesa", note: "40% a menos que R$ 1.600" },
        ]}
      />
    </Figure.Frame>
  );
}
