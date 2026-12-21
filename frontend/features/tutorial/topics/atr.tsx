import { displayMoney } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { ATR, PHASES, TIGHT_STOP, WIDE_STOP } from "../lib/indicator-examples";
import type { IllustrationProps } from "../lib/topics";
import { PricePanel } from "./indicator-price";
import { closeMark } from "./indicator-marks";

// Passos do texto (índices de `steps` em topics.ts)
const WHAT = 0;
const SIZE = 1;
const HIT = 2;

const BUY = PHASES.top;

/** O ATR embaixo do preço e os dois stops de uma compra no topo: o apertado cai no dia seguinte, o de 2 ATR aguenta. */
export default function AtrIllustration({ step }: IllustrationProps) {
  const atrToday = ATR[BUY] ?? 0;
  return (
    <Figure.Frame>
      <Figure.Heading>Fechamento de 70 pregões e o ATR de 14 pregões</Figure.Heading>
      <PricePanel
        reveal={1}
        marks={[closeMark(BUY + 1, "compra R$ 38,50", step === HIT || step === WHAT, { anchor: "end", lift: 16 })]}
        refs={[
          { value: TIGHT_STOP, label: `stop ${displayMoney(TIGHT_STOP)}`, lit: step === HIT },
          { value: WIDE_STOP, label: `stop a 2 ATR: ${displayMoney(WIDE_STOP)}`, lit: step === HIT, tone: "muted" },
        ]}
      />
      <Figure.Lines
        points={ATR.length}
        yMin={0.6}
        yMax={1.5}
        yTicks={[0.8, 1, 1.2, 1.4]}
        formatY={(value) => displayMoney(value)}
        series={[{ id: "atr", values: ATR, tone: "ink", reveal: 1 }]}
        marks={[
          { x: 19, value: ATR[19] ?? 0, label: displayMoney(ATR[19] ?? 0), lit: step === SIZE, below: true },
          { x: 49, value: ATR[49] ?? 0, label: displayMoney(ATR[49] ?? 0), lit: step === SIZE },
          { x: BUY, value: atrToday, label: `${displayMoney(atrToday)} por dia`, lit: step === WHAT || step === HIT },
        ]}
      />
      <Figure.Legend
        items={[
          { swatch: "strong", label: "Fechamento" },
          { swatch: "ink", label: "ATR 14, em reais por dia" },
        ]}
      />
    </Figure.Frame>
  );
}
