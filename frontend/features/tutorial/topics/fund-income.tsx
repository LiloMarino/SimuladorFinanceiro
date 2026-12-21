import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Do lucro realizado ao rendimento por cota, e o retorno total que soma cota e rendimentos. */
export default function FundIncomeIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Um mês de gestora</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Lucro realizado", value: "R$ 10.000", note: "Dividendos + juros + ganho nas vendas − taxas" },
          { label: "Parte distribuída: 95%", value: "R$ 9.500", note: "R$ 500 ficam no caixa e sobem a cota" },
          {
            label: "Rendimento por cota",
            value: "R$ 9,50",
            note: "R$ 9.500 ÷ 1.000 cotas; com 40, você recebe R$ 380",
          },
          { label: "Retorno total em 12 meses", value: "14%", note: "Cota de R$ 100 a R$ 108 + R$ 6 de rendimentos" },
        ]}
      />
    </Figure.Frame>
  );
}
