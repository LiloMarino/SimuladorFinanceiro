import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Fundar, vender e guardar: uma leitura por passo. */
export default function SovereignFundIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Fundar, vender e guardar</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Empurrão ao PIB", value: "+0,1% ao ano", note: "Por estatal média, enquanto existir" },
          { label: "Valor justo", value: "R$ 7,84", note: "Na oferta, 7% acima dos R$ 7,31 da bolsa" },
          { label: "Desde a fundação", value: "−43%", note: "Custo de R$ 30 bi, fatia de R$ 17,1 bi hoje" },
          { label: "Fundo Soberano", value: "Até 20% do ativo", note: "Com 150 de 1.000 ações, folga de 50" },
        ]}
      />
    </Figure.Frame>
  );
}
