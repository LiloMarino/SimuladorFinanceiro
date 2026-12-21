import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

/** O prêmio de risco que a dívida do governo soma à taxa dos títulos, e a cobertura automática. */
export default function TreasuryRiskIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Termômetro do risco: dívida sobre o PIB</Figure.Heading>
      <Figure.Columns
        max={0.04}
        ticks={[0, 0.02, 0.04]}
        format={(value) => `${(value * 100).toLocaleString("pt-BR")}%`}
        columns={[
          {
            id: "50",
            label: "Dívida de 50%",
            note: <b className="font-mono">0</b>,
            lit: step === 0,
            segments: [{ value: 0, tone: "base" }],
          },
          {
            id: "60",
            label: "60%",
            note: <b className="font-mono">+0,44</b>,
            lit: step === 1,
            segments: [{ value: 0.0044, tone: "strong" }],
          },
          {
            id: "80",
            label: "80%",
            note: <b className="font-mono">+1,64</b>,
            lit: step === 1,
            segments: [{ value: 0.0164, tone: "strong" }],
          },
          {
            id: "100",
            label: "100%",
            note: <b className="font-mono">+3,44</b>,
            lit: step === 1 || step === 2,
            segments: [{ value: 0.0344, tone: "strong" }],
          },
        ]}
      />
      <Figure.Part lit={step === 3} className="rounded-lg border bg-card px-3 py-2 text-[13px]">
        <b>Cobertura:</b> sem caixa, a despesa vende a liquidez diária e o Tesouro Selic; ligada, vende também Prefixado
        e IPCA+.
      </Figure.Part>
    </Figure.Frame>
  );
}
