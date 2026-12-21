import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const OPTIONS = [
  { label: "Ações", value: "R$ 8.000 a R$ 12.500", note: "O preço sobe e desce a cada pregão" },
  { label: "Renda fixa", value: "R$ 11.000", note: "O banco promete o rendimento" },
  { label: "Tesouro", value: "R$ 11.000", note: "O governo paga, se você esperar o vencimento" },
  { label: "Fundos", value: "R$ 9.000 a R$ 13.000", note: "Uma gestora escolhe por você" },
  { label: "Crédito", value: "−R$ 1.500", note: "Dinheiro emprestado: você paga o juro", tone: "danger" },
] as const;

/** R$ 10.000 por um ano em cada lugar do jogo: uma linha por opção, acesa no passo que a explica. */
export default function InvestmentOptionsIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>R$ 10.000 por um ano, em cada lugar</Figure.Heading>
      <div className="grid min-h-0 flex-1 content-center gap-2">
        {OPTIONS.map((option, index) => (
          <Figure.Readout key={option.label} items={[{ ...option, lit: step === index }]} />
        ))}
      </div>
    </Figure.Frame>
  );
}
