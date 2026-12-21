import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const MAX = 0.2;
const TICKS = [0, 0.1, 0.2];
const percent = (value: number) => `${Math.round(value * 100)}%`;

/** O retorno acima do CDI contra a oscilação toda (Sharpe) e contra só a oscilação para baixo (Sortino). */
export default function SharpeSortinoIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Retorno acima do CDI por unidade de oscilação</Figure.Heading>
      <Figure.Readout
        items={[
          { label: "Sharpe", value: step >= 1 ? "0,50" : "—", note: "8 ÷ 16", lit: step === 1 || step === 3 },
          { label: "Sortino", value: step >= 2 ? "0,80" : "—", note: "8 ÷ 10", lit: step >= 2 },
        ]}
      />
      <Figure.Columns
        max={MAX}
        ticks={TICKS}
        format={percent}
        columns={[
          {
            id: "excess",
            label: "Acima do CDI",
            note: <b className="font-mono">18% − 10% = 8</b>,
            lit: step === 0 || step === 3,
            segments: [{ value: 0.08, tone: "strong" }],
          },
          {
            id: "volatility",
            label: "Volatilidade",
            note: <b className="font-mono">16%</b>,
            shown: step >= 1,
            lit: step === 1,
            segments: [{ value: 0.16, tone: "base" }],
          },
          {
            id: "downside",
            label: "Só para baixo",
            note: <b className="font-mono">10%</b>,
            shown: step >= 2,
            lit: step === 2,
            segments: [{ value: 0.1, tone: "base" }],
          },
        ]}
      />
      <Figure.Part lit={step === 3} className="rounded-lg border bg-card px-3 py-2 text-[13px]">
        Abaixo de 0 perdeu para o CDI · perto de 1 é bom · acima de 2 é raro
      </Figure.Part>
    </Figure.Frame>
  );
}
