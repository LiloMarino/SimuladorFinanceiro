import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Quatro ligações do painel da economia: uma leitura por passo. */
export default function EconomyLinksIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Quatro ligações do painel da economia</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Curva de Phillips", value: "+0,7 no IPCA", note: "Desemprego 2 pontos abaixo da história" },
          { label: "Hiato do PIB", value: "Bolsa +2,5%", note: "PIB 1% acima da história" },
          { label: "Impulso fiscal", value: "+0,5 no crescimento", note: "Imposto 1% do PIB menor, por um ano" },
          {
            label: "Efeito expulsão",
            value: "−3 no crescimento",
            note: "Prêmio de risco 4 pontos acima da história",
            tone: "danger",
          },
        ]}
      />
    </Figure.Frame>
  );
}
