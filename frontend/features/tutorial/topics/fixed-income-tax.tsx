import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const BRACKETS = [
  { label: "Até 180 dias", rate: 0.225 },
  { label: "Até 360 dias", rate: 0.2 },
  { label: "Até 720 dias", rate: 0.175 },
  { label: "Acima de 720", rate: 0.15 },
] as const;

const percent = (value: number) => `${(value * 100).toLocaleString("pt-BR", { maximumFractionDigits: 1 })}%`;

/** A tabela regressiva do IR da renda fixa e o resgate líquido de um exemplo. */
export default function FixedIncomeTaxIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>IR sobre o rendimento, pelo tempo aplicado</Figure.Heading>
      <Figure.Columns
        max={0.25}
        ticks={[0, 0.1, 0.2]}
        format={percent}
        columns={BRACKETS.map((bracket, index) => ({
          id: bracket.label,
          label: bracket.label,
          note: <b className="font-mono">{percent(bracket.rate)}</b>,
          lit: step === 1 ? index === 1 : step === 2 ? index === 3 : step !== 3,
          segments: [
            { value: bracket.rate, tone: index === 1 && step === 1 ? ("strong" as const) : ("base" as const) },
          ],
        }))}
      />
      <Figure.Readout
        items={[
          {
            label: "Rendeu R$ 1.000 em 200 dias",
            value: "R$ 10.800 líquido",
            note: "Bruto R$ 11.000 − 20% de IR",
            lit: step <= 1,
          },
          {
            label: "IOF",
            value: "Até o 29º dia",
            note: "Resgatar no 1º dia perde 96% do rendimento",
            tone: "danger",
            lit: step === 3,
          },
        ]}
      />
    </Figure.Frame>
  );
}
