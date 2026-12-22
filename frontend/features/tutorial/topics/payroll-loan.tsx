import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** A margem consignável do salário e o juro travado na assinatura. */
export default function PayrollLoanIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Salário líquido de R$ 4.850,00</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Margem consignável: 35%", value: "R$ 1.697,50", note: "O máximo que as parcelas somam por mês" },
          { label: "Já usado", value: "R$ 483,56", note: "Livre para um novo contrato: R$ 1.213,94" },
          { label: "Juro travado", value: "15,76% ao ano", note: "Selic de 13,76% na assinatura + 2 pontos" },
          { label: "Se a Selic subir para 18%", value: "Continua 15,76%", note: "A taxa vale até a última parcela" },
        ]}
      />
    </Figure.Frame>
  );
}
