import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Um mês do Autônomo: uma leitura por passo. */
export default function ServicePriceIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Um mês do Autônomo</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Seu preço", value: "R$ 180", note: "Por atendimento" },
          { label: "Clientes", value: "32", note: "Dependem do preço contra a referência" },
          { label: "Renda do mês", value: "R$ 5.760", note: "R$ 180 × 32" },
          { label: "Referência", value: "R$ 150,75", note: "R$ 150 corrigidos por 0,5% de IPCA" },
        ]}
      />
    </Figure.Frame>
  );
}
