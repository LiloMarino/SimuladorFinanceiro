import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Imóveis de R$ 540.000: uma leitura por passo. */
export default function RentalIncomeIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Imóveis de R$ 540.000</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Rendimento", value: "4,1% ao ano", note: "R$ 22.320 de aluguel por ano" },
          { label: "IGP-M de 8%", value: "R$ 1.296", note: "Aluguel de R$ 1.200 no aniversário" },
          { label: "Vacância neutra", value: "5% por mês", note: "Com o desemprego em 9%" },
          { label: "Crise", value: "7% por mês", note: "Desemprego de 10,8% e PIB de −1%", tone: "danger" },
        ]}
      />
    </Figure.Frame>
  );
}
