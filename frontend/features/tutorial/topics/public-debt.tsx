import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** A conta do governo num mês: uma leitura por passo. */
export default function PublicDebtIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>A conta do governo num mês</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Receita", value: "18,38% do PIB", note: "Uns R$ 113 bi por mês em impostos" },
          {
            label: "Juros da dívida",
            value: "4,4% do PIB ao ano",
            note: "Dívida de 77,8% do PIB a 5,7% ao ano",
            tone: "danger",
          },
          { label: "Resultado", value: "Primário − juros", note: "Negativo vira dívida: a dívida sobre o PIB sobe" },
          { label: "Primário que estabiliza", value: "3% do PIB", note: "Dívida de 80%, taxa de 12%, PIB nominal +8%" },
        ]}
      />
    </Figure.Frame>
  );
}
