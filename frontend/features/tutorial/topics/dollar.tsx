import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O que move o dólar da partida: uma leitura por passo. */
export default function DollarIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>O que move o dólar da partida</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          {
            label: "Prêmio de risco +3 pontos",
            value: "R$ 5,00 → R$ 5,64",
            note: "Cada ponto soma 4% ao dólar",
            tone: "danger",
          },
          { label: "Juro real +1 ponto", value: "Dólar −2%", note: "O dinheiro de fora vem atrás do juro" },
          {
            label: "Dólar 10% mais caro",
            value: "+0,7 no IPCA",
            note: "Importados e combustível encarecem",
            tone: "danger",
          },
          { label: "Bolsa", value: "−2,9% por ponto", note: "De SELIC ou prêmio a mais, no trimestre" },
        ]}
      />
    </Figure.Frame>
  );
}
