import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O controle de mais de 50% das cotas e a relação de troca numa fusão. */
export default function FundControlIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Quem manda na gestora</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Controle", value: "5.001 de 10.000", note: "Mais da metade: nenhuma assembleia troca o gestor" },
          { label: "Folga", value: "799 cotas", note: "Com 5.800, ainda dá para vender 799 e controlar" },
          {
            label: "Relação de troca",
            value: "2 por 1",
            note: "R$ 50 por cota na incorporada, R$ 100 na incorporadora",
          },
          {
            label: "Quem vota contra",
            value: "Sai pelo valor justo",
            note: "Pago pelo caixa e pela liquidez diária das duas",
          },
        ]}
      />
    </Figure.Frame>
  );
}
