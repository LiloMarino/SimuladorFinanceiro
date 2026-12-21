import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Exportador com 60% exportados: uma leitura por passo. */
export default function LockedDollarIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Exportador com 60% exportados</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Mix de exportação", value: "1,02×", note: "0,6 × 1,05 + 0,4 × 0,98" },
          { label: "Juros na conta", value: "13,66% e 0,25%", note: "CDI aqui e Fed Funds lá" },
          { label: "Dólar travado em 12 meses", value: "R$ 2,0294", note: "Dólar de hoje a R$ 1,79" },
          { label: "Dólar do dia acima", value: "A trava perdeu", note: "Ela abre mão da alta", tone: "danger" },
        ]}
      />
    </Figure.Frame>
  );
}
