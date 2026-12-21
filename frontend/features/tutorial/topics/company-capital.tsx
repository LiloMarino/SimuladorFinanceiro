import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** R$ 38.000 de capital: uma leitura por passo. */
export default function CompanyCapitalIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>R$ 38.000 de capital</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Reinvestido no mês", value: "R$ 2.160", note: "30% de um lucro de R$ 7.200" },
          { label: "PIB de 1,4%", value: "+R$ 342", note: "0,9% ao mês, para o caixa" },
          { label: "PIB de −1,2%", value: "−R$ 532", note: "−1,4% ao mês, sai do capital", tone: "danger" },
          { label: "Vender 25%", value: "R$ 7.600", note: "R$ 9.500 menos 20% de desconto" },
        ]}
      />
    </Figure.Frame>
  );
}
