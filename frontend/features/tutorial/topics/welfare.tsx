import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Um mês no Auxílio: uma leitura por passo. */
export default function WelfareIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Um mês no Auxílio</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Tarifa social", value: "R$ 1.360", note: "Despesa de R$ 1.600 com 15% de desconto" },
          { label: "Depósito do Pé-de-Meia", value: "R$ 120", note: "20% de uma sobra de R$ 600" },
          {
            label: "Caixa negativo um dia",
            value: "+2 anos",
            note: "A liberação pula para a data seguinte",
            tone: "danger",
          },
          { label: "Curso técnico", value: "Vira CLT", note: "12 meses com o bico pela metade" },
        ]}
      />
    </Figure.Frame>
  );
}
