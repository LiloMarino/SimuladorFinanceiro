import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** SELIC, inflação e juro real: uma leitura por passo. */
export default function RealRateIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>SELIC, inflação e juro real</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "IPCA em 12 meses", value: "5%", note: "O que custava R$ 100 custa R$ 105" },
          { label: "Juro real", value: "10% − 4% = 6%", note: "A SELIC menos a inflação" },
          {
            label: "3 pontos abaixo da história por um ano",
            value: "+0,9 no IPCA",
            note: "A inflação sobe com até um ano de atraso",
            tone: "danger",
          },
          {
            label: "Inflação acima de 12% ao ano",
            value: "−1,2 por ponto",
            note: "No crescimento: o freio da inflação",
            tone: "danger",
          },
        ]}
      />
    </Figure.Frame>
  );
}
