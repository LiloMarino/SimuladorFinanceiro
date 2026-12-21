import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Uma estatal com 51% do governo: uma leitura por passo. */
export default function StateCompaniesIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Uma estatal com 51% do governo</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Fatia do governo", value: "R$ 57,1 bi", note: "51% de uma empresa de R$ 112 bi" },
          {
            label: "Política Normal: 50% do lucro",
            value: "R$ 2,0 bi ao Tesouro",
            note: "Lucro de R$ 8 bi; Espremer daria R$ 3,3 bi",
          },
          {
            label: "Controle de preço de 10%",
            value: "−0,5 no IPCA",
            note: "E uns 20% a menos de dividendo",
            tone: "danger",
          },
          {
            label: "Inflação represada",
            value: "Volta de uma vez",
            note: "No mês seguinte ao fim do controle",
            tone: "danger",
          },
        ]}
      />
    </Figure.Frame>
  );
}
