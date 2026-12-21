import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

// O valor pela curva sobe sempre; o preço de mercado desce quando a taxa sobe e encontra a curva no vencimento
const CURVE = [20_000, 21_100, 22_300, 23_600, 24_900, 26_683, 28_200, 29_800, 31_500];
const MARKET = [20_000, 20_600, 21_400, 22_500, 23_400, 24_266, 26_400, 28_900, 31_500];
const TODAY = 5;

const thousands = (value: number) => `${value / 1000} mil`;

/** A curva do título contra o preço do dia: a diferença é a marcação, que some no vencimento. */
export default function MarkToMarketIllustration({ step }: IllustrationProps) {
  const reveal = step >= 3 ? 1 : TODAY / (CURVE.length - 1);

  return (
    <Figure.Frame>
      <Figure.Heading>R$ 20.000 num Prefixado comprado a 11,80% ao ano</Figure.Heading>
      <Figure.Readout
        items={[
          { label: "Pela curva", value: "R$ 26.682,67", lit: step === 0 || step === 2 },
          {
            label: "No mercado hoje",
            value: "R$ 24.266,25",
            note: "A taxa subiu para 13,52%",
            lit: step >= 1 && step < 3,
          },
          { label: "Marcação", value: step >= 2 ? "−R$ 2.416,42" : "—", tone: "danger", lit: step === 2 },
        ]}
      />
      <div className="min-h-0 flex-1">
        <Figure.Lines
          points={CURVE.length}
          yMin={19_000}
          yMax={32_000}
          yTicks={[20_000, 25_000, 30_000]}
          formatY={thousands}
          series={[
            { id: "curve", values: CURVE, tone: "ink", reveal },
            { id: "market", values: MARKET, tone: "strong", reveal: step >= 1 ? reveal : 0 },
          ]}
          marks={[
            { x: CURVE.length - 1, value: 31_500, label: "No vencimento, iguais", lit: step === 3, anchor: "end" },
          ]}
        />
      </div>
      <Figure.Legend
        items={[
          { swatch: "ink", label: "Valor pela taxa travada" },
          { swatch: "strong", label: "Preço de venda do dia" },
        ]}
      />
    </Figure.Frame>
  );
}
