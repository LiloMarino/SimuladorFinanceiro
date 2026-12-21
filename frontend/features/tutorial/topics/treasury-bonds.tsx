import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** Os três títulos na mesma régua, e a taxa de hoje dividida em base e prêmio. */
export default function TreasuryBondsIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Três títulos, a mesma régua: equivale hoje</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Tesouro Selic", value: "Segue a SELIC", note: "Rende a taxa do dia; o preço quase não muda" },
          { label: "Tesouro Prefixado", value: "12,92% ao ano", note: "Taxa certa desde a compra até o vencimento" },
          { label: "Tesouro IPCA+", value: "14,48% ao ano", note: "IPCA de 4,60% + 9,45%: protege da inflação" },
          {
            label: "Taxa de hoje",
            value: "11,18% + 2,34",
            note: "Base, que segue juros e inflação, mais o prêmio de risco",
          },
        ]}
      />
    </Figure.Frame>
  );
}
