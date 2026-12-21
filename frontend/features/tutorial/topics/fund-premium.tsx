import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O valor justo da cota, o preço do mercado, o ágio e o preço de ranking preso à faixa de ±30%. */
export default function FundPremiumIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Uma cota de gestora</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Patrimônio por cota", value: "R$ 128,40", note: "O que a gestora tem ÷ as cotas: o valor justo" },
          { label: "Preço no mercado", value: "R$ 141,20", note: "O último negócio no livro de ofertas" },
          { label: "Ágio / P/VP", value: "+10,0% · 1,10", note: "Quem compra paga R$ 12,80 a mais do que a cota vale" },
          {
            label: "Faixa do preço de ranking",
            value: "R$ 89,88 a R$ 166,92",
            note: "A média de 20 pregões fica presa a ±30% do valor justo",
          },
        ]}
      />
    </Figure.Frame>
  );
}
