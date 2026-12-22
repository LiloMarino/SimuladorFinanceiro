import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** A renda do Servidor num ano: uma leitura por passo. */
export default function ProfessionIncomeIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>A renda do Servidor num ano</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Salário do host", value: "R$ 5.000", note: "A base que todas as profissões multiplicam" },
          { label: "Renda do Servidor", value: "R$ 4.750", note: "0,95× o salário do host" },
          { label: "Virada do ano", value: "+5%", note: "IPCA de 4% mais 1% de reajuste acima dele" },
          { label: "Imposto 5 pontos acima", value: "R$ 4.512,50", note: "A renda líquida cai 5%", tone: "danger" },
        ]}
      />
    </Figure.Frame>
  );
}
