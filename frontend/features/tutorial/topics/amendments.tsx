import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O preço dos aliados: uma leitura por passo. */
export default function AmendmentsIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>O preço dos aliados</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          {
            label: "Emendas",
            value: "0,005% do PIB por cadeira",
            note: "11 cadeiras, num PIB de R$ 7,4 tri: uns R$ 340 mi por mês, que viram dívida",
          },
          {
            label: "Verba equivalente",
            value: "R$ 49.152",
            note: "O apoio de 12 meses de acordo, a preço de campanha",
          },
          { label: "Obra de 1,2% do PIB em Energia", value: "Setor +3%", note: "Subindo em linha reta por 6 meses" },
          {
            label: "Favorecimento",
            value: "−1,8 de alvo",
            note: "Com 30% da carteira do presidente no setor",
            tone: "danger",
          },
        ]}
      />
    </Figure.Frame>
  );
}
