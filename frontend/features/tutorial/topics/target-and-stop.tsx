import { Figure } from "../figure/figure";
import type { IllustrationProps } from "../lib/topics";

// O preço sai do preço médio, balança e sobe até tocar o alvo
const PRICES = [20, 19.6, 20.3, 19.8, 20.6, 21.1, 20.7, 21.5, 22];
const money = (value: number) => `R$ ${value}`;

/** A escada da saída em par: o alvo a +10% e a proteção a −5% do preço médio; o alvo executa e a proteção cancela. */
export default function TargetAndStopIllustration({ step }: IllustrationProps) {
  return (
    <Figure.Frame>
      <Figure.Heading>100 ações com preço médio de R$ 20,00</Figure.Heading>
      <Figure.Readout
        items={[
          {
            label: "Alvo, +10%",
            value: "R$ 22,00",
            note: step === 3 ? "Vendeu: +R$ 200" : "Vende se subir até aqui",
            lit: step === 1 || step === 3,
          },
          {
            label: "Proteção, −5%",
            value: "R$ 19,00",
            note: step === 3 ? "Cancelada sozinha" : "Vende a mercado se cair até aqui",
            tone: "danger",
            lit: step === 2,
          },
        ]}
      />
      <div className="min-h-0 flex-1">
        <Figure.Lines
          points={PRICES.length}
          yMin={18}
          yMax={23}
          yTicks={[19, 20, 22]}
          formatY={money}
          series={[{ id: "price", values: PRICES, tone: "strong", reveal: step === 3 ? 1 : 0.05 }]}
          refs={[
            { value: 22, label: "Alvo", lit: step >= 1, hatch: "above" },
            { value: 20, label: "Preço médio", lit: true },
            { value: 19, label: "Proteção", lit: step >= 2 && step < 3, hatch: "below" },
          ]}
          marks={[{ x: PRICES.length - 1, value: 22, label: "Alvo executou", lit: step === 3, anchor: "end" }]}
        />
      </div>
    </Figure.Frame>
  );
}
