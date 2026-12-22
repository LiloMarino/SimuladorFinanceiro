import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const MAX = 2_400;
const TICKS = [0, 1_000, 2_000];
const money = (value: number) => (value === 0 ? "0" : `R$ ${value.toLocaleString("pt-BR")}`);

// Parcela de R$ 2.281,48: na 1ª, R$ 369,98 de juro; na 12ª, R$ 208,51; na 24ª, R$ 16,76
const SPLITS = [
  { id: "1", label: "1ª parcela", interest: 369.98 },
  { id: "12", label: "12ª parcela", interest: 208.51 },
  { id: "24", label: "24ª parcela", interest: 16.76 },
] as const;
const PAYMENT = 2_281.48;

/** O juro da nota e a parcela fixa da Tabela Price, com o juro caindo de uma parcela para a outra. */
export default function LoanRateIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>R$ 50.000 em 24 vezes, nota A</Figure.Heading>
      <Figure.Readout
        items={[
          { label: "Juro", value: "9,25% ao ano", note: "Selic 4,25% + 5 da nota A", lit: step <= 1 },
          { label: "Parcela fixa", value: "R$ 2.281,48", lit: step === 2 },
          { label: "Juro no prazo todo", value: "~R$ 4.755", lit: step === 3 },
        ]}
      />
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={money}
        columns={SPLITS.map((split) => ({
          id: split.id,
          label: split.label,
          shown: step >= 2,
          lit: step >= 2,
          segments: [
            { value: PAYMENT - split.interest, tone: "base" as const, text: "abate a dívida" },
            { value: split.interest, tone: "strong" as const },
          ],
        }))}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "Juro" },
          { swatch: "base", label: "O que abate a dívida" },
        ]}
      />
    </Figure.Frame>
  );
}
