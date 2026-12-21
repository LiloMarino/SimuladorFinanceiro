import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** A Câmara de 101 cadeiras: uma leitura por passo. */
export default function CongressBaseIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>A Câmara de 101 cadeiras</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Maioria", value: "51 cadeiras", note: "68 derrubam o presidente" },
          { label: "Base do governo", value: "33 + 24 = 57", note: "6 de folga sobre a maioria" },
          {
            label: "Pode desobedecer",
            value: "Até 1/3 da bancada",
            note: "Quando a medida contraria quem a elegeu",
            tone: "danger",
          },
          { label: "Placar previsto", value: "Sim 53 a 60", note: "60 se ninguém desobedecer, 53 se os 7 votarem Não" },
        ]}
      />
    </Figure.Frame>
  );
}
