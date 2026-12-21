import { displayMoney, displayMoneyWhole } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { MARK_TO_MARKET, markToMarketExample } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

const EXAMPLE = markToMarketExample();
const YEARS = EXAMPLE.curve.map((_, year) => `Ano ${year}`);
const LAST = EXAMPLE.curve.length - 1;

const thousands = (value: number) => `${value / 1000} mil`;

/** A curva do título contra o preço do dia: a diferença é a marcação, que some no vencimento. */
export default function MarkToMarketIllustration({ step }: IllustrationProps) {
  const reveal = step >= 3 ? 1 : MARK_TO_MARKET.elapsed / LAST;

  return (
    <Figure.Frame>
      <Figure.Heading>{displayMoneyWhole(MARK_TO_MARKET.start)} num Prefixado de 5 anos a 11,80% ao ano</Figure.Heading>
      <Figure.Readout
        items={[
          { label: "Pela curva, no ano 2", value: displayMoney(EXAMPLE.today.curve), lit: step === 0 || step === 2 },
          {
            label: "No mercado hoje",
            value: displayMoney(EXAMPLE.today.market),
            note: "A taxa subiu para 13,52%",
            lit: step >= 1 && step < 3,
          },
          {
            label: "Marcação",
            value: step >= 2 ? `−${displayMoney(-EXAMPLE.markdown)}` : "—",
            tone: "danger",
            lit: step === 2,
          },
        ]}
      />
      <div className="min-h-0 flex-1">
        <Figure.Lines
          points={EXAMPLE.curve.length}
          xLabels={YEARS}
          yMin={18_000}
          yMax={38_000}
          yTicks={[20_000, 28_000, 36_000]}
          formatY={thousands}
          series={[
            { id: "curve", values: EXAMPLE.curve, tone: "ink", reveal },
            { id: "market", values: EXAMPLE.market, tone: "strong", reveal: step >= 1 ? reveal : 0 },
          ]}
          marks={[{ x: LAST, value: EXAMPLE.maturity, label: "No vencimento, iguais", lit: step === 3, anchor: "end" }]}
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
