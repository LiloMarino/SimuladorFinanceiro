import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Uma previdência de R$ 120.000: uma leitura por passo. */
export default function PensionIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Uma previdência de R$ 120.000</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Saldo inicial", value: "R$ 120.000", note: "24 × uma renda de R$ 5.000" },
          { label: "Juro real do dia", value: "8,1%", note: "SELIC de 13,76% e IPCA esperado de 5,2%" },
          { label: "Converter R$ 20.000", value: "R$ 130,81 por mês", note: "Para sempre, sem IR" },
          { label: "Resgatar R$ 20.000", value: "R$ 14.000", note: "Na faixa de 30% de IR", tone: "danger" },
        ]}
      />
    </Figure.Frame>
  );
}
