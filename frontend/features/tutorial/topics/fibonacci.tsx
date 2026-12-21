import { displayMoney } from "@/shared/lib/utils/display";
import { Figure } from "../figure/figure";
import { FIB_SWING, retracement } from "../lib/concept-examples";
import type { IllustrationProps } from "../lib/topics";

// Sobe de R$ 10 a R$ 20, corrige até perto de 38,2% e volta a subir
const PRICES = [10, 11.5, 12.8, 14.6, 16, 17.8, 20, 18.9, 17.4, 16.3, 16.2, 17.1, 18.4, 19.2];
const TOP = 6;
const STOP = 10;
const REVEAL = [TOP / (PRICES.length - 1), TOP / (PRICES.length - 1), 1, 1];

const money = (value: number) => `R$ ${value}`;
const percent = (level: number) => `${(level * 100).toLocaleString("pt-BR", { maximumFractionDigits: 1 })}%`;

/** A subida, os níveis de correção traçados entre a mínima e a máxima e o preço parando perto de 38,2%. */
export default function FibonacciIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>Subida de R$ 10,00 a R$ 20,00 e a correção</Figure.Heading>
      <div className="min-h-0 flex-1">
        <Figure.Lines
          points={PRICES.length}
          yMin={9}
          yMax={21}
          yTicks={[10, 15, 20]}
          formatY={money}
          series={[{ id: "price", values: PRICES, tone: "strong", reveal: REVEAL[step] ?? 1 }]}
          refs={FIB_SWING.levels.map((level) => ({
            value: retracement(level),
            label: `${percent(level)} · ${displayMoney(retracement(level))}`,
            lit: step >= 1 && (step !== 2 || level === 0.382),
          }))}
          marks={[{ x: STOP, value: PRICES[STOP] ?? 0, label: "Parou perto de 38,2%", lit: step === 2, below: true }]}
        />
      </div>
    </Figure.Frame>
  );
}
