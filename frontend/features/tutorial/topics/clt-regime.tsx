import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O mês de um CLT de R$ 5.600: uma leitura por passo. */
export default function CltRegimeIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>O mês de um CLT de R$ 5.600</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Depósito do FGTS", value: "R$ 448", note: "8% do salário bruto" },
          { label: "Rendimento do FGTS", value: "3,29% ao ano", note: "3% fixos mais a TR de 0,29%" },
          {
            label: "Hora extra ligada",
            value: "+25% da renda",
            note: "O imprevisto de saúde custa o dobro",
            tone: "danger",
          },
          { label: "PIB de 12 meses", value: "Zero ou mais", note: "Abaixo disso a hora extra é cortada" },
        ]}
      />
    </Figure.Frame>
  );
}
