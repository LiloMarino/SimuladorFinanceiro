import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O que custa a parcela atrasada e o caixa negativo. */
export default function LatePaymentIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Parcela de R$ 2.000 sem caixa no vencimento</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Multa", value: "R$ 40", note: "2% da parcela atrasada", tone: "danger" },
          { label: "Mora", value: "1% ao mês", note: "Corre até você pagar", tone: "danger" },
          {
            label: "Nota de risco",
            value: "−10 pontos",
            note: "Por atraso, pesando por 12 meses; 3 atrasos zeram os 30",
          },
          {
            label: "Cheque especial",
            value: "~7,8% ao mês",
            note: "SELIC + 7,02 pontos ao mês, com a SELIC a 10% ao ano",
            tone: "danger",
          },
        ]}
      />
    </Figure.Frame>
  );
}
