import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const ROWS = [
  { label: "Giro", value: "3,00", note: "R$ 300 mil negociados ÷ R$ 100 mil de patrimônio médio" },
  {
    label: "Impacto de preço ligado",
    value: "Compra sobe o preço",
    note: "A ordem grande paga mais que o preço do dia",
  },
  {
    label: "Custo de impacto",
    value: "R$ 100",
    note: "100 ações a R$ 11,00 com o histórico em R$ 10,00",
    tone: "danger",
  },
  { label: "IR pago", value: "Já descontado", note: "Sai do patrimônio a cada venda com lucro" },
] as const;

/** O giro da carteira, o custo do impacto das ordens grandes e o IR, uma linha por passo. */
export default function TurnoverImpactIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>O que cada negócio custa</Figure.Heading>
      <div className="grid min-h-0 flex-1 content-center gap-2">
        {ROWS.map((row, index) => (
          <Figure.Readout key={row.label} items={[{ ...row, lit: step === index }]} />
        ))}
      </div>
    </Figure.Frame>
  );
}
