import { displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { growth, RISK_RETURNS } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const STEADY = growth(RISK_RETURNS.steady);
const BUMPY = growth(RISK_RETURNS.bumpy);
const YEARS = STEADY.map((_, year) => `Ano ${year}`);
const LAST = STEADY.length - 1;
/** Até que ano cada passo desenha as linhas, como fração do eixo. */
const REVEAL = [0, 2 / LAST, 3 / LAST, 1];

const thousands = (value: number) => `${value / 1000} mil`;

/** Dois ativos: o que rende 10% todo ano e o que sobe forte, cai 30% no terceiro ano e termina na frente. */
export default function RiskReturnIllustration({ step }: IllustrationProps) {
  const reveal = REVEAL[step] ?? 1;

  return (
    <Figure.Frame>
      <Figure.Heading>R$ 10.000 em cada ativo, ano a ano</Figure.Heading>
      <Figure.Readout
        items={[
          { label: "A: 10% todo ano", value: displayMoneyWhole(STEADY[Math.round(reveal * LAST)] ?? 0) },
          {
            label: "B: sobe e cai",
            value: displayMoneyWhole(BUMPY[Math.round(reveal * LAST)] ?? 0),
            tone: step === 2 ? "danger" : "default",
            lit: step >= 1,
          },
        ]}
      />
      <div className="min-h-0 flex-1">
        <Figure.Lines
          points={STEADY.length}
          xLabels={YEARS}
          yMin={8_000}
          yMax={18_000}
          yTicks={[10_000, 14_000, 18_000]}
          formatY={thousands}
          series={[
            { id: "steady", values: STEADY, tone: "ink", reveal },
            { id: "bumpy", values: BUMPY, tone: "strong", reveal: step >= 1 ? reveal : 0 },
          ]}
          marks={[{ x: 3, value: BUMPY[3] ?? 0, label: "−30%", lit: step === 2, below: true }]}
        />
      </div>
      <Figure.Legend
        items={[
          { swatch: "ink", label: "A: rende 10% todo ano" },
          { swatch: "strong", label: "B: rende mais na média e cai 30% num ano" },
        ]}
      />
    </Figure.Frame>
  );
}
