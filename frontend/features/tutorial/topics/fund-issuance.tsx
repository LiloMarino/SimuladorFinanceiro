import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** As duas fases da emissão de cotas e o que chega ao caixa da gestora. */
export default function FundIssuanceIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Emissão de 500 cotas novas a R$ 100,00</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Preferência", value: "Seu direito: 50 cotas", note: "Com 10% das cotas, 10% da emissão, sem ágio" },
          {
            label: "Sobra",
            value: "Aberta a todos",
            note: "No livro, ao preço fixo; bots e Mercado só no último pregão",
          },
          {
            label: "Captação estimada",
            value: "R$ 11.470",
            note: "115 cotas (30 dos bots e 85 do Mercado) = R$ 11.500, menos R$ 30 de comissão",
          },
          {
            label: "Comissão",
            value: "1% do que bots e jogadores pagam",
            note: "Vai aos Banqueiros de ofertas da sala, se houver; o Mercado não paga",
          },
        ]}
      />
    </Figure.Frame>
  );
}
