import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Divisão das cadeiras: 40, 35 e 25 votos: uma leitura por passo. */
export default function SeatsIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Divisão das cadeiras: 40, 35 e 25 votos</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          {
            label: "Barreira de 5%",
            value: "4,2% fica de fora",
            note: "Com 5,3%, leva umas 5 cadeiras",
            tone: "danger",
          },
          { label: "Divisões", value: "÷1, ÷2, ÷3...", note: "As 101 maiores levam uma cadeira cada" },
          { label: "1ª, 2ª, 3ª e 4ª cadeiras", value: "40, 35, 25, 20", note: "A 4ª volta ao primeiro: 40 ÷ 2" },
          { label: "Cadeira seguinte", value: "Custa mais votos", note: "Cada divisão vale menos que a anterior" },
        ]}
      />
    </Figure.Frame>
  );
}
