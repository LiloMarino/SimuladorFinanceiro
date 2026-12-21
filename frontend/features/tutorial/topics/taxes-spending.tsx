import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Medidas de imposto e de gasto: uma leitura por passo. */
export default function TaxesSpendingIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Medidas de imposto e de gasto</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Consumo de 18% para 22%", value: "+2 no IPCA", note: "O imposto entra no preço", tone: "danger" },
          {
            label: "IR das empresas +5 pontos",
            value: "Bolsa −6%",
            note: "E a folha +5 pontos soma 0,3 de desemprego por ano",
            tone: "danger",
          },
          {
            label: "Gasto novo de 1,40% do PIB",
            value: "~R$ 104 bi por ano",
            note: "Dinheiro nas mãos de quem consome",
          },
          {
            label: "Efeito na inflação",
            value: "6 meses para encher",
            note: "Cheio no pico, cai pela metade a cada 12 meses",
          },
        ]}
      />
    </Figure.Frame>
  );
}
