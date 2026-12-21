import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

const POINTS = 13;
const STEADY = Array.from({ length: POINTS }, (_, index) => 10_000 + (1_000 * index) / (POINTS - 1));
// Mesmo começo e mesmo fim, com o caminho subindo e descendo
const BUMPY = [10_000, 10_900, 9_800, 10_700, 9_300, 10_200, 11_400, 10_100, 11_800, 10_600, 11_600, 10_500, 11_000];

const thousands = (value: number) => `${(value / 1000).toLocaleString("pt-BR")} mil`;

/** Duas carteiras com o mesmo retorno no ano: uma em linha reta, outra que sobe e desce. */
export default function VolatilityIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Duas carteiras, as duas com +10% no ano</Figure.Heading>
      <Figure.Readout
        items={[
          {
            label: "A: quase toda renda fixa",
            value: "~1% ao ano",
            note: "Volatilidade",
            lit: step === 1 || step === 0,
          },
          {
            label: "B: só ações",
            value: "~25% ao ano",
            note: "Volatilidade",
            tone: "danger",
            lit: step === 2 || step === 0,
          },
        ]}
      />
      <div className="min-h-0 flex-1">
        <Figure.Lines
          points={POINTS}
          yMin={9_000}
          yMax={12_000}
          yTicks={[9_000, 10_000, 11_000, 12_000]}
          formatY={thousands}
          series={[
            { id: "steady", values: STEADY, tone: "ink", reveal: 1, lit: step !== 2 },
            { id: "bumpy", values: BUMPY, tone: "strong", reveal: step === 1 ? 0 : 1, lit: step !== 1 },
          ]}
        />
      </div>
      <Figure.Part lit={step === 3} className="rounded-lg border bg-card px-3 py-2 text-[13px]">
        <b>Janela móvel:</b> a volatilidade só dos últimos 63 pregões, dia a dia.
      </Figure.Part>
    </Figure.Frame>
  );
}
