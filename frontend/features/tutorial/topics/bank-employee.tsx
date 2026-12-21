import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O Bancário com a SELIC a 16%: uma leitura por passo. */
export default function BankEmployeeIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>O Bancário com a SELIC a 16%</Figure.Heading>
      <Figure.Rows
        step={step}
        rows={[
          { label: "Fator da renda", value: "1,16", note: "1 + 4 × (16% − 12%)" },
          { label: "Renda", value: "R$ 10.208", note: "R$ 8.800 × 1,16" },
          { label: "Prefixado de 1 ano", value: "11,84%", note: "R$ 1.000 viram R$ 1.118,40" },
          { label: "CDB da casa", value: "12,84%", note: "1 ponto acima do prefixado" },
        ]}
      />
    </Figure.Frame>
  );
}
