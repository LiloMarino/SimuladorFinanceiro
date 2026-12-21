import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O juro do Fed, o empate com o CDI e o IR do resgate da conta em dólar. */
export default function DollarAccountIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Conta em dólar contra o CDI</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Juro do Fed", value: "5% ao ano", note: "US$ 1.000 viram US$ 1.050 em um ano" },
          { label: "Empata se o dólar subir", value: "7,6%", note: "(1 + 13% de CDI) ÷ (1 + 5%) − 1" },
          { label: "Na entrada", value: "IOF de 1,1%", note: "Sai do valor aplicado", tone: "danger" },
          { label: "No resgate", value: "IR de 15%", note: "R$ 10.000 viram R$ 11.000 → R$ 150; perda não paga" },
        ]}
      />
    </Figure.Frame>
  );
}
