import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** A SELIC nas reuniões do Copom: uma leitura por passo. */
export default function SelicCopomIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>A SELIC nas reuniões do Copom</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          {
            label: "SELIC de 10,75%",
            value: "R$ 100 → R$ 110,75",
            note: "Base do CDI, do Tesouro, do crédito e da dívida",
          },
          {
            label: "Surpresa contra o Focus",
            value: "−1 ponto",
            note: "Mercado esperava 13,25% e veio 12,25%: bolsa +3% no dia",
          },
          { label: "Teto da reunião", value: "7,75% a 13,75%", note: "Passos de 0,25, até 3 pontos para cada lado" },
          {
            label: "Credibilidade",
            value: "100 → 84",
            note: "Juro real 4 pontos abaixo da história com inflação acima da meta",
            tone: "danger",
          },
        ]}
      />
    </Figure.Frame>
  );
}
